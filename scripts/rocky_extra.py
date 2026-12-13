"""Second prespecified slice using the frozen tournament runner and its resume checks."""
import argparse
import rocky_tournament as t


def supplement():
    for ds in ('km-medium','sift-100k'):
        for build in ('portable','final','native'):
            yield t.case('portable',ds,'hybrid',8,build=build)
    for ds,k in [('km-d2',4),('km-d8',16),('km-imbalanced',32),('km-overlapping',64),('km-d128',8)]:
        for variant in ('cache_aware','hybrid'):
            yield t.case('shape',ds,variant,8,k=k)
    for threads in t.P:
        for variant in ('simd','array_reduction'):
            yield t.case('r2','km-large',variant,threads)
    for variant in ('cache_aware','hybrid'):
        yield t.case('large','sift-5m',variant,8,steps=1)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run_id',type=t.identifier)
    args=parser.parse_args()
    # Only local to this process; keep first-run code and manifests immutable.
    t.BUILDS=(*t.BUILDS,'portable')
    t.plan=supplement
    raise SystemExit(t.run(args.run_id,None))
