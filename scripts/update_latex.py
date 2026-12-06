"""Render pinned, validated runs and human-reviewed prose into generated TeX."""

import argparse
from pathlib import Path
import re
import shutil
from tempfile import NamedTemporaryFile, TemporaryDirectory

from data_io import ROOT, cli, digest, identifier
from experiment_io import ALGORITHMS
from plot_results import read_figures
from summarize import read_summary


ESCAPES = dict(zip("\\{}$&#_%~^", (
    r"\textbackslash{}", r"\{", r"\}", r"\$", r"\&", r"\#", r"\_",
    r"\%", r"\textasciitilde{}", r"\textasciicircum{}",
)))


def tex(value):
    return "".join(ESCAPES.get(char, char) for char in str(value))


def notes(path, algorithm, run_id):
    header, separator, body = path.read_text(encoding="utf-8").partition("\n\n")
    expected = [f"run_id: {run_id}", f"algorithm: {algorithm}", "status: REVIEWED"]
    lines = header.splitlines()
    if not separator or len(lines) != 4 or lines[:3] != expected or not body.strip():
        raise ValueError("note identity, REVIEWED status or prose is missing")
    if not re.fullmatch(r"reviewer: TV[12](?:, TV[12])?", lines[3]):
        raise ValueError("notes need a TV1/TV2 reviewer")
    paragraphs = [" ".join(block.split()) for block in re.split(r"\n\s*\n", body.strip())]
    return lines[3].split(": ", 1)[1], paragraphs


def atomic_write(path, content):
    with NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf-8") as stream:
        tmp = Path(stream.name)
        stream.write(content)
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def description(item, algorithm):
    detail = f"{item['dataset_id']} / {item['variant']} / p={item['threads_actual']}"
    if algorithm == "kmeans":
        detail += f" / {item['init']} / {item['init_seed']}"
    return tex(detail)


def report_rows(items, algorithm):
    lines = []
    for item in items:
        compute = item["timing_ms"]["compute"]
        total = item["timing_ms"]["total"]
        speedup = item["speedup"]["compute"]
        efficiency = item["efficiency_pct"]["compute"]
        cells = [
            description(item, algorithm),
            str(item["valid"]), f"{compute['median']:.4g}", f"{total['median']:.4g}",
            f"{compute['iqr']:.4g}", f"{speedup:.3g}" if speedup is not None else "NA",
            f"{efficiency:.3g}" if efficiency is not None else "NA",
        ]
        if algorithm == "kmeans":
            cells.extend((f"{item['inertia']['median']:.4g}", f"{item['iterations']['median']:.3g}"))
        lines.append(" & ".join(cells) + r" \\")
    return "\n".join(lines)


def render(summary, algorithm, run_id, reviewer, paragraphs, figures_path, figure_files):
    items = summary["configurations"]
    run = tex(run_id)
    run_text = (rf"Lượt đo \texttt{{{run}}}, có {len(items)} cấu hình. "
                rf"Ghi chú đã duyệt bởi {tex(reviewer)}.")
    columns = r"p{.31\linewidth}rrrrrr" if algorithm == "dot_product" else r"p{.29\linewidth}rrrrrrrr"
    header = "Cấu hình & Lần & Compute & Total & IQR & Speedup & Hiệu suất"
    if algorithm == "kmeans":
        header += " & SSE & Vòng"
    table = [
        r"\begingroup\footnotesize\setlength{\tabcolsep}{3pt}",
        rf"\begin{{longtable}}{{{columns}}}", r"\toprule", header + r" \\", r"\midrule",
        r"\endhead", report_rows(items, algorithm), r"\bottomrule", r"\end{longtable}", r"\endgroup",
    ]
    repo_figures = f"generated/{algorithm}/{figures_path.name}"
    show_pdf = list(sorted(name for name in figure_files if name.endswith(".pdf")))
    preferred = ("E0-compute-runtime.pdf" if algorithm == "dot_product" else "E2-compute-speedup.pdf")
    slide_name = preferred if preferred in show_pdf else show_pdf[0]
    slide = [
        run_text, r"\par\centering",
        rf"\includegraphics[width=.85\linewidth,height=.57\textheight,keepaspectratio]{{{repo_figures}/{slide_name}}}",
    ]
    report = [
        run_text, r"\par Compute, Total và IQR tính bằng ms. Hiệu suất compute tính theo phần trăm.",
        *table, *(tex(paragraph) + r"\par" for paragraph in paragraphs),
    ]
    for name in show_pdf:
        report.extend([
            r"\begin{figure}[htbp]", r"\centering",
            rf"\includegraphics[width=.76\linewidth]{{{repo_figures}/{name}}}",
            rf"\caption{{{tex(name.removesuffix('.pdf'))}, lượt đo {run}.}}", r"\end{figure}",
        ])
    return "\n".join(slide) + "\n", "\n".join(report) + "\n"


def update(results, latex, algorithm, run_id):
    summary = read_summary(results, algorithm, identifier(run_id))
    if any(item["fixture"] for item in summary["configurations"]):
        raise ValueError("fixture datasets cannot be published")
    git = summary["git"]
    if git["dirty"] is not False or not re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", git["sha"] or ""):
        raise ValueError("LaTeX publication requires measurements from a clean Git revision")
    reviewer, paragraphs = notes(results / algorithm / "notes" / f"{run_id}.md", algorithm, run_id)
    summary_path = results / algorithm / "summary" / run_id / "summary.json"
    directory, manifest = read_figures(results, algorithm, run_id, digest(summary_path))
    pdfs = [name for name in manifest["files"] if name.endswith(".pdf")]
    if not pdfs or any(not re.fullmatch(r"[A-Za-z0-9-]+\.pdf", name) for name in pdfs):
        raise ValueError("no safe PDF figure references")
    destination = latex / "generated" / algorithm
    bundled = destination / f"figures-{run_id}"
    slide, report = render(summary, algorithm, run_id, reviewer, paragraphs, bundled, pdfs)
    destination.mkdir(parents=True, exist_ok=True)
    if bundled.exists():
        if {path.name for path in bundled.iterdir()} != set(pdfs) or any(
                digest(bundled / name) != manifest["files"][name] for name in pdfs):
            raise ValueError(f"existing bundled figures differ: {bundled}")
    else:
        with TemporaryDirectory(dir=destination) as tmp:
            staging = Path(tmp)
            for name in pdfs:
                shutil.copyfile(directory / name, staging / name)
            staging.rename(bundled)
    for name, content in (("slide.tex", slide), ("report.tex", report)):
        atomic_write(destination / name, "% Generated from the explicitly pinned run.\n" + content)
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--algorithm", choices=ALGORITHMS, required=True)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--run-id")
    modes.add_argument("--pending", action="store_true")
    parser.add_argument("--results-root", type=Path, default=ROOT / "results")
    parser.add_argument("--latex-root", type=Path, default=ROOT / "latex")
    args = parser.parse_args()
    if args.pending:
        directory = args.latex_root / "generated" / args.algorithm
        directory.mkdir(parents=True, exist_ok=True)
        for name in ("slide.tex", "report.tex"):
            atomic_write(directory / name, "Chưa có số liệu thực nghiệm.\n")
        print(directory)
    else:
        print(update(args.results_root, args.latex_root, args.algorithm, args.run_id))


if __name__ == "__main__":
    raise SystemExit(cli(main))
