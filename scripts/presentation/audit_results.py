#!/usr/bin/env python3
"""Independent read-only audit of results/kmeans/verified/ for K89-DOCS-FINAL-V1."""

from __future__ import annotations

import csv
import hashlib
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
VERIFIED = ROOT / "results" / "kmeans" / "verified"
OUT_MANIFEST = ROOT / "latex" / "generated" / "evidence_manifest.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def q_median_iqr(values: list[float]) -> tuple[float, float, float, float]:
    s = sorted(values)
    n = len(s)
    med = statistics.median(s)
    # Inclusive/linear quartiles matching numpy/python common check
    if n == 5:
        q1, q3 = s[1], s[3]
    else:
        mid = n // 2
        lo = s[:mid]
        hi = s[mid:] if n % 2 == 0 else s[mid + 1 :]
        q1 = statistics.median(lo)
        q3 = statistics.median(hi)
    return med, s[0], s[-1], q3 - q1


def verify_sha256sums() -> dict[str, Any]:
    manifest = VERIFIED / "SHA256SUMS"
    checked = 0
    mismatches = []
    with manifest.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            expected, rel = line.split(None, 1)
            target = VERIFIED / rel
            actual = sha256_file(target)
            checked += 1
            if actual != expected:
                mismatches.append({"file": rel, "expected": expected, "actual": actual})
    return {"checked": checked, "mismatches": mismatches}


def main() -> int:
    sha_report = verify_sha256sums()

    with (VERIFIED / "cases.json").open("r", encoding="utf-8") as f:
        cases = json.load(f)
    if isinstance(cases, dict) and "cases" in cases:
        cases_list = cases["cases"]
    else:
        cases_list = cases
    cases_by_id = {c["id"]: c for c in cases_list}

    with (VERIFIED / "rocky89-a" / "official.csv").open("r", encoding="utf-8") as f:
        ra = list(csv.DictReader(f))
    with (VERIFIED / "rocky89-b" / "official.csv").open("r", encoding="utf-8") as f:
        rb = list(csv.DictReader(f))
    with (VERIFIED / "phase-k" / "checked.csv").open("r", encoding="utf-8") as f:
        pk = list(csv.DictReader(f))

    with (VERIFIED / "snapshot" / "provenance.json").open("r", encoding="utf-8") as f:
        prov = json.load(f)

    hybrid_src = ROOT / "src" / "kmeans" / "parallel" / "hybrid.cpp"
    hybrid_snap = VERIFIED / "snapshot" / "hybrid-before-controls.cpp"
    hybrid_src_sha = sha256_file(hybrid_src)
    hybrid_snap_sha = sha256_file(hybrid_snap)

    # Parse raw.jsonl
    raw_records = []
    rc_nonzero = 0
    status_bad = 0
    threads_mismatch = 0
    warmup_count = 0
    measured_count = 0
    by_case_measured: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_case_warmup: dict[str, list[dict[str, Any]]] = defaultdict(list)
    prefix_counts: Counter[str] = Counter()
    prefix_measured: Counter[str] = Counter()

    with (VERIFIED / "raw.jsonl").open("r", encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            raw_records.append(rec)
            cid = rec["id"]
            prefix = cid.split("/", 1)[0]
            prefix_counts[prefix] += 1
            if rec.get("rc", -1) != 0:
                rc_nonzero += 1
            res = rec.get("result", {})
            if res.get("status") != "OK":
                status_bad += 1
            if res.get("threads_requested") != res.get("threads_actual"):
                threads_mismatch += 1
            if rec.get("warmup"):
                warmup_count += 1
                by_case_warmup[cid].append(rec)
            else:
                measured_count += 1
                prefix_measured[prefix] += 1
                by_case_measured[cid].append(rec)

    rep_dist = Counter(len(v) for v in by_case_measured.values())
    warmup_dist = Counter(len(v) for v in by_case_warmup.values())

    # Cross-check rocky89-a and rocky89-b against raw.jsonl
    discrepancies: list[str] = []
    if len(ra) != 146:
        discrepancies.append(f"rocky89-a count={len(ra)} != 146")
    if len(rb) != 28:
        discrepancies.append(f"rocky89-b count={len(rb)} != 28")
    if len(pk) != 115:
        discrepancies.append(f"phase-k count={len(pk)} != 115")

    for row in ra:
        cid = f"rocky89-a/{row['index']}"
        samples = by_case_measured.get(cid, [])
        if not samples:
            discrepancies.append(f"Missing raw samples for {cid}")
            continue
        comp = [float(s["result"]["timing_ms"]["compute"]) for s in samples]
        med, mn, mx, iqr = q_median_iqr(comp)
        csv_med = float(row["compute_ms"])
        if abs(med - csv_med) > 1e-3:
            discrepancies.append(f"{cid}: raw med={med:.4f} vs csv={csv_med:.4f}")

    for row in rb:
        cid = f"rocky89-b/{row['index']}"
        samples = by_case_measured.get(cid, [])
        if not samples:
            discrepancies.append(f"Missing raw samples for {cid}")
            continue
        comp = [float(s["result"]["timing_ms"]["compute"]) for s in samples]
        med, mn, mx, iqr = q_median_iqr(comp)
        csv_med = float(row["compute_ms"])
        if abs(med - csv_med) > 1e-3:
            discrepancies.append(f"{cid}: raw med={med:.4f} vs csv={csv_med:.4f}")

    for row in pk:
        cid = f"phase-k/{row['group']}/{row['cell']}"
        samples = by_case_measured.get(cid, [])
        if not samples:
            discrepancies.append(f"Missing raw samples for {cid}")
            continue
        comp = [float(s["result"]["timing_ms"]["compute"]) for s in samples]
        med, mn, mx, iqr = q_median_iqr(comp)
        csv_med = float(row["compute_median"])
        if abs(med - csv_med) > 1e-3:
            discrepancies.append(f"{cid}: raw med={med:.4f} vs csv={csv_med:.4f}")

    # Check phase-k case IDs format
    pk_id_samples = sorted(k for k in by_case_measured if not k.startswith("rocky89-"))[:5]
    pk_matched = 0
    for cid in by_case_measured:
        if not cid.startswith("rocky89-"):
            pk_matched += 1

    # Check distinct centers SHA
    center_shas = sorted({c.get("centers_sha", "") for c in cases_list if c.get("centers_sha")})

    # Verify reference numbers from prompt
    refs: dict[str, Any] = {}
    # SIFT10M strong scaling (phase-k group=scale)
    scale_h = {}
    for row in pk:
        if row["group"] == "scale" and row["method"] == "hybrid":
            scale_h[int(row["p"])] = {
                "compute_ms": float(row["compute_median"]),
                "iqr_ms": float(row["compute_iqr"]),
                "speedup": float(row["internal_speedup"]) if row["internal_speedup"] else None,
                "efficiency": float(row["internal_efficiency"]) if row["internal_efficiency"] else None,
            }
    refs["sift10m_hybrid_scale"] = scale_h

    # Full convergence P12
    full_h = {}
    for row in pk:
        if row["group"] in ("full", "five", "ten") and row["method"] == "hybrid":
            full_h[row["ds"]] = {
                "group": row["group"],
                "iterations": int(row["iterations"]),
                "compute_s": float(row["compute_median"]) / 1000.0,
                "iqr_s": float(row["compute_iqr"]) / 1000.0,
                "sse": float(row["sse"]),
                "peak_kib": int(float(row["peak_kib"])),
            }
    refs["p12_full_convergence"] = full_h

    # 1M convergence comparison
    conv_1m = {}
    for row in pk:
        if row["group"] in ("full", "million") and row["ds"] in ("syn1m", "s1m"):
            conv_1m.setdefault(row["ds"], {})[row["method"]] = {
                "iterations": int(row["iterations"]),
                "compute_s": float(row["compute_median"]) / 1000.0,
                "iqr_s": float(row["compute_iqr"]) / 1000.0,
                "sse": float(row["sse"]),
            }
    refs["conv_1m"] = conv_1m

    # SIFT100K ablation (group == 'ablate')
    ablation = {}
    for row in pk:
        if row["group"] == "ablate":
            ablation[row["build"]] = {
                "compute_ms": float(row["compute_median"]),
                "iqr_ms": float(row["compute_iqr"]),
                "cell": row["cell"],
            }
    refs["ablation_timing"] = ablation

    # Check Silhouette JSON
    with (VERIFIED / "phase-k" / "silhouette.json").open("r", encoding="utf-8") as f:
        sil = json.load(f)
    sil_scores = {
        str(obs["k"]): {
            "iterations": obs["iterations"],
            "converged": obs["converged"],
            "sse": obs["sse"],
            "sampled_silhouette": obs["sampled_silhouette"],
        }
        for obs in sil.get("observations", [])
    }

    # Check centers first-K-rows provenance note
    init_values = Counter(c.get("init", "") for c in cases_list)
    centers_files = sorted(p.name for p in (VERIFIED / "centers").glob("*.f64le"))

    # Group counts for phase-k
    pk_groups = Counter(r["group"] for r in pk)
    ra_studies = Counter(r["study"] for r in ra)
    rb_studies = Counter(r["study"] for r in rb)

    manifest = {
        "audit_version": "K89-DOCS-FINAL-V1",
        "sha256sums": sha_report,
        "counts": {
            "rocky89_a_configs": len(ra),
            "rocky89_b_configs": len(rb),
            "phase_k_configs": len(pk),
            "total_configs": len(ra) + len(rb) + len(pk),
            "cases_json_count": len(cases_list),
            "raw_records_total": len(raw_records),
            "warmup_records": warmup_count,
            "measured_records": measured_count,
            "rep_distribution": {str(k): v for k, v in sorted(rep_dist.items())},
            "warmup_distribution": {str(k): v for k, v in sorted(warmup_dist.items())},
            "prefix_total_records": dict(prefix_counts),
            "prefix_measured_records": dict(prefix_measured),
            "phase_k_groups": dict(pk_groups),
            "rocky89_a_studies": dict(ra_studies),
            "rocky89_b_studies": dict(rb_studies),
            "phase_k_case_count_in_raw": pk_matched,
            "pk_id_samples": pk_id_samples,
            "distinct_center_files": len(centers_files),
            "distinct_center_shas_in_cases": len(center_shas),
        },
        "quality_checks": {
            "rc_nonzero": rc_nonzero,
            "status_bad": status_bad,
            "threads_mismatch": threads_mismatch,
            "discrepancies": discrepancies,
        },
        "provenance": {
            "hardware": prov.get("hardware"),
            "compiler": prov.get("compiler"),
            "checkpoint": prov.get("checkpoint"),
            "hybrid_src_sha256": hybrid_src_sha,
            "hybrid_snapshot_sha256": hybrid_snap_sha,
            "hybrid_matches_snapshot": hybrid_src_sha == hybrid_snap_sha,
            "hybrid_base_binary_sha256": prov.get("controls", {}).get("base", {}).get("binary"),
            "hybrid_prov_source_sha256": prov.get("controls", {}).get("base", {}).get("source"),
            "note": (
                "Initial benchmarks (rocky89-a, rocky89-b, phase-k) were measured from a dirty working tree "
                "based on commit 0a26571. Fixed initial centers (first K rows) were passed via --initial-centers "
                "for all 289 verified configurations; init=random in CLI metadata does NOT represent a Random initializer run."
            ),
        },
        "reference_verification": refs,
        "silhouette_summary": sil_scores if isinstance(sil_scores, dict) else {"keys": list(sil.keys())},
    }

    OUT_MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    with OUT_MANIFEST.open("w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    print("=== AUDIT SUMMARY ===")
    print(f"SHA256SUMS: {sha_report['checked']} checked, {len(sha_report['mismatches'])} mismatches")
    print(f"Configs: A={len(ra)}, B={len(rb)}, Phase-K={len(pk)}, Total={len(ra)+len(rb)+len(pk)}")
    print(f"Raw records: total={len(raw_records)}, warmup={warmup_count}, measured={measured_count}")
    print(f"Rep distribution: {dict(sorted(rep_dist.items()))}")
    print(f"Warmup distribution: {dict(sorted(warmup_dist.items()))}")
    print(f"rc!=0: {rc_nonzero}, status!=OK: {status_bad}, threads_mismatch: {threads_mismatch}")
    print(f"Distinct center files: {len(centers_files)}")
    print(f"Phase-K groups: {dict(pk_groups)}")
    print(f"hybrid.cpp SHA == snapshot: {hybrid_src_sha == hybrid_snap_sha} ({hybrid_src_sha[:12]} vs {hybrid_snap_sha[:12]})")
    print(f"hybrid.cpp SHA == prov source: {hybrid_src_sha == prov.get('controls', {}).get('base', {}).get('source')}")
    print(f"Discrepancies: {len(discrepancies)}")
    for d in discrepancies[:20]:
        print("  !", d)
    print(f"Saved: {OUT_MANIFEST}")
    return 0 if not sha_report["mismatches"] and rc_nonzero == 0 and status_bad == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
