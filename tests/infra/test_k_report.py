import pytest
from pathlib import Path


def test_exclude_unready():
    from phase_k_report import inspect_group
    if not Path('build-k89/smoke').exists():pytest.skip('requires staged raw')
    rows=inspect_group('smoke')
    assert len(rows)==1 and rows[0]['n']==5 and rows[0]['outcome']=='FIXED'
    assert inspect_group('missing')==[]


def test_no_crossing_dataset():
    from phase_k_report import scale_key
    from phase_k import case
    c=case('s10m','hybrid',1,1)
    assert scale_key(c)==scale_key(dict(c,p=8))
    for k,v in [('k',32),('limit',2),('method','local'),('ds','s100')]:
        assert scale_key(c)!=scale_key(dict(c,**{k:v}))
