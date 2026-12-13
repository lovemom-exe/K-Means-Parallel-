"""Prepare explicitly fixed first-K centers and pilot config, not an official initializer."""
import argparse
from pathlib import Path
from data_io import ROOT, load_json, verify_manifest, write_json
from experiment_io import VARIANTS


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT/'build/parallel-screening')
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    sweeps=[]
    for name in ('km-small','km-medium','km-large'):
        path=ROOT/'data/kmeans/generated'/name/'manifest.json'
        m=verify_manifest(path)
        with (path.parent/m['inputs']['points']['file']).open('rb') as stream:
            centers=stream.read(8*m['D']*8)
        center_file=args.output/f'{name}-centers.f64le'
        center_file.write_bytes(centers)
        sweeps.append(dict(experiment='PILOT',datasets=[name],threads=[1,4],
                           variants=[v for v in VARIANTS['kmeans'] if v!='seq'],K=8,
                           max_iter=3,tol=0,inits=['random'],seeds=[123],initial_centers=center_file.name))
    write_json(args.output/'config.json',dict(schema_version=1,algorithm='kmeans',
               study_mode='pilot_fixed_cap_3_iterations',repetitions=1,warmups=1,
               timeout_s=60,order_seed=89,sweeps=sweeps))
    print(args.output/'config.json')


if __name__=='__main__': main()
