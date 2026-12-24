#!/usr/bin/env python3
"""Generate LaTeX tables directly from verified CSV/JSON benchmark files."""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VERIFIED = ROOT / "results" / "kmeans" / "verified"
TAB_DIR = ROOT / "latex" / "generated" / "kmeans" / "tables"

VNAME = {
    "assignment": "P01 Assignment",
    "critical": "P02 Critical",
    "atomic": "P03 Atomic",
    "lock": "P04 Cluster Lock",
    "local": "P05 Local Red.",
    "array_reduction": "P06 Array Red.",
    "fused_reduction": "P07 Fused Red.",
    "persistent": "P08 Persistent",
    "cache_aware": "P09 Cache-aware",
    "simd": "P10 SIMD",
    "blocked": "P11 Blocked",
    "hybrid": "P12 Hybrid",
    "std_thread": "P13 std::thread",
    "tasks": "P14 Tasks",
}
ORDER = list(VNAME.keys())


def load_csv(rel: str) -> list[dict[str, str]]:
    with (VERIFIED / rel).open("r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_tex(name: str, body: str) -> None:
    TAB_DIR.mkdir(parents=True, exist_ok=True)
    (TAB_DIR / name).write_text(body.strip() + "\n", encoding="utf-8")


def main() -> int:
    ra = load_csv("rocky89-a/official.csv")
    rb = load_csv("rocky89-b/official.csv")
    pk = load_csv("phase-k/checked.csv")
    with (VERIFIED / "phase-k" / "silhouette.json").open("r", encoding="utf-8") as f:
        sil = json.load(f)

    # 1. R1 table (14 methods, 3 workloads, P=4)
    r1 = {(r["dataset"], r["variant"]): r for r in ra if r["round"] == "r1"}
    lines = [
        r"\begin{tabular}{lrrr}",
        r"\toprule",
        r"Phương pháp & \texttt{km-small} (ms) & \texttt{km-medium} (ms) & \texttt{sift-100k} (ms) \\",
        r"\midrule",
    ]
    for v in ORDER:
        s1 = float(r1[("km-small", v)]["compute_ms"])
        s2 = float(r1[("km-medium", v)]["compute_ms"])
        s3 = float(r1[("sift-100k", v)]["compute_ms"])
        if v == "hybrid":
            lines.append(rf"\textbf{{{VNAME[v]}}} & \textbf{{{s1:.3f}}} & \textbf{{{s2:.3f}}} & \textbf{{{s3:.3f}}} \\")
        else:
            lines.append(rf"{VNAME[v]} & {s1:.3f} & {s2:.3f} & {s3:.3f} \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_tex("tab_r1_methods.tex", "\n".join(lines))

    # 2. SIFT10M Strong Scaling table
    sc = {(r["method"], int(r["p"])): r for r in pk if r["group"] == "scale"}
    lines = [
        r"\begin{tabular}{lrrrrr}",
        r"\toprule",
        r"Phương pháp & $P$ & Compute (ms) & IQR (ms) & $S_P^{\text{int}}$ & $E_P^{\text{int}}$ (\%) \\",
        r"\midrule",
    ]
    for m in ["local", "cache_aware", "hybrid"]:
        for p in [1, 2, 4, 8, 16]:
            r = sc[(m, p)]
            cm = float(r["compute_median"])
            iq = float(r["compute_iqr"])
            sp = float(r["internal_speedup"])
            ef = float(r["internal_efficiency"]) * 100.0
            row = rf"{VNAME[m]} & {p} & {cm:.2f} & {iq:.2f} & {sp:.3f}$\times$ & {ef:.2f}\% \\"
            if m == "hybrid" and p in (8, 16):
                row = rf"\textbf{{{VNAME[m]}}} & \textbf{{{p}}} & \textbf{{{cm:.2f}}} & \textbf{{{iq:.2f}}} & \textbf{{{sp:.3f}$\times$}} & \textbf{{{ef:.2f}\%}} \\"
            lines.append(row)
        if m != "hybrid":
            lines.append(r"\midrule")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_tex("tab_sift10m_scaling.tex", "\n".join(lines))

    # 3. P12 Full Convergence table (6 datasets)
    fc = {r["ds"]: r for r in pk if r["group"] in ("full", "five", "ten") and r["method"] == "hybrid"}
    labels = [
        ("syn100", "Synthetic 100K (D=32)"),
        ("syn1m", "Synthetic 1M (D=32)"),
        ("s100", "SIFT100K (D=128)"),
        ("s1m", "SIFT1M (D=128)"),
        ("s5m", "SIFT5M (D=128)"),
        ("s10m", "SIFT10M (D=128)"),
    ]
    lines = [
        r"\begin{tabular}{lrrrrr}",
        r"\toprule",
        r"Dữ liệu & Vòng & Compute (s) & IQR (s) & RSS (MiB) & SSE cuối \\",
        r"\midrule",
    ]
    for k, lbl in labels:
        r = fc[k]
        it = int(r["iterations"])
        cs = float(r["compute_median"]) / 1000.0
        iq = float(r["compute_iqr"]) / 1000.0
        rss = float(r["peak_kib"]) / 1024.0
        sse = float(r["sse"])
        lines.append(rf"{lbl} & {it} & {cs:.3f} & {iq:.3f} & {rss:.1f} & \numprint{{{sse:.3e}}} \\" if False else rf"{lbl} & {it} & {cs:.3f} & {iq:.3f} & {rss:.1f} & ${sse:.3e}$ \\".replace("e+", r"\times 10^{").replace(" \\", "} \\") if "e+" in f"{sse:.3e}" else rf"{lbl} & {it} & {cs:.3f} & {iq:.3f} & {rss:.1f} & {sse:.3e} \\")
    # Clean scientific notation formatting properly
    lines = [
        r"\begin{tabular}{lrrrrr}",
        r"\toprule",
        r"Dữ liệu & Vòng & Compute (s) & IQR (s) & RSS (MiB) & SSE cuối \\",
        r"\midrule",
    ]
    for k, lbl in labels:
        r = fc[k]
        it = int(r["iterations"])
        cs = float(r["compute_median"]) / 1000.0
        iq = float(r["compute_iqr"]) / 1000.0
        rss = float(r["peak_kib"]) / 1024.0
        mant, exp = f"{float(r['sse']):.3e}".split("e")
        sse_tex = rf"${mant} \times 10^{{{int(exp)}}}$"
        lines.append(rf"{lbl} & {it} & {cs:.3f} & {iq:.3f} & {rss:.1f} & {sse_tex} \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_tex("tab_p12_convergence.tex", "\n".join(lines))

    # 4. 1M & 100K Convergence Comparison table
    cm = {(r["ds"], r["method"]): r for r in pk if r["group"] in ("full", "compare", "million")}
    lines = [
        r"\begin{tabular}{lrrrr}",
        r"\toprule",
        r"Phương pháp & Syn 100K (s) & SIFT 100K (s) & Syn 1M (s) & SIFT 1M (s) \\",
        r"\midrule",
    ]
    for m in ["atomic", "local", "cache_aware", "simd", "hybrid"]:
        vals = [float(cm[(d, m)]["compute_median"]) / 1000.0 for d in ("syn100", "s100", "syn1m", "s1m")]
        if m == "hybrid":
            lines.append(rf"\textbf{{{VNAME[m]}}} & \textbf{{{vals[0]:.3f}}} & \textbf{{{vals[1]:.3f}}} & \textbf{{{vals[2]:.3f}}} & \textbf{{{vals[3]:.3f}}} \\")
        else:
            lines.append(rf"{VNAME[m]} & {vals[0]:.3f} & {vals[1]:.3f} & {vals[2]:.3f} & {vals[3]:.3f} \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_tex("tab_conv_comparison.tex", "\n".join(lines))

    # 5. Ablation + Perf table (separate groups clearly!)
    ab = {r["build"]: r for r in pk if r["group"] == "ablate"}
    pf = {r["build"]: r for r in pk if r["group"] == "profile"}
    base_ms = float(ab["base"]["compute_median"])
    ab_list = [
        ("base", "Base (tile 128)"),
        ("nosimd", "Bỏ pragma SIMD"),
        ("unfused", "Tách hai lượt"),
        ("fresh", "Cấp lại scratch"),
        ("unaligned", "Không ép căn 64B"),
        ("serialmerge", "Merge tuần tự"),
        ("notile", "Tile = 1"),
        ("generic", "Đọc generic"),
        ("tile32", "Tile = 32"),
        ("tile64", "Tile = 64"),
        ("tile256", "Tile = 256"),
        ("tile512", "Tile = 512"),
        ("tile1024", "Tile = 1024"),
    ]
    lines = [
        r"\begin{tabular}{lrrrrr}",
        r"\toprule",
        r"Biến thể đối chứng & Compute (ms) & IQR (ms) & Chênh & Inst. (triệu) & IPC \\",
        r"\midrule",
    ]
    for k, lbl in ab_list:
        ms = float(ab[k]["compute_median"])
        iq = float(ab[k]["compute_iqr"])
        pct = (ms / base_ms - 1.0) * 100.0
        pct_tex = "0.0\\%" if k == "base" else rf"{pct:+.2f}\%".replace("-", "$-$")
        inst = float(pf[k]["instructions"]) / 1e6 if k in pf and pf[k]["instructions"] else 0.0
        ipc = float(pf[k]["IPC"]) if k in pf and pf[k]["IPC"] else 0.0
        lines.append(rf"{lbl} & {ms:.3f} & {iq:.3f} & {pct_tex} & {inst:.1f} & {ipc:.3f} \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_tex("tab_ablation_perf.tex", "\n".join(lines))

    # 6. Storage dtype table (SIFT10M)
    st = {r["dtype"]: r for r in pk if r["group"] == "storage"}
    lines = [
        r"\begin{tabular}{lrrrrrr}",
        r"\toprule",
        r"Dtype & Compute (ms) & Load (ms) & Total (ms) & RSS (GiB) & MinFlt & Chuẩn bị (s) \\",
        r"\midrule",
    ]
    for d in ["u8", "u16", "f16", "f32", "f64"]:
        r = st[d]
        lines.append(
            rf"\texttt{{{d}}} & {float(r['compute_median']):.2f} & {float(r['load_median']):.2f} & "
            rf"{float(r['total_median']):.2f} & {float(r['peak_kib'])/(1024*1024):.2f} & "
            rf"{int(float(r['minflt']))} & {float(r['conversion_s']):.2f} \\"
        )
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_tex("tab_storage_dtype.tex", "\n".join(lines))

    # 7. Layout × Backend table (SIFT100K & SIFT1M)
    ly = {(r["ds"], r["layout"], r["backend"]): r for r in pk if r["group"] == "layout"}
    lines = [
        r"\begin{tabular}{llrrr}",
        r"\toprule",
        r"Dataset & Layout & \texttt{memory} (ms) & \texttt{mmap} (ms) & \texttt{stream} (ms) \\",
        r"\midrule",
    ]
    for ds, dlbl in [("s100", "SIFT100K"), ("s1m", "SIFT1M")]:
        for layout in ["aos", "soa", "aosoa"]:
            lines.append(
                rf"{dlbl} & \texttt{{{layout}}} & {float(ly[(ds, layout, 'memory')]['total_median']):.2f} & "
                rf"{float(ly[(ds, layout, 'mmap')]['total_median']):.2f} & "
                rf"{float(ly[(ds, layout, 'stream')]['total_median']):.2f} \\"
            )
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_tex("tab_layout_backend.tex", "\n".join(lines))

    # 8. K grid fixed table
    kg = {(r["method"], int(r["k"])): r for r in pk if r["group"] == "kgrid"}
    lines = [
        r"\begin{tabular}{rrrrr}",
        r"\toprule",
        r"$K$ & P03 Atomic (ms) & P09 Cache (ms) & P12 Hybrid (ms) & SSE cuối (P12) \\",
        r"\midrule",
    ]
    for k in [4, 8, 16, 32, 64]:
        mant, exp = f"{float(kg[('hybrid', k)]['sse']):.3e}".split("e")
        lines.append(
            rf"{k} & {float(kg[('atomic', k)]['compute_median']):.2f} & "
            rf"{float(kg[('cache_aware', k)]['compute_median']):.2f} & "
            rf"{float(kg[('hybrid', k)]['compute_median']):.2f} & "
            rf"${mant} \times 10^{{{int(exp)}}}$ \\"
        )
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_tex("tab_kgrid.tex", "\n".join(lines))

    # 9. Silhouette table
    lines = [
        r"\begin{tabular}{rrrr}",
        r"\toprule",
        r"$K$ & Vòng hội tụ & SSE cuối & Silhouette mẫu (2.048 điểm) \\",
        r"\midrule",
    ]
    for o in sil["observations"]:
        mant, exp = f"{o['sse']:.3e}".split("e")
        lines.append(rf"{o['k']} & {o['iterations']} & ${mant} \times 10^{{{int(exp)}}}$ & {o['sampled_silhouette']:.5f} \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_tex("tab_silhouette.tex", "\n".join(lines))

    # 10. Affinity table
    aff = sorted([r for r in pk if r["group"] == "affinity"], key=lambda r: float(r["compute_median"]))
    lines = [
        r"\begin{tabular}{lrrr}",
        r"\toprule",
        r"Binding & $P$ & Median compute (ms) & IQR (ms) \\",
        r"\midrule",
    ]
    for r in aff:
        b = r["binding"].replace("_", r"\_")
        lines.append(rf"\texttt{{{b}}} & {r['p']} & {float(r['compute_median']):.3f} & {float(r['compute_iqr']):.3f} \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_tex("tab_affinity.tex", "\n".join(lines))

    # 11. Rocky-B Shape table
    sh = {(r["dataset"], r["variant"]): r for r in rb if r["round"] == "shape"}
    lines = [
        r"\begin{tabular}{lrrrrr}",
        r"\toprule",
        r"Dataset & $D$ & $K$ & P09 Cache (ms) & P12 Hybrid (ms) & P09/P12 \\",
        r"\midrule",
    ]
    for ds in ["km-d2", "km-d8", "km-imbalanced", "km-overlapping", "km-d128"]:
        p09 = float(sh[(ds, "cache_aware")]["compute_ms"])
        p12 = float(sh[(ds, "hybrid")]["compute_ms"])
        dsl = ds.replace("_", r"\_")
        lines.append(rf"\texttt{{{dsl}}} & {sh[(ds, 'hybrid')]['D']} & {sh[(ds, 'hybrid')]['k']} & {p09:.3f} & {p12:.3f} & {p09/p12:.2f}$\times$ \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_tex("tab_shape_workloads.tex", "\n".join(lines))

    print(f"Generated 11 LaTeX tables in {TAB_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
