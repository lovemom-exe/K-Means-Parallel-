"""No benchmark subprocesses or real datasets used here."""
from copy import deepcopy
import pytest
from final_matrix import expand, load_plan, plan_details
from aggregate_full import combine


def test_study_coverage():
    plan = load_plan()
    names = set(('E0 E0XL E1 E1L E2 E3 E4 E5 E6 SIFT XDOTfast XDOTsync XScreenSyn '
                 'XScreen100K XScreen1M XScreen5M XScreen10M XScale1M XScale5M XScale10M '
                 'XFull1M XFull5M XFull10M8 XFull10M16 XFull10Mseq XInitSyn XInit100K XInit1M').split())
    assert names <= plan['studies'].keys()
    for name in plan['studies']:
        details = plan_details(plan, name)
        cells = details['cells']
        assert cells and details['warmups'] == 1 and details['repetitions'] >= 5
        assert all('dataset_seed' in c and c['timeout'] > 0 for c in cells)
        assert details['min_available_bytes'] > 0 and details['min_disk_bytes'] > 0
        keys = {(c['dataset'], c['variant'], c['threads'], c.get('K'), c.get('fixed_iterations'),
                 c.get('init'), c.get('init_seed')) for c in cells}
        assert len(cells) == len(keys)
        if name.startswith('XInit') or name == 'E6':
            for mode in ('random','kmeans++'):
                assert {c['init_seed'] for c in cells if c['init']==mode} == set(range(42,47))
    one, = expand(plan, 'XFull10Mseq')
    assert (one['N'],one['D'],one['K'],one['threads'],one['max_iter'],one['tol'],one['fixed_iterations']) == (10000000,128,8,1,600,0.0001,False)


@pytest.mark.parametrize('k,v', [('threads',[0]), ('variants',['oops']), ('threads',[8,8]),
    ('datasets',['../fake']), ('seeds',[False]), ('timeout',-2), ('inits',['typo']), ('fixed',[1])])
def test_reject_schema(k,v):
    p=load_plan()
    p['studies']['XScale1M'][k]=v
    with pytest.raises(ValueError):
        list(expand(p,'XScale1M'))
    with pytest.raises(ValueError):
        list(expand(p,'unknown'))


def fixture():
    common = dict(signature=dict(dataset='a', centers='b', scope='compute', env='c', binary='d', source='f'),
                  iterations=3, converged=True, inertia=4.0)
    return [dict(common, study='ref', variant='seq', threads=1, compute=12, total=15, wall=16),
            dict(deepcopy(common), study='p', variant='hybrid', threads=8, compute=2, total=3, wall=4)]


def test_cross_study():
    a,b=fixture()
    row=combine([b,a])[0]
    assert row['compute_speedup']==6 and row['compute_efficiency']==.75
    assert row['total_speedup']==5 and row['wall_speedup']==4
    for invalid in ([b], [a,a,b], [a,b,b], [a,dict(b,converged=False)],
                    [a,dict(b,iterations=4)], [a,dict(b,inertia=4.01)]):
        with pytest.raises(ValueError):
            combine(invalid)


@pytest.mark.parametrize('key',['dataset','centers','scope','env','binary','source'])
def test_mismatch(key):
    a,b=fixture()
    b['signature'][key]='other'
    with pytest.raises(ValueError):
        combine([a,b])


def test_invalid_protocol():
    p = load_plan()
    p['studies']['XFull10Mseq']['timout'] = 3
    with pytest.raises(ValueError):
        list(expand(p, 'XFull10Mseq'))
    p['studies']['XFull10M8']['threads'] = [1]
    with pytest.raises(ValueError):
        list(expand(p, 'XFull10M8'))
