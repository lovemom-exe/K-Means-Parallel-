"""Sensitivity repeat: all P8 cells, since one sample overlapped figure rendering."""
import os, fcntl, time, uuid, signal
from pathlib import Path
import phase_k as k
from phase_k import matrix as original


def repeat(name):
    if name!='sensitivity':raise ValueError(name)
    return [c for c in original('scale') if c['p']==8]


if __name__=='__main__':
    cg=Path('/proc/self/cgroup').read_text().strip().split('::/')[-1];ctrl=Path('/sys/fs/cgroup')/cg
    k.require(cg.startswith('system.slice/k89-k-') and os.getuid()!=0,'independent job required')
    k.require(int((ctrl/'memory.max').read_text())<=20*2**30 and (ctrl/'memory.swap.max').read_text().strip()=='0','limits')
    lock=Path('build-rocky/tournament.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX)
    k.require(k.load(k.B/'scale/progress.json')['done']==15,'wait for complete scale')
    job=uuid.uuid4().hex[:12];path=k.B/f'job-{job}.json';meta=dict(job=job,pid=os.getpid(),cgroup=cg,groups=['sensitivity'],started=time.time(),rc=None)
    k.save(path,meta);print('job',job,flush=True);code=1
    try:
        k.matrix=repeat
        k.run('sensitivity',job,0);code=0
    finally:
        meta.update(ended=time.time(),rc=code);k.save(path,meta)
