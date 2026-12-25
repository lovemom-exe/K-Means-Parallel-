"""Synthetic file-boundary checks; no benchmark inputs or executable required."""
import json
import os
import pytest

from aggregate_full import read_study
from data_io import digest
from experiment_io import canonical_id
from trial_recovery import recover


def test_log_alias(tmp_path):
    raw = tmp_path / 'raw.jsonl'
    raw.write_bytes(b'{"rep":')
    os.link(raw, tmp_path / 'recovery.jsonl')
    with pytest.raises(ValueError, match='unsafe'):
        recover(raw, [], 'dot_product', 'test')
    assert raw.read_bytes() == b'{"rep":'


def test_artifact_mode(tmp_path):
    raw = tmp_path / 'raw.jsonl'
    raw.write_bytes(b'{')
    raw.chmod(0o600)
    prior = os.umask(0o022)
    try:
        recover(raw, [], 'dot_product', 'test')
    finally:
        os.umask(prior)
    assert all(p.stat().st_mode & 0o077 == 0 for p in tmp_path.iterdir())


@pytest.mark.parametrize('case', ['ok', 'order', 'inertia', 'iterations', 'boolean'])
def test_read_study(tmp_path, case):
    center = tmp_path / 'centers.csv'
    center.write_text('0,0\n10,10\n')
    cfg = dict(warmups=1, repetitions=5)
    meta = dict(git=dict(sha='a'*40, dirty=False), hashes={'kmeans':'b'*64},
                build=dict(type='Release', compile_commands=['test']), config_sha256=canonical_id(cfg),
                cpu='test', kernel='test', architecture='test', physical_cores=1, logical_cores=1,
                host_alias='test', affinity=[0], cpu_governors=['test'], omp_environment={}, os='test')
    c = dict(study='test', variant='seq', threads=1, dataset='tiny', N=4, D=2, K=2, init='random',
             init_seed=89, max_iter=10, tol=0.0001, fixed_iterations=False, binding='spread',
             centers_source='explicit', centers_sha256=digest(center), input_sha256={'points':'c'*64},
             manifest_sha256='d'*64)
    args = ('kmeans --format csv --input tiny.csv --n 4 --d 2 --k 2 --init random --variant seq '
            '--seed 89 --threads 1 --tol 0.0001 --max-iter 10 --fixed-iterations no '
            '--centers-format csv --initial-centers centers.csv').split()
    plan = dict(pilot=False, cells=[c], commands=[args], plan=cfg)
    token = canonical_id([plan, meta['hashes'], meta['git']])
    records = []
    for i in range(6):
        steps = 3 if i == 0 and case == 'iterations' else 2
        inertia = 6 if i == 0 and case == 'inertia' else 4
        payload = dict(schema_version=1, status='OK', algorithm='kmeans', variant='seq',
                       N=4, D=2, K=2, init='random', seed=89, max_iter=10, tol=0.0001,
                       fixed_iterations=False, threads_actual=1, threads_requested=1,
                       iterations=steps, converged=True, inertia=inertia, inertia_trace=[inertia]*steps,
                       timing_ms=dict(load=1, init=1, compute=5, total=7, assignment=1,
                                      accumulation=1, merge_update=1, iteration_wall=3, final_assignment=1))
        records.append(dict(run_hash=token, rep=i, index=0, warmup=i==0, payload=payload,
                            started=1, rss=1, before={'cpus':[0]}, wall_s=0.01 if i else 5))
    if case == 'order':
        records.reverse()
    if case == 'boolean':
        records[2]['wall_s'] = True
    (tmp_path/'raw.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in records))
    (tmp_path/'env.json').write_text(json.dumps(meta))
    (tmp_path/'plan.json').write_text(json.dumps(plan))
    (tmp_path/'checksums.json').write_text(json.dumps({p.name:digest(p) for p in tmp_path.iterdir()}))
    if case == 'ok':
        assert read_study(tmp_path)['wall'] == 10
    else:
        with pytest.raises(ValueError):
            read_study(tmp_path)
