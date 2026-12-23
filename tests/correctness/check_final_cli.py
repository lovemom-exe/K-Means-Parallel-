"""Independent release gate; 78 is BLOCKED, not a passing or skipped test."""
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def main(build):
    pending = []
    passed = 0
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        centers = base / 'centers.csv'
        centers.write_text('0,0\n10,10\n')
        paths = {'csv': ROOT/'data/kmeans/samples/km-known/points.csv',
                 'f64le': base/'points.f64le', 'u8bin': base/'points.u8bin'}
        points = [int(x) for line in paths['csv'].read_text().splitlines() for x in line.split(',')]
        paths['f64le'].write_bytes(struct.pack('<8d', *points))
        paths['u8bin'].write_bytes(struct.pack('<II', 4, 2) + bytes(points))
        for fmt, path in paths.items():
            for init in ('fixed', 'random', 'kmeans++'):
                for variant in ('seq', 'local', 'hybrid'):
                    label = f'{fmt} {init} {variant}'
                    threads = 1 if variant == 'seq' else 4
                    args = [build/'kmeans', '--format', fmt, '--input', path, '--n', '4', '--d', '2',
                            '--k', '2', '--variant', variant, '--threads', str(threads), '--seed', '123',
                            '--init', 'random' if init == 'fixed' else init, '--max-iter', '100',
                            '--tol', '0.0001', '--emit-solution', 'yes']
                    if init == 'fixed':
                        args += ['--initial-centers', centers, '--centers-format', 'csv']
                    p = subprocess.run(args, capture_output=True, text=True, timeout=30)
                    if p.returncode == 78 and json.loads(p.stdout)['status'] == 'NOT_IMPLEMENTED':
                        pending.append(label)
                        continue
                    p.check_returncode()
                    r = json.loads(p.stdout)
                    expected = [0,0,1,1]
                    valid = r['labels'] == expected and r['centroids'] == [0,1,10,11]
                    if init != 'fixed':
                        valid |= r['labels'] == [1,1,0,0] and r['centroids'] == [10,11,0,1]
                    if not (valid and r['inertia'] == 4 and r['status'] == 'OK' and r['converged']
                            and r['threads_actual'] == threads and r['variant'] == variant):
                        raise ValueError(label)
                    passed += 1
    for name in pending:
        print('BLOCKED', name)
    print(f'{passed} passed, {len(pending)} blocked')
    return 78 if pending else 0


if __name__ == '__main__':
    sys.exit(main(Path(sys.argv[1]).resolve()))
