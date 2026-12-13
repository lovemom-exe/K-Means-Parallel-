"""Group 89 Rocky CPU tournament. One process group per sample; no worker pool."""
import argparse
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import random
import signal
import statistics as st
import subprocess as sp
import time
import uuid

import numpy as np
import psutil
from convert_storage import convert
from data_io import digest, identifier
from experiment_io import VARIANTS, canonical_id, validate

ROOT=Path('build-rocky')
SIFT=Path('data/kmeans/public/sift-10m/points.u8bin')
P=(1,2,4,8,16)
METHODS=VARIANTS['kmeans'][1:]
BUILDS=('final','scalar','avx2','avx512','native','no-simd')


def stats(values):
    if len(values)<5 or not all(math.isfinite(v) and v>0 for v in values):
        raise ValueError('need at least five valid samples')
    a,b,c=st.quantiles(values,n=4,method='inclusive')
    return dict(min=min(values),median=b,max=max(values),iqr=c-a)


def case(group,ds,method,p,**kw):
    spec=dict(round=group,dataset=ds,variant=method,threads=p,k=8,mode='fixed',
              study='official',steps=2,schedule='static',affinity='compact',build='native',
              dtype='u8' if ds.startswith('sift') else 'f64',layout='aos',
              backend='mmap' if ds.startswith('sift') else 'memory')
    return {**spec,**kw}


def pair_id(c):
    return canonical_id({k:v for k,v in c.items() if k!='threads'})


def plan():
    # Multiple workloads before narrowing the scaling / ablation slices.
    rng=random.Random(89)
    for ds in ('km-small','km-medium','sift-100k'):
        variants=list(METHODS); rng.shuffle(variants)
        for v in variants:
            yield case('r1',ds,v,4,study='pilot')
        for v in variants:
            yield case('r1',ds,v,4)
    for ds,k in [('km-d2',4),('km-d8',16),('km-imbalanced',32),('km-overlapping',64),('km-d128',8)]:
        for v in ('cache_aware','hybrid'):
            yield case('shape',ds,v,8,k=k,study='pilot')
    for v in METHODS:
        yield case('r2','km-large',v,8,study='pilot')
    for p in P:
        for v in ('cache_aware','persistent','hybrid'):
            yield case('r2','km-large',v,p)
    for ds in ('sift-5m','sift-10m'):
        for v in ('cache_aware','hybrid'):
            yield case('r3',ds,v,8,study='pilot',steps=1)
    for dt in ('u8','u16','f16','f32','f64'):
        for layout in ('aos','soa','aosoa'):
            for backend in ('memory','mmap','stream'):
                yield case('r4','sift-10k','hybrid',4,dtype=dt,layout=layout,backend=backend)
    for ds in ('km-medium','sift-100k'):
        for build in BUILDS:
            yield case('r5',ds,'hybrid',8,build=build)
    for sched,affinity in [('static','compact'),('static,4','compact'),('dynamic,4','compact'),
                           ('dynamic,32','compact'),('guided,4','compact'),('static','spread')]:
        yield case('binding','sift-100k','hybrid',4,schedule=sched,affinity=affinity)
    for p in P:
        for v in ('hybrid','local'):
            yield case('r6','sift-100k',v,p)
    for v in METHODS:
        yield case('convergence','km-small',v,4,mode='converge',steps=300)
    for v in ('hybrid','cache_aware'):
        yield case('large','sift-10m',v,8,steps=1)


def atomic(path,value):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(value,indent=1,allow_nan=False)+'\n')
    tmp.replace(path)


def snapshot():
    mem=psutil.virtual_memory(); sw=psutil.swap_memory()
    sensors=psutil.sensors_temperatures().get('coretemp',[])
    freq=psutil.cpu_freq()
    return dict(ts=time.time(),available=mem.available,swap_used=sw.used,
                swap_in=sw.sin,swap_out=sw.sout,mhz=freq.current if freq else None,
                cpu_c=max((x.current for x in sensors),default=None),load=os.getloadavg())


def inputs(folder,c,sift_hash):
    name=c['dataset']; k=c['k']; raw=c['round']=='r4'
    if name.startswith('sift'):
        n={'sift-10k':10000,'sift-100k':100000,'sift-5m':5000000,'sift-10m':10000000}[name]
        d=128; data=SIFT; fmt='u8bin'; checksum=sift_hash
        values=np.memmap(data,dtype='u1',mode='r',offset=8,shape=(k,d))
        if raw:
            fmt='raw'; data=folder/f"{name}-{c['dtype']}-{c['layout']}.raw"
            if not data.exists(): convert(SIFT,data,n,c['dtype'],c['layout'])
            info=json.loads(data.with_suffix('.raw.json').read_text())
            checksum=digest(data)
            if info['sha256']!=checksum or info['source_sha256']!=sift_hash:
                raise ValueError('invalid storage provenance')
    else:
        data=Path('data/kmeans/generated')/name/'points.f64le'; fmt='f64le'
        meta=json.loads((data.parent/'manifest.json').read_text()); n=meta['N']; d=meta['D']
        checksum=digest(data)
        if checksum!=meta['inputs']['points']['sha256']:
            raise ValueError('synthetic checksum mismatch')
        values=np.memmap(data,dtype='<f8',mode='r',shape=(k,d))
    centers=folder/f'{name}-k{k}.f64le'
    content=values.astype('<f8').tobytes()
    if not centers.exists(): centers.write_bytes(content)
    if centers.read_bytes()!=content: raise ValueError('fixed centers changed')
    return dict(N=n,D=d,data=str(data),sha256=checksum,fmt=fmt,centers=str(centers),centers_sha=digest(centers))


def gated_builds():
    result={}
    for b in BUILDS:
        gate=ROOT/'checkpoints'/f'{b}.gate'
        sp.run(['sha256sum','--check','--quiet',str(gate)],check=True)
        binary=Path('build-'+b)/'kmeans'
        commands=json.loads((binary.parent/'compile_commands.json').read_text())
        result[b]=dict(binary=str(binary),sha256=digest(binary),
            flags=next(x['command'] for x in commands if x['file'].endswith('/hybrid.cpp')))
    return result


def sample(c,src,binary,limit,log):
    t=c['threads']; cpus=list(range(t)) if c['affinity']=='compact' else [0,2,4,6]
    fixed=c['mode']=='fixed'; d=src['D']; n=src['N']; k=c['k']
    spec=dict(variant=c['variant'],N=n,D=d,K=k,threads=t,init='random',init_seed=89,
              max_iter=c['steps'],fixed_iterations=fixed,tol=0 if fixed else 1e-4)
    cmd=['taskset','-c',','.join(map(str,cpus)),binary,'--variant',c['variant'],'--input',src['data'],
         '--format',src['fmt'],'--n',n,'--d',d,'--k',k,'--threads',t,'--init','random','--seed',89,
         '--initial-centers',src['centers'],'--centers-format','f64le','--tol',spec['tol'],
         '--max-iter',c['steps'],'--fixed-iterations','yes' if fixed else 'no']
    if src['fmt']=='raw': cmd+=['--storage-dtype',c['dtype'],'--layout',c['layout'],'--backend',c['backend']]
    bind='FALSE' if c['variant']=='std_thread' else 'close'
    env=dict(os.environ,OMP_SCHEDULE=c['schedule'],OMP_DYNAMIC='FALSE',OMP_PROC_BIND=bind,OMP_PLACES='threads')
    row=dict(command=list(map(str,cmd)),mask=cpus,bind=bind,before=snapshot(),status='FAIL')
    if row['before']['available']<3*2**30: raise RuntimeError('low available memory')
    # wait4 gives this child's RSS, not the maximum of previous trials.
    with log.with_suffix('.stdout').open('xb') as out, log.with_suffix('.stderr').open('xb') as err:
        start=time.monotonic(); proc=sp.Popen(row['command'],stdout=out,stderr=err,env=env)
        row['pid']=proc.pid
        while True:
            pid,status,ru=os.wait4(proc.pid,os.WNOHANG)
            if pid: break
            if time.monotonic()-start>limit:
                proc.kill(); _,status,ru=os.wait4(proc.pid,0); row['status']='TIMEOUT'; break
            time.sleep(.005)
        proc.returncode=os.waitstatus_to_exitcode(status)
        row.update(rc=proc.returncode,rss_kib=ru.ru_maxrss,after=snapshot())
    if row['rc']==0:
        try:
            payload=json.loads(log.with_suffix('.stdout').read_text()); validate(payload,spec,'kmeans')
            if fixed and payload['iterations']!=c['steps']: raise ValueError('iteration count mismatch')
            if not fixed and not payload['converged']: raise ValueError('not converged')
            row.update(status='OK',result=payload)
        except (ValueError,KeyError,TypeError) as exc: row['reason']=str(exc)
    return row


def run(name,stop_after):
    folder=ROOT/name; folder.mkdir(exist_ok=True)
    job=uuid.uuid4().hex[:12]; cg=Path('/proc/self/cgroup').read_text().strip()
    if os.getuid()==0 or 'hermes-gateway' in cg or '/system.slice/k89-' not in cg:
        raise RuntimeError('use the independent owner service')
    cgroup=Path('/sys/fs/cgroup')/cg.split('::/')[-1]
    if (cgroup/'memory.swap.max').read_text().strip()!='0' or int((cgroup/'memory.max').read_text())>20*2**30:
        raise RuntimeError('invalid cgroup budget')
    lock=(ROOT/'tournament.lock').open('a'); fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    builds=gated_builds(); cases=list(plan()); sift_hash=digest(SIFT)
    if sift_hash!=json.loads((SIFT.parent/'manifest.json').read_text())['sha256']:
        raise ValueError('SIFT10M checksum mismatch')
    meta=dict(host=platform.node(),system=platform.platform(),compiler=sp.check_output(['g++','--version'],text=True).splitlines()[0],
              sha=sp.check_output(['git','--no-optional-locks','rev-parse','HEAD'],text=True).strip(),
              dirty=True,runner_sha=digest(Path(__file__)),builds=builds,sift_hash=sift_hash,plan=cases)
    manifest=folder/'manifest.json'
    if manifest.exists() and json.loads(manifest.read_text())!=meta: raise ValueError('resume mismatch; use fresh run id')
    atomic(manifest,meta)
    jobfile=folder/f'job-{job}.json'
    info=dict(id=job,cgroup=cg,pid=os.getpid(),start=time.time(),rc=None,timeout_s=120)
    atomic(jobfile,info)
    def abort(sig,frame): raise SystemExit(128+sig)
    signal.signal(signal.SIGTERM,abort)
    valid={}; failed=0; completed=0; rc=1
    try:
        for idx,c in enumerate(cases):
            path=folder/f'{idx:03d}-{c["round"]}'; path.mkdir(exist_ok=True)
            spec=inputs(folder,c,sift_hash); finish=path/'done.json'
            key=(c['dataset'],c['mode'],c['steps'],c['k'],spec['centers_sha'])
            if finish.exists():
                doc=json.loads(finish.read_text())
                if doc['case']!=c or doc['input']!=spec: raise ValueError('resume inputs changed')
                valid.setdefault(key,doc['inertia']);completed+=1;continue
            atomic(folder/'progress.json',dict(job=job,index=idx,case=c,total=len(cases),done=completed,failed=failed))
            records=[]; count=5 if c['study']=='official' else 2
            for i in range(count+1):
                log=path/f'{job}-{i}'
                row=sample(c,spec,builds[c['build']]['binary'],120,log)
                row.update(warmup=i==0,job_id=job,index=i,case=c,input=spec)
                if row['status']=='OK':
                    sse=row['result']['inertia']; ref=valid.setdefault(key,sse)
                    if not math.isclose(sse,ref,rel_tol=1e-8,abs_tol=1e-9):
                        row.update(status='MISMATCH',expected_sse=ref)
                atomic(log.with_suffix('.json'),row)
                if row['status']!='OK':
                    print('FAILED',idx,i,row['status'],row.get('reason',''),flush=True); failed+=1;break
                if i: records.append(row)
            if len(records)!=count: continue
            metrics={}
            for scope in ('compute','total','load','iteration_wall','final_assignment'):
                samples=[x['result']['timing_ms'][scope] for x in records]
                metrics[scope]=stats(samples) if count>=5 else dict(pilot_median=st.median(samples))
            result=dict(case=c,input=spec,job=job,n=count,metrics=metrics,inertia=sse,
                        peak_kib=max(x['rss_kib'] for x in records),iterations=records[-1]['result']['iterations'],
                        official_sequential_speedup=None)
            atomic(finish,result); completed+=1
            print(idx,c['round'],c['dataset'],c['variant'],c['threads'],metrics['compute'],flush=True)
            if stop_after and completed>=stop_after:break
        atomic(folder/'progress.json',dict(job=job,total=len(cases),done=completed,failed=failed))
        rc=2 if failed else 0
    except SystemExit as exc:
        rc=exc.code;raise
    finally:
        info.update(end=time.time(),rc=rc,completed=completed,failed=failed);atomic(jobfile,info)
    return rc


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run_id',type=identifier)
    parser.add_argument('--stop-after',type=int)
    args=parser.parse_args();raise SystemExit(run(args.run_id,args.stop_after))
