"""Only temporary synthetic runner records; no executable or official data."""
import hashlib
import json
import pytest
from final_matrix import recover

CELL = dict(dataset='tiny', N=2, variant='seq', threads=1, input_sha256={'left':'a','right':'b'})


def record(rep=0, **overrides):
    row = dict(index=0, rep=rep, warmup=rep == 0, run_hash='token', rss=100,
               wall_s=0.005, started=1234, before={'cpus':[0]}, payload=dict(schema_version=1,
               algorithm='dot_product', status='OK', N=2, variant='seq', threads_actual=1,
               threads_requested=1, result=2.0, timing_ms=dict(load=1, compute=2, total=4)))
    row.update(overrides)
    return json.dumps(row).encode()


def read(path):
    return recover(path,[CELL],'dot_product','token',5)


def test_empty_and_complete(tmp_path):
    p=tmp_path/'raw.jsonl'
    p.touch()
    assert read(p)=={}
    data=b''.join(record(i)+b'\n' for i in range(6))
    p.write_bytes(data)
    assert len(read(p))==6 and read(p)[0,0]['warmup']
    assert list(tmp_path.iterdir())==[p] and p.read_bytes()==data


@pytest.mark.parametrize('tail',[b'{"index":',b'{"name":"\xe1\xbb',b'{"warmup":fa',
                                 b'{"index":0,"payload":{"x":[1,2,',b'{"v":1.2e-'])
def test_torn_write_and_idempotence(tmp_path,tail):
    p=tmp_path/'raw.jsonl'; prefix=record()+b'\n'+record(1)+b'\n'
    p.write_bytes(prefix+tail)
    assert set(read(p))=={(0,0),(0,1)}
    assert p.read_bytes()==prefix and len(read(p))==2
    backup,=tmp_path.glob('*.bak'); q,=tmp_path.glob('*.quarantine')
    assert backup.read_bytes()==prefix+tail and q.read_bytes()==tail
    entry=json.loads((tmp_path/'recovery.jsonl').read_text().splitlines()[0])
    assert entry['sha256_before']==hashlib.sha256(prefix+tail).hexdigest()
    assert entry['sha256_after']==hashlib.sha256(prefix).hexdigest()
    with p.open('ab') as f:f.write(record(2)+b'\n')
    assert set(read(p))=={(0,0),(0,1),(0,2)}


def test_interrupted_warmup(tmp_path):
    p=tmp_path/'raw.jsonl';p.write_bytes(record()[:20])
    assert read(p)=={} and p.read_bytes()==b''


def test_missing_newline(tmp_path):
    p=tmp_path/'raw.jsonl';p.write_bytes(record())
    assert len(read(p))==1 and p.read_bytes()==record()+b'\n'
    assert not list(tmp_path.glob('*.quarantine'))
    assert next(tmp_path.glob('*.bak')).read_bytes()==record()
    with p.open('ab') as f:f.write(record(1)+b'\n')
    assert len(read(p))==2


@pytest.mark.parametrize('invalid', [record(),record(1,run_hash='other'),record(1,index=1),
    record(1,index=-1),record(1,index=False),record(1,warmup=True),record(1,warmup=0),
    record(-1),record(6),record(1.0),record(True),record(1,payload={}),record(1,rss=0),
    record(1,wall_s=-1),record(1,dataset='wrong'),record(1,config_hash='wrong'),
    record(1).replace(b'"N": 2',b'"N": 8'),record(1).replace(b'"result": 2.0',b'"result": 9.0'),
    b'{}', b'{"bad":!}', b'{"x":1,}', b'{"x":true, "x":2}', b'{"x":NaN}', b'{"x":"\xff',
    b'{"x":\n', b'{"x":\n'+record(1), b'\n'+record(1), b'{"x":1e2.',
    b'{"x":1.2.', record(1,before={'cpus':[-1]}),record(1,rss=1.5)])
def test_corruption_fails_closed(tmp_path,invalid):
    p=tmp_path/'raw.jsonl';data=record()+b'\n'+invalid;p.write_bytes(data)
    with pytest.raises(ValueError,match='line 2'):
        read(p)
    assert p.read_bytes()==data and list(tmp_path.iterdir())==[p]


@pytest.mark.parametrize('marker',['summary.csv','checksums.json'])
def test_completed_is_immutable(tmp_path,marker):
    p=tmp_path/'raw.jsonl';p.write_bytes(record()[:25]);(tmp_path/marker).touch()
    with pytest.raises(ValueError,match='immutable'):read(p)
    assert p.read_bytes()==record()[:25] and not list(tmp_path.glob('*.bak'))
