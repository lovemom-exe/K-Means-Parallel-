#!/usr/bin/env python3
"""Validate generated PDFs, LaTeX logs, figure index, and PENDING markers."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "latex" / "build"
FIG_INDEX = ROOT / "latex" / "generated" / "figure_index.json"


def pdf_pages(pdf: Path) -> int:
    out = subprocess.check_output(["pdfinfo", str(pdf)], text=True)
    m = re.search(r"Pages:\s+(\d+)", out)
    return int(m.group(1)) if m else 0


def check_log(log_path: Path) -> dict[str, list[str]]:
    txt = log_path.read_text(encoding="utf-8", errors="replace")
    return {
        "overfull_hbox": re.findall(r"Overfull \\hbox.*", txt),
        "overfull_vbox": re.findall(r"Overfull \\vbox.*", txt),
        "missing_char": re.findall(r"Missing character.*", txt),
        "undefined_ref": re.findall(r"Reference `.*' on page .* undefined|Citation `.*' on page .* undefined", txt),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true", help="Fail if PENDING markers remain")
    args = ap.parse_args()

    pdfs = [("slides.pdf", "slides-pass2.log"), ("public.pdf", "public-pass2.log"), ("report.pdf", "report-pass3.log")]
    ok = True
    print("=== DOCUMENT VALIDATION ===")
    for pdf_name, log_name in pdfs:
        pdf = BUILD / pdf_name
        log = BUILD / log_name
        if not pdf.exists() or pdf.stat().st_size == 0:
            print(f"[FAIL] Missing {pdf}")
            ok = False
            continue
        pages = pdf_pages(pdf)
        issues = check_log(log) if log.exists() else {}
        print(f"[OK] {pdf_name}: {pages} pages, {pdf.stat().st_size // 1024} KiB")
        for k, vals in issues.items():
            if vals:
                print(f"     {k}: {len(vals)}")
                for v in vals[:5]:
                    print(f"       - {v}")
        if issues.get("missing_char") or issues.get("undefined_ref"):
            ok = False

    if FIG_INDEX.exists():
        figs = json.loads(FIG_INDEX.read_text(encoding="utf-8"))
        missing_figs = [f["id"] for f in figs if not (ROOT / f["pdf"]).exists()]
        print(f"Figures indexed: {len(figs)}, missing PDFs: {len(missing_figs)}")
        if missing_figs:
            ok = False
    else:
        print("[FAIL] Missing figure_index.json")
        ok = False

    # Count PENDING markers in LaTeX sources
    pending_hits = []
    for p in list((ROOT / "latex" / "slides").rglob("*.tex")) + list((ROOT / "latex" / "report").rglob("*.tex")):
        for m in re.finditer(r"\\Pending(?:Result|Implementation|Review)\{([^}]+)\}", p.read_text(encoding="utf-8")):
            pending_hits.append((str(p.relative_to(ROOT)), m.group(1)))
    print(f"PENDING markers remaining (expected before TV2 merge): {len(pending_hits)}")
    for rel, pid in pending_hits:
        print(f"  - {pid} ({rel})")
    if args.strict and pending_hits:
        print("[FAIL] --strict enabled and PENDING items remain.")
        return 2

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
