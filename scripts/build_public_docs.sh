#!/bin/bash
# No private roster, shell escape or external downloads. Run twice for references.
set -euo pipefail
cd "$(dirname "$0")/../latex"
export TEXINPUTS="HUST_THEME_BEAMER___LATEX_BY_FRC:${TEXINPUTS:-}:"
out=${1:-build}
mkdir -p "$out"
for f in slides/main report/main slides/public; do
    n=${f%/*}
    if [[ $f == slides/public ]]; then n=public; fi
    for pass in 1 2; do
        xelatex -no-shell-escape -halt-on-error -interaction=nonstopmode -file-line-error \
          -output-directory="$out" -jobname="$n" "$f.tex" >"$out/$n-pass$pass.txt" || {
            tail -30 "$out/$n-pass$pass.txt"; exit 1;
        }
    done
    test -s "$out/$n.pdf"
    if grep -E 'Missing character:|Overfull \\[hv]box|Font .* not found' "$out/$n.log"; then exit 1; fi
    pdfinfo "$out/$n.pdf" | grep -E 'Pages|Page size'
done
