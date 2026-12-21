#!/bin/bash
# Run from repo root as the project owner, not as root. No system changes.
set -euo pipefail
export OMP_DYNAMIC=FALSE OMP_SCHEDULE=static OPENBLAS_NUM_THREADS=1
mkdir -p build-rocky/checkpoints
build() {
    local dir=build-$1 flags=$2
    cmake -S . -B "$dir" -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS_RELEASE="-O3 -DNDEBUG -ffp-contract=off $flags"
    cmake --build "$dir" --parallel 4
    ctest --test-dir "$dir" --output-on-failure
    .venv/bin/python tests/correctness/check_parallel.py "$dir/kmeans"
    sha256sum "$dir/kmeans" "$dir/compile_commands.json" > "build-rocky/checkpoints/$1.gate"
}
if [[ ${1:-} == portable ]]; then
    build portable '-march=x86-64 -mtune=generic'
    exit 0
fi
build final ''
build scalar '-fno-tree-vectorize -fno-tree-slp-vectorize -DK89_NO_SIMD'
build avx2 '-mavx2 -mf16c -mprefer-vector-width=256'
build avx512 '-mavx512f -mavx512bw -mavx512vl -mf16c -mprefer-vector-width=512'
build native '-march=native -mtune=native'
build no-simd '-march=native -mtune=native -DK89_NO_SIMD'
