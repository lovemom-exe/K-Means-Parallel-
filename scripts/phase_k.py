"""Phase K single-host controlled trials. Run through systemd as project owner."""
import argparse, csv, fcntl, hashlib, json, math, os, platform, random, signal
import statistics as st
import subprocess as sp
import time, uuid
from pathlib import Path
from functools import lru_cache
import numpy as np
from convert_storage import convert
from rocky_tournament import snapshot

B=Path('build-k89')
SIFT=Path('data/kmeans/public/sift-10m/points.u8bin')
P=(1,2,4,8,16)
METHODS=('hybrid','cache_aware','local','simd','atomic')
DS={'syn100':(100000,32,'km-medium'),'syn1m':(1000000,32,'km-large'),
    's100':(100000,128,None),'s1m':(1000000,128,None),'s5m':(5000000,128,None),'s10m':(10000000,128,None)}
CONTROLS=['base','nosimd','unfused','fresh','unaligned','serialmerge','notile','generic',
          'tile32','tile64','tile256','tile512','tile1024']


def require(value,msg):
    if not value: raise ValueError(msg)


def verdict(converged,iterations,limit,fixed):
    require(0<iterations<=limit,'invalid iterations')
    if fixed:
        require(iterations==limit,'short fixed run');return 'FIXED'
    if converged:return 'CONVERGED'
    require(iterations==limit,'early exit without convergence');return 'CAP'


def mask(p,binding):
    if binding=='paired':
        require(p==8,'paired needs 8');return [0,1,2,3,8,9,10,11]
    if binding=='siblings':
        require(p==8,'siblings needs 8');return list(range(8,16))
    return list(range(p))


def case(ds,method='hybrid',p=8,steps=0,**opts):
    n,d,_=DS[ds]
    return dict(ds=ds,n=n,d=d,method=method,p=p,fixed=bool(steps),limit=steps or 600,
                k=opts.get('k',8),binding=opts.get('binding','physical'),build=opts.get('build','native'),
                dtype=opts.get('dtype','u8' if ds.startswith('s') and not ds.startswith('syn') else 'f64'),
                layout=opts.get('layout','aos'),backend=opts.get('backend','header' if DS[ds][2] is None else 'f64le'),
                schedule=opts.get('schedule','static'))


def matrix(group):
    if group=='full':
        for ds in ('syn100','s100','syn1m','s1m'):yield case(ds)
    elif group=='compare':
        for ds in ('syn100','s100'):
            for m in METHODS[1:]:yield case(ds,m)
    elif group=='million':
        for m in ('cache_aware','local','simd','atomic'):yield case('syn1m',m)
        for m in ('cache_aware','local','simd','atomic'):yield case('s1m',m)
    elif group in ('five','ten'):yield case('s5m' if group=='five' else 's10m')
    elif group=='scale':
        for p in (8,16,4,2,1):
            for m in ('hybrid','local','cache_aware'):yield case('s10m',m,p,1)
    elif group=='affinity':
        for p,bind in [(8,'physical'),(16,'physical'),(8,'siblings'),(8,'paired'),(16,'spread'),(16,'free'),(8,'free')]:
            yield case('s100',p=p,steps=2,binding=bind)
    elif group in ('ablate','profile'):
        for tag in CONTROLS:yield case('s100',steps=4,build=tag)
    elif group=='storage':
        for dt in ('u8','u16','f16','f32','f64'):yield case('s10m',steps=1,dtype=dt,backend='mmap')
    elif group=='layout':
        for ds in ('s100','s1m'):
            for layout in ('aos','soa','aosoa'):
                for backend in ('mmap','memory','stream'):yield case(ds,steps=1,layout=layout,backend=backend)
    elif group=='kgrid':
        for k in (4,8,16,32,64):
            for m in ('hybrid','atomic','cache_aware'):yield case('s100',m,steps=2,k=k)
    elif group=='kconv':
        for k in (4,16,32,64):yield case('s100',k=k)
    elif group=='smoke':yield case('syn100',steps=2)
    else:raise ValueError(group)


def load(p):return json.loads(p.read_text())


@lru_cache(maxsize=None)
def sha(f):
    with Path(f).open('rb') as r:return hashlib.file_digest(r,'sha256').hexdigest()


def save(p,obj):
    tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(obj,allow_nan=False)+'\n');tmp.replace(p)


def immutable(p,obj):
    if p.exists():require(obj==load(p),f'resume identity mismatch {p}')
    else:save(p,obj)


def source(c):
    n,d,name=DS[c['ds']]; k=c['k'];folder=B/'inputs';folder.mkdir(exist_ok=True)
    f=Path(f'data/kmeans/generated/{name}/points.f64le') if name else SIFT
    meta=load(f.parent/'manifest.json')
    require(sha(f)==(meta['inputs']['points']['sha256'] if name else meta['sha256']),'source checksum')
    first=np.memmap(f,mode='r',dtype='<f8' if name else 'u1',offset=0 if name else 8,shape=(k,d))
    cc=folder/f"{name or 'sift'}-k{k}.f64le"
    if not cc.exists():cc.write_bytes(first.astype('<f8').tobytes())
    require(cc.read_bytes()==first.astype('<f8').tobytes(),'fixed initialization')
    fmt='f64le' if name else 'u8bin';raw_hash=None
    if c['backend'] not in ('header','f64le'):
        fmt='raw';f=folder/f"{c['ds']}-{c['dtype']}-{c['layout']}.raw";record=f.with_suffix('.conversion.json')
        if not f.exists():
            start=time.monotonic();info=convert(SIFT,f,n,c['dtype'],c['layout'])
            save(record,dict(seconds_including_validation=time.monotonic()-start,**info))
        info=load(record);require(info['source_sha256']==sha(SIFT) and sha(f)==info['sha256'],'corrupt representation')
        raw_hash=info['logical_u8_sha256'];immutable(folder/f"{c['ds']}-logical.json",dict(hash=raw_hash))
    return dict(input=str(f),centers=str(cc),fmt=fmt,sha=sha(f),init_sha=sha(cc),logical=raw_hash)


def binary(tag):
    if tag=='native':
        b=B/'snapshot/build-native/kmeans';require(sha(b)==sha(B/'frozen/build-native/kmeans')==sha('build-native/kmeans'),'native gate')
    else:
        b=B/'controls'/tag/'kmeans';require(sha(b)==(b.parent/'PASS').read_text().split()[0],'control gate')
    return str(b)


def trial(group,c,src,i,dest,job):
    path=dest/f'{job}-{i}'; bind=c['binding'];p=c['p'];cpus=mask(p,bind);aff=','.join(map(str,cpus))
    env=dict(os.environ,OMP_DYNAMIC='FALSE',OMP_NUM_THREADS=str(p),OMP_SCHEDULE=c['schedule'],OMP_PLACES='threads',
             OMP_PROC_BIND='FALSE' if bind=='free' else 'spread' if bind=='spread' else 'close',LC_ALL='C')
    b=binary(c['build']);cmd=['taskset','-c',aff,b,'--variant',c['method'],'--threads',p,'--k',c['k'],'--n',c['n'],
        '--d',c['d'],'--init','random','--seed',89,'--input',src['input'],'--format',src['fmt'],'--centers-format','f64le',
        '--initial-centers',src['centers'],'--max-iter',c['limit'],'--fixed-iterations','yes' if c['fixed'] else 'no','--tol','0.0001']
    if src['fmt']=='raw':cmd+=['--layout',c['layout'],'--storage-dtype',c['dtype'],'--backend',c['backend']]
    if group=='profile':cmd=['perf','stat','-x',';','-o',str(path.with_suffix('.perf')),'-e','cycles:u,instructions:u,cache-misses:u,branch-misses:u,page-faults','--']+cmd
    cmd=list(map(str,cmd));info=dict(job=job,case=c,source=src,index=i,warmup=i==0,binary=sha(b),cmd=cmd,before=snapshot(),
          omp={k:v for k,v in env.items() if k.startswith('OMP_')},limit_seconds=2400)
    require(info['before']['available']>4*2**30,'insufficient free RAM')
    with path.with_suffix('.stdout').open('xb') as out,path.with_suffix('.stderr').open('xb') as err:
        proc=sp.Popen(cmd,stdout=out,stderr=err,env=env,start_new_session=True);start=time.monotonic();info['pid']=proc.pid
        info['affinity_observed']=[]
        while True:
            pid,status,ru=os.wait4(proc.pid,os.WNOHANG)
            if pid:break
            elapsed=time.monotonic()-start
            if elapsed>info['limit_seconds']:
                os.killpg(proc.pid,signal.SIGKILL);_,status,ru=os.wait4(proc.pid,0);info['timeout']=True;break
            if elapsed>.01 and not info['affinity_observed'] and group!='profile':
                try:
                    tasks=list(Path(f'/proc/{proc.pid}/task').iterdir())
                    if len(tasks)>=p:info['affinity_observed']=[sorted(os.sched_getaffinity(int(t.name))) for t in tasks]
                except (ProcessLookupError,FileNotFoundError):pass
            time.sleep(.005 if elapsed<.2 else .1)
        proc.returncode=os.waitstatus_to_exitcode(status)
        info.update(rc=proc.returncode,minflt=ru.ru_minflt,majflt=ru.ru_majflt,peak_kib=ru.ru_maxrss,after=snapshot())
    save(path.with_suffix('.json'),info);require(proc.returncode==0,f'bad exit {path}')
    y=load(path.with_suffix('.stdout')); require(y['status']=='OK' and y['variant']==c['method'] and y['threads_actual']==p and
        y['threads_requested']==p and y['N']==c['n'] and y['D']==c['d'] and y['K']==c['k'] and y['tol']==.0001 and
        y['max_iter']==c['limit'] and y['fixed_iterations']==c['fixed'],'wrong output')
    v=verdict(y['converged'],y['iterations'],c['limit'],c['fixed']);trace=y['inertia_trace']
    require(len(trace)==y['iterations'] and all(math.isfinite(x) and x>=0 for x in trace+[y['inertia']]),'invalid trace')
    require(all(b<=a*(1+1e-8)+1e-8 for a,b in zip(trace,trace[1:]+[y['inertia']])),'nonmonotonic SSE')
    t=y['timing_ms'];require(t['total']>=t['compute']>0,'bad timing')
    info.update(result=y,outcome=v);save(path.with_suffix('.json'),info);return info


def stats(a):
    q=st.quantiles(a,n=4,method='inclusive');return dict(median=st.median(a),min=min(a),max=max(a),iqr=q[2]-q[0])


def run(group,job,stop):
    folder=B/group;folder.mkdir(exist_ok=True);cases=list(matrix(group)); binaries={c['build']:sha(binary(c['build'])) for c in cases}
    immutable(folder/'plan.json',dict(cases=cases,binary=binaries,runner=sha(__file__),compiler=sp.check_output(['g++','--version'],text=True).splitlines()[0],
        host=platform.node(),git=sp.check_output(['git','rev-parse','HEAD'],text=True).strip(),sift=sha(SIFT),environment='minhon; cgroup swap max=0'))
    n=10 if group=='affinity' else 5
    # Interleave replicates in seeded blocks, except conversions with a large disk footprint.
    records={}; order=[]
    if group in ('storage','layout'):
        order=[(i,j) for i in range(len(cases)) for j in range(n+1)]
    else:
        for j in range(n+1):
            block=list(range(len(cases))); random.Random(89000+j).shuffle(block);order.extend((i,j) for i in block)
    todo=0
    for i,j in order:
        c=cases[i]; d=folder/f'{i:03d}';d.mkdir(exist_ok=True)
        if i not in records:records[i]=source(c)
        src=records[i];immutable(d/'source.json',src)
        marker=d/f'ok-{j}.json'
        if marker.exists():
            ref=load(marker);file=d/ref['file'];require(sha(file)==ref['sha'] and load(file)['case']==c,'resume mismatch')
        else:
            save(folder/'progress.json',dict(job=job,case=c,i=i,j=j,total=len(cases),done=len(list(folder.glob('*/done.json')))))
            row=trial(group,c,src,j,d,job);file=d/f'{job}-{j}.json';save(marker,dict(file=file.name,sha=sha(file)));todo+=1
            print(group,i,j,c['ds'],c['method'],row['outcome'],row['result']['iterations'],row['result']['timing_ms']['compute'],flush=True)
        if j==n and not (d/'done.json').exists():
            rr=[load(d/load(d/f'ok-{a}.json')['file']) for a in range(1,n+1)]
            require(len(rr)>=5 and all(not x['warmup'] and x['rc']==0 for x in rr),'incomplete')
            sse=[x['result']['inertia'] for x in rr]; require(math.isclose(max(sse),min(sse),rel_tol=1e-7),'unstable SSE')
            summary=dict(case=c,n=n,source=src,outcomes=[x['outcome'] for x in rr],iterations=[x['result']['iterations'] for x in rr],
                inertia=st.median(sse),peak_kib=max(x['peak_kib'] for x in rr),minflt=st.median(x['minflt'] for x in rr),
                majflt=st.median(x['majflt'] for x in rr),official_seq_speedup='PENDING',official_seq_efficiency='PENDING')
            for key in ('compute','total','load','iteration_wall','final_assignment'):
                summary[key]=stats([x['result']['timing_ms'][key] for x in rr])
            save(d/'done.json',summary)
        if stop and todo>=stop:return
    save(folder/'progress.json',dict(job=job,done=len(list(folder.glob('*/done.json'))),total=len(cases)))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('groups',nargs='+');parser.add_argument('--stop',type=int);a=parser.parse_args()
    cg=Path('/proc/self/cgroup').read_text().strip().split('::/')[-1];ctrl=Path('/sys/fs/cgroup')/cg
    require(cg.startswith('system.slice/k89-k-') and os.getuid()!=0,'not independent')
    require(int((ctrl/'memory.max').read_text())<=20*2**30 and (ctrl/'memory.swap.max').read_text().strip()=='0','limits')
    lock=Path('build-rocky/tournament.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX)
    job=uuid.uuid4().hex[:12];file=B/f'job-{job}.json';meta=dict(job=job,pid=os.getpid(),groups=a.groups,cgroup=cg,started=time.time(),rc=None)
    print('job',job,flush=True);save(file,meta)
    def cancel(sig,frame):raise SystemExit(128+sig)
    signal.signal(signal.SIGTERM,cancel);rc=1
    try:
        for group in a.groups:run(group,job,a.stop)
        rc=0
    except SystemExit as e:rc=e.code;raise
    finally:
        meta.update(ended=time.time(),rc=rc);save(file,meta)
