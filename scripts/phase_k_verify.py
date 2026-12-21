"""Second read-only pass on completed K cells, independently of the live runner.
Use --deep after the sequence exits; --out must be a new derived directory.
"""
import argparse
import csv
import hashlib
import json
import math
import statistics as st
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

B = Path('build-k89')


def read(f):
    return f.read_bytes() if f.suffix == '.bin' else json.loads(f.read_text())


def check(condition, why):
    if not condition:
        raise ValueError(str(why))


@lru_cache(None)
def digest(f):
    with Path(f).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def eligible(rc, n, ids):
    return rc == 0 and n >= 5 and sorted(ids) == list(range(n+1))


def validate_trial(row, c, index):
    check(row['index']==index and row['warmup']==(index==0) and row['rc']==0, 'sample identity or exit')
    check(row['case']==c and not row.get('timeout'), 'case/timeout')
    y=row['result']
    expected=dict(status='OK',N=c['n'],D=c['d'],K=c['k'],threads_actual=c['p'],
                  threads_requested=c['p'],variant=c['method'],tol=.0001,
                  max_iter=c['limit'],fixed_iterations=c['fixed'])
    check(all(y[k]==v for k,v in expected.items()), 'CLI / plan drift')
    trace=y['inertia_trace']; n=y['iterations']
    check(0<n<=c['limit'] and len(trace)==n, 'invalid iteration count')
    check(all(math.isfinite(x) and x>=0 for x in trace+[y['inertia']]), 'invalid SSE')
    check(all(b<=a*(1+1e-8)+1e-8 for a,b in zip(trace,trace[1:]+[y['inertia']])), 'increasing SSE')
    check(isinstance(y['converged'],bool),'convergence flag')
    if c['fixed']:
        check(n==c['limit'],'short fixed trial')
        status='FIXED'
    elif y['converged']:
        status='CONVERGED'
    else:
        check(n==c['limit'],'premature stop')
        status='CAP'
    check(row['outcome']==status and row['peak_kib']>0, 'outcome or RSS')
    t=y['timing_ms']
    check(0<t['compute']<=t['total'] and t['load']+t['compute']<=t['total']+1e-6, 'timing')
    return status


def metrics(x):
    x=sorted(x)
    def percentile(fraction):
        j=(len(x)-1)*fraction; i=int(j)
        return x[i]+(j-i)*(x[i+1]-x[i])
    return dict(min=x[0],max=x[-1],median=st.median(x),iqr=percentile(.75)-percentile(.25))


def same(a,b,why):
    check(math.isclose(float(a),float(b),rel_tol=1e-12,abs_tol=1e-9),why)


def verify(out,deep=False):
    check(not out.exists(), 'use a new output name')
    meta=read(B/'reports/coverage.json')
    with (B/'reports/measured.csv').open() as stream:
        rows=list(csv.DictReader(stream))
    keys={(r['group'],int(r['cell'])) for r in rows}
    check(len(keys)==len(rows)==meta['cells'], 'missing or duplicate cells')
    groups={f.parent.name:read(f) for f in B.glob('*/plan.json') if f.parent.name!='smoke'}
    planned={(g,i) for g,p in groups.items() for i in range(len(p['cases']))}
    check(keys<=planned and (not deep or keys==planned),'plan / coverage mismatch')
    dates=[]; compares={}; traces=[]; trials=[]; observed=Counter(); jobs={}
    run_sha=digest('scripts/phase_k.py')
    for r in rows:
        g=r['group'];i=int(r['cell']);plan=groups[g];c=plan['cases'][i];folder=B/g/f'{i:03d}'
        doc=read(folder/'done.json');src=read(folder/'source.json')
        check(c==doc['case'] and doc['source']==src and plan['runner']==run_sha,folder)
        check(all(str(v)==r['N' if k=='n' else k] for k,v in c.items()), (g,i,'CSV spec'))
        exe=B/'snapshot/build-native/kmeans' if c['build']=='native' else B/'controls'/c['build']/'kmeans'
        check(digest(exe)==plan['binary'][c['build']]==r['binary'],exe)
        check(digest(src['centers'])==src['init_sha']==r['centers_sha'],folder)
        check(src['sha']==r['source_sha'] and (not deep or digest(src['input'])==src['sha']),src['input'])
        n=doc['n'];check(n==int(r['n']) and n==(10 if g=='affinity' else 5),folder)
        check(r['sequential_speedup']==r['sequential_efficiency']=='PENDING','sequential not integrated')
        samples=[]; perfs=[]; ids=[]
        for j in range(n+1):
            marker=read(folder/f'ok-{j}.json');f=folder/marker['file'];x=read(f);y=x['result']
            check(f.parent==folder and digest(f)==marker['sha'] and y==read(f.with_suffix('.stdout')), f)
            job=jobs.setdefault(x['job'],read(B/f"job-{x['job']}.json"))
            check(job['rc']==0 and g in job['groups'] and job['cgroup'].startswith('system.slice/k89-k-'),f)
            check(job['started']<=x['before']['ts']<=x['after']['ts']<=job['ended'],f)
            check(x['source']==src and x['binary']==r['binary'],f)
            status=validate_trial(x,c,j);ids.append(x['index'])
            args=x['cmd'];k=args.index('taskset');opts=dict(zip(args[k+4::2],args[k+5::2]))
            check(args[k+3]==str(exe) and opts['--initial-centers']==src['centers'] and opts['--input']==src['input'],f)
            check(opts['--format']==src['fmt'] and x['omp']['OMP_SCHEDULE']==c['schedule'],f)
            if src['fmt']=='raw':
                check([opts['--storage-dtype'],opts['--layout'],opts['--backend']]==[c['dtype'],c['layout'],c['backend']],f)
            mask=set(map(int,args[k+2].split(',')))
            check(len(mask)==c['p'] and all(set(a)<=mask for a in x['affinity_observed']),f)
            dates.append((x['before']['ts'],x['after']['ts']))
            if not j:continue
            samples.append(x);observed[status]+=1
            trials.append([g,i,j,x['job'],status,y['iterations'],y['converged'],y['inertia'],y['timing_ms']['compute'],y['timing_ms']['total'],x['peak_kib'],x['minflt'],x['majflt'],marker['sha']])
            if not c['fixed']:
                traces.extend([g,i,j,step,sse] for step,sse in enumerate(y['inertia_trace'],1))
            if g=='profile':
                events={}
                for line in f.with_suffix('.perf').read_text().splitlines():
                    v=line.split(';')
                    if len(v)>4 and v[0].isdigit():events[v[2].split(':')[0]]=int(v[0])
                events['IPC']=events['instructions']/events['cycles'];perfs.append(events)
        check(eligible(job['rc'],n,ids),folder)
        for field in ('compute','total','iteration_wall','load','final_assignment'):
            for key,v in metrics([x['result']['timing_ms'][field] for x in samples]).items():
                same(v,doc[field][key],folder);same(v,r[field+'_'+key],folder)
        for field in ('peak_kib','minflt','majflt'):
            same(r[field],(max if field=='peak_kib' else st.median)(x[field] for x in samples),folder)
        for field in ('cycles','instructions','IPC','branch-misses','cache-misses','page-faults'):
            if perfs:same(st.median(a[field] for a in perfs),r[field],folder)
        check(r['outcome']==','.join(sorted({x['outcome'] for x in samples})),folder)
        check(int(r['converged_n'])==sum(x['result']['converged'] for x in samples),folder)
        check(r['iterations']==','.join(map(str,sorted({x['result']['iterations'] for x in samples}))),folder)
        same(st.median(x['result']['inertia'] for x in samples),r['sse'],folder)
        for x in samples:
            key=(c['ds'],c['k'],src['init_sha'],c['fixed'],c['limit'],x['outcome'])
            sse=x['result']['inertia'];check(math.isclose(sse,compares.setdefault(key,sse),rel_tol=1e-7),folder)
        if g=='scale':
            base,=[b for b in rows if b['group']==g and b['method']==r['method'] and b['p']=='1']
            check(all(base[s]==r[s] for s in ('source_sha','centers_sha','binary','k','limit','layout','dtype','backend')),folder)
            speed=float(base['compute_median'])/float(r['compute_median'])
            same(speed,r['internal_speedup'],folder);same(speed/c['p'],r['internal_efficiency'],folder)
    dates.sort();check(all(x[1]<=y[0] for x,y in zip(dates,dates[1:])), 'concurrent samples')
    check(len(trials)==meta['samples'],'sample count')
    equality=read(B/'storage-validation.json'); fingerprints={}
    check(len(equality)==len([r for r in rows if r['group'] in ('storage','layout')]),'storage coverage')
    for x in equality:
        c=x['case'];g='storage' if c['ds']=='s10m' else 'layout'; i=groups[g]['cases'].index(c)
        src=read(B/g/f'{i:03d}'/'source.json');fp=[x[k] for k in ('labels','centers','logical','initial')]
        check(fp==fingerprints.setdefault(c['ds'],fp) and x['logical']==src['logical'] and x['initial']==src['init_sha'],'storage')
        r,=[a for a in rows if a['group']==g and int(a['cell'])==i]
        check(math.isclose(float(r['sse']),x['sse'],rel_tol=1e-9),'storage SSE')
        same(read(Path(src['input']).with_suffix('.conversion.json'))['seconds_including_validation'],r['conversion_s'],'conversion')
    if deep:
        sil=read(B/'silhouette.json');check(len(set(sil['indices']))==len(sil['indices'])==2048,'subset')
        check([x['k'] for x in sil['observations']]==[4,8,16,32,64],'silhouette grid')
        for x in sil['observations']:
            r,=[r for r in rows if r['ds']=='s100' and r['method']=='hybrid' and r['fixed']=='False' and int(r['k'])==x['k']]
            check(math.isclose(x['sse'],float(r['sse']),rel_tol=1e-7) and x['converged']==(r['outcome']=='CONVERGED'),'silhouette evidence')
    summary=dict(cells=len(rows),planned=len(planned),measured=len(trials),warmups=len(rows),intervals=len(dates),
                 perf=sum(x[0]=='profile' for x in trials),outcomes=observed,missing=sorted(planned-keys),
                 jobs=sorted(jobs),deep=deep,storage=len(equality),trace_entries=len(traces))
    out.mkdir()
    for name,cols,data in [('trials','group cell rep job status iterations converged sse compute_ms total_ms rss_kib minflt majflt sha',trials),
                           ('traces','group cell rep update sse_after_update',traces)]:
        with (out/(name+'.csv')).open('x',newline='') as f:
            w=csv.writer(f);w.writerow(cols.split());w.writerows(data)
    (out/'checked.csv').write_bytes((B/'reports/measured.csv').read_bytes())
    (out/'verified.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary))


def emit_review(out,archive):
    """Package only certified cells, never an active writer's in-flight files."""
    import zipfile
    if archive.exists():raise FileExistsError(archive)
    evidence=read(out/'verified.json')
    with (out/'checked.csv').open() as f:rows=list(csv.DictReader(f))
    check(len(rows)==evidence['cells'],'stale snapshot')
    description=['# Phase K · Bản kiểm chứng nội bộ, chưa chốt phương pháp', '',
        f"Đủ {len(rows)}/{evidence['planned']} cấu hình; {evidence['measured']} lượt đo, "
        f"trong đó {evidence['perf']} lượt có perf. Tách riêng {evidence['warmups']} warmup.",
        'Số liệu bảng dưới: P8, tâm cố định, tol=0,0001, max_iter=600, median; không gồm fixed.',
        'CONVERGED = đạt tiêu chí; CAP = chạm giới hạn, không coi là hội tụ. Sequential: PENDING.',
        '','|Tập|K|Phương pháp|Trạng thái|Số vòng|Compute (s)|Total (s)|SSE cuối|RSS KiB|',
        '|---|---:|---|---|---:|---:|---:|---:|---:|']
    for r in sorted(rows,key=lambda a:(a['ds'],int(a['k']),a['method'])):
        if r['fixed']=='False':
            description.append('|{ds}|{k}|{method}|{outcome}|{iterations}|'.format(**r)+
                f"{float(r['compute_median'])/1000:.6f}|{float(r['total_median'])/1000:.6f}|{r['sse']}|{r['peak_kib']}|")
    description+=['','`verified/checked.csv`: thống kê theo cấu hình (ms). `verified/trials.csv`: từng lượt đo.',
        '`verified/traces.csv`: SSE theo nhãn trước khi gán lại; SSE cuối lấy từ trials.csv.',
        'Nhóm full/compare/five/ten/million là các lượt khác thời điểm; không dùng làm đối chứng theo cặp.',
        'Cả A/B và K dùng source chưa commit. Xem hồ sơ cục bộ build-k89/snapshot và manifest trong gói.',
        'Không kèm dataset, binary, Git, hồ sơ riêng hay bản LaTeX. Không tự apply trên cây hiện tại.']
    items={}
    def take(f,alias=None):
        check(f.is_file() and not f.is_symlink() and not f.is_absolute() and '..' not in f.parts,f)
        items[alias or f.as_posix()]=f
    for name in ['verified.json','checked.csv','traces.csv','trials.csv']:take(out/name,'verified/'+name)
    for name in ['ALGORITHM_WALKTHROUGH','HYBRID_EXPLAINED','PERFORMANCE_ANALYSIS','DEFENSE_QA']:
        take(Path('docs')/(name+'.md'))
    for f in [*Path('scripts').glob('phase_k*.py'),Path('scripts/phase_k_sequence.sh'),
              *Path('tests/infra').glob('test_k_*.py'),*Path('tests/infra').glob('test_phase_k*.py'),
              Path('src/kmeans/parallel/hybrid.cpp'),B/'storage-validation.json',B/'repro.json',
              B/'logs/archer-all.out',B/'logs/archer.out',B/'logs/ck03-ab.out']:
        take(f)
    for tag in evidence['jobs']:
        f=B/f'job-{tag}.json';check(read(f)['rc']==0,f);take(f)
    for r in rows:
        folder=B/r['group'];d=folder/f"{int(r['cell']):03d}"
        take(folder/'plan.json');take(d/'done.json');take(d/'source.json')
        src=read(d/'source.json');take(Path(src['centers']))
        if src['fmt']=='raw':take(Path(src['input']).with_suffix('.conversion.json'))
        if r['build']!='native':take(B/'controls'/r['build']/'recipe.json')
        for j in range(int(r['n'])+1):
            marker=d/f'ok-{j}.json';ref=read(marker);f=d/ref['file']
            check(f.parent==d and digest(f)==ref['sha'] and read(f)['result']==read(f.with_suffix('.stdout')),f)
            for path in (marker,f,f.with_suffix('.stdout'),f.with_suffix('.stderr')):take(path)
            if r['group']=='profile':take(f.with_suffix('.perf'))
    if evidence['deep'] and (B/'silhouette.json').is_file():
        take(B/'silhouette.json');description+=['','## Silhouette thăm dò · cùng 2.048 chỉ số, seed 89']
        for x in read(B/'silhouette.json')['observations']:
            description.append(f"- K={x['k']}: {x['sampled_silhouette']} (converged={x['converged']})")
    snapshot={str(f):digest(f) for f in [B/'snapshot/source.tar.gz', B/'snapshot/history.bundle',B/'snapshot/status',
              *sorted((B/'snapshot').glob('build-*/kmeans'))]}
    sums=[]
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        def add(n,data):
            z.writestr(n,data);sums.append(hashlib.sha256(data).hexdigest()+'  '+n)
        add('CHECKPOINT.md', ('\n'.join(description)+'\n').encode());add('source-hashes.json',json.dumps(snapshot,indent=2).encode())
        for name,f in sorted(items.items()):add(name,f.read_bytes())
        z.writestr('SHA256SUMS','\n'.join(sums)+'\n')
    with zipfile.ZipFile(archive) as z:
        for line in z.read('SHA256SUMS').decode().splitlines():
            h,n=line.split('  ',1);check(hashlib.sha256(z.read(n)).hexdigest()==h,n)
        check(sum(n.endswith('.stdout') for n in z.namelist())==evidence['intervals'],'incorrect archive coverage')
    print(archive,digest(archive))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--deep',action='store_true')
    parser.add_argument('--zip',type=Path)
    args=parser.parse_args();verify(args.out,args.deep)
    if args.zip:emit_review(args.out,args.zip)
