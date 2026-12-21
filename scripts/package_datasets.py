"""Build datasets-v1 on the owner machine from reviewed, hash-pinned inputs."""
import argparse
import hashlib
import json
import re
import shutil
import struct
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
UCI={'iris':('R. A. Fisher, Iris (1936)','10.24432/C56C76'),
     'pendigits':('E. Alpaydin & F. Alimoglu, Pen-Based Recognition of Handwritten Digits (1996)','10.24432/C5MG6K'),
     'covertype':('J. Blackard, Covertype (1998)','10.24432/C50K5N')}
SIFT='3f92342f582ebe3aa50751be105791e11894c4caac5b9d3321999457c56b054d'
SMALL={'dp-small','km-small','iris','pendigits'}
ALLOWED={'left.csv','right.csv','points.csv','labels.csv','uci-data.csv','points.f64le','left.f64le','right.f64le','points.u8bin'}


def sha(path):
    with path.open('rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()


def record(path):return dict(bytes=path.stat().st_size,sha256=sha(path))


def contents(source,license):
    m=json.loads((source/'manifest.json').read_text())
    if source.name!=m['dataset_id'] or m['license']!=license or not re.fullmatch('[a-z0-9-]+',source.name):
        raise ValueError('dataset identity or license mismatch')
    if source.name=='sift-10m':
        entries=[dict(file='points.u8bin',bytes=1280000008,sha256=SIFT)]
        if m['sha256']!=SIFT or m['N']!=10000000 or m['D']!=128:raise ValueError('not Rocky SIFT10M')
        with (source/'points.u8bin').open('rb') as stream:
            if stream.read(8)!=struct.pack('<II',10000000,128):raise ValueError('SIFT header')
    else:entries=list(m['inputs'].values())+list(m.get('attachments',{}).values())
    files={'manifest.json':record(source/'manifest.json')}
    for e in entries:
        name=e['file'];f=source/name
        if name not in ALLOWED or name in files or f.is_symlink():raise ValueError(name)
        files[name]=record(f)
        if any(e[k]!=v for k,v in files[name].items()):raise ValueError('checksum mismatch: '+str(f))
    return m,files


def package(source,dest,license,notice):
    m,files=contents(source,license)
    z=dest/(source.name+'.zip');note=notice.encode('utf-8')
    if z.exists():raise FileExistsError(z)
    tmp=z.with_suffix('.part')
    with zipfile.ZipFile(tmp,'x',compression=zipfile.ZIP_STORED) as archive:
        for name in sorted(files):
            with (source/name).open('rb') as src,archive.open(zipfile.ZipInfo(name),'w') as dst:
                shutil.copyfileobj(src,dst,1<<20)
        archive.writestr(zipfile.ZipInfo('NOTICE.txt'),note)
    if tmp.stat().st_size>=2**31:raise ValueError('asset exceeds release cap')
    with zipfile.ZipFile(tmp) as archive:
        if archive.testzip() is not None:raise ValueError('CRC failure')
    tmp.rename(z)
    return dict(name=z.name,**record(z),files=files,notice_sha256=hashlib.sha256(note).hexdigest(),
                license=license,N=m['N'],D=m.get('D'),K_reference=m.get('K_reference'),seed=m.get('seed'))


def build(out):
    data=ROOT/'data';catalog=out/'datasets-v1';assets=out/'assets';assets.mkdir(parents=True);catalog.mkdir()
    specs=json.loads((ROOT/'configs/datasets.json').read_text())['datasets']
    sources=[data/s['algorithm']/'generated'/s['dataset_id'] for s in specs if s['group'] in ('standard','sweeps')]
    sources += [data/'kmeans/public'/s for s in [*UCI,'sift-10m']]
    entries={};checks=[];payload=[]
    for src in sources:
        ds=src.name;path=src.relative_to(data).as_posix()
        if ds in UCI:
            author,doi=UCI[ds];license='CC-BY-4.0'
            note=f'{author}. UCI Machine Learning Repository. https://doi.org/{doi}\nCC BY 4.0 https://creativecommons.org/licenses/by/4.0/\nUnmodified source CSV; Group 89 converted feature columns to little-endian float64 and separated labels. No endorsement.\n'
        elif ds=='sift-10m':
            license='CC0 (upstream listing)'
            note='BIGANN — Big ANN Benchmarks, NeurIPS 2021. https://big-ann-benchmarks.com/neurips21.html\nCC0 https://creativecommons.org/publicdomain/zero/1.0/\nFirst 10M uint8 rows of the base file. Row-count header rewritten to 10000000. See manifest for source and prefix hash.\n'
        else:
            license='MIT';note='Group 89 synthetic data. PCG64; parameters in manifest.json.\n'+(ROOT/'LICENSE').read_text()
        e=package(src,assets,license,note);e.update(path=path,small=ds in SMALL);entries[ds]=e
        checks.append(e['sha256']+'  '+e['name']);print(ds,e['bytes'],e['sha256'],flush=True)
        folder=catalog/'manifests'/ds;folder.mkdir(parents=True)
        shutil.copyfile(src/'manifest.json',folder/'manifest.json');(folder/'NOTICE.txt').write_text(note)
        for name,meta in e['files'].items():
            payload.append(meta['sha256']+'  data/'+path+'/'+name)
            if ds in SMALL and name!='manifest.json':
                small=catalog/'small'/ds;small.mkdir(parents=True,exist_ok=True);shutil.copyfile(src/name,small/name)
    for suffix in ('10k','100k','1m','5m','10m-view'):
        folder=catalog/'manifests'/('sift-'+suffix);folder.mkdir()
        shutil.copyfile(data/'kmeans/public'/folder.name/'manifest.json',folder/'manifest.json')
    (catalog/'index.json').write_text(json.dumps(dict(tag='datasets-v1',datasets=entries),indent=2)+'\n')
    (catalog/'SHA256SUMS').write_text('\n'.join(checks)+'\n');(catalog/'PAYLOAD.sha256').write_text('\n'.join(payload)+'\n')
    shutil.copyfile(catalog/'SHA256SUMS',assets/'SHA256SUMS');shutil.copyfile(catalog/'index.json',assets/'index.json')
    print('PASS',len(entries),sum(e['bytes'] for e in entries.values()))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True)
    build(p.parse_args().out)
