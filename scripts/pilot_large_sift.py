"""One guarded large SIFT pilot per process, with Linux child peak RSS. Never official data."""
import argparse
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import resource
import subprocess
import time
import sys
import traceback
from data_io import ROOT,digest,load_json,write_json


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--n',type=int,choices=[100000,1000000,5000000,10000000],required=True)
    parser.add_argument('--variant',choices=['local','blocked','simd','persistent','std_thread'],required=True)
    parser.add_argument('--threads',type=int,default=4)
    parser.add_argument('--timeout',type=float,default=180)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.output.exists(): raise ValueError('output exists; use a fresh pilot ID')
    if args.threads<1 or args.threads>len(os.sched_getaffinity(0)) or args.timeout<=0:
        raise ValueError('invalid threads/timeout for affinity')
    base=ROOT/'data/kmeans/public/sift-10m'
    source=base/'points.u8bin'
    manifest=load_json(base/'manifest.json')
    if source.stat().st_size!=1280000008 or digest(source)!=manifest['sha256']:
        raise ValueError('SIFT size/checksum mismatch')
    binary=ROOT/'build-final/kmeans'
    centers=ROOT/'build/sift-screening/centers.f64le'
    cmd=[str(binary),'--input',str(source),'--format','u8bin','--n',str(args.n),'--d','128','--k','8',
         '--variant',args.variant,'--threads',str(args.threads),'--init','random','--seed','123',
         '--max-iter','1','--fixed-iterations','yes','--tol','0',
         '--initial-centers',str(centers),'--centers-format','f64le']
    record=dict(schema_version=1,study_mode='pilot_single_large_fixed_iteration',
                timestamp=datetime.now(timezone.utc).isoformat(),N=args.n,D=128,K=8,variant=args.variant,
                threads=args.threads,affinity=sorted(os.sched_getaffinity(0)),timeout_s=args.timeout,
                cache_state='uncontrolled; full checksum scan before run; not cold-cache',
                dataset_sha256=manifest['sha256'],initial_centers_sha256=digest(centers),binary_sha256=digest(binary),
                environment={key:os.getenv(key) for key in ['OMP_DYNAMIC','OMP_SCHEDULE','OMP_PROC_BIND','OMP_PLACES']},
                status='ERROR',output=None)
    if resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss:
        raise RuntimeError('pilot must run in a fresh fork with empty child usage counters')
    start=time.monotonic()
    try:
        p=subprocess.run(cmd,capture_output=True,text=True,timeout=args.timeout,
                         env={**os.environ,'OMP_DYNAMIC':'FALSE'})
        record.update(exit_code=p.returncode,stderr=p.stderr,stdout=p.stdout)
        if p.returncode==0:
            payload=json.loads(p.stdout)
            if payload['status']!='OK' or payload['threads_actual']!=args.threads or payload['iterations']!=1:
                raise ValueError('pilot output contract mismatch')
            record.update(status='OK',output=payload,throughput_points_per_second=args.n/(payload['timing_ms']['compute']/1000),official_sequential_speedup=None)
    except subprocess.TimeoutExpired:
        record.update(status='TIMEOUT',exit_code=None)
    record['external_wall_ms']=(time.monotonic()-start)*1000
    # This Python process launches exactly one child; ru_maxrss is not cumulative across pilots.
    record['peak_rss_bytes']=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss*1024
    args.output.parent.mkdir(parents=True,exist_ok=True)
    write_json(args.output,record)
    print(json.dumps({key:record[key] for key in ['status','N','variant','peak_rss_bytes','external_wall_ms']}))
    return 0 if record['status']=='OK' else 1


if __name__=='__main__':
    # Shell exec can preserve prior child-usage counters. Fork resets them before measurement.
    worker=os.fork()
    if worker==0:
        try: code=main()
        except BaseException:
            traceback.print_exc();code=2
        sys.stdout.flush();sys.stderr.flush();os._exit(code)
    _,status=os.waitpid(worker,0)
    raise SystemExit(os.waitstatus_to_exitcode(status))
