"""Create benchmark-compatible logical prefix manifests; payload is never duplicated."""
from pathlib import Path
import struct
from data_io import ROOT, digest, load_json, write_json


def main():
    base=ROOT/'data/kmeans/public/sift-10m'
    metadata=load_json(base/'manifest.json')
    source=base/'points.u8bin'
    if source.stat().st_size!=1_280_000_008 or digest(source)!=metadata['sha256']:
        raise ValueError('SIFT subset is not verified')
    with source.open('rb') as stream:
        if struct.unpack('<II',stream.read(8))!=(10_000_000,128): raise ValueError('subset header mismatch')
    # Do not overwrite the downloader provenance manifest at sift-10m.
    for suffix,n in [('10k',10000),('100k',100000),('1m',1000000),('5m',5000000),('10m-view',10000000)]:
        target=base.parent/f'sift-{suffix}'
        target.mkdir(exist_ok=True)
        link=target/'points.u8bin'
        if not link.exists(): link.symlink_to('../sift-10m/points.u8bin')
        if link.resolve()!=source.resolve(): raise ValueError('existing view points elsewhere')
        write_json(target/'manifest.json',dict(schema_version=1,dataset_id=target.name,algorithm='kmeans',
                   N=n,D=128,K_reference=8,fixture=False,distribution='SIFT-prefix',seed=None,
                   source=metadata['source'],license='CC0',inputs=dict(points=dict(file=link.name,
                   shape=[n,128],dtype='|u1',format='u8bin',bytes=metadata['bytes'],sha256=metadata['sha256']))))
    print('PASS 5 logical prefix manifests; one shared payload')


if __name__=='__main__': main()
