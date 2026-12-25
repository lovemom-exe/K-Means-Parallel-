import pytest
from final_matrix import expand, validate_group, ratios, load_plan


def test_matrix():
    plan = load_plan()
    cells = list(expand(plan, 'E1'))
    assert len({c['variant'] for c in cells}) == 15
    assert all(c['threads'] == 1 for c in cells if c['variant'] == 'seq')
    assert {c['K'] for c in expand(plan, 'E4')} == {4, 8, 16, 32, 64}
    e6 = list(expand(plan, 'E6'))
    for name in ('seq', 'local', 'hybrid'):
        a, b = [{c['init_seed'] for c in e6 if c['variant'] == name and c['init'] == init}
                for init in ('random', 'kmeans++')]
        assert a == b and len(a) >= 5
    assert all(c['timeout'] > 300 for c in expand(plan, 'SIFT'))
    # The archive manifest is not a benchmark manifest; the view is.
    assert {c['dataset'] for c in expand(plan, 'SIFT')} == {'sift-10m-view'}


def test_baselines_and_validation():
    assert ratios(2, 4, 8, 6) == (4, 1, 3)
    assert ratios(2, 4, None, 6) == (None, None, 3)
    ref = dict(inertia=4., iterations=2, converged=True)
    with pytest.raises(ValueError):
        validate_group([ref]*4, ref, False)
    for change in (dict(inertia=5.), dict(iterations=3), dict(converged=False)):
        with pytest.raises(ValueError):
            validate_group([ref]*4 + [dict(ref, **change)], ref, False)


def test_binding_is_process_local(monkeypatch):
    import os
    from final_matrix import child_env
    for key in ('OMP_PROC_BIND', 'OMP_PLACES', 'GOMP_CPU_AFFINITY', 'KMP_AFFINITY'):
        monkeypatch.setenv(key, 'conflicting')
    before = dict(os.environ)
    native = child_env('std_thread')
    assert native['OMP_PROC_BIND'] == 'FALSE'
    assert not {'OMP_PLACES', 'GOMP_CPU_AFFINITY', 'KMP_AFFINITY'}.intersection(native)
    omp = child_env('hybrid')
    assert (omp['OMP_PROC_BIND'], omp['OMP_PLACES']) == ('spread', 'cores')
    assert 'GOMP_CPU_AFFINITY' not in omp and 'KMP_AFFINITY' not in omp
    assert dict(os.environ) == before and native is not omp


def test_native_checks():
    from final_matrix import check_replay
    output = dict(seed=89, inertia=4., iterations=2, converged=True)
    check_replay(output, output, 89)
    for key, value in [('iterations', 3), ('converged', False), ('inertia', 5.), ('seed', 42)]:
        with pytest.raises(ValueError):
            check_replay(dict(output, **{key: value}), output, 89)


def test_resume_rejects_mismatched_run(tmp_path):
    from final_matrix import recover
    path = tmp_path / 'raw.jsonl'
    assert recover(path, [], 'dot_product', 'new') == {}
    path.write_text('{"index":0,"rep":1,"run_hash":"different"}\n')
    with pytest.raises(ValueError, match='resume'):
        recover(path, [], 'dot_product', 'new')


def test_resource_floor(tmp_path, monkeypatch):
    import final_matrix as runner
    from types import SimpleNamespace
    monkeypatch.setattr(runner.psutil, 'virtual_memory', lambda: SimpleNamespace(available=1))
    with pytest.raises(RuntimeError, match='insufficient'):
        runner.resources(tmp_path, [{'N': 100}])
