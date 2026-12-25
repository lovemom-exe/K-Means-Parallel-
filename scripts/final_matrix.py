"""Serial Rocky E0-E6 runner. Plan by default; never reuse an output directory."""
import argparse
from collections import defaultdict
import fcntl
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import random
import re
import shutil
import statistics
import subprocess
import time
import psutil

from benchmark import dataset_index
from capture_env import capture
from data_io import ROOT, digest, load_json, parse_json, verify_manifest, write_json
from experiment_io import VARIANTS, canonical_id, validate
from finalization import evidence, present, publish, started as publication_started
from summarize import describe
from trial_recovery import recover


def child_env(variant):
    env = os.environ.copy()
    for key in ('OMP_PLACES', 'OMP_PROC_BIND', 'GOMP_CPU_AFFINITY', 'KMP_AFFINITY',
                'KMP_HW_SUBSET', 'OMP_THREAD_LIMIT', 'KMP_PLACE_THREADS'):
        env.pop(key, None)
    env.update(OMP_DYNAMIC='FALSE', OMP_SCHEDULE='static', OPENBLAS_NUM_THREADS='1')
    if variant == 'std_thread':
        env['OMP_PROC_BIND'] = 'FALSE'
    else:
        env.update(OMP_PLACES='cores', OMP_PROC_BIND='spread')
    return env


def check_replay(result, measured, seed):
    if (result['seed'] != seed or measured['seed'] != seed or
            result['iterations'] != measured['iterations'] or
            result['converged'] != measured['converged'] or
            not math.isclose(result['inertia'], measured['inertia'], rel_tol=1e-9, abs_tol=1e-9)):
        raise ValueError('seed, SSE or stopping condition mismatch')


def memory_floor(cells):
    return 2**31 + max(c['N'] * (16 if 'D' not in c else (8*c['D']+32)) for c in cells)


def resources(folder, cells):
    memory = psutil.virtual_memory().available
    disk = shutil.disk_usage(folder).free
    if memory < memory_floor(cells) or disk < 2**30:
        raise RuntimeError(f'insufficient resources: available bytes RAM={memory} disk={disk}')
    return dict(available=memory, disk_free=disk, load=os.getloadavg(),
                cpus=sorted(os.sched_getaffinity(0)))


def load_plan():
    plan = load_json(ROOT / 'configs/final_matrix.json')
    extra = load_json(ROOT / 'configs/extreme_matrix.json')
    if plan['studies'].keys() & extra.keys():
        raise ValueError('duplicate study')
    plan['studies'].update(extra)
    return plan


def validate_study(plan, name, datasets):
    if name not in plan['studies']:
        raise ValueError('unknown study')
    s = plan['studies'][name]
    allowed = {'datasets','variants','threads','fixed','seeds','clusters','inits',
               'limit','timeout','steps','tol','review_selection'}
    if not isinstance(s, dict) or set(s) - allowed:
        raise ValueError('unknown study fields')
    single = {'XFull10Mseq': ('seq', 1), 'XFull10M8': ('hybrid', 8), 'XFull10M16': ('hybrid', 16)}
    if name in single:
        variant, threads = single[name]
        if (s.get('threads') != [threads] or s.get('variants') != [variant] or
                s.get('datasets') != ['sift-10m-view'] or s.get('fixed') != [False]):
            raise ValueError('wrong single-study identity')
    if (type(plan['warmups']) is not int or plan['warmups'] != 1 or
            type(plan['repetitions']) is not int or plan['repetitions'] < 5 or
            type(plan['order_seed']) is not int):
        raise ValueError('invalid measurement protocol')
    for k in ('datasets','variants','threads','fixed','seeds','clusters','inits'):
        if k not in s and k not in ('datasets','variants','threads'):
            continue
        values = s.get(k)
        kind = int if k in ('threads','seeds','clusters') else bool if k == 'fixed' else str
        if (not isinstance(values, list) or not values or any(type(v) is not kind for v in values)
                or len(set(values)) != len(values)):
            raise ValueError('invalid or duplicate '+k)
        if kind is int and min(values) < (0 if k == 'seeds' else 1):
            raise ValueError('out of range '+k)
    for k in ('limit','timeout','steps'):
        if k in s and (type(s[k]) is not int or s[k] <= 0):
            raise ValueError('invalid '+k)
    tol = s.get('tol', 0)
    if type(tol) not in (int,float) or not math.isfinite(tol) or tol < 0:
        raise ValueError('invalid tolerance')
    alg = 'dot_product' if s['datasets'][0].startswith('dp-') else 'kmeans'
    if any(ds not in datasets or ds.startswith('dp-') != (alg == 'dot_product') for ds in s['datasets']):
        raise ValueError('unknown or mixed datasets')
    if set(s['variants']) - set(VARIANTS[alg]) or set(s.get('inits', [])) - {'random','kmeans++'}:
        raise ValueError('invalid variant or initializer')
    if name == 'E6' or name.startswith('XInit'):
        if len(s.get('seeds', [])) < 5 or set(s.get('inits', [])) != {'random','kmeans++'}:
            raise ValueError('need five paired seeds')


def plan_details(plan, study):
    cells = list(expand(plan, study))
    seeds = {d['dataset_id']: d['seed'] for d in load_json(ROOT/'configs/datasets.json')['datasets']}
    native = study in ('E6','pilot-gate') or study.startswith('XInit')
    for c in cells:
        env = child_env(c['variant'])
        c.update(dataset_seed=seeds.get(c['dataset']), binding=env['OMP_PROC_BIND'], places=env.get('OMP_PLACES'),
                 centers_policy=('native' if native else 'explicit') if 'K' in c else 'not applicable')
    return dict(study=study, cells=cells, warmups=plan['warmups'], repetitions=plan['repetitions'],
                order_seed=plan['order_seed'], min_available_bytes=memory_floor(cells),
                min_disk_bytes=2**30, min_logical_cpus=max(c['threads'] for c in cells))


def expand(plan, study):
    db = load_json(ROOT / 'data/datasets-v1/index.json')['datasets']
    sizes = {d['dataset_id']: d for d in load_json(ROOT / 'configs/datasets.json')['datasets']}
    validate_study(plan, study, set(db) | set(sizes) | {'sift-100k','sift-1m','sift-5m','sift-10m-view'})
    s = plan['studies'][study]
    for ds in s['datasets']:
        meta = (load_json(ROOT/'data/datasets-v1/manifests'/ds/'manifest.json')
                if ds.startswith('sift-') else db.get(ds) or sizes[ds])
        for variant in s['variants']:
            for threads in ([1] if variant == 'seq' else s['threads']):
                cell = dict(study=study, dataset=ds, N=meta['N'], variant=variant,
                            threads=threads, timeout=s.get('timeout', 1800))
                if ds.startswith('dp-'):
                    yield cell
                    continue
                for k, fixed, seed, init in itertools.product(
                        s.get('clusters', [meta.get('K_reference') or 8]),
                        s.get('fixed', [False]), s.get('seeds', [89]), s.get('inits', ['random'])):
                    yield dict(cell, D=meta['D'], K=k, fixed_iterations=fixed, init_seed=seed,
                               init=init, max_iter=s.get('steps', 2) if fixed else s.get('limit', 300),
                               tol=s.get('tol', 0.0 if fixed else 1e-4))


def validate_group(rows, ref, fixed):
    if len(rows) < 5:
        raise ValueError('missing repetitions')
    for r in rows:
        if 'result' in ref:
            if not math.isclose(r['result'], ref['result'], rel_tol=1e-10, abs_tol=1e-9):
                raise ValueError('dot result mismatch')
        elif (not math.isclose(r['inertia'], ref['inertia'], rel_tol=1e-9, abs_tol=1e-9)
              or r['iterations'] != ref['iterations'] or r['converged'] != ref['converged']
              or (fixed and r['iterations'] != r['max_iter'])):
            raise ValueError('SSE/stop mismatch')


def ratios(ms, threads, seq, single):
    speedup = seq / ms if seq else None
    return speedup, speedup / threads if speedup else None, single / ms if single else None


def prepare(cells, build, root, out, alg, native, *, resume=False):
    index = dataset_index(root, alg)
    datasets, centers, commands = {}, {}, []
    for c in cells:
        ds = c['dataset']
        if ds not in datasets:
            if ds not in index:
                raise ValueError('missing data: ' + ds)
            datasets[ds] = verify_manifest(index[ds])
        m = datasets[ds]
        if (m['dataset_id'] != ds or m['N'] != c['N'] or m.get('D') != c.get('D')
                or m['algorithm'] != alg):
            raise ValueError('wrong shape or algorithm')
        inputs = m['inputs']
        fmt, = {x['format'] for x in inputs.values()}
        paths = {k: index[ds].parent / x['file'] for k, x in inputs.items()}
        c['input_sha256'] = {k: x['sha256'] for k, x in inputs.items()}
        c['manifest_sha256'] = digest(index[ds])
        args = [build / alg, '--format', fmt, '--n', c['N'], '--threads', c['threads'],
                '--variant', c['variant']]
        if alg == 'dot_product':
            args += ['--left', paths['left'], '--right', paths['right']]
        else:
            key = ds, c['K'], c['init'], c['init_seed']
            if key not in centers:
                data = subprocess.check_output(list(map(str, [build / 'export_initial_centers',
                    paths['points'], fmt, c['N'], c['D'], *key[1:]])), timeout=c['timeout'],
                    env=child_env('seq'))
                path = out / (canonical_id(key) + '.csv')
                if present(path):
                    if path.read_bytes() != data:
                        raise ValueError('resume centers mismatch')
                elif resume:
                    raise ValueError('missing original centers')
                else:
                    path.write_bytes(data)
                centers[key] = path
            path = centers[key]
            c['centers_sha256'] = digest(path)
            c['centers_source'] = 'expected_from_seed' if native else 'explicit'
            args += ['--input', paths['points'], '--d', c['D'], '--k', c['K'], '--init', c['init'],
                     '--seed', c['init_seed'], '--tol', c['tol'], '--max-iter', c['max_iter'],
                     '--fixed-iterations', 'yes' if c['fixed_iterations'] else 'no']
            if not native:
                args += ['--initial-centers', path, '--centers-format', 'csv']
        commands.append(list(map(str, args)))
    return commands


def measure(args, timeout, out):
    # GNU time reports the child high-water mark, not Python's cumulative RSS.
    report = out / 'last-rss-kib.txt'
    env = child_env(args[args.index('--variant')+1])
    start = time.monotonic()
    p = subprocess.Popen(['/usr/bin/time', '-f', '%M', '-o', report, *args],
                         text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         start_new_session=True, env=env)
    try:
        stdout, stderr = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        import signal
        os.killpg(p.pid, signal.SIGKILL)  # own isolated trial only
        p.communicate()
        raise
    elapsed = time.monotonic() - start
    if p.returncode:
        raise RuntimeError(f'exit {p.returncode}: {stdout[:150]} {stderr[:150]}')
    return parse_json(stdout), int(report.read_text()), elapsed


def summarize(cells, trials, alg, pilot):
    groups = defaultdict(dict)
    for i, cell in enumerate(cells):
        key = canonical_id({k: v for k, v in cell.items() if k not in ('variant', 'threads', 'binding')})
        groups[key][cell['variant'], cell['threads']] = i
    results = []
    for members in groups.values():
        seq = members.get(('seq', 1))
        if seq is None and not pilot and not cells[next(iter(members.values()))]['study'].startswith('XFull'):
            raise ValueError('no sequential reference')
        ref = trials[seq if seq is not None else next(iter(members.values()))][0]['payload']
        for (variant, threads), i in members.items():
            records = trials[i]
            values = [x['payload'] for x in records]
            validate_group(values, ref, cells[i].get('fixed_iterations', False))
            row = dict(cells[i], pilot=pilot, valid=len(values), peak_rss_kib=max(x['rss'] for x in records))
            if alg == 'kmeans':
                row.update(iterations=values[0]['iterations'], converged=values[0]['converged'],
                           final_sse=statistics.median(x['inertia'] for x in values))
                row['trace'] = json.dumps([statistics.median(col) for col in
                                           zip(*(x['inertia_trace'] for x in values), strict=True)])
                row['convergence_rate'] = statistics.mean(int(x['converged']) for x in values)
                row['termination'] = ('fixed' if row['fixed_iterations'] else
                                      'converged' if row['converged'] else 'max_iter')
                if not row['fixed_iterations'] and not row['converged'] and row['iterations'] != row['max_iter']:
                    raise ValueError('invalid early stop')
            else:
                row['dot'] = statistics.median(x['result'] for x in values)
                row['abs_error'] = max(abs(x['result'] - ref['result']) for x in values)
            for scope in ('compute', 'total', 'load', 'wall') + (('init','iteration_wall','final_assignment') if alg == 'kmeans' else ()):
                def times(j):
                    return [x['wall_s'] * 1000 if scope == 'wall' else
                            x['payload']['timing_ms'][scope] for x in trials[j]]
                nums = times(i)
                stats = dict(describe(nums), mean=statistics.mean(nums), stdev=statistics.stdev(nums))
                stats['cv'] = stats['stdev']/stats['mean'] if stats['mean'] else None
                row.update({scope + '_ms_' + k: v for k, v in stats.items()})
                if scope in ('compute', 'total', 'wall'):
                    single = members.get((variant, 1))
                    speed, efficiency, internal = ratios(stats['median'], threads,
                        statistics.median(times(seq)) if seq is not None else None,
                        statistics.median(times(single)) if single is not None and variant != 'seq' else None)
                    row.update({scope + '_speedup': speed, scope + '_efficiency': efficiency,
                                scope + '_internal': internal})
            if alg == 'dot_product':
                row['bandwidth_GBs'] = 16 * row['N'] / (row['compute_ms_median'] * 1e6)
            else:
                row['avg_iteration_ms'] = row['iteration_wall_ms_median'] / row['iterations']
            results.append(row)
    return results


def quality(c, args, output, out):
    # Untimed validation; native trials never receive a centers file.
    import numpy as np
    from sklearn.metrics import silhouette_score
    key = c['dataset'], c['K'], c['init'], c['init_seed']
    centers = out / (canonical_id(key) + '.csv')
    if digest(centers) != c['centers_sha256'] or int(args[args.index('--seed')+1]) != c['init_seed']:
        raise ValueError('initial centers or seed changed')
    fmt = args[args.index('--format')+1]
    if fmt not in ('f64le', 'u8bin'):
        raise ValueError('unsupported silhouette format')
    base = args + ['--emit-solution', 'yes']
    commands = [base]
    if '--initial-centers' not in base:
        commands.append(base + ['--initial-centers', str(centers), '--centers-format', 'csv'])
    results = [parse_json(subprocess.check_output(cmd, timeout=c['timeout'], env=child_env(c['variant'])))
               for cmd in commands]
    native = results[0]
    for result in results:
        validate(result, c, 'kmeans')
        for measured in output:
            check_replay(result, measured['payload'], c['init_seed'])
        if native['labels'] != result['labels']:
            raise ValueError('native and explicit centers disagree')
    points = np.memmap(args[args.index('--input')+1], dtype='<f8' if fmt == 'f64le' else 'u1',
                       offset=0 if fmt == 'f64le' else 8, mode='r', shape=(c['N'], c['D']))
    sample = np.random.default_rng(89).choice(c['N'], min(2000,c['N']), replace=False)
    labels = np.asarray(native['labels'])[sample]
    if not 1 < len(np.unique(labels)) < len(sample):
        return None
    return float(silhouette_score(points[sample].astype(float), labels))


def execute(opts, plan, cells):
    name, out, build = opts.study, opts.out.resolve(), opts.build.resolve()
    pilot = name.startswith('pilot-')
    alg = 'dot_product' if cells[0]['dataset'].startswith('dp-') else 'kmeans'
    native = name in ('E6', 'pilot-gate') or name.startswith('XInit')
    env = capture(build, alg, 'rocky89')
    if env['build']['type'] != 'Release' or not env['build']['compile_commands']:
        raise ValueError('Release build required')
    if not pilot and (env['git']['dirty'] or not env['git']['sha'] or not opts.approve):
        raise ValueError('official runs require clean commit and --approve after review')
    if max(c['threads'] for c in cells) > len(os.sched_getaffinity(0)):
        raise ValueError('insufficient CPUs')
    if plan['warmups'] != 1 or plan['repetitions'] < 5:
        raise ValueError('invalid repetitions')
    verify_only = getattr(opts, 'verify_only', False)
    resume = getattr(opts, 'resume', False) or verify_only
    legacy = getattr(opts, 'legacy_sha', None)
    if legacy is not None and (not resume or not re.fullmatch('[0-9a-f]{40}', legacy)):
        raise ValueError('legacy finalization needs resume/verification and a full source SHA')
    if not resume:
        out.mkdir(parents=True)
    elif not all(present(out/n) for n in ('env.json', 'plan.json')):
        raise ValueError('missing resume metadata')
    finalizing = publication_started(out)
    env['preflight'] = resources(out, cells)
    env['config_sha256'] = canonical_id(plan)
    env['runner_sha256'] = digest(Path(__file__))
    env['timing_scope'] = 'compute/total/GNU-time-wall-ms'
    binaries = [alg] + (['export_initial_centers'] if alg == 'kmeans' else [])
    env['hashes'] = {b: digest(build / b) for b in binaries}
    current_git = env['git']
    source = current_git
    if resume:
        old = load_json(out/'env.json')
        if legacy is not None:
            # An explicitly pinned prior runner may finalize, never acquire new samples.
            source = old['git']
            if source['sha'] != legacy or source['dirty'] is not False or current_git['dirty']:
                raise ValueError('legacy source mismatch')
            runner = subprocess.check_output(['git', 'show', legacy+':scripts/final_matrix.py'],
                                             cwd=ROOT, timeout=30)
            if hashlib.sha256(runner).hexdigest() != old.get('runner_sha256'):
                raise ValueError('historical runner mismatch')
        elif current_git != old['git'] or env['runner_sha256'] != old.get('runner_sha256'):
            raise ValueError('changed resume conditions: git or runner_sha256')
        for k in ('hashes','config_sha256','affinity','cpu','timing_scope',
                  'build','cpu_governors','omp_environment'):
            if k not in old or env[k] != old[k]:
                raise ValueError('changed resume conditions: '+k)
    else:
        write_json(out / 'env.json', env)
    for c in cells:
        c['binding'] = child_env(c['variant'])['OMP_PROC_BIND']
    commands = prepare(cells, build, opts.data, out, alg, native, resume=resume)
    spec = dict(plan=plan, cells=cells, commands=commands, pilot=pilot)
    if resume:
        if spec != load_json(out/'plan.json'):
            raise ValueError('changed inputs or trial plan')
    else:
        write_json(out / 'plan.json', spec)
    token = canonical_id([spec, env['hashes'], source])
    raw_path = out/'raw.jsonl'
    reps = plan['repetitions']
    saved = recover(raw_path, cells, alg, token, reps,
                    read_only=finalizing or verify_only or legacy is not None)
    complete = len(saved) == len(cells)*(reps+1)
    if not complete:
        if finalizing or legacy is not None:
            raise ValueError('final output exists with incomplete trials')
        print('RAW_INCOMPLETE')
        if verify_only:
            raise RuntimeError('verification cannot run missing trials')
    order = list(range(len(cells)))
    rng = random.Random(plan['order_seed'])
    with raw_path.open('r' if complete else ('a' if resume else 'x')) as raw:
        for rep in range(0 if complete else reps+1):
            rng.shuffle(order)
            for i in order:
                c = cells[i]
                if (i, rep) in saved:
                    continue
                try:
                    snapshot = resources(out, [c])
                    if snapshot['cpus'] != env['affinity']:
                        raise RuntimeError('affinity changed')
                    started = time.time()
                    result, rss, wall = measure(commands[i], c['timeout'], out)
                    validate(result, c, alg)
                    if alg == 'kmeans' and 'inertia_trace' not in result:
                        raise ValueError('missing trace')
                except Exception as exc:
                    with (out/'failures.jsonl').open('a') as fail:
                        fail.write(json.dumps(dict(index=i, rep=rep, error=str(exc), at=time.time()))+'\n')
                    raise
                record = dict(index=i, rep=rep, warmup=not rep, payload=result, rss=rss, wall_s=wall,
                              started=started, before=snapshot, run_hash=token)
                raw.write(json.dumps(record, allow_nan=False) + '\n')
                raw.flush()
                os.fsync(raw.fileno())

    # Re-read exactly what is on disk, including warmups, before publishing.
    inputs = evidence(out, cells)
    records = recover(raw_path, cells, alg, token, reps, read_only=True)
    if len(records) != len(cells)*(reps+1):
        raise ValueError('missing trials after measurement')
    if any(r['before']['cpus'] != env['affinity'] for r in records.values()):
        raise ValueError('recorded affinity mismatch')
    trials = {i:[records[i,rep] for rep in range(1,reps+1)] for i in range(len(cells))}
    rows = summarize(cells, trials, alg, pilot)
    if native or name == 'E4':
        scores = {canonical_id(c): quality(c, commands[i], trials[i], out)
                  for i, c in enumerate(cells)}
        for row in rows:
            row['silhouette_sample2000'] = scores[canonical_id({k: row[k] for k in cells[0]})]
    if any(digest(build/b) != env['hashes'][b] for b in binaries):
        raise ValueError('binary changed')
    for ds in {c['dataset'] for c in cells}:
        ref = next(c for c in cells if c['dataset'] == ds)
        path = dataset_index(opts.data, alg)[ds]
        verify_manifest(path)
        if digest(path) != ref['manifest_sha256']:
            raise ValueError('dataset changed')
    if alg == 'kmeans':
        for c in cells:
            key = c['dataset'], c['K'], c['init'], c['init_seed']
            if digest(out / (canonical_id(key) + '.csv')) != c['centers_sha256']:
                raise ValueError('centers changed')
    if capture(build, alg, 'rocky89')['git'] != current_git:
        raise ValueError('source changed during study')
    for row in rows:
        row.update(source_sha=source['sha'], binary_sha256=env['hashes'][alg],
                   config_sha256=env['config_sha256'])
    print(publish(out, rows, inputs, token, verify_only))
    print(name, len(rows), 'configs;', len(rows)*plan['repetitions'], 'valid measurements')


def main():
    plan = load_plan()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--study', choices=plan['studies'])
    parser.add_argument('--plan-json', action='store_true', help='Print expanded plan only; no dataset required')
    parser.add_argument('--out', type=Path, help='New directory; omit for plan only')
    parser.add_argument('--data', type=Path, default=ROOT/'data')
    parser.add_argument('--build', type=Path, default=ROOT/'build-release')
    parser.add_argument('--approve', action='store_true')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--resume', action='store_true', help='Resume measurements or interrupted publication')
    mode.add_argument('--verify-only', action='store_true', help='Validate without writing or measuring')
    parser.add_argument('--legacy-sha', help='Pin an earlier runner for complete raw trials only')
    opts = parser.parse_args()
    if (opts.resume or opts.verify_only) and not opts.out:
        parser.error('resume/verification requires --out')
    if opts.plan_json:
        if opts.out:
            parser.error('--plan-json cannot be combined with --out')
        print(json.dumps([plan_details(plan, n) for n in ([opts.study] if opts.study else plan['studies'])]))
        return
    if not opts.out:
        for name in ([opts.study] if opts.study else plan['studies']):
            cells = list(expand(plan, name))
            print(name, len(cells), 'configs;', len(cells)*(1+plan['repetitions']), 'invocations')
        return
    if not opts.study:
        parser.error('--out needs --study')

    with (Path.home()/'.k89-final-benchmark.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            execute(opts, plan, list(expand(plan, opts.study)))
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError('CORRUPTED_OR_INCONSISTENT or unmet precondition: '+str(exc)) from exc


if __name__ == '__main__':
    try:
        main()
    except (ValueError, RuntimeError, OSError, subprocess.SubprocessError) as exc:
        raise SystemExit('BLOCKED: ' + str(exc))
