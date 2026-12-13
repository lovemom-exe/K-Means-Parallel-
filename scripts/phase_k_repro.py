"""Validation only; exclude every timing here from the tournament."""
import hashlib, json, math, os, subprocess as sp, sys
import numpy as np
from experiment_io import VARIANTS
from phase_k import B, SIFT, P, binary, source, case, require, save, load


def final_objective(points,centers):
    # Final objective check, no Lloyd iteration or TV2 baseline. O(N+D*block) space.
    labels=np.zeros(len(points),dtype=np.int64);best=np.full(len(points),np.inf)
    for start in range(0,len(points),2048):
        section=slice(start,start+2048);x=points[section].astype(np.float64)
        for c,center in enumerate(centers):
            distance=((x-center)**2).sum(axis=1);better=distance<best[section]
            labels[section][better]=c;best[section][better]=distance[better]
    return labels,float(best.sum())


def run(n,k,m,p,schedule,steps):
    src=source(case('s100',m,p,steps,k=k));args=[binary('native'),'--input',str(SIFT),'--format','u8bin','--n',n,'--d',128,'--k',k,
           '--initial-centers',src['centers'],'--centers-format','f64le','--threads',p,'--variant',m,'--tol','0.0001','--init','random',
           '--seed',89,'--emit-solution','yes','--max-iter',steps or 600,'--fixed-iterations','yes' if steps else 'no']
    y=json.loads(sp.check_output(list(map(str,args)),timeout=500,env=dict(os.environ,OMP_SCHEDULE=schedule,OMP_DYNAMIC='FALSE')))
    require(y['threads_actual']==p and y['status']=='OK','runtime');return y


def check():
    n=1027;points=np.memmap(SIFT,dtype='u1',mode='r',offset=8,shape=(n,128));rows=[];reference=None
    for m in VARIANTS['kmeans'][1:]:
        for p in P:
            for s in ('static','guided,4','dynamic,4'):
                y=run(n,8,m,p,s,4);cent=np.asarray(y['centroids']).reshape(8,128)
                labels,sse=final_objective(points,cent)
                require(np.array_equal(labels,y['labels']) and math.isclose(y['inertia'],sse,rel_tol=1e-9),'final assignment')
                if reference is None:reference=(cent,labels,sse)
                require(np.array_equal(labels,reference[1]) and np.allclose(cent,reference[0],rtol=1e-10,atol=1e-10),'disagreement')
                rows.append(dict(method=m,p=p,schedule=s,sse=y['inertia'],centroid_delta=float(np.max(np.abs(cent-reference[0]))),
                           labels_sha=hashlib.sha256(labels.astype('<u8').tobytes()).hexdigest()))
    save(B/'repro.json',rows);print('PASS reproducibility',len(rows),flush=True)


def silhouette():
    from sklearn.metrics import silhouette_score
    # Same 2048 fixed indices, labels learned from the same 100k-prefix source.
    n=100000;points=np.memmap(SIFT,dtype='u1',mode='r',offset=8,shape=(n,128));idx=np.random.default_rng(89).choice(n,2048,replace=False)
    out=[]
    for k in (4,8,16,32,64):
        y=run(n,k,'hybrid',8,'static',0);labels=np.array(y['labels'])[idx]
        out.append(dict(k=k,converged=y['converged'],iterations=y['iterations'],sse=y['inertia'],
            sampled_silhouette=float(silhouette_score(points[idx].astype('f8'),labels)) if y['converged'] else None))
        save(B/'silhouette.json',dict(seed=89,indices=idx.tolist(),observations=out))
        print('exploratory',out[-1],flush=True)


if __name__=='__main__':
    if sys.argv[1]=='check':check()
    elif sys.argv[1]=='silhouette':silhouette()
    else:raise ValueError('unknown scope')
