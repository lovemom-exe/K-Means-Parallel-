"""Inspect Linux worker CPU masks outside any measured trial, without kernel edits."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import time
from final_matrix import child_env


def observe(command, variant, mode, count):
    env = child_env('hybrid' if mode == 'before' else variant)
    p = subprocess.Popen(command, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    seen = []
    until = time.monotonic() + 45
    while p.poll() is None and time.monotonic() < until:
        try:
            task = Path(f'/proc/{p.pid}/task')
            masks = {t.name: sorted(os.sched_getaffinity(int(t.name))) for t in task.iterdir()}
            if len(masks) == count + (variant == 'std_thread'):
                seen.append(masks)
                break
        except (FileNotFoundError, ProcessLookupError):
            pass
        time.sleep(0.0005)
    stdout, err = p.communicate(timeout=60)
    if p.returncode or not seen or json.loads(stdout)['threads_actual'] != count:
        raise RuntimeError('worker diagnostic failed: ' + err.decode()[:200])
    return seen[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('binary')
    ap.add_argument('points')
    a = ap.parse_args()
    cpus = sorted(os.sched_getaffinity(0))
    siblings = {c: Path(f'/sys/devices/system/cpu/cpu{c}/topology/thread_siblings_list').read_text().strip()
                for c in cpus}
    evidence = dict(allowed=cpus, siblings=siblings, physical=len(set(siblings.values())))
    for threads in (4, 8):
        for variant, mode in [('std_thread','before'), ('std_thread','after'), ('hybrid','after')]:
            cmd = [a.binary,'--input',a.points,'--format','f64le','--n','100000','--d','32',
                   '--k','8','--init','random','--seed','89','--tol','0','--max-iter','2',
                   '--fixed-iterations','yes','--variant',variant,'--threads',str(threads)]
            masks = observe(cmd, variant, mode, threads)
            evidence[f'{variant}-{mode}-{threads}'] = masks
            if mode == 'after' and variant == 'std_thread' and any(m != cpus for m in masks.values()):
                raise RuntimeError(f'worker restricted: {masks}')
            if variant == 'hybrid' and len({siblings[c] for m in masks.values() for c in m}) < threads:
                raise RuntimeError('OpenMP workers do not span enough cores')
    print(json.dumps(evidence, indent=2))


if __name__ == '__main__':
    main()
