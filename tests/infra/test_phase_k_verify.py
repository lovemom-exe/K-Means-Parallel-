"""Check the verifier against existing measurements and corrupted copies only."""
import json
from pathlib import Path
import pytest


def test_checked_trial_cannot_be_mislabeled():
    from phase_k_verify import validate_trial, read
    folder=Path('build-k89/ten/000')
    if not (folder/'done.json').exists(): pytest.skip('requires complete 10M evidence')
    doc=read(folder/'done.json')
    path=folder/read(folder/'ok-1.json')['file']
    row=read(path)
    assert validate_trial(row,doc['case'],1)=='CONVERGED'
    for bad in (dict(row,rc=1),dict(row,warmup=True),dict(row,index=2),
                dict(row,result=dict(row['result'],fixed_iterations=True)),
                dict(row,result=dict(row['result'],converged=False)),
                dict(row,result=dict(row['result'],inertia_trace=[]))):
        with pytest.raises(ValueError):validate_trial(bad,doc['case'],1)


def test_group_requires_clean_exit_and_warmup():
    from phase_k_verify import eligible
    assert not eligible(None,5,[0,1,2,3,4,5])
    assert not eligible(0,5,[1,2,3,4,5])
    assert not eligible(0,4,[0,1,2,3,4])
    assert not eligible(0,5,[0,1,2,3,4,4])
    assert eligible(0,5,[0,1,2,3,4,5])


def test_delivery_uses_verified_only(tmp_path):
    from phase_k_verify import emit_review
    path=Path('build-k89/checkpoint-03')
    if not path.exists():pytest.skip('checkpoint required')
    out=tmp_path/'review.zip'
    emit_review(path,out)
    import zipfile
    with zipfile.ZipFile(out) as z:
        assert not any('/million/' in s or 'private/' in s or s.endswith('.raw') for s in z.namelist())
        assert 'verified/traces.csv' in z.namelist()
        assert len([s for s in z.namelist() if s.endswith('.stdout')])==json.loads(z.read('verified/verified.json'))['intervals']
        assert 'CONVERGED' in z.read('CHECKPOINT.md').decode()
    with pytest.raises(FileExistsError):emit_review(path,out)
