"""Restore datasets-v1. Python 3.12+. No token or Git LFS required."""
import argparse
import hashlib
from http.client import HTTPException
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import struct
from tempfile import TemporaryDirectory
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import zipfile

ROOT=Path(__file__).resolve().parents[1]
CAT=ROOT/'data/datasets-v1'
BASE='https://github.com/lovemom-exe/K-Means-Parallel-/releases/download/datasets-v1/'
BLOCK=1<<20


def sha(f):
    with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()


def target(root,name):
    p=PurePosixPath(name)
    if not name or p.is_absolute() or p.as_posix()!=name or '..' in p.parts or '\\' in name or ':' in name:
        raise ValueError('unsafe relative path: '+name)
    if root.is_symlink():raise ValueError('symlink root')
    for part in p.parts:
        root=root/part
        if root.is_symlink():raise ValueError(f'unsafe symlink {root}')
    return root


def valid(f,meta):
    if f.is_symlink():raise ValueError(f'unexpected symlink: {f}')
    if not f.exists():return False
    if not f.is_file() or f.stat().st_size!=meta['bytes'] or sha(f)!=meta['sha256']:
        raise ValueError(f'size/SHA-256 mismatch; kept existing file: {f}')
    return True


def fetch(url,dest,meta,opener=urlopen,delay=1):
    if valid(dest,meta):return
    if not url.startswith('https://'):raise ValueError('HTTPS required')
    dest.parent.mkdir(parents=True,exist_ok=True)
    part=target(dest.parent,dest.name+'.part');length=meta['bytes']
    for attempt in range(4):
        if part.exists() and (not part.is_file() or part.stat().st_nlink!=1):raise ValueError('invalid partial')
        n=part.stat().st_size if part.exists() else 0
        if n>length:raise ValueError('oversized partial')
        if n==length:
            try:
                valid(part,meta)
            except ValueError:
                part.unlink()
                continue
            break
        req=Request(url,headers={'Accept-Encoding':'identity','User-Agent':'Group89-Datasets/1'})
        if n:req.add_header('Range',f'bytes={n}-')
        try:
            with opener(req,timeout=60) as reply:
                if hasattr(reply,'geturl') and not reply.geturl().startswith('https://'):
                    raise ValueError('HTTPS downgrade')
                if reply.headers.get('Content-Encoding','identity')!='identity':raise ValueError('encoded response')
                if reply.status==206:
                    if reply.headers.get('Content-Range')!=f'bytes {n}-{length-1}/{length}':
                        raise ValueError('invalid HTTP Content-Range')
                elif reply.status==200:n=0
                else:raise ValueError(f'unexpected HTTP status {reply.status}')
                remaining=length-n
                if int(reply.headers.get('Content-Length',remaining))!=remaining:raise ValueError('wrong length')
                with part.open('ab' if n else 'wb') as out:
                    while remaining:
                        buf=reply.read(min(BLOCK,remaining))
                        if not buf:raise OSError('short transfer')
                        out.write(buf);remaining-=len(buf)
                    if reply.read(1):raise ValueError('oversized response')
            break
        except (OSError,HTTPException) as exc:
            if attempt==3 or (isinstance(exc,HTTPError) and exc.code in (401,403,404)):raise
            time.sleep(delay*2**attempt)
    if not valid(part,meta):raise ValueError('incomplete transfer')
    os.link(part,dest);part.unlink()


def unpack(archive,stage,meta):
    allowed=meta['files']
    with zipfile.ZipFile(archive) as z:
        if sorted(z.namelist())!=sorted([*allowed,'NOTICE.txt']):raise ValueError('unknown or duplicate member')
        for member in z.infolist():
            name=member.filename
            if not re.fullmatch('[A-Za-z0-9_.-]+',name) or name in ('.','..') or stat.S_ISLNK(member.external_attr>>16):
                raise ValueError('unsafe member')
            if name=='NOTICE.txt':
                if member.file_size>65536 or hashlib.sha256(z.read(member)).hexdigest()!=meta['notice_sha256']:
                    raise ValueError('notice mismatch')
                continue
            if member.file_size!=allowed[name]['bytes']:raise ValueError('wrong expanded size')
            dst=target(stage,name)
            with z.open(member) as src,dst.open('xb') as out:shutil.copyfileobj(src,out,BLOCK)
            valid(dst,allowed[name])


def restore_origin(ds,meta,stage,cache):
    if ds=='sift-10m':
        from download_sift import download
        source=cache/'bigann'
        if source.is_symlink():raise ValueError('unsafe cache')
        for name in ('resume.json','source-prefix.part','points.u8bin','manifest.json'):
            f=target(source,name)
            if f.exists() and f.stat().st_nlink>1:raise ValueError('unsafe cache member')
        download(source,workers=3);shutil.copyfile(source/'points.u8bin',stage/'points.u8bin')
    elif ds in ('iris','pendigits','covertype'):
        import pandas as pd
        desc=json.loads((CAT/'manifests'/ds/'manifest.json').read_text())
        uri=f"https://archive.ics.uci.edu/static/public/{int(desc['uci_id'])}/data.csv"
        f=cache/(ds+'.csv');fetch(uri,f,meta['files']['uci-data.csv']);shutil.copyfile(f,stage/'uci-data.csv')
        table=pd.read_csv(f)
        table[desc['feature_names']].to_numpy(dtype='<f8').tofile(stage/'points.f64le')
        table[[desc['label_name']]].to_csv(stage/'labels.csv',index=False,lineterminator='\n')
    else:
        from generate_data import generate
        specs=json.loads((ROOT/'configs/datasets.json').read_text())['datasets']
        spec,=[s for s in specs if s['dataset_id']==ds and s['group'] in ('standard','sweeps')]
        original=generate(spec,stage/'generated').parent
        for f in meta['files']:
            if f!='manifest.json':shutil.copyfile(original/f,stage/f)
    shutil.copyfile(CAT/'manifests'/ds/'manifest.json',stage/'manifest.json')


def views(root,db):
    base=target(root,db['sift-10m']['path'])/'points.u8bin'
    with base.open('rb') as stream:
        if stream.read(8)!=struct.pack('<II',10000000,128):raise ValueError('wrong SIFT header')
    for suffix,n in [('10k',10000),('100k',100000),('1m',1000000),('5m',5000000),('10m-view',10000000)]:
        ds='sift-'+suffix;d=target(root,'kmeans/public/'+ds);d.mkdir(parents=True,exist_ok=True)
        src=CAT/'manifests'/ds/'manifest.json';m=json.loads(src.read_text())
        point=m['inputs']['points']
        if (m.get('dataset_id')!=ds or m.get('N')!=n or m.get('D')!=128 or
            point.get('bytes')!=1280000008 or
            point.get('sha256')!=db['sift-10m']['files']['points.u8bin']['sha256']):
            raise ValueError('prefix manifest mismatch')
        link=d/'points.u8bin'
        if not link.exists() and not link.is_symlink():link.symlink_to('../sift-10m/points.u8bin')
        if not link.is_symlink() or link.resolve()!=base.resolve():raise ValueError('wrong existing SIFT view')
        f=target(d,'manifest.json')
        if not f.exists():
            with f.open('xb') as out:out.write(src.read_bytes())
        if sha(f)!=sha(src):raise ValueError('existing SIFT view metadata differs')


def provision(root,all_data,source='auto',assets=None,only=None):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    db=json.loads((CAT/'index.json').read_text())['datasets']
    if only and not set(only)<=db.keys():raise ValueError('unknown dataset')
    cache=target(root,'.datasets-v1-cache');cache.mkdir(exist_ok=True)
    for ds,e in db.items():
        if (only and ds not in only) or (not only and not all_data and not e['small']):continue
        if e['name']!=ds+'.zip' or not re.fullmatch('[a-z0-9-]+',ds):raise ValueError('invalid catalog')
        folder=target(root,e['path']);need=[k for k,m in e['files'].items() if not valid(target(folder,k),m)]
        if need:
            folder.parent.mkdir(parents=True,exist_ok=True)
            with TemporaryDirectory(dir=folder.parent) as tmp:
                stage=Path(tmp)
                if e['small'] and source!='release' and assets is None:
                    for f in need:
                        src=CAT/('manifests' if f=='manifest.json' else 'small')/ds/f
                        shutil.copyfile(src,stage/f)
                elif assets is not None:
                    z=target(Path(assets),e['name'])
                    if not valid(z,e):raise FileNotFoundError(z)
                    unpack(z,stage,e)
                elif source=='offline':raise FileNotFoundError(folder)
                elif source=='official':restore_origin(ds,e,stage,cache)
                else:
                    archive=cache/e['name']
                    try:fetch(BASE+e['name'],archive,e)
                    except (OSError,HTTPException):
                        if source!='auto':raise
                        print(f'{ds}: release unavailable; using official source or generator',flush=True)
                        restore_origin(ds,e,stage,cache)
                    else:unpack(archive,stage,e)
                for f in need:
                    if not valid(stage/f,e['files'][f]):raise ValueError('missing '+f)
                folder.mkdir(exist_ok=True)
                for f in need:os.link(stage/f,folder/f)
        print('PASS',ds,'restored' if need else 'cached',flush=True)
    if (all_data and not only) or (only and 'sift-10m' in only):views(root,db)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    choice=ap.add_mutually_exclusive_group();choice.add_argument('--small',action='store_true')
    choice.add_argument('--all',action='store_true');choice.add_argument('--only',nargs='+')
    ap.add_argument('--source',choices=['auto','release','official','offline'],default='auto')
    ap.add_argument('--assets',type=Path,help='Offline directory containing datasets-v1 ZIPs')
    ap.add_argument('--data-root',type=Path,default=ROOT/'data')
    a=ap.parse_args()
    try:provision(a.data_root,a.all,a.source,a.assets,a.only)
    except (ValueError,OSError,KeyError,HTTPException,zipfile.BadZipFile) as e:ap.exit(2,'BLOCKED: '+str(e)+'\n')
