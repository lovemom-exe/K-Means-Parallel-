"""Phase K: fail closed on corrupted provenance and false convergence."""
from pathlib import Path
import json
import pytest


def test_raw_tamper():
    from phase_k_audit import check_raw
    root=Path('build-rocky/rocky89-a')
    if not root.exists(): pytest.skip('requires A evidence')
    doc=json.loads(next(root.glob('014-r1/*-1.json')).read_text())
    check_raw(doc,doc['case'],1)
    for field,val in [('rc',1),('warmup',True),('index',0)]:
        with pytest.raises(ValueError): check_raw(dict(doc,**{field:val}),doc['case'],1)


def test_convergence_not_inferred_from_exit():
    from phase_k import verdict
    assert verdict(False,300,300,False)=='CAP'
    assert verdict(True,171,600,False)=='CONVERGED'
    assert verdict(True,1,1,True)=='FIXED'
    with pytest.raises(ValueError): verdict(False,2,300,False)


def test_topology_and_matrix():
    from phase_k import matrix, mask
    assert mask(8,'physical')==list(range(8))
    assert mask(8,'paired')==[0,1,2,3,8,9,10,11]
    x=list(matrix('scale')); assert len(x)==15
    assert {(z['p'],z['method']) for z in x}=={(p,m) for p in (1,2,4,8,16) for m in ('local','cache_aware','hybrid')}
    assert len({z['k'] for z in matrix('kgrid')})==5
    assert all(z['limit']==600 and not z['fixed'] for z in matrix('full'))


def test_repeat_matches_p8_scale_without_other_cells():
    from phase_k_repeat import repeat
    from phase_k import matrix
    assert list(repeat('sensitivity'))==[c for c in matrix('scale') if c['p']==8]
