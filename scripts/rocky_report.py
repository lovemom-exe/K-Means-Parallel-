"""Recompute all published numbers from raw records; never estimate skipped results."""
import argparse
import csv
import json
import math
from collections import Counter,defaultdict
from pathlib import Path
import statistics as st

from rocky_tournament import ROOT, pair_id, stats, atomic
from data_io import identifier


def comparison(c):
    return tuple(sorted((k,v) for k,v in c.items() if k!='variant'))


def verify_batch(rows,c):
    if len(rows)!=6 or not rows[0]['warmup'] or any(x['warmup'] for x in rows[1:]):
        raise ValueError('need exactly one warmup and five measured observations')
    for i,x in enumerate(rows):
        if x['index']!=i or x['case']!=c or x['status']!='OK' or x['rc']!=0:
            raise ValueError('wrong sample metadata')
        result=x['result']
        if result['threads_actual']!=c['threads'] or result['variant']!=c['variant']:
            raise ValueError('runtime mismatch')
        if x['input']!=rows[0]['input'] or not math.isclose(result['inertia'],rows[0]['result']['inertia'],rel_tol=1e-8,abs_tol=1e-9):
            raise ValueError('data / SSE mismatch')
        if result['fixed_iterations']!=(c['mode']=='fixed'):
            raise ValueError('protocol mismatch')
        if not result['fixed_iterations'] and not result['converged']:
            raise ValueError('convergence required')
    return {k:stats([x['result']['timing_ms'][k] for x in rows[1:]]) for k in ('compute','total')}


def load(folder,partial=False):
    meta=json.loads((folder/'manifest.json').read_text()); approved=[]; pilot=[]; pending=[]
    for index,c in enumerate(meta['plan']):
        path=folder/f"{index:03d}-{c['round']}"; f=path/'done.json'
        if not f.exists(): pending.append(index);continue
        doc=json.loads(f.read_text());job=doc['job']
        if c!=doc['case']: raise ValueError('index drift')
        rows=[]
        for i in range(doc['n']+1):
            stem=path/f'{job}-{i}'
            row=json.loads(stem.with_suffix('.json').read_text())
            if row['input']!=doc['input'] or row['result']!=json.loads(stem.with_suffix('.stdout').read_text()):
                raise ValueError(f'inconsistent child output: {stem}')
            rows.append(row)
        if c['study']!='official':
            if doc['n']!=2 or any(x['rc']!=0 or x['status']!='OK' for x in rows): raise ValueError('bad pilot')
            pilot.append(dict(**c,compute_ms=doc['metrics']['compute']['pilot_median'],n=2));continue
        metrics=verify_batch(rows,c)
        if any(metrics[k]!=doc['metrics'][k] for k in metrics):raise ValueError('stale statistics')
        obs=[v for row in rows[1:] for v in (row['before'],row['after'])]
        def measured(field,fn):
            a=[o[field] for o in obs if o[field] is not None]
            return fn(a) if a else None
        a=metrics['compute'];b=metrics['total'];inp=doc['input'];ms=a['median']
        approved.append(dict(**c,index=index,job=job,n=5,N=inp['N'],D=inp['D'],iterations=doc['iterations'],
            compute_ms=ms,min_ms=a['min'],max_ms=a['max'],iqr_ms=a['iqr'],total_ms=b['median'],
            total_min_ms=b['min'],total_max_ms=b['max'],total_iqr_ms=b['iqr'],
            sse=doc['inertia'],peak_kib=doc['peak_kib'],points_per_second=inp['N']*1000/ms,
            max_cpu_c=measured('cpu_c',max),mhz_median=measured('mhz',st.median),
            min_available=measured('available',min),max_host_swap=measured('swap_used',max),
            dataset_sha=inp['sha256'],centers_sha=inp['centers_sha'],git_sha=meta['sha'],
            binary_sha=meta['builds'][c['build']]['sha256'],internal_speedup=None,internal_efficiency=None,
            official_sequential_speedup='PENDING'))
    if pending and not partial: raise ValueError(f'not complete; missing indices {pending}')
    def pair(x):return (pair_id(meta['plan'][x['index']]),x['dataset_sha'],x['centers_sha'],x['binary_sha'])
    base={pair(x):x['compute_ms'] for x in approved if x['threads']==1}
    for x in approved:
        if pair(x) in base:
            x['internal_speedup']=base[pair(x)]/x['compute_ms']
            x['internal_efficiency']=x['internal_speedup']/x['threads']
    return approved,pilot,pending


def export(folder,approved,pilot,pending):
    dest=folder/('partial' if pending else 'verified'); dest.mkdir(exist_ok=True)
    for tag,rows in [('official',approved),('pilot',pilot)]:
        if rows:
            with (dest/(tag+'.csv')).open('w',newline='') as out:
                writer=csv.DictWriter(out,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print('official',len(approved),'pilot',len(pilot),'pending',len(pending))
    print(Counter(x['round'] for x in approved))
    groups=defaultdict(list); ranking=defaultdict(list)
    for x in approved:
        c={k:x[k] for k in ('dataset','k','mode','steps','build','threads','dtype','layout','backend','round','schedule','affinity','variant')}
        groups[comparison(c)].append(x)
    winners=[]
    for xs in groups.values():
        if len(xs)<2:continue
        best=min(xs,key=lambda r:r['compute_ms']);winners.append(best)
        if best['round']=='r1' and len(xs)==14:
            for r in xs: ranking[r['variant']].append(r['compute_ms']/best['compute_ms'])
    scores={v:st.geometric_mean(xs) for v,xs in ranking.items() if len(xs)==3}
    atomic(dest/'winners.json',dict(pending=pending,winners=winners,r1_relative_geomean=scores))
    if scores: print('R1 relative compute (lower better)',sorted(scores.items(),key=lambda a:a[1])[:3])
    return dest


def charts(rows,dest):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import ScalarFormatter
    fig,axes=plt.subplots(1,2,figsize=(13,6),layout='constrained')
    a,b=axes
    items=sorted([r for r in rows if r['round']=='r1' and r['dataset']=='sift-100k'],key=lambda x:x['compute_ms'])
    assert len(items)==14
    a.barh([x['variant'] for x in items],[x['compute_ms'] for x in items],color=['#13786c']+['#6184a3']*13)
    a.invert_yaxis();a.set_xlabel('Compute (ms) · median of 5');a.set_title('SIFT 100K · K=8 · D=128 · P=4')
    for v,col in [('hybrid','#13786c'),('cache_aware','#365389'),('persistent','#b35435')]:
        items=sorted([r for r in rows if r['round']=='r2' and r['variant']==v],key=lambda x:x['threads'])
        assert len(items)==5
        b.plot([x['threads'] for x in items],[x['internal_speedup'] for x in items],marker='o',label=v,color=col)
    b.set_xscale('log',base=2); b.set_xticks([1,2,4,8,16]);b.xaxis.set_major_formatter(ScalarFormatter())
    b.set_xlabel('Threads');b.set_ylabel('Internal speedup · T(1) / T(P)');b.set_title('Synthetic 1M · K=8 · D=32');b.legend();b.grid(axis='y',alpha=.22)
    fig.suptitle('Group 89   /   Rocky · native · 2 fixed updates + final assignment',fontsize=15)
    fig.savefig(dest/'comparison.png',dpi=160);plt.close(fig)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run_id',type=identifier);parser.add_argument('--partial',action='store_true');parser.add_argument('--charts',action='store_true')
    a=parser.parse_args();folder=ROOT/a.run_id
    rows,pilot,pending=load(folder,a.partial);dest=export(folder,rows,pilot,pending)
    if a.charts and not pending: charts(rows,dest)
