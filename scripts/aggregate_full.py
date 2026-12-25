"""Read-only cross-study comparison of checked, single-cell full K-means runs."""
import argparse
import csv
import math
from pathlib import Path
import re
from statistics import median
import sys

from data_io import digest, load_json, parse_json
from experiment_io import canonical_id
from trial_recovery import accept_record

SCOPES = ('compute', 'total', 'wall')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def signature(cell, env, scope):
    require(env['git']['dirty'] is False and re.fullmatch('[a-f0-9]{40}', env['git']['sha']), 'invalid source')
    require(cell['fixed_iterations'] is False and cell['centers_source'] == 'explicit', 'need explicit full run')
    require(env['build']['type'] == 'Release' and env['build']['compile_commands'], 'missing Release flags')
    hashes = [env['hashes']['kmeans'], cell['input_sha256']['points'], cell['centers_sha256'],
              cell['manifest_sha256']]
    require(all(re.fullmatch('[a-f0-9]{64}', x) for x in hashes), 'invalid digest')
    fields = ('cpu','kernel','architecture','physical_cores','logical_cores','host_alias',
              'affinity','cpu_governors','omp_environment','build','os')
    require(env['affinity'] and env['cpu'] and env['cpu_governors'], 'incomplete CPU provenance')
    return dict(source=env['git']['sha'], binary=hashes[0], dataset=hashes[1], centers=hashes[2],
                manifest=hashes[3], env=canonical_id({k: env[k] for k in fields}), scope=scope,
                workload={k: cell[k] for k in ('dataset','N','D','K','init_seed','init','fixed_iterations',
                                               'max_iter','tol','binding','centers_source')})


def read_study(root, name=None):
    # Accept runner output directories or the extracted V2 layout. Never execute recorded commands.
    if name is not None:
        require(re.fullmatch('[A-Za-z0-9_-]+', name), 'invalid study name')
        plan, env, raw, checks = [root / folder / (name+'-'+file) for folder,file in
            [('manifests','plan.json'),('environment','env.json'),('raw','raw.jsonl'),('checksums','checksums.json')]]
    else:
        plan, env, raw, checks = [root/f for f in ('plan.json','env.json','raw.jsonl','checksums.json')]
    hashes = load_json(checks)
    for path, key in [(plan,'plan.json'),(env,'env.json'),(raw,'raw.jsonl')]:
        require(digest(path) == hashes[key], 'checksum mismatch: '+key)
    spec, meta = load_json(plan), load_json(env)
    c, = spec['cells']
    args, = spec['commands']
    cfg = spec['plan']
    require(spec['pilot'] is False and (name is None or name == c['study']), 'pilot or wrong study')
    require(canonical_id(cfg) == meta['config_sha256'], 'config mismatch')
    require(cfg['warmups'] == 1 and type(cfg['repetitions']) is int and cfg['repetitions'] >= 5, 'invalid trial protocol')
    require(len(args) % 2 == 1 and len(set(args[1::2])) == len(args[1::2]), 'invalid arguments')
    options = dict(zip(args[1::2], args[2::2]))
    for flag,key in [('n','N'),('k','K'),('d','D'),('init','init'),('variant','variant'),('seed','init_seed'),
                     ('threads','threads'),('tol','tol'),('max-iter','max_iter')]:
        require(options['--'+flag] == str(c[key]), 'CLI mismatch: '+flag)
    require(options['--fixed-iterations']=='no' and options['--centers-format']=='csv', 'wrong stopping/center policy')
    center = Path(options['--initial-centers']).name
    # The supplemental sequential run reused the original CSV, not a regenerated copy.
    require(name is not None or hashes.get(center) == c['centers_sha256'], 'center hash mismatch')
    if name is not None:
        require(digest(root/'manifests'/center) == c['centers_sha256'], 'center file mismatch')
        require(re.fullmatch('[A-Za-z0-9_-]+', c['dataset']), 'invalid dataset ID')
        manifest = root/'manifests'/(c['dataset']+'.json')
        require(digest(manifest)==c['manifest_sha256'] and
                load_json(manifest)['inputs']['points']['sha256']==c['input_sha256']['points'], 'dataset mismatch')
    else:
        require(digest(root/center)==c['centers_sha256'], 'center file mismatch')
    token = canonical_id([spec,meta['hashes'],meta['git']])
    trials = {}
    with raw.open(encoding='utf-8') as stream:
        for line in stream:
            r = parse_json(line)
            accept_record(r, [c], 'kmeans', token, cfg['repetitions'], trials)
            require(r['payload']['converged'], 'incomplete convergence')
            require(r['before']['cpus'] == meta['affinity'], 'trial affinity mismatch')
    require(len(trials)==cfg['repetitions']+1, 'missing trials')
    measured = [trials[0, i] for i in range(1, cfg['repetitions']+1)]
    ref = measured[0]['payload']
    require(all(x['payload']['iterations']==ref['iterations'] and
                math.isclose(x['payload']['inertia'],ref['inertia'],rel_tol=1e-9,abs_tol=1e-9)
                for x in measured), 'inconsistent trials')
    scope = (meta.get('timing_scope','compute/total/GNU-time-wall-ms'),
             {k:v for k,v in options.items() if k not in ('--input','--initial-centers','--variant','--threads')},
             options['--format'], meta.get('runner_sha256'),
             tuple(sorted(ref['timing_ms'])), cfg['warmups'], cfg['repetitions'])
    return dict(signature=signature(c,meta,scope), study=c['study'],variant=c['variant'], threads=c['threads'],
                iterations=ref['iterations'],converged=ref['converged'],
                inertia=median(x['payload']['inertia'] for x in measured),
                compute=median(x['payload']['timing_ms']['compute'] for x in measured),
                total=median(x['payload']['timing_ms']['total'] for x in measured),
                wall=median(x['wall_s']*1000 for x in measured))


def combine(records):
    refs = [r for r in records if r['variant']=='seq']
    require(len(refs)==1 and refs[0]['threads']==1 and len(records)>1, 'need one sequential baseline and parallel runs')
    base = refs[0]
    seen, result = set(), []
    for r in records:
        key = r['variant'], r['threads']
        require(key not in seen and r['threads']>0, 'duplicate or invalid config')
        seen.add(key)
        require(r['signature']==base['signature'], 'incompatible provenance, workload or timing scope')
        require(r['converged'] and r['iterations']==base['iterations'] and
                math.isclose(r['inertia'],base['inertia'],rel_tol=1e-9,abs_tol=1e-9), 'incompatible solution')
        row = {k:v for k,v in r.items() if k not in ('signature', *SCOPES)}
        row.update(baseline=base['study'], comparison_id=canonical_id(r['signature']))
        for k in SCOPES:
            require(math.isfinite(r[k]) and r[k]>0, 'invalid timing')
            row[k+'_ms_median'] = r[k]
            row[k+'_speedup'] = base[k]/r[k]
            row[k+'_efficiency'] = row[k+'_speedup']/r['threads']
        result.append(row)
    return result


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle',type=Path,help='Extracted publication bundle; inputs are then study IDs')
    parser.add_argument('inputs',nargs='+',help='Single-cell run directories, or IDs with --bundle')
    args = parser.parse_args()
    try:
        records = [read_study(args.bundle,x) if args.bundle else read_study(Path(x)) for x in args.inputs]
        rows = combine(records)
        writer = csv.DictWriter(sys.stdout,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        raise SystemExit('BLOCKED: '+str(error))
