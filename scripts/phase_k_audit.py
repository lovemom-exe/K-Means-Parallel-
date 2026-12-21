"""Replay archived A/B evidence without using the original report or runner modules."""
from pathlib import Path
from functools import lru_cache
import csv, hashlib, json, math, statistics, subprocess, tarfile, zipfile
import numpy as np

ROOT=Path('build-rocky')
SNAP=Path('build-k89/snapshot')


def need(ok,msg):
    if not ok: raise ValueError(str(msg))


def read(path):return json.loads(path.read_text())


@lru_cache(maxsize=None)
def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def check_raw(x,c,i):
    need(x['case']==c and x['rc']==0 and x['status']=='OK' and x['index']==i and x['warmup']==(i==0),'sample identity/exit')
    y=x['result']; t=y['timing_ms']; fixed=c['mode']=='fixed'
    need(y['status']=='OK' and y['variant']==c['variant'] and y['K']==c['k'] and y['max_iter']==c['steps'],'method')
    need(y['fixed_iterations']==fixed and y['tol']==(0 if fixed else .0001),'mode')
    need(y['threads_actual']==y['threads_requested']==c['threads'] and len(x['mask'])==c['threads'],'team')
    need(y['iterations']==len(y['inertia_trace']) and 0<y['iterations']<=c['steps'],'trace length')
    need(y['iterations']==c['steps'] if fixed else y['converged'],'termination')
    need(all(math.isfinite(z) and z>=0 for z in [*y['inertia_trace'],y['inertia']]),'invalid SSE')
    need(0<t['compute']<=t['total'] and t['total']+1e-6>=t['load']+t['compute'],'timing')
    need(x['before']['ts']<=x['after']['ts'] and x['rss_kib']>0,'system metadata')


def audit():
    index=[]; jobs=[]; ranges=[]; checks={}; allraw=[]; builds={}
    with tarfile.open(SNAP/'source.tar.gz') as tar:
        for x in tar:
            need(tar.extractfile(x).read()==(SNAP/'tree'/x.name).read_bytes(),x.name)
        checks['snapshot_files']=len(tar.getmembers())
    archive=ROOT/'K89-Rocky-review.zip'
    need(sha(archive)=='c81c2791352368943be23d76965b565e895294a80bcca73199c721615357c5d8','previous ZIP')
    with zipfile.ZipFile(archive) as z:
        for line in z.read('SHA256SUMS').decode().splitlines():
            h,n=line.split('  ',1);need(hashlib.sha256(z.read(n)).hexdigest()==h,n)
            if n.startswith('runs/'): need(sha(ROOT/n[5:])==h,n)
    sift=Path('data/kmeans/public/sift-10m/points.u8bin');sift_sha=sha(sift)
    need(sift_sha==read(sift.parent/'manifest.json')['sha256'],'SIFT')
    logical=np.memmap(sift,dtype='u1',offset=8,mode='r',shape=(10000000,128))
    for name in ('rocky89-a','rocky89-b'):
        d=ROOT/name; meta=read(d/'manifest.json'); prog=read(d/'progress.json');job=read(d/('job-'+prog['job']+'.json'))
        need(job['rc']==0 and job['failed']==0 and job['completed']==len(meta['plan']),'job completion');jobs.append(job)
        need(sha(SNAP/'tree/scripts/rocky_tournament.py')==meta['runner_sha'],'runner SHA')
        for tag,b in meta['builds'].items():
            binpath=Path(b['binary']); compile_path=binpath.parent/'compile_commands.json'
            need(b['sha256']==sha(binpath)==sha(SNAP/binpath)==sha(Path('build-k89/frozen')/binpath),tag)
            need(sha(compile_path)==sha(SNAP/compile_path) and b['flags'] in [x['command'] for x in read(compile_path)],'compiler flags')
            builds[tag]=b['sha256']
        with (d/'verified/official.csv').open() as stream:rows=list(csv.DictReader(stream))
        need(sorted(int(x['index']) for x in rows)==[i for i,c in enumerate(meta['plan']) if c['study']=='official'],'CSV coverage')
        for csvrow in rows:
            j=int(csvrow['index']);c=meta['plan'][j]; folder=d/f"{j:03d}-{c['round']}";doc=read(folder/'done.json');src=doc['input']
            need(doc['case']==c and all(str(v)==csvrow[k] for k,v in c.items()),(j,'case'))
            need(csvrow['job']==job['id']==doc['job'] and csvrow['n']=='5' and doc['n']==5,'repetitions')
            need(meta['sha']==csvrow['git_sha'] and csvrow['binary_sha']==builds[c['build']],'identity')
            data=Path(src['data']); centers=Path(src['centers']);k=c['k'];n=src['N'];dim=src['D']
            need(sha(data)==src['sha256']==csvrow['dataset_sha'] and sha(centers)==src['centers_sha']==csvrow['centers_sha'],'input')
            if c['dataset'].startswith('sift'):
                first=logical[:k].astype('<f8');need(dim==128 and n=={'sift-10k':10000,'sift-100k':100000,'sift-5m':5000000,'sift-10m':10000000}[c['dataset']],'SIFT prefix')
                if src['fmt']=='raw':
                    info=read(data.with_suffix('.raw.json'));need(info['source_sha256']==sift_sha and info['sha256']==sha(data),'converted hash')
                    arr=np.fromfile(data,dtype={'u8':'u1','u16':'<u2','f16':'<f2','f32':'<f4','f64':'<f8'}[c['dtype']])
                    a=arr.reshape(dim,n).T if c['layout']=='soa' else arr.reshape(-1,dim,32).transpose(0,2,1).reshape(-1,dim)[:n] if c['layout']=='aosoa' else arr.reshape(n,dim)
                    need(np.array_equal(a,logical[:n]),'logical readback')
            else:
                need(sha(data)==read(data.parent/'manifest.json')['inputs']['points']['sha256'],'synthetic hash')
                first=np.fromfile(data,dtype='<f8',count=k*dim)
            need(first.tobytes()==centers.read_bytes(),'centers')
            samples=[]; need(len(list(folder.glob('*.stdout')))==6,'unexpected retries')
            for i in range(6):
                f=folder/f"{job['id']}-{i}";x=read(f.with_suffix('.json'));check_raw(x,c,i);y=x['result']
                need(y==read(f.with_suffix('.stdout')) and x['input']==src and x['job_id']==job['id'],'stdout')
                need(y['N']==n and y['D']==dim and x['command'][3]==meta['builds'][c['build']]['binary'],'shape/binary')
                args=dict(zip(x['command'][4::2],x['command'][5::2]))
                need(args['--input']==str(data) and args['--initial-centers']==str(centers) and args['--variant']==c['variant'],'args')
                need(math.isclose(y['inertia'],doc['inertia'],rel_tol=1e-8),'SSE')
                ranges.append((x['before']['ts'],x['after']['ts']));allraw.append(x['rc'])
                if i:samples.append(x)
            for scope in ('compute','total','iteration_wall','load','final_assignment'):
                vals=sorted(x['result']['timing_ms'][scope] for x in samples)
                for key,value in zip(('min','median','max','iqr'),(vals[0],vals[2],vals[4],vals[3]-vals[1])):
                    need(math.isclose(value,doc['metrics'][scope][key],abs_tol=1e-10),('done',scope,key,j))
                    if scope not in ('compute','total'):continue
                    field=scope if key=='median' else ('' if scope=='compute' else 'total_')+key
                    need(math.isclose(float(csvrow[field+'_ms']),value,abs_tol=1e-10),('csv',field,j))
            need(float(csvrow['sse'])==samples[-1]['result']['inertia'] and int(csvrow['peak_kib'])==max(x['rss_kib'] for x in samples),'RSS/SSE')
            need(csvrow['official_sequential_speedup']=='PENDING','TV2');index.append(csvrow)
    need(len(index)==174 and len(allraw)==1044,'totals');ranges.sort();need(all(a[1]<=b[0] for a,b in zip(ranges,ranges[1:])),'overlap')
    report=(SNAP/'tree/docs/ROCKY_RESULTS.md').read_text();checked=0
    def pick(g,**args):return [x for x in index if x['round']==g and all(x[k]==v for k,v in args.items())]
    for line in report.splitlines():
        if not line.startswith('| '):continue
        fields=[s.strip() for s in line.strip('|').split('|')]
        if len(fields)==9 and fields[0].startswith(('km-','sift-')):
            ds,m,p,it=fields[:4];a=[x for x in index if (x['dataset'],x['variant'],x['threads'],x['iterations'])==(ds,m,p,it)]
            need(any([f'{float(x[k]):.3f}' for k in ('compute_ms','min_ms','max_ms','iqr_ms','total_ms')]==fields[4:] for x in a),line);checked+=1
        if len(fields)==4 and fields[0].isdigit():
            x,=pick('r2',variant='hybrid',threads=fields[0]);one,=pick('r2',variant='hybrid',threads='1');speed=float(one['compute_ms'])/float(x['compute_ms'])
            need(fields[1:]==[f"{float(x['compute_ms']):.3f}",f'{speed:.3f}×',f'{speed*100/int(fields[0]):.2f}%'],line);checked+=1
    need(checked==14,'table coverage')
    for g,ds,v,tag,key in [('r5','sift-100k','hybrid',b,'compute_ms') for b in ('native','no-simd','avx512')]+[('r5','km-medium','hybrid','avx512','compute_ms'),('portable','sift-100k','hybrid','portable','compute_ms'),('portable','sift-100k','hybrid','native','compute_ms')]:
        x,=pick(g,dataset=ds,variant=v,build=tag);need(f'{float(x[key]):.3f}'.replace('.',',') in report,tag)
    a,b=sorted(pick('large',dataset='sift-10m'),key=lambda x:float(x['compute_ms']));ratio=float(b['compute_ms'])/float(a['compute_ms'])
    need(f'{ratio:.3f}' in report and f'{100*(1-1/ratio):.2f}' in report and a['sse']==b['sse'] and a['sse'] in report,'10M')
    checks.update(official=len(index),nonwarmup=len(index)*5,raw=len(allraw),builds=builds,report_rows=checked,ratio10m=ratio,jobs=[x['id'] for x in jobs],sift=sift_sha)
    print(json.dumps(checks,indent=2))


if __name__=='__main__':audit()
