#!/usr/bin/env python3
"""Generate verified publication-grade figures (PDF + PNG + CSV + metadata)."""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path
from typing import Any

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl-k89-docs")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
VERIFIED = ROOT / "results" / "kmeans" / "verified"
FIG_DIR = ROOT / "latex" / "generated" / "kmeans" / "figures"
SUM_DIR = ROOT / "latex" / "generated" / "kmeans" / "summaries"
INDEX_OUT = ROOT / "latex" / "generated" / "figure_index.json"

# HUST-aligned colorblind-conscious palette
HUST_BLUE = "#005a8c"
HUST_DARK = "#0b2e46"
TEAL = "#0f766e"
AMBER = "#c26d0a"
CRIMSON = "#b91c1c"
VIOLET = "#4f46e5"
SLATE = "#475569"
LIGHT_GRAY = "#cbd5e1"
MUTED_BG = "#f8fafc"

VARIANT_LABELS = {
    "assignment": "P01 Assignment",
    "critical": "P02 Critical",
    "atomic": "P03 Atomic",
    "lock": "P04 Lock",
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
VARIANT_ORDER = list(VARIANT_LABELS.keys())
METHOD_COLORS = {
    "atomic": CRIMSON,
    "local": SLATE,
    "cache_aware": TEAL,
    "simd": AMBER,
    "hybrid": HUST_BLUE,
    "critical": "#7c2d12",
    "lock": "#9333ea",
    "fused_reduction": VIOLET,
}
METHOD_MARKERS = {
    "atomic": "s",
    "local": "^",
    "cache_aware": "D",
    "simd": "v",
    "hybrid": "o",
}


def configure_style() -> None:
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Liberation Sans", "Noto Sans", "DejaVu Sans"],
        "axes.unicode_minus": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "axes.edgecolor": "#334155",
        "axes.linewidth": 0.85,
        "axes.titlesize": 11.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "xtick.labelsize": 8.8,
        "ytick.labelsize": 8.8,
        "legend.fontsize": 8.5,
        "legend.frameon": True,
        "legend.facecolor": "white",
        "legend.edgecolor": "#cbd5e1",
        "grid.color": "#e2e8f0",
        "grid.linewidth": 0.7,
        "axes.grid": True,
        "axes.axisbelow": True,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })


def save_fig(fig: plt.Figure, name: str, meta: dict[str, Any], index: list[dict[str, Any]]) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    pdf_path = FIG_DIR / f"{name}.pdf"
    png_path = FIG_DIR / f"{name}.png"
    fig.savefig(pdf_path, bbox_inches="tight", pad_inches=0.08)
    fig.savefig(png_path, dpi=220, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    entry = dict(meta)
    entry["id"] = name
    entry["pdf"] = str(pdf_path.relative_to(ROOT))
    entry["png"] = str(png_path.relative_to(ROOT))
    entry["status"] = "GENERATED"
    index.append(entry)


def write_csv(name: str, fieldnames: list[str], rows: list[dict[str, Any]]) -> str:
    SUM_DIR.mkdir(parents=True, exist_ok=True)
    out = SUM_DIR / f"{name}.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    return str(out.relative_to(ROOT))


def load_csv(rel: str) -> list[dict[str, str]]:
    with (VERIFIED / rel).open("r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main() -> int:
    configure_style()
    ra = load_csv("rocky89-a/official.csv")
    rb = load_csv("rocky89-b/official.csv")
    pk = load_csv("phase-k/checked.csv")
    with (VERIFIED / "phase-k" / "silhouette.json").open("r", encoding="utf-8") as f:
        sil = json.load(f)

    # Load raw samples for dispersion plot
    raw_by_id: dict[str, list[float]] = {}
    with (VERIFIED / "raw.jsonl").open("r", encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            if rec.get("warmup"):
                continue
            raw_by_id.setdefault(rec["id"], []).append(float(rec["result"]["timing_ms"]["compute"]))

    index: list[dict[str, Any]] = []

    # ------------------------------------------------------------------
    # FIG01: 14 methods on R1 (km-small, km-medium, sift-100k, P=4, 2 upd + final)
    # ------------------------------------------------------------------
    r1_ds = ["km-small", "km-medium", "sift-100k"]
    r1_titles = {"km-small": "km-small (N=10K, D=32)", "km-medium": "km-medium (N=100K, D=32)", "sift-100k": "sift-100k (N=100K, D=128)"}
    r1_data = {(r["dataset"], r["variant"]): r for r in ra if r["round"] == "r1"}
    csv_rows = []
    fig, axes = plt.subplots(1, 3, figsize=(12.2, 4.35), sharey=True)
    y = np.arange(len(VARIANT_ORDER))[::-1]
    for ax, ds in zip(axes, r1_ds):
        vals = [float(r1_data[(ds, v)]["compute_ms"]) for v in VARIANT_ORDER]
        mins = [float(r1_data[(ds, v)]["min_ms"]) for v in VARIANT_ORDER]
        maxs = [float(r1_data[(ds, v)]["max_ms"]) for v in VARIANT_ORDER]
        colors = [HUST_BLUE if v == "hybrid" else (CRIMSON if v in ("critical", "atomic", "lock") else (TEAL if v in ("cache_aware", "fused_reduction", "array_reduction") else "#64748b")) for v in VARIANT_ORDER]
        ax.barh(y, vals, color=colors, height=0.68, alpha=0.92, edgecolor="none")
        ax.errorbar(vals, y, xerr=[np.subtract(vals, mins), np.subtract(maxs, vals)], fmt="none", ecolor="#0f172a", elinewidth=0.9, capsize=2.0)
        ax.set_xscale("log")
        ax.set_title(r1_titles[ds], color=HUST_DARK, pad=8)
        ax.set_xlabel("Median compute (ms, thang log)")
        best = min(vals)
        for yi, v, val, mxv in zip(y, VARIANT_ORDER, vals, maxs):
            if v == "hybrid" or val == best:
                ax.text(mxv * 1.12, yi, f"{val:.2f}" if val < 10 else f"{val:.1f}", va="center", fontsize=7.4, fontweight="bold", color=HUST_BLUE)
            csv_rows.append({"dataset": ds, "variant": v, "compute_ms": f"{val:.3f}", "min_ms": f"{mins[len(VARIANT_ORDER)-1-yi]:.3f}", "max_ms": f"{maxs[len(VARIANT_ORDER)-1-yi]:.3f}", "iqr_ms": r1_data[(ds, v)]["iqr_ms"]})
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.set_xlim(right=max(maxs) * 2.2)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels([VARIANT_LABELS[v] for v in VARIANT_ORDER])
    axes[0].grid(axis="y", visible=False)
    for ax in axes[1:]:
        ax.grid(axis="y", visible=False)
    fig.suptitle("So sánh 14 phương pháp song song (P=4, K=8, 2 updates + gán cuối, tâm cố định)", fontsize=12, fontweight="bold", color=HUST_DARK, y=1.02)
    csv_rel = write_csv("fig01_methods_r1", ["dataset", "variant", "compute_ms", "min_ms", "max_ms", "iqr_ms"], csv_rows)
    save_fig(fig, "fig01_methods_r1", {
        "question": "Runtime của 14 phương pháp trên cùng workload P=4, K=8",
        "source": "results/kmeans/verified/rocky89-a/official.csv",
        "run_id": "rocky89-a (round=r1)",
        "dataset": "km-small, km-medium, sift-100k",
        "config": "P=4, K=8, 2 updates + final assignment, fixed first-K centers",
        "metric": "Median compute time (ms), thanh sai số min–max",
        "valid_runs": 5,
        "filters": "round == 'r1'",
        "limitations": "Không phải hội tụ; không phải sequential speedup",
        "summary_csv": csv_rel,
    }, index)

    # ------------------------------------------------------------------
    # FIG02: Sync family comparison (P02, P03, P04, P05, P07, P09, P12)
    # ------------------------------------------------------------------
    sync_vars = ["critical", "atomic", "lock", "local", "fused_reduction", "cache_aware", "hybrid"]
    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    x = np.arange(len(r1_ds))
    width = 0.115
    for idx_v, v in enumerate(sync_vars):
        vals = [float(r1_data[(ds, v)]["compute_ms"]) for ds in r1_ds]
        offset = (idx_v - (len(sync_vars) - 1) / 2) * width
        color = METHOD_COLORS.get(v, SLATE)
        bars = ax.bar(x + offset, vals, width=width * 0.92, label=VARIANT_LABELS[v], color=color, alpha=0.92)
        if v == "hybrid":
            for b, val in zip(bars, vals):
                ax.text(b.get_x() + b.get_width() / 2, val * 1.15, f"{val:.1f}" if val >= 10 else f"{val:.2f}", ha="center", va="bottom", fontsize=7.0, fontweight="bold", color=HUST_BLUE, rotation=90)
    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels([r1_titles[ds] for ds in r1_ds])
    ax.set_ylabel("Median compute (ms, thang log)")
    ax.set_title("Chi phí đồng bộ: Critical / Atomic / Lock so với họ Reduction (P=4, K=8)", color=HUST_DARK, pad=10)
    ax.legend(ncol=4, loc="upper left", bbox_to_anchor=(0, 1.0))
    ax.set_ylim(top=ax.get_ylim()[1] * 3.0)
    ax.grid(axis="x", visible=False)
    save_fig(fig, "fig02_sync_comparison", {
        "question": "Chênh lệch hiệu năng giữa các cơ chế xử lý race condition",
        "source": "results/kmeans/verified/rocky89-a/official.csv",
        "run_id": "rocky89-a (round=r1)",
        "dataset": "km-small, km-medium, sift-100k",
        "config": "P=4, K=8, 2 updates + final",
        "metric": "Median compute time (ms)",
        "valid_runs": 5,
        "filters": "round == 'r1' and variant in sync family",
        "limitations": "Không có lock-wait/contention counter; P12 khác cả kernel khoảng cách",
        "summary_csv": csv_rel,
    }, index)

    # ------------------------------------------------------------------
    # FIG03, FIG04, FIG05: SIFT10M Strong scaling (group=scale)
    # ------------------------------------------------------------------
    scale_rows = [r for r in pk if r["group"] == "scale"]
    threads = [1, 2, 4, 8, 16]
    sc_methods = ["local", "cache_aware", "hybrid"]
    sc_map = {(r["method"], int(r["p"])): r for r in scale_rows}
    sc_csv = []
    for m in sc_methods:
        for p in threads:
            r = sc_map[(m, p)]
            sc_csv.append({
                "method": m, "p": p,
                "compute_ms": r["compute_median"], "min_ms": r["compute_min"], "max_ms": r["compute_max"], "iqr_ms": r["compute_iqr"],
                "internal_speedup": r["internal_speedup"], "internal_efficiency": r["internal_efficiency"],
            })
    sc_csv_rel = write_csv("fig03_05_sift10m_scale", ["method", "p", "compute_ms", "min_ms", "max_ms", "iqr_ms", "internal_speedup", "internal_efficiency"], sc_csv)

    # FIG03 runtime
    fig, ax = plt.subplots(figsize=(7.6, 4.1))
    for m in sc_methods:
        vals = [float(sc_map[(m, p)]["compute_median"]) / 1000.0 for p in threads]
        iqr = [float(sc_map[(m, p)]["compute_iqr"]) / 1000.0 for p in threads]
        ax.errorbar(threads, vals, yerr=[np.array(iqr) / 2, np.array(iqr) / 2], label=VARIANT_LABELS[m], color=METHOD_COLORS[m], marker=METHOD_MARKERS[m], markersize=6.5, linewidth=2.1, capsize=3)
        for p, v in zip(threads, vals):
            if m == "hybrid":
                ax.annotate(f"{v:.2f}s", (p, v), textcoords="offset points", xytext=(0, -14), ha="center", fontsize=7.6, fontweight="bold", color=HUST_BLUE)
    ax.axvspan(8, 16.6, color="#f1f5f9", alpha=0.85, zorder=0)
    ax.axvline(8, color="#94a3b8", linestyle="--", linewidth=1.0)
    ax.text(12.2, ax.get_ylim()[1] * 0.90, "Vùng SMT\n(P > 8 lõi vật lý)", ha="center", va="top", fontsize=7.8, color="#475569")
    ax.set_xticks(threads)
    ax.set_xlabel("Số luồng P")
    ax.set_ylabel("Median compute (giây)")
    ax.set_ylim(bottom=0)
    ax.set_title("SIFT10M: Thời gian compute theo số luồng (K=8, D=128, 1 update + gán cuối)", color=HUST_DARK, pad=10)
    ax.legend(loc="upper right")
    save_fig(fig, "fig03_scaling_runtime", {
        "question": "Thời gian compute thay đổi thế nào khi tăng P từ 1 đến 16 trên SIFT10M?",
        "source": "results/kmeans/verified/phase-k/checked.csv",
        "run_id": "phase-k/scale (job 06e2aff13e0c)",
        "dataset": "SIFT10M (u8 AoS mmap, D=128)",
        "config": "K=8, 1 update + final assignment, fixed first-K centers",
        "metric": "Median compute (s) ± IQR/2",
        "valid_runs": 5,
        "filters": "group == 'scale'",
        "limitations": "Không phải thời gian hội tụ; mẫu P05 P=8 số 2 có tác vụ nền trên CPU 15",
        "summary_csv": sc_csv_rel,
    }, index)

    # FIG04 speedup
    fig, ax = plt.subplots(figsize=(7.6, 4.1))
    ax.plot([1, 8], [1, 8], color="#94a3b8", linestyle=":", linewidth=1.4, label="Tuyến tính lý tưởng (≤8 lõi)")
    for m in sc_methods:
        vals = [float(sc_map[(m, p)]["internal_speedup"]) for p in threads]
        ax.plot(threads, vals, label=VARIANT_LABELS[m], color=METHOD_COLORS[m], marker=METHOD_MARKERS[m], markersize=6.5, linewidth=2.1)
        if m == "hybrid":
            for p, v in zip(threads, vals):
                if p > 1:
                    ax.annotate(f"{v:.2f}×", (p, v), textcoords="offset points", xytext=(-2, 8), ha="center", fontsize=7.6, fontweight="bold", color=HUST_BLUE)
    ax.axvspan(8, 16.6, color="#f1f5f9", alpha=0.85, zorder=0)
    ax.axvline(8, color="#94a3b8", linestyle="--", linewidth=1.0)
    ax.set_xticks(threads)
    ax.set_ylim(0, 8.8)
    ax.set_xlabel("Số luồng P")
    ax.set_ylabel("Internal speedup $S_P = T_1 / T_P$")
    ax.set_title("SIFT10M: Internal speedup theo số luồng (so với P=1 của cùng phương pháp)", color=HUST_DARK, pad=10)
    ax.legend(loc="upper left")
    save_fig(fig, "fig04_scaling_speedup", {
        "question": "Internal speedup trên SIFT10M của P05, P09, P12",
        "source": "results/kmeans/verified/phase-k/checked.csv",
        "run_id": "phase-k/scale",
        "dataset": "SIFT10M",
        "config": "K=8, D=128, 1 update + final",
        "metric": "Internal speedup T_1/T_P (không phải sequential speedup)",
        "valid_runs": 5,
        "filters": "group == 'scale'",
        "limitations": "Không thay thế baseline tuần tự của TV2",
        "summary_csv": sc_csv_rel,
    }, index)

    # FIG05 efficiency
    fig, ax = plt.subplots(figsize=(7.6, 4.1))
    for m in sc_methods:
        vals = [float(sc_map[(m, p)]["internal_efficiency"]) * 100.0 for p in threads]
        ax.plot(threads, vals, label=VARIANT_LABELS[m], color=METHOD_COLORS[m], marker=METHOD_MARKERS[m], markersize=6.5, linewidth=2.1)
        if m == "hybrid":
            for p, v in zip(threads, vals):
                ax.annotate(f"{v:.1f}%", (p, v), textcoords="offset points", xytext=(0, -13), ha="center", fontsize=7.6, fontweight="bold", color=HUST_BLUE)
    ax.axvspan(8, 16.6, color="#f1f5f9", alpha=0.85, zorder=0)
    ax.axvline(8, color="#94a3b8", linestyle="--", linewidth=1.0)
    ax.set_xticks(threads)
    ax.set_ylim(0, 112)
    ax.set_xlabel("Số luồng P")
    ax.set_ylabel("Internal efficiency $E_P = S_P / P$ (%)")
    ax.set_title("SIFT10M: Internal parallel efficiency theo số luồng", color=HUST_DARK, pad=10)
    ax.legend(loc="upper right")
    save_fig(fig, "fig05_scaling_efficiency", {
        "question": "Hiệu suất song song nội bộ suy giảm ra sao khi tăng P?",
        "source": "results/kmeans/verified/phase-k/checked.csv",
        "run_id": "phase-k/scale",
        "dataset": "SIFT10M",
        "config": "K=8, D=128, 1 update + final",
        "metric": "Internal efficiency (%)",
        "valid_runs": 5,
        "filters": "group == 'scale'",
        "limitations": "Phản ánh so với P=1 của cùng phương pháp; P=16 dùng SMT",
        "summary_csv": sc_csv_rel,
    }, index)

    # ------------------------------------------------------------------
    # FIG06: P12 full convergence scaling vs N (synth vs SIFT)
    # ------------------------------------------------------------------
    conv_p12 = {r["ds"]: r for r in pk if r["group"] in ("full", "five", "ten") and r["method"] == "hybrid"}
    sift_n = [("s100", 1e5), ("s1m", 1e6), ("s5m", 5e6), ("s10m", 1e7)]
    syn_n = [("syn100", 1e5), ("syn1m", 1e6)]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.0))
    xs_s = [n for _, n in sift_n]
    ys_s = [float(conv_p12[k]["compute_median"]) / 1000.0 for k, _ in sift_n]
    it_s = [int(conv_p12[k]["iterations"]) for k, _ in sift_n]
    xs_y = [n for _, n in syn_n]
    ys_y = [float(conv_p12[k]["compute_median"]) / 1000.0 for k, _ in syn_n]
    it_y = [int(conv_p12[k]["iterations"]) for k, _ in syn_n]

    ax1.plot(xs_s, ys_s, marker="o", linewidth=2.2, color=HUST_BLUE, label="SIFT (D=128)")
    ax1.plot(xs_y, ys_y, marker="s", linewidth=2.2, color=TEAL, label="Synthetic (D=32)")
    for xv, yv, itv in zip(xs_s, ys_s, it_s):
        ax1.annotate(f"{yv:.1f}s\n({itv}v)", (xv, yv), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=7.4, color=HUST_BLUE)
    for xv, yv, itv in zip(xs_y, ys_y, it_y):
        ax1.annotate(f"{yv:.2f}s ({itv}v)", (xv, yv), textcoords="offset points", xytext=(6, -13), ha="center", fontsize=7.4, color=TEAL)
    ax1.set_xscale("log")
    ax1.set_yscale("log")
    ax1.set_xlabel("Số điểm dữ liệu N (thang log)")
    ax1.set_ylabel("Median compute hội tụ (s, thang log)")
    ax1.set_title("Tổng thời gian đến hội tụ (P=8, K=8)", color=HUST_DARK)
    ax1.legend(loc="upper left")

    # Per-iteration normalized compute time (ms / iter)
    per_s = [float(conv_p12[k]["compute_median"]) / int(conv_p12[k]["iterations"]) for k, _ in sift_n]
    per_y = [float(conv_p12[k]["compute_median"]) / int(conv_p12[k]["iterations"]) for k, _ in syn_n]
    ax2.plot(xs_s, per_s, marker="o", linewidth=2.2, color=HUST_BLUE, label="SIFT (D=128)")
    ax2.plot(xs_y, per_y, marker="s", linewidth=2.2, color=TEAL, label="Synthetic (D=32)")
    for xv, yv in zip(xs_s, per_s):
        ax2.annotate(f"{yv:.1f}", (xv, yv), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=7.5, color=HUST_BLUE)
    for xv, yv in zip(xs_y, per_y):
        ax2.annotate(f"{yv:.2f}", (xv, yv), textcoords="offset points", xytext=(4, -12), ha="center", fontsize=7.5, color=TEAL)
    ax2.set_xscale("log")
    ax2.set_yscale("log")
    ax2.set_xlabel("Số điểm dữ liệu N (thang log)")
    ax2.set_ylabel("Compute trung bình / vòng (ms, thang log)")
    ax2.set_title("Chi phí xấp xỉ mỗi vòng lặp (bao gồm 1/I gán cuối)", color=HUST_DARK)
    ax2.legend(loc="upper left")

    n_rows = [
        {"dataset": k, "N": int(n), "D": int(conv_p12[k]["d"]), "iterations": int(conv_p12[k]["iterations"]),
         "compute_s": f"{float(conv_p12[k]['compute_median'])/1000:.3f}", "iqr_s": f"{float(conv_p12[k]['compute_iqr'])/1000:.3f}",
         "sse": conv_p12[k]["sse"], "peak_kib": conv_p12[k]["peak_kib"]}
        for k, n in (syn_n + sift_n)
    ]
    n_csv = write_csv("fig06_p12_conv_n", ["dataset", "N", "D", "iterations", "compute_s", "iqr_s", "sse", "peak_kib"], n_rows)
    save_fig(fig, "fig06_scaling_n_p12", {
        "question": "P12 Hybrid mở rộng theo N ra sao khi chạy đến hội tụ đầy đủ?",
        "source": "results/kmeans/verified/phase-k/checked.csv",
        "run_id": "phase-k/{full,five,ten}",
        "dataset": "syn100, syn1m, s100, s1m, s5m, s10m",
        "config": "P=8, K=8, tol=1e-4, max_iter=600, fixed first-K centers",
        "metric": "Median compute (s) và compute/iterations (ms)",
        "valid_runs": 5,
        "filters": "group in {full,five,ten} and method == hybrid",
        "limitations": "Không so trực tiếp D=32 với D=128 như chỉ đổi N; số vòng I không đơn điệu theo N",
        "summary_csv": n_csv,
    }, index)

    # ------------------------------------------------------------------
    # FIG08: K sweep on SIFT100K (group=kgrid, P=8, 2 updates + final)
    # ------------------------------------------------------------------
    kgrid = [r for r in pk if r["group"] == "kgrid"]
    ks = [4, 8, 16, 32, 64]
    kg_map = {(r["method"], int(r["k"])): r for r in kgrid}
    fig, ax = plt.subplots(figsize=(7.6, 4.0))
    for m in ["atomic", "cache_aware", "hybrid"]:
        vals = [float(kg_map[(m, k)]["compute_median"]) for k in ks]
        iqr = [float(kg_map[(m, k)]["compute_iqr"]) for k in ks]
        ax.errorbar(ks, vals, yerr=[np.array(iqr)/2, np.array(iqr)/2], label=VARIANT_LABELS[m], color=METHOD_COLORS[m], marker=METHOD_MARKERS[m], markersize=6.5, linewidth=2.1, capsize=3)
        if m == "hybrid":
            for k, v in zip(ks, vals):
                ax.annotate(f"{v:.1f}", (k, v), textcoords="offset points", xytext=(0, -13), ha="center", fontsize=7.5, fontweight="bold", color=HUST_BLUE)
    ax.set_xticks(ks)
    ax.set_xlabel("Số cụm K")
    ax.set_ylabel("Median compute (ms)")
    ax.set_ylim(bottom=0)
    ax.set_title("SIFT100K: Ảnh hưởng của K (P=8, D=128, 2 updates + gán cuối)", color=HUST_DARK, pad=10)
    ax.legend(loc="upper left")
    kg_csv = write_csv("fig08_k_sweep", ["method", "k", "compute_ms", "iqr_ms", "sse"], [
        {"method": m, "k": k, "compute_ms": kg_map[(m, k)]["compute_median"], "iqr_ms": kg_map[(m, k)]["compute_iqr"], "sse": kg_map[(m, k)]["sse"]}
        for m in ["atomic", "cache_aware", "hybrid"] for k in ks
    ])
    save_fig(fig, "fig08_k_sweep", {
        "question": "Thời gian compute tăng ra sao khi K từ 4 đến 64 trên cùng SIFT100K?",
        "source": "results/kmeans/verified/phase-k/checked.csv",
        "run_id": "phase-k/kgrid (job 82358112fb67)",
        "dataset": "SIFT100K (D=128)",
        "config": "P=8, K in {4,8,16,32,64}, 2 updates + final",
        "metric": "Median compute (ms)",
        "valid_runs": 5,
        "filters": "group == 'kgrid'",
        "limitations": "Không phải hội tụ; P03 K=4 chậm hơn K=8 (giả thuyết contention chưa đo bằng lock counter)",
        "summary_csv": kg_csv,
    }, index)

    # ------------------------------------------------------------------
    # FIG09: Diverse shapes (rocky89-b/shape, P=8, 2 updates + final)
    # ------------------------------------------------------------------
    shape_rows = [r for r in rb if r["round"] == "shape"]
    shape_order = [
        ("km-d2", "D=2, K=4"),
        ("km-d8", "D=8, K=16"),
        ("km-imbalanced", "Imbal. (K=32)"),
        ("km-overlapping", "Overlap (K=64)"),
        ("km-d128", "D=128, K=8"),
    ]
    sh_map = {(r["dataset"], r["variant"]): r for r in shape_rows}
    fig, ax = plt.subplots(figsize=(8.0, 4.0))
    x = np.arange(len(shape_order))
    w = 0.34
    for i_m, m in enumerate(["cache_aware", "hybrid"]):
        vals = [float(sh_map[(ds, m)]["compute_ms"]) for ds, _ in shape_order]
        ax.bar(x + (i_m - 0.5) * w, vals, width=w * 0.92, label=VARIANT_LABELS[m], color=METHOD_COLORS[m])
        for xi, v in zip(x + (i_m - 0.5) * w, vals):
            ax.text(xi, v * 1.03, f"{v:.1f}", ha="center", va="bottom", fontsize=7.2, color=METHOD_COLORS[m], fontweight="bold" if m == "hybrid" else "normal")
    ax.set_xticks(x)
    ax.set_xticklabels([lbl for _, lbl in shape_order])
    ax.set_ylabel("Median compute (ms)")
    ax.set_title("So sánh P09 và P12 trên các cấu hình hình dạng đa dạng (P=8, 2 updates + final)", color=HUST_DARK, pad=10)
    ax.legend(loc="upper left")
    ax.grid(axis="x", visible=False)
    save_fig(fig, "fig09_shape_workloads", {
        "question": "P12 có duy trì ưu thế so với P09 trên các hình dạng dữ liệu lệch/chồng lấn?",
        "source": "results/kmeans/verified/rocky89-b/official.csv",
        "run_id": "rocky89-b (round=shape)",
        "dataset": "km-d2, km-d8, km-imbalanced, km-overlapping, km-d128",
        "config": "P=8, 2 updates + final (nhiều biến D/K/phân bố đổi đồng thời)",
        "metric": "Median compute (ms)",
        "valid_runs": 5,
        "filters": "round == 'shape'",
        "limitations": "Không cô lập riêng D, K hay độ lệch phân bố",
        "summary_csv": "results/kmeans/verified/rocky89-b/official.csv",
    }, index)

    # ------------------------------------------------------------------
    # FIG12 & FIG13: Full convergence comparison 1M and 100K
    # ------------------------------------------------------------------
    conv_methods = ["atomic", "local", "cache_aware", "simd", "hybrid"]
    cm_map = {(r["ds"], r["method"]): r for r in pk if r["group"] in ("full", "compare", "million")}

    for fig_id, pairs, title, fname in [
        ("fig12_conv_1m", [("syn1m", "Synthetic 1M (D=32, 286 vòng)"), ("s1m", "SIFT1M (D=128, 497 vòng)")],
         "Hội tụ đầy đủ trên tập 1 triệu điểm (P=8, K=8, tol=1e-4)", "fig12_conv_1m"),
        ("fig13_conv_100k", [("syn100", "Synthetic 100K (D=32, 188 vòng)"), ("s100", "SIFT100K (D=128, 171 vòng)")],
         "Hội tụ đầy đủ trên tập 100 nghìn điểm (P=8, K=8, tol=1e-4)", "fig13_conv_100k"),
    ]:
        fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.0))
        c_rows = []
        for ax, (ds, sub) in zip(axes, pairs):
            vals = [float(cm_map[(ds, m)]["compute_median"]) / 1000.0 for m in conv_methods]
            iqr = [float(cm_map[(ds, m)]["compute_iqr"]) / 1000.0 for m in conv_methods]
            colors = [METHOD_COLORS[m] for m in conv_methods]
            xm = np.arange(len(conv_methods))
            bars = ax.bar(xm, vals, color=colors, width=0.62, yerr=[np.array(iqr)/2, np.array(iqr)/2], capsize=3, error_kw={"elinewidth": 1.0})
            for b, v in zip(bars, vals):
                ax.text(b.get_x() + b.get_width() / 2, v + max(vals) * 0.025, f"{v:.2f}s" if v < 10 else f"{v:.1f}s", ha="center", va="bottom", fontsize=7.9, fontweight="bold")
            ax.set_xticks(xm)
            ax.set_xticklabels([VARIANT_LABELS[m].replace(" ", "\n", 1) for m in conv_methods], fontsize=8.0)
            ax.set_ylabel("Median compute (giây)")
            ax.set_title(sub, color=HUST_DARK)
            ax.set_ylim(0, max(vals) * 1.18)
            ax.grid(axis="x", visible=False)
            for m, v, iq in zip(conv_methods, vals, iqr):
                c_rows.append({"dataset": ds, "method": m, "iterations": cm_map[(ds, m)]["iterations"], "compute_s": f"{v:.3f}", "iqr_s": f"{iq:.3f}", "sse": cm_map[(ds, m)]["sse"]})
        fig.suptitle(title, fontsize=11.8, fontweight="bold", color=HUST_DARK, y=1.02)
        c_csv = write_csv(fname, ["dataset", "method", "iterations", "compute_s", "iqr_s", "sse"], c_rows)
        save_fig(fig, fig_id, {
            "question": f"So sánh thời gian đến hội tụ đầy đủ: {title}",
            "source": "results/kmeans/verified/phase-k/checked.csv",
            "run_id": "phase-k/{full,compare,million}",
            "dataset": ", ".join(p[0] for p in pairs),
            "config": "P=8, K=8, tol=1e-4, max_iter=600, fixed first-K centers",
            "metric": "Median compute (s) ± IQR/2",
            "valid_runs": 5,
            "filters": "group in {full,compare,million}",
            "limitations": "Không xen kẽ thời điểm giữa nhóm full và nhóm million/compare; không thay sequential baseline",
            "summary_csv": c_csv,
        }, index)

    # ------------------------------------------------------------------
    # FIG14: Normalized SSE traces from traces.csv joined to checked.csv
    # ------------------------------------------------------------------
    trace_rows = load_csv("phase-k/traces.csv")
    gc_to_info = {(r["group"], r["cell"]): r for r in pk}
    fig, ax = plt.subplots(figsize=(8.2, 4.1))
    trace_map: dict[str, dict[int, list[float]]] = {}
    for r in trace_rows:
        info = gc_to_info.get((r["group"], r["cell"]))
        if not info:
            continue
        if info["group"] in ("full", "five", "ten") and info["method"] == "hybrid":
            ds_col = info["ds"]
            if ds_col in ("s100", "s1m", "s5m", "s10m", "syn100", "syn1m") and r["rep"] == "1":
                trace_map.setdefault(ds_col, {}).setdefault(int(r["update"]), []).append(float(r["sse_after_update"]))
    pal = {"syn100": "#0f766e", "syn1m": "#14b8a6", "s100": "#64748b", "s1m": "#d97706", "s5m": "#4f46e5", "s10m": HUST_BLUE}
    lbl = {"syn100": "Synthetic 100K (188v)", "syn1m": "Synthetic 1M (286v)", "s100": "SIFT100K (171v)", "s1m": "SIFT1M (497v)", "s5m": "SIFT5M (368v)", "s10m": "SIFT10M (377v)"}
    for ds in ["syn100", "syn1m", "s100", "s1m", "s5m", "s10m"]:
        by_it = trace_map.get(ds)
        if not by_it:
            continue
        xs = sorted(by_it)
        ys = [float(np.median(by_it[i])) for i in xs]
        y0 = ys[0]
        yn = [v / y0 for v in ys]
        ax.plot(xs, yn, label=lbl[ds], color=pal[ds], linewidth=2.2 if ds == "s10m" else 1.55)
    ax.set_xlabel("Số vòng lặp Lloyd")
    ax.set_ylabel("SSE chuẩn hóa ($\\mathrm{SSE}_t / \\mathrm{SSE}_1$)")
    ax.set_title("Đường cong giảm SSE khi hội tụ — P12 Hybrid (P=8, K=8, tol=1e-4)", color=HUST_DARK, pad=10)
    ax.legend(loc="upper right", ncol=2, fontsize=8.0)
    save_fig(fig, "fig14_sse_traces", {
        "question": "SSE hội tụ theo vòng lặp của P12 trên các quy mô dữ liệu",
        "source": "results/kmeans/verified/phase-k/traces.csv + checked.csv",
        "run_id": "phase-k/{full,five,ten}",
        "dataset": "syn100, syn1m, s100, s1m, s5m, s10m",
        "config": "P=8, K=8, tol=1e-4, fixed first-K centers, rep=1",
        "metric": "Normalized SSE_t / SSE_1 (trace đo sau update, trên nhãn cũ)",
        "valid_runs": 1,
        "filters": "group in {full,five,ten}, method == hybrid, rep == 1",
        "limitations": "Chuẩn hóa để so sánh tốc độ giảm tương đối; SSE tuyệt đối khác bậc độ lớn giữa Synthetic và SIFT",
        "summary_csv": "results/kmeans/verified/phase-k/traces.csv",
    }, index)

    # ------------------------------------------------------------------
    # FIG15: Silhouette & SSE vs K on SIFT100K (silhouette.json)
    # ------------------------------------------------------------------
    obs = sil["observations"]
    ks_s = [o["k"] for o in obs]
    sils = [o["sampled_silhouette"] for o in obs]
    sses = [o["sse"] / 1e9 for o in obs]
    iters_k = [o["iterations"] for o in obs]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 3.8))
    ax1.plot(ks_s, sils, marker="o", color=HUST_BLUE, linewidth=2.2, markersize=7)
    for k, v in zip(ks_s, sils):
        ax1.annotate(f"{v:.4f}", (k, v), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.0, color=HUST_BLUE, fontweight="bold")
    ax1.set_xticks(ks_s)
    ax1.set_ylim(0, 0.072)
    ax1.set_xlabel("Số cụm K")
    ax1.set_ylabel("Silhouette mẫu (2.048 điểm, seed 89)")
    ax1.set_title("Silhouette thăm dò theo K (SIFT100K)", color=HUST_DARK)

    ax2.plot(ks_s, sses, marker="s", color=AMBER, linewidth=2.2, markersize=7)
    for k, v, itv in zip(ks_s, sses, iters_k):
        ax2.annotate(f"{v:.2f}B\n({itv}v)", (k, v), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=7.6, color="#92400e")
    ax2.set_xticks(ks_s)
    ax2.set_ylim(7.8, 13.0)
    ax2.set_xlabel("Số cụm K")
    ax2.set_ylabel("SSE cuối khi hội tụ (tỷ, $\\times 10^9$)")
    ax2.set_title("SSE cuối giảm đơn điệu theo K (không đủ chọn K)", color=HUST_DARK)
    save_fig(fig, "fig15_silhouette_k", {
        "question": "Silhouette và SSE cuối biến thiên ra sao theo K trên SIFT100K?",
        "source": "results/kmeans/verified/phase-k/silhouette.json",
        "run_id": "phase-k/{full,kconv}",
        "dataset": "SIFT100K (mẫu 2.048 điểm cố định, seed 89)",
        "config": "P12 Hybrid, P=8, tol=1e-4, fixed first-K centers",
        "metric": "Sampled Euclidean Silhouette & Final SSE",
        "valid_runs": 1,
        "filters": "all observations",
        "limitations": "Chỉ là thăm dò trên mẫu con 1 seed; không kết luận K=4 hay K=8 là tối ưu",
        "summary_csv": "results/kmeans/verified/phase-k/silhouette.json",
    }, index)

    # ------------------------------------------------------------------
    # FIG16: Controlled ablation P12 (group=ablate)
    # ------------------------------------------------------------------
    ab_map = {r["build"]: r for r in pk if r["group"] == "ablate"}
    ab_order = [
        ("unaligned", "Không ép căn 64B"),
        ("base", "Base (tile 128)"),
        ("generic", "Đọc generic (bỏ ptr u8)"),
        ("unfused", "Tách hai lượt"),
        ("fresh", "Cấp lại scratch"),
        ("notile", "Tile = 1"),
        ("serialmerge", "Merge tuần tự"),
        ("nosimd", "Bỏ pragma SIMD"),
    ]
    base_ms = float(ab_map["base"]["compute_median"])
    fig, ax = plt.subplots(figsize=(8.6, 4.1))
    ya = np.arange(len(ab_order))[::-1]
    vals = [float(ab_map[k]["compute_median"]) for k, _ in ab_order]
    iqrs = [float(ab_map[k]["compute_iqr"]) for k, _ in ab_order]
    colors = [HUST_BLUE if k == "base" else (CRIMSON if k == "nosimd" else (TEAL if v < base_ms else "#64748b")) for (k, _), v in zip(ab_order, vals)]
    ax.barh(ya, vals, color=colors, height=0.62, xerr=[np.array(iqrs)/2, np.array(iqrs)/2], capsize=2.8, error_kw={"elinewidth": 1.0})
    ax.axvline(base_ms, color=HUST_BLUE, linestyle="--", linewidth=1.1, alpha=0.8)
    for yi, (k, _), v in zip(ya, ab_order, vals):
        pct = (v / base_ms - 1.0) * 100.0
        tag = "mốc" if k == "base" else f"{pct:+.1f}%"
        ax.text(v + iqrs[len(ab_order)-1-yi]/2 + 1.8, yi, f"{v:.1f} ms ({tag})", va="center", fontsize=8.0, fontweight="bold" if k in ("base", "nosimd") else "normal")
    ax.set_yticks(ya)
    ax.set_yticklabels([lbl for _, lbl in ab_order])
    ax.set_xlim(0, max(vals) * 1.38)
    ax.set_xlabel("Median compute (ms) ± IQR/2")
    ax.set_title("Ablation kiểm soát từng yếu tố của P12 (SIFT100K, P=8, K=8, 4 updates + final)", color=HUST_DARK, pad=10)
    ax.grid(axis="y", visible=False)
    save_fig(fig, "fig16_ablation_p12", {
        "question": "Yếu tố kỹ thuật nào tạo chênh lệch rõ nhất trong P12?",
        "source": "results/kmeans/verified/phase-k/checked.csv",
        "run_id": "phase-k/ablate (job 66eb18410c7a)",
        "dataset": "SIFT100K (D=128)",
        "config": "P=8, K=8, 4 updates + final, tách riêng timing (không trộn perf)",
        "metric": "Median compute (ms) ± IQR/2, % so với base",
        "valid_runs": 5,
        "filters": "group == 'ablate', exclude tile variants except base/notile",
        "limitations": "Bỏ pragma SIMD vẫn cho phép auto-vectorization; nhiều chênh lệch nhỏ nằm trong IQR",
        "summary_csv": "results/kmeans/verified/phase-k/checked.csv",
    }, index)

    # ------------------------------------------------------------------
    # FIG17: Tile size sweep (1, 32, 64, 128, 256, 512, 1024)
    # ------------------------------------------------------------------
    tiles = [("notile", 1), ("tile32", 32), ("tile64", 64), ("base", 128), ("tile256", 256), ("tile512", 512), ("tile1024", 1024)]
    fig, ax = plt.subplots(figsize=(7.6, 3.9))
    xt = np.arange(len(tiles))
    vt = [float(ab_map[k]["compute_median"]) for k, _ in tiles]
    it = [float(ab_map[k]["compute_iqr"]) for k, _ in tiles]
    colors = [HUST_BLUE if sz == 128 else "#64748b" for _, sz in tiles]
    bars = ax.bar(xt, vt, color=colors, width=0.58, yerr=[np.array(it)/2, np.array(it)/2], capsize=3)
    ax.axhline(base_ms, color=HUST_BLUE, linestyle="--", linewidth=1.0, alpha=0.75)
    for b, v in zip(bars, vt):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.9, f"{v:.1f}", ha="center", va="bottom", fontsize=7.9, fontweight="bold")
    ax.set_xticks(xt)
    ax.set_xticklabels([str(sz) for _, sz in tiles])
    ax.set_xlabel("Kích thước tile (số điểm/tile; mốc hiện tại = 128)")
    ax.set_ylabel("Median compute (ms) ± IQR/2")
    ax.set_ylim(0, max(vt) * 1.28)
    ax.set_title("Ảnh hưởng kích thước tile trên P12 (SIFT100K, P=8, K=8, 4 updates + final)", color=HUST_DARK, pad=10)
    ax.grid(axis="x", visible=False)
    save_fig(fig, "fig17_tile_size", {
        "question": "Tile 128 có cần thay bằng tile 32 hay 1024 không?",
        "source": "results/kmeans/verified/phase-k/checked.csv",
        "run_id": "phase-k/ablate",
        "dataset": "SIFT100K",
        "config": "P=8, K=8, 4 updates + final",
        "metric": "Median compute (ms) ± IQR/2",
        "valid_runs": 5,
        "filters": "group == 'ablate' tile variants",
        "limitations": "Chênh giữa tile 32 (57.9 ms) và 128 (58.7 ms) nhỏ hơn nhiều so với IQR (~15 ms)",
        "summary_csv": "results/kmeans/verified/phase-k/checked.csv",
    }, index)

    # ------------------------------------------------------------------
    # FIG18: Storage dtype (SIFT10M) & layout/backend (SIFT1M)
    # ------------------------------------------------------------------
    st_rows = {r["dtype"]: r for r in pk if r["group"] == "storage"}
    ly_rows = {(r["ds"], r["layout"], r["backend"]): r for r in pk if r["group"] == "layout"}
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.0))
    dtypes = ["u8", "u16", "f16", "f32", "f64"]
    xd = np.arange(len(dtypes))
    comp_s = [float(st_rows[d]["compute_median"]) / 1000.0 for d in dtypes]
    load_s = [float(st_rows[d]["load_median"]) / 1000.0 for d in dtypes]
    ax1.bar(xd, comp_s, width=0.58, label="Compute (s)", color=HUST_BLUE)
    ax1.bar(xd, load_s, width=0.58, bottom=comp_s, label="Load & finite scan (s)", color=AMBER)
    for i_d, (cs, ls) in enumerate(zip(comp_s, load_s)):
        ax1.text(i_d, cs + ls + 0.6, f"{cs+ls:.2f}s", ha="center", fontsize=7.6, fontweight="bold")
    ax1.set_xticks(xd)
    ax1.set_xticklabels(dtypes)
    ax1.set_ylabel("Thời gian median (giây)")
    ax1.set_title("SIFT10M AoS mmap: Dtype lưu trữ (1 update + final)", color=HUST_DARK)
    ax1.legend(loc="upper left")
    ax1.grid(axis="x", visible=False)

    layouts = ["aos", "soa", "aosoa"]
    backends = ["memory", "mmap", "stream"]
    b_colors = {"memory": TEAL, "mmap": HUST_BLUE, "stream": CRIMSON}
    xl = np.arange(len(layouts))
    bw = 0.25
    for i_b, be in enumerate(backends):
        vs = [float(ly_rows[("s1m", ly, be)]["total_median"]) for ly in layouts]
        ax2.bar(xl + (i_b - 1) * bw, vs, width=bw * 0.92, label=be, color=b_colors[be])
        for xi, v in zip(xl + (i_b - 1) * bw, vs):
            ax2.text(xi, v + 12, f"{v:.0f}", ha="center", fontsize=7.2)
    ax2.set_xticks(xl)
    ax2.set_xticklabels(["AoS", "SoA", "AoSoA-32"])
    ax2.set_ylabel("Median total (ms)")
    ax2.set_title("SIFT1M (u8, P=8): Layout × Backend (1 update + final)", color=HUST_DARK)
    ax2.legend(loc="upper left")
    ax2.grid(axis="x", visible=False)
    save_fig(fig, "fig18_storage_dtype_layout", {
        "question": "Ảnh hưởng của kiểu lưu trữ, layout và backend đến tổng thời gian P12",
        "source": "results/kmeans/verified/phase-k/checked.csv",
        "run_id": "phase-k/{storage,layout}",
        "dataset": "SIFT10M (storage), SIFT1M (layout)",
        "config": "P12 Hybrid, P=8, K=8, 1 update + final",
        "metric": "Compute + Load (s) và Total (ms)",
        "valid_runs": 5,
        "filters": "group in {storage,layout}",
        "limitations": "f16/f32/f64 có finite-scan lúc load; u8 AoS có đường con trỏ trực tiếp; tính toán luôn dùng double",
        "summary_csv": "results/kmeans/verified/phase-k/checked.csv",
    }, index)

    # ------------------------------------------------------------------
    # FIG19: Affinity & SMT (group=affinity, 10 reps)
    # ------------------------------------------------------------------
    aff_rows = [r for r in pk if r["group"] == "affinity"]
    aff_labels = {
        "0-7_close": "CPU 0–7 close\n(8 lõi)",
        "8-15_close": "CPU 8–15 close\n(8 lõi)",
        "smt4_close": "4 lõi × SMT\n(P=8)",
        "0-15_close": "CPU 0–15 close\n(8C×SMT, P=16)",
        "0-15_spread": "CPU 0–15 spread\n(8C×SMT, P=16)",
        "0-7_unpinned": "CPU 0–7\nkhông pin (P=8)",
        "0-15_unpinned": "CPU 0–15\nkhông pin (P=16)",
    }
    aff_rows_sorted = sorted(aff_rows, key=lambda r: float(r["compute_median"]))
    fig, ax = plt.subplots(figsize=(8.4, 3.9))
    yaf = np.arange(len(aff_rows_sorted))[::-1]
    vaf = [float(r["compute_median"]) for r in aff_rows_sorted]
    iqaf = [float(r["compute_iqr"]) for r in aff_rows_sorted]
    paf = [int(r["p"]) for r in aff_rows_sorted]
    caf = [HUST_BLUE if p == 16 else TEAL for p in paf]
    ax.barh(yaf, vaf, color=caf, height=0.62, xerr=[np.array(iqaf)/2, np.array(iqaf)/2], capsize=2.8)
    for yi, r, v, iq in zip(yaf, aff_rows_sorted, vaf, iqaf):
        ax.text(v + iq / 2 + 0.6, yi, f"{v:.2f} ms (IQR {iq:.2f})", va="center", fontsize=7.8)
    ax.set_yticks(yaf)
    ax.set_yticklabels([f"{r['binding']} (P={r['p']})" for r in aff_rows_sorted], fontsize=8.1)
    ax.set_xlim(0, max(vaf) * 1.38)
    ax.set_xlabel("Median compute (ms) ± IQR/2 (10 lần đo/cấu hình)")
    ax.set_title("SIFT100K: Affinity, SMT và độ dao động (P12, K=8, 2 updates + final)", color=HUST_DARK, pad=10)
    ax.grid(axis="y", visible=False)
    save_fig(fig, "fig19_affinity_smt", {
        "question": "Binding/affinity và SMT ảnh hưởng thế nào đến tốc độ và IQR của P12?",
        "source": "results/kmeans/verified/phase-k/checked.csv",
        "run_id": "phase-k/affinity",
        "dataset": "SIFT100K",
        "config": "P12, K=8, 2 updates + final, 10 repetitions, randomized block order",
        "metric": "Median compute (ms) ± IQR/2",
        "valid_runs": 10,
        "filters": "group == 'affinity'",
        "limitations": "Không tái tạo lại đỉnh bất thường 126 ms ở R6 cũ; chỉ kết luận trong phạm vi lượt đo này",
        "summary_csv": "results/kmeans/verified/phase-k/checked.csv",
    }, index)

    # ------------------------------------------------------------------
    # FIG20: Peak RSS (ru_maxrss) for convergence and storage dtype
    # ------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.8))
    ds_rss = [("syn100", "Syn 100K"), ("s100", "SIFT 100K"), ("s1m", "SIFT 1M"), ("syn1m", "Syn 1M"), ("s5m", "SIFT 5M"), ("s10m", "SIFT 10M")]
    vals_rss = [float(conv_p12[k]["peak_kib"]) / 1024.0 for k, _ in ds_rss]
    xr = np.arange(len(ds_rss))
    ax1.bar(xr, vals_rss, color=HUST_BLUE, width=0.60)
    for xi, v in zip(xr, vals_rss):
        ax1.text(xi, v + 22, f"{v:.0f}", ha="center", fontsize=7.8, fontweight="bold")
    ax1.set_xticks(xr)
    ax1.set_xticklabels([l for _, l in ds_rss], fontsize=8.0)
    ax1.set_ylabel("Peak RSS (MiB, ru_maxrss)")
    ax1.set_title("Peak RSS tiến trình — P12 hội tụ (P=8, K=8)", color=HUST_DARK)
    ax1.grid(axis="x", visible=False)

    vals_st_rss = [float(st_rows[d]["peak_kib"]) / (1024.0 * 1024.0) for d in dtypes]
    ax2.bar(xd, vals_st_rss, color=[HUST_BLUE, TEAL, AMBER, "#64748b", CRIMSON], width=0.58)
    for xi, v in zip(xd, vals_st_rss):
        ax2.text(xi, v + 0.25, f"{v:.2f}", ha="center", fontsize=7.8, fontweight="bold")
    ax2.set_xticks(xd)
    ax2.set_xticklabels(dtypes)
    ax2.set_ylabel("Peak RSS (GiB, ru_maxrss)")
    ax2.set_title("Peak RSS trên SIFT10M theo dtype lưu trữ", color=HUST_DARK)
    ax2.grid(axis="x", visible=False)
    save_fig(fig, "fig20_peak_rss", {
        "question": "Mức tiêu thụ bộ nhớ đỉnh (ru_maxrss) theo N và theo dtype lưu trữ",
        "source": "results/kmeans/verified/phase-k/checked.csv",
        "run_id": "phase-k/{full,five,ten,storage}",
        "dataset": "syn/sift 100K–10M",
        "config": "P12, P=8, K=8",
        "metric": "Peak RSS (ru_maxrss của tiến trình con)",
        "valid_runs": 5,
        "filters": "group in {full,five,ten,storage}",
        "limitations": "ru_maxrss không tách riêng heap của kernel và trang mmap/cache",
        "summary_csv": "results/kmeans/verified/phase-k/checked.csv",
    }, index)

    # ------------------------------------------------------------------
    # FIG24: Sample-level dispersion (raw.jsonl) for SIFT10M P12 scaling
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.6, 3.9))
    h_scale_cells = sorted([r for r in scale_rows if r["method"] == "hybrid"], key=lambda r: int(r["p"]))
    pos = np.arange(len(h_scale_cells))
    for i_c, r in enumerate(h_scale_cells):
        cid = f"phase-k/scale/{r['cell']}"
        samples = [v / 1000.0 for v in raw_by_id[cid]]
        med = np.median(samples)
        ax.scatter(np.full(len(samples), i_c) + np.linspace(-0.08, 0.08, len(samples)), samples, color=HUST_BLUE, alpha=0.82, s=42, zorder=3, label="Mẫu hợp lệ (n=5)" if i_c == 0 else None)
        ax.plot([i_c - 0.18, i_c + 0.18], [med, med], color=CRIMSON, linewidth=2.2, zorder=4, label="Median" if i_c == 0 else None)
        ax.plot([i_c, i_c], [min(samples), max(samples)], color="#64748b", linewidth=1.1, zorder=2)
    ax.set_xticks(pos)
    ax.set_xticklabels([f"P={r['p']}" for r in h_scale_cells])
    ax.set_ylabel("Compute mỗi mẫu (giây)")
    ax.set_ylim(bottom=0)
    ax.set_title("Độ phân tán 5 mẫu hợp lệ — P12 Hybrid, SIFT10M (1 update + final)", color=HUST_DARK, pad=10)
    ax.legend(loc="upper right")
    save_fig(fig, "fig24_dispersion_iqr", {
        "question": "Các mẫu hợp lệ có ổn định không khi tăng P lên 16 trên SIFT10M?",
        "source": "results/kmeans/verified/raw.jsonl",
        "run_id": "phase-k/scale (hybrid)",
        "dataset": "SIFT10M",
        "config": "P=1,2,4,8,16, K=8, 1 update + final",
        "metric": "Compute (s) từng mẫu, min–median–max",
        "valid_runs": 5,
        "filters": "warmup == False and id in phase-k/scale hybrid",
        "limitations": "n=5 chỉ mang tính mô tả phân tán, không kiểm định ý nghĩa thống kê",
        "summary_csv": sc_csv_rel,
    }, index)

    # ------------------------------------------------------------------
    # FIG_KM_KNOWN: Real fixture km-known illustration (4 points, SSE=4)
    # ------------------------------------------------------------------
    pts = np.array([[0, 0], [0, 2], [10, 10], [10, 12]], dtype=float)
    init_c = np.array([[0, 0], [10, 10]], dtype=float)
    final_c = np.array([[0, 1], [10, 11]], dtype=float)
    labels = np.array([0, 0, 1, 1])
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.4), sharex=True, sharey=True)
    for c_id, col, lbl in [(0, HUST_BLUE, "Cụm 0"), (1, CRIMSON, "Cụm 1")]:
        sel = labels == c_id
        ax1.scatter(pts[sel, 0], pts[sel, 1], s=90, color=col, alpha=0.35 if c_id < 0 else 0.85, label=lbl, zorder=3)
        ax2.scatter(pts[sel, 0], pts[sel, 1], s=90, color=col, label=lbl, zorder=3)
        for p in pts[sel]:
            ax2.plot([p[0], final_c[c_id, 0]], [p[1], final_c[c_id, 1]], color=col, linestyle="--", linewidth=1.1, alpha=0.7)
    ax1.scatter(init_c[:, 0], init_c[:, 1], s=160, marker="X", color="#0f172a", label="Tâm đầu", zorder=4)
    ax2.scatter(final_c[:, 0], final_c[:, 1], s=170, marker="*", color=AMBER, edgecolor="#0f172a", linewidth=0.8, label="Tâm cuối (SSE=4)", zorder=4)
    ax1.set_title("Bước 0: Khởi tạo (km-known)", color=HUST_DARK)
    ax2.set_title("Sau hội tụ: Tâm (0,1), (10,11) · SSE = 4", color=HUST_DARK)
    for ax in (ax1, ax2):
        ax.set_xlabel("$x_1$")
        ax.set_xlim(-2.2, 12.2)
        ax.set_ylim(-2.2, 14.2)
        ax.legend(loc="upper left", fontsize=7.6)
    ax1.set_ylabel("$x_2$")
    save_fig(fig, "fig_km_known_fixture", {
        "question": "Minh họa K-means bằng fixture kiểm chứng thật km-known",
        "source": "data/kmeans/samples/km-known/points.csv",
        "run_id": "fixture (expected SSE=4)",
        "dataset": "km-known (N=4, D=2, K=2)",
        "config": "Tâm đầu (0,0), (10,10)",
        "metric": "Tọa độ 2D, nhãn [0,0,1,1], SSE=4",
        "valid_runs": 1,
        "filters": "all 4 fixture points",
        "limitations": "Minh họa thuật toán, không phải benchmark hiệu năng",
        "summary_csv": "data/kmeans/samples/km-known/points.csv",
    }, index)

    # Save index
    with INDEX_OUT.open("w", encoding="utf-8") as f:
        json.dump(index, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(index)} figures in {FIG_DIR}")
    print(f"Saved index: {INDEX_OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
