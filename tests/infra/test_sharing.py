"""Offline tests of the publication contract, not benchmark samples."""
from pathlib import Path
import hashlib
import io
import json
import zipfile
import pytest


def test_catalog_and_asset_contents(tmp_path):
    from package_datasets import package
    source=Path('data/dot_product/samples/dp-known')
    info=package(source,tmp_path,'MIT','Group 89')
    z=tmp_path/info['name']
    assert info['bytes']==z.stat().st_size<2**31
    assert info['sha256']==hashlib.sha256(z.read_bytes()).hexdigest()
    with zipfile.ZipFile(z) as a:
        assert sorted(a.namelist())==['NOTICE.txt','left.csv','manifest.json','right.csv']
        assert a.read('left.csv')==(source/'left.csv').read_bytes()
        assert a.testzip() is None
    with pytest.raises(FileExistsError):package(source,tmp_path,'MIT','Group 89')


def test_disallow_mismatched_license(tmp_path):
    from package_datasets import package
    with pytest.raises(ValueError):package(Path('data/dot_product/samples/dp-known'),tmp_path,'CC0','wrong')

def test_resumable_http_and_skip(tmp_path):
    from fetch_all_data import fetch
    data=b'abcdefghijk'; dest=tmp_path/'a.zip'; (tmp_path/'a.zip.part').write_bytes(data[:4]);attempts=[]
    class Reply(io.BytesIO):
        status=206
        headers={'Content-Range':'bytes 4-10/11','Content-Length':'7'}
    def open_url(req,timeout):
        attempts.append(req.get_header('Range'))
        if len(attempts)==1:raise OSError('transient')
        return Reply(data[4:])
    spec={'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
    for _ in range(2):fetch('https://example.invalid/data',dest,spec,opener=open_url,delay=0)
    assert dest.read_bytes()==data and attempts==['bytes=4-','bytes=4-']


def test_bad_range_hash_and_symlink(tmp_path):
    from fetch_all_data import fetch, target
    path=tmp_path/'a.zip';part=tmp_path/'a.zip.part';part.write_bytes(b'abc')
    class Bad(io.BytesIO):
        status=206
        headers={'Content-Range':'bytes 5-5/6'}
    with pytest.raises(ValueError):fetch('https://example.invalid/data',path,dict(bytes=6,sha256='0'*64),opener=lambda *a,**k:Bad(b'd'),delay=0)
    assert part.read_bytes()==b'abc' and not path.exists()
    (tmp_path/'link').symlink_to(tmp_path)
    for name in ['../x','/absolute','link/file','foo\\bar']:
        with pytest.raises(ValueError):target(tmp_path,name)


def test_no_archive_traversal(tmp_path):
    from fetch_all_data import unpack
    z=tmp_path/'bad.zip'
    with zipfile.ZipFile(z,'w') as a:a.writestr('../escaped',b'bad')
    with pytest.raises(ValueError):unpack(z,tmp_path,{'files':{},'notice_sha256':'0'*64})
    assert not (tmp_path.parent/'escaped').exists()


def test_small_offline_and_no_clobber(tmp_path):
    from fetch_all_data import provision
    provision(tmp_path,False,'offline')
    f=tmp_path/'kmeans/generated/km-small/points.f64le';before=f.stat().st_mtime_ns
    provision(tmp_path,False,'offline');assert f.stat().st_mtime_ns==before
    assert not (tmp_path/'kmeans/public/sift-10m').exists()
    f.write_bytes(b'local edit')
    with pytest.raises(ValueError):provision(tmp_path,False,'offline')
    assert f.read_bytes()==b'local edit'

def test_evidence_centers_and_policies(tmp_path):
    from export_evidence import export, verify
    if not Path('build-k89/checkpoint-03/verified.json').exists():pytest.skip('requires Rocky owner evidence')
    dest=tmp_path/'output';export(dest,'checkpoint-03')
    counts=verify(dest)
    assert counts['A/B']==174 and counts['K']==107
    centers=next((dest/'centers').glob('*.f64le'));centers.write_bytes(b'invalid')
    with pytest.raises(ValueError):verify(dest)

def test_same_bytes_and_centers_for_seq_and_parallel(tmp_path):
    from replay_case import command
    from fetch_all_data import provision
    provision(tmp_path,False,'offline')
    dataset=tmp_path/'kmeans/generated/km-small/points.f64le'
    with dataset.open('rb') as f:centers=f.read(8*32*8)
    h=hashlib.sha256(centers).hexdigest();(tmp_path/'centers').mkdir()
    (tmp_path/'centers'/f'{h}.f64le').write_bytes(centers)
    rec=dict(id='rocky89-a/21',case={'dataset':'km-small','round':'r1'},
             input_sha256=hashlib.sha256(dataset.read_bytes()).hexdigest(),centers_sha256=h,
             policy=dict(N=10000,D=32,K=8,seed=89,init='random',variant='hybrid',threads_requested=4,max_iter=2,tol=0,fixed_iterations=True))
    opts=[command(rec,tmp_path,tmp_path,seq) for seq in [False,True]]
    left,right=[dict(zip(a[::2],a[1::2])) for a in opts]
    assert left.pop('--variant')=='hybrid' and right.pop('--variant')=='seq'
    assert left.pop('--threads')=='4' and right.pop('--threads')=='1'
    assert left==right and left['--fixed-iterations']=='yes' and left['--seed']=='89'
    with pytest.raises(ValueError):command(dict(rec,input_sha256='0'*64),tmp_path,tmp_path,False)
