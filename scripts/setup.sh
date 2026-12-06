#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."

case "${1:---check}" in
  --venv)
    "${PYTHON:-python3}" -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python -m pip check
    exit
    ;;
  --check) ;;
  *) echo "Usage: bash scripts/setup.sh [--check|--venv]" >&2; exit 2 ;;
esac

status=0
for cmd in git "${CXX:-c++}" cmake ctest make "${PYTHON:-python3}" xelatex latexmk kpsewhich fc-match; do
  if command -v "$cmd" >/dev/null; then
    printf '%s ' "$cmd"
    "$cmd" --version | sed -n '1p'
  else
    echo "MISSING $cmd"
    status=1
  fi
done
if command -v kpsewhich >/dev/null; then
  for pkg in beamer.cls fontspec.sty bookmark.sty booktabs.sty; do
    if ! kpsewhich "$pkg"; then status=1; fi
  done
fi
if command -v fc-match >/dev/null; then
  for family in 'Noto Sans' 'Noto Serif'; do
    font=$(fc-match --format='%{family}' "$family")
    echo "$family -> $font"
    if [[ "$font" != "$family" ]]; then status=1; fi
  done
fi
if [[ -x .venv/bin/python ]]; then
  .venv/bin/python -m pip check || status=1
  .venv/bin/python -c 'import numpy, pandas, matplotlib, sklearn, ucimlrepo, psutil, pytest' || status=1
else
  echo 'MISSING .venv (bash scripts/setup.sh --venv)'
  status=1
fi
echo 'OpenMP runtime check: configure/build with CMake and run CTest.'
exit "$status"
