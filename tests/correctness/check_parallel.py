"""Independent scalar oracle for tests only; never an official sequential baseline."""
import json
import math
import os
from pathlib import Path
import random
import struct
import subprocess
import sys
import tempfile

VARIANTS = ['assignment', 'critical', 'atomic', 'lock', 'local', 'array_reduction', 'fused_reduction', 'cache_aware', 'simd', 'blocked', 'std_thread', 'tasks', 'persistent', 'hybrid']
BINARY = sys.argv[1]
capabilities=json.loads(subprocess.check_output([BINARY,'--capabilities'],text=True))
if not capabilities['array_reduction']:
    VARIANTS.remove('array_reduction')
    print('SKIP array_reduction: compiler capability probe failed')
if len(sys.argv)>2:
    assert sys.argv[2] in VARIANTS
    VARIANTS=[sys.argv[2]]


def oracle(points, centers, limit, tol):
    centers = [row[:] for row in centers]
    for iteration in range(limit):
        labels = [min(range(len(centers)), key=lambda c: sum((a-b)**2 for a,b in zip(p,centers[c]))) for p in points]
        new = []
        for c, old in enumerate(centers):
            members = [p for p,l in zip(points, labels) if l == c]
            new.append([sum(p[j] for p in members)/len(members) for j in range(len(old))] if members else old[:])
        shift = max(math.dist(a,b) for a,b in zip(centers,new))
        centers = new
        if shift <= tol:
            break
    labels = [min(range(len(centers)), key=lambda c: math.dist(p,centers[c])) for p in points]
    sse = sum(math.dist(p,centers[l])**2 for p,l in zip(points,labels))
    return centers, labels, sse, iteration+1, shift <= tol


def run(points, centers, variant, threads, limit=100, tol=1e-4, storage=False, expected=0, fixed=False):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        data, initial = root/'points', root/'centers'
        n,d,k = len(points),len(points[0]),len(centers)
        data.write_text(''.join(','.join(map(str,row))+'\n' for row in points))
        if storage:
            # A logical prefix must ignore the extra row.
            data.write_bytes(struct.pack('<II', n+1,d)+bytes(v for row in points for v in row)+bytes([255]*d))
        extra=[]
        if isinstance(storage,tuple):
            dtype,layout,backend=storage
            physical=points+[[255]*d]
            flat=sum(physical,[]) if layout=='aos' else [physical[i][j] for j in range(d) for i in range(n+1)] if layout=='soa' else [physical[i][j] if i<n+1 else 0 for b in range((n+32)//32) for j in range(d) for i in range(b*32,(b+1)*32)]
            code={'u8':'B','u16':'H','f16':'e','f32':'f','f64':'d'}[dtype]
            data.write_bytes(struct.pack('<'+str(len(flat))+code,*flat))
            extra=['--storage-dtype',dtype,'--layout',layout,'--backend',backend,'--storage-rows',str(n+1)]
        initial.write_text(''.join(','.join(map(str,row))+'\n' for row in centers))
        args = [BINARY,'--input',str(data),'--format','raw' if isinstance(storage,tuple) else 'u8bin' if storage else 'csv','--n',str(n),'--d',str(d),
                '--k',str(k),'--variant',variant,'--threads',str(threads),'--init','random','--seed','123',
                '--max-iter',str(limit),'--tol',str(tol),'--initial-centers',str(initial),
                '--centers-format','csv','--emit-solution','yes']
        if storage=='mislabel': extra += ['--backend','stream']
        if fixed: extra += ["--fixed-iterations","yes"]
        p = subprocess.run(args+extra, capture_output=True, text=True, timeout=30,
                           env={**os.environ, 'OMP_DYNAMIC':'FALSE'})
        assert p.returncode == expected, (args,p.stdout,p.stderr)
        return json.loads(p.stdout)


rng = random.Random(89)
cases = [([[0,0],[0,2],[10,10],[10,12]],[[0,0],[10,10]]),
         ([[0],[1],[2],[9],[10]],[[0],[10]]),
         ([[1],[1],[1]],[[1],[1]]),
         ([[0],[2],[1]],[[0],[2],[99]]),
         ([[0],[2],[1]],[[0],[2]]),
         ([[1,2],[3,4]],[[0,0]]),
         ([[1],[3],[5]],[[1],[3],[5]]),
         ([[rng.uniform(-5,5) for _ in range(8)] for _ in range(37)], [[-3]*8,[0]*8,[3]*8])]
iris=Path(__file__).resolve().parents[2]/'data/kmeans/public/iris/points.f64le'
if iris.exists():
    values=struct.unpack('<600d',iris.read_bytes())
    points=[list(values[i*4:(i+1)*4]) for i in range(150)]
    cases.append((points,[points[0],points[50],points[100]]))
checks = 0
for points, centers in cases:
    for limit in (1,100):
        ref,labels,sse,iterations,converged = oracle(points,centers,limit,1e-4)
        for variant in VARIANTS:
            for threads in (1,2,8):
                out = run(points,centers,variant,threads,limit)
                assert out['labels'] == labels, (variant,out,labels)
                assert all(math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-10) for a,b in zip(out['centroids'],sum(ref,[])))
                assert math.isclose(out['inertia'],sse,rel_tol=1e-10,abs_tol=1e-10)
                assert out['iterations'] == iterations and out['converged'] == converged
                assert out['threads_actual'] == threads
                assert [out['labels'].count(c) for c in range(len(centers))] == [labels.count(c) for c in range(len(centers))]
                assert len(out['inertia_trace']) == iterations
                checks += 1
for variant in VARIANTS:
    out=run([[0,0],[0,2],[10,10],[10,12]],[[0,0],[10,10]],variant,2,storage=True)
    assert out['inertia'] == 4
    run([[0]],[[0]],variant,2,storage='mislabel',expected=2)
    run([[float('nan')]],[[0]],variant,2,expected=2)
    run([[1e308]],[[0]],variant,2,expected=2)
    run([[0]],[[0]],variant,0,expected=2)
    run([[0]],[[0]],variant,1,limit=0,expected=2)
    run([[0]],[[0]],variant,1,tol=-1,expected=2)
print(f'PASS {checks} oracle comparisons, uint8 prefix views and invalid input checks')

for dtype in ('u8','u16','f16','f32','f64'):
    for layout in ('aos','soa','aosoa'):
        for backend in ('mmap','memory','stream'):
            out=run([[0,0],[0,2],[10,10],[10,12]],[[0,0],[10,10]],'std_thread' if VARIANTS==['std_thread'] else 'local',2,storage=(dtype,layout,backend))
            assert out['inertia']==4 and out['labels']==[0,0,1,1], (dtype,layout,backend,out)
print('PASS 45 raw dtype/layout/backend combinations')

# Cross multiple stream blocks and the padded AoSoA tail. Compare to a scalar oracle.
wide = [[i%13, (i*7)%17, i%5] for i in range(2113)]
initial = [[0,0,0],[12,16,4]]
ref,labels,sse,_,_=oracle(wide,initial,3,0)
for variant in VARIANTS:
    for layout in ('aos','soa','aosoa'):
        out=run(wide,initial,variant,4,limit=3,tol=0,storage=('u8',layout,'stream'))
        assert out['labels']==labels and math.isclose(out['inertia'],sse,rel_tol=1e-10)
        assert all(math.isclose(a,b,rel_tol=1e-10) for a,b in zip(out['centroids'],sum(ref,[])))
if 'hybrid' in VARIANTS:
    for dtype in ('u8','u16','f16','f32','f64'):
        for layout in ('aos','soa','aosoa'):
            for backend in ('mmap','memory','stream'):
                out=run(wide,initial,'hybrid',4,limit=3,tol=0,storage=(dtype,layout,backend))
                assert out['labels']==labels and math.isclose(out['inertia'],sse,rel_tol=1e-10)
    print('PASS hybrid 45 representations, multi-block oracle')
print('PASS multi-block and tail checks across variants')

for variant in VARIANTS:
    result=run([[0],[2]],[[1]],variant,2,limit=3,fixed=True)
    assert result['iterations']==3 and result['converged'] and result['inertia']==2
print('PASS fixed-iteration mode for all implemented variants')
