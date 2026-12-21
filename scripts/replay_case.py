"""Replay input semantics, not timings. No sequential implementation here."""
from pathlib import Path
import argparse
import json
import os
import re
import shlex
import subprocess
import sys
from fetch_all_data import CAT, ROOT, sha, target


def command(rec,data,evidence,seq):
    c=rec['case']; p=rec['policy']; h=rec['centers_sha256']
    if not re.fullmatch('[0-9a-f]{64}',h):raise ValueError('invalid center digest')
    centers=target(evidence,'centers/'+h+'.f64le')
    if centers.stat().st_size!=8*p['K']*p['D'] or sha(centers)!=h:raise ValueError('wrong centers')
    db=json.loads((CAT/'index.json').read_text())['datasets']
    ds=c.get('dataset',c.get('ds'))
    ds={'syn100':'km-medium','syn1m':'km-large','s100':'sift-100k','s1m':'sift-1m',
        's5m':'sift-5m','s10m':'sift-10m'}.get(ds,ds)
    sift=ds.startswith('sift-'); fmt='u8bin' if sift else 'f64le'
    if ds not in db:
        raise ValueError('unknown dataset: '+str(ds))
    meta=db['sift-10m' if sift else ds]
    if p['D']!=meta['D'] or (not sift and p['N']!=meta['N']) or (sift and p['N']>meta['N']):
        raise ValueError('case dimensions do not match catalog')
    inp=target(data,meta['path']+'/points.'+fmt);extra=[]
    raw=c.get('round')=='r4' or rec['id'].startswith(('phase-k/storage/','phase-k/layout/'))
    if raw:
        from convert_storage import convert, DTYPES
        dt,layout=c['dtype'],c['layout']; fmt='raw'
        if dt not in DTYPES or layout not in ('aos','soa','aosoa'):raise ValueError('invalid representation')
        if sha(inp)!=meta['files']['points.u8bin']['sha256']:raise ValueError('bad SIFT source')
        out=target(data,'.datasets-v1-cache/'+rec['input_sha256']+'.raw')
        if not out.exists():convert(inp,out,p['N'],dt,layout)
        inp=out;extra=['--storage-dtype',dt,'--layout',layout,'--backend',c['backend']]
    if sha(inp)!=rec['input_sha256']:raise ValueError('wrong input bytes')
    args=['--variant','seq' if seq else p['variant'],'--threads',1 if seq else p['threads_requested'],
          '--format',fmt,'--input',inp,'--n',p['N'],'--d',p['D'],'--k',p['K'],'--init',p['init'],
          '--seed',p['seed'],'--initial-centers',centers,'--centers-format','f64le','--tol',p['tol'],
          '--max-iter',p['max_iter'],'--fixed-iterations','yes' if p['fixed_iterations'] else 'no']
    return list(map(str,args+extra))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case');parser.add_argument('--seq',action='store_true')
    parser.add_argument('--binary',type=Path,default=ROOT/'build-replay/kmeans')
    parser.add_argument('--evidence',type=Path,default=ROOT/'results/kmeans/verified')
    parser.add_argument('--data-root',type=Path,default=ROOT/'data')
    parser.add_argument('--print-only',action='store_true',help='Verify input and print command; may generate raw formats')
    args=parser.parse_args()
    try:
        rec,=[r for r in json.loads((args.evidence/'cases.json').read_text()) if r['id']==args.case]
        cmd=[str(args.binary),*command(rec,args.data_root,args.evidence,args.seq)]
        if args.print_only:
            print('OMP_DYNAMIC=FALSE OMP_SCHEDULE='+shlex.quote(rec['case']['schedule'])+' '+shlex.join(cmd));sys.exit(0)
        run=subprocess.run(cmd,env=dict(os.environ,OMP_DYNAMIC='FALSE',OMP_SCHEDULE=rec['case']['schedule']))
        sys.exit(run.returncode)
    except (ValueError,OSError,KeyError) as exc:parser.exit(2,'BLOCKED: '+str(exc)+'\n')
