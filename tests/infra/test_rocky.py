"""Statistical protocol tests; these are not measurements."""
import pytest


def test_stats_only_after_five():
    from rocky_tournament import stats
    with pytest.raises(ValueError):
        stats([1,2,3,4])
    assert stats([5,2,1,4,3]) == dict(min=1, median=3, max=5, iqr=2)


def test_pairing_excludes_other_builds_and_pilots():
    from rocky_tournament import case, pair_id, plan
    a=case('r1','km-small','atomic',1)
    assert pair_id(a)==pair_id(dict(a,threads=8))
    for k,v in [('build','avx2'),('mode','converge'),('study','pilot'),('k',32),('layout','soa')]:
        assert pair_id(a)!=pair_id(dict(a,**{k:v}))
    cases=list(plan())
    assert len({str(sorted(c.items())) for c in cases})==len(cases)
    fixed=[c for c in cases if c['study']=='official' and c['mode']=='fixed']
    assert {c['threads'] for c in fixed}=={1,2,4,8,16}
    assert all(c['variant']!='seq' for c in cases)
    assert len({c['variant'] for c in cases if c['round']=='r1'})==14
    assert len({(c['dtype'],c['layout'],c['backend']) for c in cases if c['round']=='r4'})==45


def test_no_mixed_phase_comparisons():
    from rocky_report import verify_batch, comparison
    from rocky_tournament import case
    fixed=case('r1','km-medium','local',4)
    assert comparison(fixed)==comparison(dict(fixed,variant='hybrid'))
    assert comparison(fixed)!=comparison(dict(fixed,mode='converge'))
    assert comparison(fixed)!=comparison(dict(fixed,threads=8))
    with pytest.raises(ValueError):
        verify_batch([],fixed)


def test_portable_and_shape_plan():
    from rocky_extra import supplement
    cases=list(supplement())
    assert {c['build'] for c in cases if c['round']=='portable'}=={'portable','final','native'}
    assert {c['k'] for c in cases}=={4,8,16,32,64}
    assert len({tuple(sorted(c.items())) for c in cases})==len(cases)
