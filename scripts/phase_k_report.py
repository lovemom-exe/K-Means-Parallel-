"""Recompute Phase K output strictly from complete, digest-checked cells."""
from pathlib import Path
import csv, math, statistics as st, sys, time
from phase_k import B, sha, load, require, verdict, stats, save


def scale_key(c):return tuple(sorted((k,v) for k,v in c.items() if k!='p'))


def counters(path):
    out={}
    for line in path.read_text().splitlines():
        a=line.split(';')
        if len(a)>=5 and a[0].strip().isdigit():out[a[2].split(':')[0]]=int(a[0])
    if not all(k in out for k in ('cycles','instructions','cache-misses','branch-misses','page-faults')):return {}
    out['IPC']=out['instructions']/out['cycles'];return out


def inspect_group(name):
    folder=B/name; result=[]
    if not (folder/'plan.json').exists():return []
    meta=load(folder/'plan.json')
    for i,c in enumerate(meta['cases']):
        d=folder/f'{i:03d}'
        if not (d/'done.json').exists():continue
        doc=load(d/'done.json');raw=[];hw=[];n=doc['n']
        require(n>=5 and doc['case']==c and doc['source']==load(d/'source.json'),str(d))
        for j in range(n+1):
            ref=load(d/f'ok-{j}.json');f=d/ref['file'];x=load(f);y=x['result']
            require(sha(f)==ref['sha'] and x['case']==c and x['rc']==0 and x['warmup']==(j==0) and x['index']==j,str(f))
            require(x['binary']==meta['binary'][c['build']] and x['source']==doc['source'],'provenance')
            require(y==load(f.with_suffix('.stdout')) and y['threads_actual']==c['p'] and y['variant']==c['method'],'output')
            require(y['iterations']==len(y['inertia_trace']) and x['outcome']==verdict(y['converged'],y['iterations'],c['limit'],c['fixed']),'outcome')
            if j:
                raw.append(x)
                if name=='profile':hw.append(counters(f.with_suffix('.perf')))
        src=doc['source'];r=dict(group=name,cell=i,**{("N" if key=="n" else key):value for key,value in c.items()},n=n,source_sha=src['sha'],centers_sha=src['init_sha'],binary=meta['binary'][c['build']],
          outcome=','.join(sorted({x['outcome'] for x in raw})),iterations=','.join(str(v) for v in sorted({x['result']['iterations'] for x in raw})),
          converged_n=sum(x['result']['converged'] for x in raw),sse=st.median(x['result']['inertia'] for x in raw),
          peak_kib=max(x['peak_kib'] for x in raw),minflt=st.median(x['minflt'] for x in raw),majflt=st.median(x['majflt'] for x in raw),
          conversion_s=None,internal_speedup=None,internal_efficiency=None,sequential_speedup='PENDING',sequential_efficiency='PENDING',
          affinity_observed_n=sum(bool(x['affinity_observed']) for x in raw))
        if src['fmt']=='raw':r['conversion_s']=load(Path(src['input']).with_suffix('.conversion.json'))['seconds_including_validation']
        if hw and all(hw):r.update({k:st.median(o[k] for o in hw) for k in hw[0]})
        for scope in ('compute','total','iteration_wall','load','final_assignment'):
            metrics=stats([x['result']['timing_ms'][scope] for x in raw]);require(metrics==doc[scope],scope)
            r.update({scope+'_'+k:v for k,v in metrics.items()})
        result.append(r)
    if name=='scale':
        for r in result:
            c=meta['cases'][r['cell']]
            one=[o for o in result if o['p']==1 and scale_key(meta['cases'][o['cell']])==scale_key(c)]
            if one:
                a,=one;require(all(a[k]==r[k] for k in ('source_sha','centers_sha','binary')),'scaling mismatch')
                r['internal_speedup']=a['compute_median']/r['compute_median'];r['internal_efficiency']=r['internal_speedup']/r['p']
    return result


def report():
    dest=B/'reports';dest.mkdir(exist_ok=True);allrows=[];audit={};scores={}
    for path in sorted(B.glob('*/plan.json')):
        g=path.parent.name
        if g=='smoke':continue
        rows=inspect_group(g); planned=len(load(path)['cases']);audit[g]=dict(done=len(rows),planned=planned)
        print(g,len(rows),'/',planned)
        for r in rows:
            key=(r['ds'],r['k'],r['fixed'],r['limit'],r['centers_sha'])
            if r['outcome']!='CAP':
                ref=scores.setdefault(key,r['sse']);require(math.isclose(ref,r['sse'],rel_tol=1e-7),f'SSE drift {g} {r["cell"]}')
        allrows+=rows
    if not allrows:return
    fields=list(dict.fromkeys(k for x in allrows for k in x))
    tmp=dest/'measured.csv.tmp'
    with tmp.open('w',newline='') as stream:
        w=csv.DictWriter(stream,fields);w.writeheader();w.writerows(allrows)
    tmp.replace(dest/'measured.csv');save(dest/'coverage.json',dict(updated=time.time(),groups=audit,cells=len(allrows),samples=sum(x['n'] for x in allrows)))


if __name__=='__main__':report()
