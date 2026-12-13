"""Network safety: reject 200, wrong ranges, short/oversized bodies before publication."""
import io
from urllib.error import HTTPError
import pytest
from download_sift import fetch_range


class Response(io.BytesIO):
    def __init__(self, body=b'abcd', status=206, content_range='bytes 0-3/10'):
        super().__init__(body)
        self.status=status
        self.headers={'Content-Range':content_range}


def test_exact_range():
    output=io.BytesIO()
    fetch_range('https://example.invalid',0,3,10,output,opener=lambda *a,**k:Response())
    assert output.getvalue()==b'abcd'


@pytest.mark.parametrize('response', [Response(status=200),Response(content_range='bytes 0-9/10'),
                                     Response(body=b'ab'),Response(body=b'abcde')])
def test_reject_unbounded_or_corrupt_response(response):
    with pytest.raises((ValueError,OSError)):
        fetch_range('https://example.invalid',0,3,10,io.BytesIO(),opener=lambda *a,**k:response)


def test_resume_retry_and_rewrite_header(tmp_path, monkeypatch):
    import hashlib
    import struct
    import download_sift as module
    monkeypatch.setattr(module,'N',5)
    monkeypatch.setattr(module,'D',2)
    monkeypatch.setattr(module,'SOURCE_N',20)
    monkeypatch.setattr(module,'SIZE',18)
    monkeypatch.setattr(module,'SOURCE_SIZE',48)
    monkeypatch.setattr(module.time,'sleep',lambda _:None)
    source=struct.pack('<II',20,2)+bytes(range(40))
    requests=[]
    def fetch(url,start,end,total,output,**kwargs):
        requests.append((start,end,total))
        if (start,end)==(0,7):
            output.write(source[:8]);return {'ETag':'"fixture-v1"'}
        if len(requests)==2:
            output.write(source[:12]);raise OSError('fixture interruption')
        output.write(source[start:end+1])
        return {'ETag':'"fixture-v1"'}
    monkeypatch.setattr(module,'fetch_range',fetch)
    info=module.download(tmp_path)
    result=(tmp_path/'points.u8bin').read_bytes()
    assert result==struct.pack('<II',5,2)+bytes(range(10))
    assert requests==[(0,7,48),(0,17,48),(0,17,48)]
    assert info['source_prefix_sha256']==hashlib.sha256(source[:18]).hexdigest()
    assert info['sha256']==hashlib.sha256(result).hexdigest()
    assert module.download(tmp_path)==info


def test_protocol_rejection_rolls_back_partial(tmp_path,monkeypatch):
    import struct
    import download_sift as module
    monkeypatch.setattr(module,'N',5);monkeypatch.setattr(module,'D',2)
    monkeypatch.setattr(module,'SOURCE_N',20);monkeypatch.setattr(module,'SIZE',18)
    monkeypatch.setattr(module,'SOURCE_SIZE',48)
    def fetch(url,start,end,total,output,**kwargs):
        if end==7:
            output.write(struct.pack('<II',20,2));return {'ETag':'"fixture"'}
        output.write(b'x'*18)
        raise ValueError('oversized rejected response')
    monkeypatch.setattr(module,'fetch_range',fetch)
    with pytest.raises(ValueError): module.download(tmp_path)
    assert (tmp_path/'source-prefix.part').stat().st_size==0
    assert not (tmp_path/'points.u8bin').exists()


def test_legacy_resume_checks_source_tail(tmp_path,monkeypatch):
    import struct
    import download_sift as module
    for key,value in {'N':5,'D':2,'SOURCE_N':20,'SIZE':18,'SOURCE_SIZE':48}.items():
        monkeypatch.setattr(module,key,value)
    source=struct.pack('<II',20,2)+bytes(range(40))
    (tmp_path/'source-prefix.part').write_bytes(source[:12])
    calls=[]
    def fetch(url,start,end,total,output,**kwargs):
        calls.append((start,end));output.write(source[start:end+1]);return {'ETag':'"fixed"'}
    monkeypatch.setattr(module,'fetch_range',fetch)
    module.download(tmp_path)
    assert calls==[(0,7),(0,11),(12,17)]
    assert (tmp_path/'points.u8bin').read_bytes()==struct.pack('<II',5,2)+bytes(range(10))
