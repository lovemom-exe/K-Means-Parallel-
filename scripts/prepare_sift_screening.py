"""Prepare a one-trial SIFT-100K pilot using fixed external centers; not official timing."""
from pathlib import Path
import numpy as np
from data_io import ROOT, write_json
from experiment_io import VARIANTS
from prepare_sift_views import main as views


def main():
    views()
    output=ROOT/'build/sift-screening'
    output.mkdir(exist_ok=True)
    source=ROOT/'data/kmeans/public/sift-10m/points.u8bin'
    # Fixed data-derived input file only; no random/k-means++ initializer implementation.
    centers=np.memmap(source,dtype='u1',mode='r',offset=8,shape=(8,128)).astype('<f8')
    centers.tofile(output/'centers.f64le')
    write_json(output/'config.json',dict(schema_version=1,algorithm='kmeans',study_mode='pilot_sift_100k',
               repetitions=1,warmups=1,timeout_s=60,order_seed=89,sweeps=[dict(
               experiment='SIFT-PILOT',datasets=['sift-100k'],threads=[1,4],
               variants=[v for v in VARIANTS['kmeans'] if v!='seq'],K=8,max_iter=1,tol=0,
               inits=['random'],seeds=[123],initial_centers='centers.f64le',centers_format='f64le')]))
    print(output/'config.json')


if __name__=='__main__': main()
