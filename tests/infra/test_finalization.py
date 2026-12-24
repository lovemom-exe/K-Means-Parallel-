"""Exercise the real runner finalization path without launching any workload."""
import csv
import fcntl
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest
import final_matrix as runner
from data_io import digest, load_json, write_json
from experiment_io import canonical_id, write_csv


@pytest.fixture
def case(tmp_path, monkeypatch):
    out = tmp_path / 'run'
    out.mkdir()
    opts = SimpleNamespace(study='E0', out=out, build=tmp_path, data=tmp_path,
                           approve=True, resume=True, verify_only=False)
    binary = tmp_path / 'dot_product'
    binary.write_bytes(b'fixture only')
    manifest = tmp_path / 'manifest.json'
    write_json(manifest, dict(dataset_id='dp-test', N=2, algorithm='dot_product', inputs={
        key: dict(format='csv', file=key+'.csv', sha256='a'*64) for key in ('left','right')}))
    monkeypatch.setattr(runner, 'dataset_index', lambda *_: {'dp-test': manifest})
    monkeypatch.setattr(runner, 'verify_manifest', load_json)
    monkeypatch.setattr(runner, 'resources', lambda *_: dict(cpus=[0]))
    monkeypatch.setattr(runner, 'measure', lambda *_: pytest.fail('trial replayed'))
    plan = dict(warmups=1, repetitions=5, order_seed=89)
    env = dict(git=dict(sha='c'*40, dirty=False), cpu='fixture', affinity=[0],
               build=dict(type='Release', compile_commands=['test']), cpu_governors=['test'],
               omp_environment={}, config_sha256=canonical_id(plan),
               hashes=dict(dot_product=digest(binary)), runner_sha256=digest(Path(runner.__file__)),
               timing_scope='compute/total/GNU-time-wall-ms')
    monkeypatch.setattr(runner, 'capture', lambda *_: dict(env))
    write_json(out/'env.json', env)
    cells = [dict(study='E0', dataset='dp-test', N=2, variant=v, threads=1, timeout=9,
                  binding='spread') for v in ('seq','reduction')]
    commands = runner.prepare(cells, tmp_path, tmp_path, out, 'dot_product', False)
    spec = dict(plan=plan, cells=cells, commands=commands, pilot=False)
    write_json(out/'plan.json', spec)
    token = canonical_id([spec, env['hashes'], env['git']])
    raw = out/'raw.jsonl'
    trials = {0: [], 1: []}
    with raw.open('w') as stream:
        for rep in range(6):
            for i, c in enumerate(cells):
                p = dict(schema_version=1, algorithm='dot_product', status='OK', N=2,
                         variant=c['variant'], threads_requested=1, threads_actual=1, result=32,
                         timing_ms=dict(load=1, compute=rep+1, total=rep+2))
                row = dict(index=i, rep=rep, warmup=not rep, run_hash=token, payload=p,
                           rss=42, wall_s=.02, started=123, before={'cpus':[0]})
                stream.write(json.dumps(row)+'\n')
                if rep:
                    trials[i].append(row)
    rows = runner.summarize(cells, trials, 'dot_product', False)
    for row in rows:
        row.update(source_sha=env['git']['sha'], binary_sha256=digest(binary),
                   config_sha256=env['config_sha256'])
    summary = out/'summary.csv'
    checks = out/'checksums.json'
    write_csv(summary, rows, list(rows[0]))
    expected = summary.read_bytes()
    legacy = {p.name:digest(p) for p in out.iterdir()}
    return SimpleNamespace(out=out, raw=raw, summary=summary, checks=checks, expected=expected,
                           legacy=legacy, opts=opts, binary=binary, manifest=manifest,
                           go=lambda: runner.execute(opts, plan, cells))


def snapshot(out):
    return {p.name:(digest(p), p.stat().st_mtime_ns) for p in out.iterdir() if p.is_file()}


@pytest.mark.parametrize('state', ['missing','empty','partial','last-row','missing-row','full','checksum'])
def test_resume(case, state, capsys):
    c = case
    before = snapshot(c.out)['raw.jsonl']
    if state == 'missing':
        c.summary.unlink()
    elif state == 'empty':
        c.summary.write_bytes(b'')
    elif state == 'partial':
        c.summary.write_bytes(c.expected[:17])
    elif state == 'last-row':
        c.summary.write_bytes(c.expected[:-9])
    elif state == 'missing-row':
        c.summary.write_bytes(b''.join(c.expected.splitlines(True)[:-1]))
    elif state == 'checksum':
        write_json(c.checks, c.legacy)
        c.checks.write_bytes(c.checks.read_bytes()[:-22])
    old = {p.name:digest(p) for p in (c.summary,c.checks) if p.exists()}
    (c.out/'.old.tmp').touch()
    (c.out/'recovery.jsonl').touch()
    c.go()
    output = capsys.readouterr().out
    assert ('RAW_COMPLETE' if state=='missing' else 'FINALIZATION_INTERRUPTED') in output
    assert c.summary.read_bytes()==c.expected and load_json(c.checks)==c.legacy
    assert snapshot(c.out)['raw.jsonl']==before
    assert len(list(csv.DictReader(c.summary.open())))==2
    for name, sha in old.items():
        assert any(digest(p)==sha for p in c.out.glob(name+'.*.bak'))
        assert sha in (c.out/'finalization.jsonl').read_text()
    frozen = snapshot(c.out)
    c.go()
    assert 'COMPLETED_VERIFIED' in capsys.readouterr().out and snapshot(c.out)==frozen


@pytest.mark.parametrize('damage', ['duplicate','wrong-stat','schema','bad-checksum','changed-raw',
                                    'missing-raw','missing-summary','truncated-raw','invalid-json',
                                    'config','binary','dataset','warmup','run-hash','duplicate-trial'])
def test_stop_before_changes(case, damage):
    c = case
    if damage in ('bad-checksum','changed-raw','missing-raw','missing-summary'):
        write_json(c.checks,c.legacy)
    if damage=='duplicate':
        c.summary.write_bytes(c.expected+c.expected.splitlines(True)[-1])
    elif damage=='wrong-stat':
        c.summary.write_bytes(c.expected.replace(b',32,',b',33,',1))
        assert c.summary.read_bytes()!=c.expected
    elif damage=='schema':
        c.summary.write_bytes(b'foo,bar\n')
    elif damage=='bad-checksum':
        write_json(c.checks,dict(c.legacy, **{'raw.jsonl':'0'*64}))
    elif damage=='changed-raw':
        c.raw.write_bytes(c.raw.read_bytes().replace(b'123',b'124',1))
    elif damage=='missing-raw':
        c.raw.unlink()
    elif damage=='missing-summary':
        c.summary.unlink()
    elif damage=='truncated-raw':
        c.raw.write_bytes(c.raw.read_bytes()[:-24])
    elif damage=='invalid-json':
        c.checks.write_bytes(b'{"raw.jsonl":"invalid')
    elif damage=='config':
        p = c.out/'env.json'
        write_json(p, dict(load_json(p), config_sha256='bad'))
    elif damage=='binary':
        c.binary.write_bytes(b'other')
    elif damage=='dataset':
        c.manifest.write_bytes(c.manifest.read_bytes()+b' ')
    elif damage=='warmup':
        c.raw.write_bytes(c.raw.read_bytes().replace(b'true',b'false',1))
    elif damage=='run-hash':
        c.raw.write_bytes(c.raw.read_bytes().replace(b'"run_hash": "', b'"run_hash": "bad',1))
    elif damage=='duplicate-trial':
        c.raw.write_bytes(c.raw.read_bytes()+c.raw.read_bytes().splitlines(True)[-1])
    before = snapshot(c.out)
    with pytest.raises(ValueError):
        c.go()
    assert snapshot(c.out)==before


def test_legacy(case,capsys):
    write_json(case.checks,case.legacy)
    frozen = snapshot(case.out)
    case.go()
    assert 'COMPLETED_VERIFIED' in capsys.readouterr().out and snapshot(case.out)==frozen


@pytest.mark.parametrize('destination',['summary.csv','checksums.json','complete.json'])
def test_interrupted_restart(case, monkeypatch, destination):
    case.summary.write_bytes(b'')
    original = os.replace
    def interrupt(src,dst):
        if Path(dst).name==destination:
            assert Path(src).parent==case.out and Path(src).stat().st_size>0
            raise OSError('power failure')
        original(src,dst)
    with monkeypatch.context() as m:
        m.setattr(os,'replace',interrupt)
        with pytest.raises(OSError,match='power failure'):
            case.go()
    if destination=='summary.csv':
        assert case.summary.read_bytes()==b''
    else:
        assert not (case.out/destination).exists()
    case.go()
    assert case.summary.read_bytes()==case.expected and load_json(case.checks)==case.legacy


def test_concurrent_runner(tmp_path, monkeypatch):
    monkeypatch.setenv('HOME',str(tmp_path))
    monkeypatch.setattr(sys,'argv',['runner','--study','E0','--out',str(tmp_path/'new')])
    with (tmp_path/'.k89-final-benchmark.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(BlockingIOError):
            runner.main()
    assert not (tmp_path/'new').exists()


@pytest.mark.parametrize('name',['checksums.json','summary.csv','publication.json','complete.json','raw.jsonl'])
def test_sealed_damage(case, name):
    case.go()
    path = case.out/name
    path.write_bytes(path.read_bytes()[:10])
    before = snapshot(case.out)
    with pytest.raises(ValueError):
        case.go()
    assert snapshot(case.out)==before


def test_verification_only(case):
    case.opts.verify_only = True
    before = snapshot(case.out)
    with pytest.raises(RuntimeError, match='not completed'):
        case.go()
    assert snapshot(case.out)==before
    case.summary.unlink()
    case.raw.write_bytes(case.raw.read_bytes()[:12])
    before = snapshot(case.out)
    with pytest.raises(ValueError):
        case.go()
    assert snapshot(case.out)==before


def test_incomplete_verification(case, capsys):
    case.summary.unlink()
    case.raw.write_bytes(case.raw.read_bytes().splitlines(True)[0])
    case.opts.verify_only = True
    before = snapshot(case.out)
    with pytest.raises(RuntimeError, match='missing trials'):
        case.go()
    assert 'RAW_INCOMPLETE' in capsys.readouterr().out
    assert snapshot(case.out)==before


def test_legacy_auxiliary_checksum(case):
    aux = case.out/'last-rss-kib.txt'
    aux.write_text('42')
    write_json(case.checks, {**case.legacy, aux.name:digest(aux)})
    old = snapshot(case.out)
    case.go()
    assert snapshot(case.out)==old
    aux.write_text('43')
    with pytest.raises(ValueError, match='checksum mismatch'):
        case.go()


def test_bad_prior_metadata(case):
    path = case.out/'env.json'
    write_json(path, dict(load_json(path), runner_sha256='a'*64))
    with pytest.raises(ValueError, match='runner_sha256'):
        case.go()


def test_incomplete_legacy_checksum_different_order(case):
    write_json(case.checks, dict(reversed(list(case.legacy.items()))))
    case.checks.write_bytes(case.checks.read_bytes()[:-20])
    case.go()
    assert load_json(case.checks)==case.legacy


@pytest.mark.parametrize('changed', [False, True])
def test_legacy_recovery_artifacts(case, changed):
    prefix = 'raw.jsonl.' + 'a'*32
    artifacts = ['recovery.jsonl', prefix+'.bak', prefix+'.quarantine']
    for name in artifacts:
        (case.out/name).write_text('preserve me')
    old = {name:digest(case.out/name) for name in artifacts}
    write_json(case.checks, old | case.legacy)
    case.checks.write_bytes(case.checks.read_bytes()[:-20])
    if changed:
        (case.out/artifacts[0]).write_text('changed')
        frozen = snapshot(case.out)
        with pytest.raises(ValueError, match='checksum fragment'):
            case.go()
        assert snapshot(case.out)==frozen
    else:
        case.go()
        assert load_json(case.checks)==case.legacy
        assert all(digest(case.out/n)==sha for n,sha in old.items())


@pytest.mark.parametrize('mode', ['valid','changed','missing-trial'])
def test_previous_runner(case, mode, monkeypatch):
    import hashlib
    import subprocess
    env_path = case.out/'env.json'
    env = load_json(env_path)
    source = env['git']['sha']
    case.opts.legacy_sha = source
    env['runner_sha256'] = hashlib.sha256(b'previous runner').hexdigest()
    write_json(env_path,env)
    case.summary.unlink()
    monkeypatch.setattr(runner, 'capture', lambda *_: dict(env, git=dict(sha='d'*40, dirty=False)))
    def historical(args, **kwargs):
        assert args[-1]==source+':scripts/final_matrix.py'
        return b'previous runner' if mode!='changed' else b'other'
    monkeypatch.setattr(subprocess, 'check_output', historical)
    if mode=='missing-trial':
        case.raw.write_bytes(b''.join(case.raw.read_bytes().splitlines(True)[:-1]))
    if mode=='valid':
        case.go()
        assert case.summary.read_bytes()==case.expected
    else:
        with pytest.raises(ValueError):
            case.go()
        assert not case.summary.exists()
