"""Bounded/resumable BIGANN prefix download; never accept an unbounded response."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from collections import deque
import io
import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
import time
from urllib.request import Request, urlopen

URL = 'https://dl.fbaipublicfiles.com/billion-scale-ann-benchmarks/bigann/base.1B.u8bin'
N, D, SOURCE_N = 10_000_000, 128, 1_000_000_000
SIZE = 8 + N * D
SOURCE_SIZE = 8 + SOURCE_N * D


def fetch_range(url, start, end, total, output, opener=urlopen, validator=None):
    request = Request(url, headers={'Range': f'bytes={start}-{end}', 'Accept-Encoding': 'identity'})
    if validator:
        request.add_header('If-Range', validator)
    with opener(request, timeout=30) as response:
        match = re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)', response.headers.get('Content-Range', ''))
        if response.status != 206 or not match or tuple(map(int, match.groups())) != (start, end, total):
            raise ValueError('server did not honor exact HTTP 206 Content-Range; download refused')
        length = end-start+1
        if response.headers.get('Content-Encoding', 'identity') != 'identity':
            raise ValueError('encoded Range response refused')
        if response.headers.get('Content-Length') and int(response.headers['Content-Length']) != length:
            raise ValueError('Content-Length mismatch')
        remaining = length
        while remaining:
            data = response.read(min(1 << 20, remaining))
            if not data:
                raise OSError('truncated range response')
            output.write(data)
            remaining -= len(data)
        if response.read(1):
            raise ValueError('oversized Range response')
        return dict(response.headers)


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def download(destination, retries=3, workers=4):
    if not 1 <= workers <= 8:
        raise ValueError("workers must be in [1,8]")
    destination.mkdir(parents=True, exist_ok=True)
    final = destination/'points.u8bin'
    manifest = destination/'manifest.json'
    partial = destination/'source-prefix.part'
    if final.exists():
        info = json.loads(manifest.read_text())
        if final.stat().st_size != SIZE or sha(final) != info['sha256']:
            raise ValueError('existing dataset checksum/size mismatch')
        with final.open('rb') as stream:
            if struct.unpack('<II', stream.read(8)) != (N, D):
                raise ValueError('existing subset header mismatch')
        return info
    offset = partial.stat().st_size if partial.exists() else 0
    if offset > SIZE:
        raise ValueError('oversized partial file; preserve for inspection')
    # A separate 8-byte request validates source identity before appending anything.
    import io
    header = io.BytesIO()
    identity = None
    for attempt in range(retries):
        try:
            header.seek(0); header.truncate()
            identity = fetch_range(URL, 0, 7, SOURCE_SIZE, header)
            break
        except OSError:
            if attempt+1 == retries: raise
            time.sleep(2**attempt)
    validator = identity.get('ETag') or identity.get('Last-Modified')
    resume_file = destination/'resume.json'
    provenance = dict(url=URL, target_bytes=SIZE, source_bytes=SOURCE_SIZE, validator=validator)
    if offset and not resume_file.exists():
        # Recover a pre-sidecar partial only after checking its source header and tail.
        # This checks source continuity, not an independently trusted full-prefix hash.
        begin=max(0,offset-65536)
        tail=io.BytesIO()
        fetch_range(URL,begin,offset-1,SOURCE_SIZE,tail,validator=validator)
        with partial.open('rb') as stream:
            stream.seek(begin)
            if stream.read(offset-begin)!=tail.getvalue():
                raise ValueError('legacy resume tail mismatch; partial preserved')
        resume_file.write_text(json.dumps(provenance,indent=2)+'\n')
        print(f'verified legacy partial continuity at {offset} bytes',flush=True)
    if offset:
        if json.loads(resume_file.read_text()) != provenance:
            raise ValueError('resume provenance changed; existing partial preserved')
    else:
        resume_file.write_text(json.dumps(provenance,indent=2)+'\n')
    if struct.unpack('<II', header.getvalue()) != (SOURCE_N, D):
        raise ValueError('unexpected BIGANN source header')
    if offset:
        with partial.open('rb') as stream:
            if stream.read(8) != header.getvalue():
                raise ValueError('resume header mismatch')
    if shutil.disk_usage(destination).free < SIZE-offset+(256 << 20):
        raise ValueError('insufficient disk reserve')
    def chunk(begin,end):
        for attempt in range(retries):
            try:
                buffer=io.BytesIO()
                fetch_range(URL,begin,end,SOURCE_SIZE,buffer,validator=validator)
                return buffer.getvalue()
            except OSError:
                if attempt+1==retries: raise
                time.sleep(2**attempt)
    # Sliding window: at most workers MiB buffered, ordered append, no sparse holes.
    with partial.open('ab') as output, ThreadPoolExecutor(max_workers=workers) as pool:
        pending=deque()
        next_byte=offset
        while pending or next_byte<SIZE:
            while len(pending)<workers and next_byte<SIZE:
                end=min(next_byte+(1<<20),SIZE)-1
                pending.append(pool.submit(chunk,next_byte,end))
                next_byte=end+1
            data=pending.popleft().result()
            output.write(data);output.flush()
            offset+=len(data)
            print(f'prefix {offset}/{SIZE} bytes',flush=True)
    if partial.stat().st_size != SIZE:
        raise ValueError('prefix size mismatch')
    source_sha = sha(partial)
    with partial.open('r+b') as stream:
        if stream.read(8) != header.getvalue():
            raise ValueError('download header mismatch')
        stream.seek(0)
        stream.write(struct.pack('<II', N, D))
    partial.rename(final)
    info = dict(schema_version=1, dataset_id='sift-10m', N=N, D=D, dtype='uint8',
                layout='row-major', source=URL, license='CC0 (upstream listing)',
                source_range=f'bytes=0-{SIZE-1}', source_header=[SOURCE_N,D],
                source_prefix_sha256=source_sha, sha256=sha(final), bytes=SIZE,
                checksum_scope='locally computed integrity; no trusted upstream prefix hash available',
                views=[dict(id=f'sift-{label}', N=n, file='points.u8bin', offset=8)
                       for label,n in [('10k',10000),('100k',100000),('1m',1000000),('5m',5000000),('10m',N)]])
    manifest.write_text(json.dumps(info, indent=2)+'\n')
    return info


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--output', type=Path, default=Path('data/kmeans/public/sift-10m'))
    args = parser.parse_args()
    try:
        print(json.dumps(download(args.output,workers=args.workers), indent=2))
    except (OSError, ValueError) as error:
        parser.exit(2, f'BLOCKED: {error}\n')
