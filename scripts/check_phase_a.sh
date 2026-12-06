#!/usr/bin/env bash
# The acceptance check for the Phase A placeholders. Run from a fresh snapshot.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
export PATH="$PWD/.venv/bin:$PATH"
export LC_ALL=C.UTF-8

expect() {
  local expected=$1 actual=0
  shift
  printf '\n$'
  printf ' %q' "$@"
  printf '\n'
  "$@" || actual=$?
  if [[ "$actual" == "$expected" ]]; then
    printf 'PASS (exit %s)\n' "$actual"
  else
    printf 'FAIL (exit %s, expected %s)\n' "$actual" "$expected" >&2
    exit 1
  fi
}

expect 0 bash scripts/setup.sh --check
expect 0 cmake --preset release -DPython3_EXECUTABLE="$PWD/.venv/bin/python"
expect 0 cmake --build --preset release --parallel
expect 0 ctest --preset release
expect 0 python -m pytest -q tests/infra
expect 0 python scripts/capture_env.py --output results/env.json --host-alias phase-a
expect 0 python scripts/generate_data.py --config configs/smoke.json
expect 0 python scripts/generate_data.py --config configs/datasets.json --group standard
expect 0 python scripts/generate_data.py --config configs/datasets.json --group sweeps
expect 0 python scripts/download_datasets.py
expect 0 python scripts/download_datasets.py
expect 0 python scripts/verify_data.py data/{dot_product,kmeans}/{samples,generated}/*/manifest.json \
  data/kmeans/public/*/manifest.json
expect 78 build/dot_product --left data/dot_product/samples/dp-known/left.csv \
  --right data/dot_product/samples/dp-known/right.csv --format csv --n 3 --variant seq --threads 1
expect 78 build/kmeans --input data/kmeans/samples/km-known/points.csv --format csv \
  --n 4 --d 2 --k 2 --variant seq --threads 1 --init random --seed 123 --max-iter 100 --tol 0.0001

# Unique local directory preserves any previous Phase A diagnostic runs.
validation=$(mktemp -d "$PWD/build/phase-a.XXXXXX")
for algorithm in dot_product kmeans; do
  expect 0 python scripts/benchmark.py --config "configs/$algorithm.json" --dry-run --results-root "$validation"
  test ! -e "$validation/$algorithm"
  expect 78 python scripts/benchmark.py --config "configs/${algorithm}_smoke.json" \
    --run-id core-pending --results-root "$validation"
  expect 2 python scripts/benchmark.py --config "configs/${algorithm}_smoke.json" \
    --run-id core-pending --results-root "$validation"
  expect 2 python scripts/summarize.py --algorithm "$algorithm" --run-id core-pending --results-root "$validation"
  expect 2 python scripts/plot_results.py --algorithm "$algorithm" --run-id core-pending --results-root "$validation"
  expect 2 python scripts/update_latex.py --algorithm "$algorithm" --run-id core-pending --results-root "$validation"
  test ! -e "$validation/$algorithm/summary/core-pending"
  test ! -e "$validation/$algorithm/figures/core-pending"
  expect 0 python scripts/update_latex.py --algorithm "$algorithm" --pending
done
expect 0 make -C latex check
for file in latex/build/{slides,report}.pdf; do
  expect 0 pdfinfo "$file"
  pdftotext "$file" "$validation/$(basename "$file" .pdf).txt"
  expect 0 rg -c 'Chưa có số liệu thực nghiệm' "$validation/$(basename "$file" .pdf).txt"
done
printf '\nEvidence directory: %s\n' "$validation"
