"""Export selected public evidence without usernames, home paths or host/process details."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import statistics

ROOT=Path(__file__).resolve().parents[1]
K=ROOT/'build-k89'
AB=ROOT/'build-rocky'


def read(f):return json.loads(f.read_text())


def sha(f):
    with f.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def check(ok,key):
    if not ok:raise ValueError(str(key))


def public_value(value):
    if isinstance(value,dict):
        return {k:public_value(v) for k,v in value.items()
                if k not in {'cpu_mask','affinity_observed','hostname','host','command','env','cwd'}}
    if isinstance(value,list):return [public_value(v) for v in value]
    if isinstance(value,str):
        if re.search(r'(?i)(?:/home/|/Users/|BEGIN (?:OPENSSH |RSA |EC )?PRIVATE KEY|github_pat_|gh[puso]_)',value):
            return '[REDACTED]'
    return value


def copy_centers(src,h,dest,k,d):
    check(src.is_file() and not src.is_symlink() and sha(src)==h and src.stat().st_size==8*k*d,src)
    name='centers/'+h+'.f64le';target=dest/name
    if not target.exists():shutil.copyfile(src,target)
    return name


def safe_csv(f,d):
    text=f.read_text();check(not re.search('/home/|/Users/|@|BEGIN PRIVATE',text),f)
    (d/f.name).write_text(text)


def export(dest,checkpoint):
    dest.mkdir(parents=True,exist_ok=False);(dest/'centers').mkdir()
    index=[]; raw=(dest/'raw.jsonl').open('x')
    def emit(group,cell,case,folder,files,center,center_sha,binary,input_sha):
        key=f'{group}/{cell}';rec=None;values=[]
        for i,f in enumerate(files):
            x=read(f);y=read(f.with_suffix('.stdout'))
            check(x['rc']==0 and x['warmup']==(i==0) and x['result']==y and y['status']=='OK' and x['index']==i,f)
            policy={k:y[k] for k in ('N','D','K','variant','threads_requested','init','seed','tol','max_iter','fixed_iterations')}
            if not rec:
                name=copy_centers(center,center_sha,dest,y['K'],y['D'])
                rec=dict(id=key,case=case,policy=policy,centers=name,centers_sha256=center_sha,
                         binary_sha256=binary,input_sha256=input_sha,center_policy='first K rows; f64le; seed is CLI metadata',
                         convergence='max Euclidean shift <= tol unless fixed; final reassignment',
                         sequential_speedup='PENDING',sequential_efficiency='PENDING')
            check(policy==rec['policy'],f)
            published=dict(id=key,sample=i,warmup=i==0,rc=x['rc'],stdout_sha256=sha(f.with_suffix('.stdout')),
                raw_json_sha256=sha(f),peak_kib=x.get('peak_kib',x.get('rss_kib')),minflt=x.get('minflt'),majflt=x.get('majflt'),
                result=public_value(y))
            if (f.with_suffix('.perf')).is_file():
                published['perf']=[line for line in f.with_suffix('.perf').read_text().splitlines() if re.match('^[0-9]+;',line)]
            raw.write(json.dumps(published,separators=(',',':'),allow_nan=False)+'\n')
            if i:values.append(y['timing_ms']['compute'])
        check(len(values)>=5 and rec is not None,key)
        rec.update(repetitions=len(values),compute_median_ms=statistics.median(values));index.append(rec)
    for name in ['rocky89-a','rocky89-b']:
        base=AB/name;summary=dest/name;summary.mkdir();meta=read(base/'manifest.json')
        safe_csv(base/'verified/official.csv',summary)
        if name=='rocky89-a':shutil.copyfile(base/'verified/comparison.png',summary/'comparison.png')
        for i,c in enumerate(meta['plan']):
            if c['study']!='official':continue
            f=base/f"{i:03d}-{c['round']}";done=read(f/'done.json');s=done['input']
            files=[f/f"{done['job']}-{j}.json" for j in range(done['n']+1)]
            emit(name,i,c,f,files,ROOT/s['centers'],s['centers_sha'],meta['builds'][c['build']]['sha256'],s['sha256'])
    ck=K/checkpoint;summary=dest/'phase-k';summary.mkdir()
    safe_csv(ck/'checked.csv',summary);safe_csv(ck/'traces.csv',summary)
    shutil.copyfile(K/'reports/phase-k.png',summary/'phase-k.png')
    if read(ck/'verified.json')['deep']:
        shutil.copyfile(K/'silhouette.json',summary/'silhouette.json')
    with (ck/'checked.csv').open() as stream:
        for row in csv.DictReader(stream):
            g=row['group'];i=int(row['cell']);folder=K/g/f'{i:03d}';doc=read(folder/'done.json');src=doc['source']
            files=[]
            for j in range(doc['n']+1):
                marker=read(folder/f'ok-{j}.json');f=folder/marker['file']
                check(f.parent==folder and sha(f)==marker['sha'] and read(f)['binary']==row['binary'],f);files.append(f)
            emit('phase-k/'+g,i,doc['case'],folder,files,ROOT/src['centers'],src['init_sha'],row['binary'],src['sha'])
    raw.close();(dest/'cases.json').write_text(json.dumps(index,indent=2)+'\n')
    # Preserve the exact pre-control hybrid source. The other compilation units must match.
    snap=K/'snapshot';files={};(dest/'snapshot').mkdir()
    for src in sorted((snap/'tree').rglob('*')):
        rel=src.relative_to(snap/'tree')
        if not src.is_file() or (rel.parts[0] not in ('src','include') and rel.name!='CMakeLists.txt'):continue
        if sha(src)!=sha(ROOT/rel):
            check(str(rel)=='src/kmeans/parallel/hybrid.cpp',rel)
            shutil.copyfile(src,dest/'snapshot/hybrid-before-controls.cpp')
        files[str(rel)]=sha(src)
    info=dict(base=read(AB/'rocky89-a/manifest.json')['sha'],dirty=True,source_archive=sha(snap/'source.tar.gz'),
              inputs=files,builds={},controls={},hardware='Intel Core i9-11900H, 8C/16T, 30 GiB RAM, CPU only, Rocky Linux',
              compiler=read(K/'full/plan.json')['compiler'],checkpoint=checkpoint)
    for b in sorted(snap.glob('build-*')):
        flags=next(s.split('=',1)[1] for s in (b/'CMakeCache.txt').read_text().splitlines() if s.startswith('CMAKE_CXX_FLAGS_RELEASE:'))
        info['builds'][b.name]=dict(binary=sha(b/'kmeans'),flags=flags)
    for f in sorted((K/'controls').glob('*/recipe.json')):
        r=read(f);info['controls'][f.parent.name]=dict(diff=r['diff'],source=r['source'],binary=sha(f.parent/'kmeans'))
    (dest/'snapshot/provenance.json').write_text(json.dumps(info,indent=2)+'\n')
    (dest/'SHA256SUMS').write_text(''.join(f'{sha(f)}  {f.relative_to(dest)}\n' for f in sorted(dest.rglob('*')) if f.is_file()))


def verify(dest):
    for line in (dest/'SHA256SUMS').read_text().splitlines():
        h,n=line.split('  ',1);f=dest/n
        check(f.resolve().is_relative_to(dest.resolve()) and not f.is_symlink() and sha(f)==h,n)
    cases=read(dest/'cases.json');check(cases and (dest/'raw.jsonl').stat().st_size>0,'empty evidence')
    by_id={x['id']:x for x in cases};check(len(by_id)==len(cases),'duplicate case')
    obs={k:[] for k in by_id};counts={'A/B':0,'K':0}
    with (dest/'raw.jsonl').open() as raw:
        for line in raw:
            x=json.loads(line);a=obs[x['id']];r=x['result'];case=by_id[x['id']]
            check(x['rc']==0 and x['sample']==len(a) and x['warmup']==(not a),x['id'])
            check(all(r[k]==v for k,v in case['policy'].items()) and r['threads_actual']==r['threads_requested'],x['id'])
            check(len(r['inertia_trace'])==r['iterations'] and math.isfinite(r['inertia']),x['id'])
            a.append(r['timing_ms']['compute'])
    for c in cases:
        a=obs[c['id']][1:];p=c['policy'];center=dest/c['centers']
        check(c['centers']=='centers/'+c['centers_sha256']+'.f64le' and sha(center)==c['centers_sha256'] and center.stat().st_size==8*p['D']*p['K'],center)
        check(len(a)==c['repetitions']>=5 and statistics.median(a)==c['compute_median_ms'],c['id'])
        counts['K' if c['id'].startswith('phase-k/') else 'A/B']+=1
    counts.update(centers=len({c['centers'] for c in cases}),samples=sum(len(a)-1 for a in obs.values()))
    check(counts['A/B']>0 and counts['K']>0 and counts['centers']>0 and counts['samples']>0,'incomplete evidence')
    return counts


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'results/kmeans/verified')
    parser.add_argument('--export',choices=['checkpoint-03','checkpoint-04'])
    args=parser.parse_args()
    if args.export:export(args.output,args.export)
    print(verify(args.output))
