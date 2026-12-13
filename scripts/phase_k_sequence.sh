#!/bin/bash
# Run only inside a bounded k89-k-* transient service, from the HUST root.
set -eu -o pipefail
[[ $UID != 0 ]] && grep -q '/system.slice/k89-k-' /proc/self/cgroup || exit 77
exec 9>>build-k89/sequence.lock
flock -n 9 || exit 75
p=.venv/bin/python
export OPENBLAS_NUM_THREADS=1 OMP_DYNAMIC=FALSE OMP_SCHEDULE=static PYTHONDONTWRITEBYTECODE=1
lock=build-rocky/tournament.lock
# Same cross-phase file lock used by the original A/B benchmark.
locked() { flock -w 14400 "$lock" "$@"; }
errors=0
step() {
    local tag=$1; shift
    printf '%s start %s\n' "$(date -Is)" "$tag"
    if "$@"; then
        printf '%s OK %s\n' "$(date -Is)" "$tag"
    else
        local rc=$?;printf '%s FAIL %s rc=%s\n' "$(date -Is)" "$tag" "$rc" >&2
        errors=1;return "$rc"
    fi
}
trials() {
    step "$1" "$p" scripts/phase_k.py "$1" || return $?
    step "report-$1" "$p" scripts/phase_k_report.py
}
locked env PYTHONPATH=scripts "$p" -m pytest -q tests/infra
step verification locked "$p" scripts/phase_k_repro.py check
step first-report "$p" scripts/phase_k_report.py
if step controls locked "$p" scripts/phase_k_controls.py; then
    trials ablate || :
    trials profile || :
fi
# Priority sweep before the longer convergence and storage blocks.
for g in scale compare kgrid five; do trials "$g" || :; done
# Only proceed to the largest convergence run if 5M was measured inside budget.
if "$p" -c 'import json,pathlib; x=json.loads(pathlib.Path("build-k89/five/000/done.json").read_text()); assert x["n"]>=5 and x["total"]["max"]<1000000'; then
    trials ten || :
else
    printf 'SKIP ten: missing or too expensive 5M trial\n' >&2;errors=1
fi
for g in storage layout; do trials "$g" || :; done
step check-storage locked "$p" scripts/phase_k_storage_check.py || :
for g in kconv million; do trials "$g" || :; done
step silhouette locked "$p" scripts/phase_k_repro.py silhouette || :
step report "$p" scripts/phase_k_report.py || :
printf '%s sequence result %d\n' "$(date -Is)" "$errors"
exit "$errors"
