"""Untimed, one representation at a time: compare emitted centroids and final labels."""
import hashlib, math, os, subprocess as sp, json
import numpy as np
from phase_k import B, require, source, binary, load, save


def agree(x,y):
    require(all(x[k]==y[k] for k in ('logical','labels','centers','initial')),'representation drift')
    require(math.isclose(x['sse'],y['sse'],rel_tol=1e-9),'inertia mismatch')


def fingerprint(c):
    a=source(c)
    args=[binary('native'),'--input',a['input'],'--format','raw','--backend',c['backend'],
        '--storage-dtype',c['dtype'],'--layout',c['layout'],'--initial-centers',a['centers'],'--centers-format','f64le',
        '--variant','hybrid','--threads',8,'--k',8,'--d',128,'--n',c['n'],'--init','random','--seed',89,'--tol',.0001,
        '--fixed-iterations','yes','--max-iter',1,'--emit-solution','yes']
    y=json.loads(sp.check_output(list(map(str,args)),timeout=900,env=dict(os.environ,OMP_SCHEDULE='static',OMP_DYNAMIC='FALSE')))
    require(y['threads_actual']==8 and len(y['labels'])==c['n'] and len(y['centroids'])==8*128,'shape')
    return dict(case=c,logical=a['logical'],initial=a['init_sha'],sse=y['inertia'],
                labels=hashlib.sha256(np.asarray(y['labels'],dtype='<u4').tobytes()).hexdigest(),
                centers=hashlib.sha256(np.asarray(y['centroids'],dtype='<f8').tobytes()).hexdigest())


if __name__=='__main__':
    refs={};out=[]
    for g in ('storage','layout'):
        for i,c in enumerate(load(B/g/'plan.json')['cases']):
            require((B/g/f'{i:03d}'/'done.json').exists(),'missing trials')
            rec=fingerprint(c);agree(refs.setdefault(c['ds'],rec),rec);out.append(rec)
            save(B/'storage-validation.json',out)
    print('PASS storage equality',len(out))
