"""Create labelled PDFs and PNGs from a single validated run."""

import argparse
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt

from data_io import ROOT, cli, digest, identifier, load_json, write_json
from experiment_io import ALGORITHMS
from summarize import read_summary


X_AXES = {"E0": "N", "E1": "N", "E2": "threads_actual", "E3": "D", "E4": "K",
          "E5": "dataset_id", "E6": "init"}


def save_figure(fig, directory, name):
    fig.tight_layout()
    for extension in ("pdf", "png"):
        options = {"metadata": {"CreationDate": None, "ModDate": None}} if extension == "pdf" else {}
        fig.savefig(directory / f"{name}.{extension}", dpi=150, **options)
    plt.close(fig)


def series_for(experiment, rows):
    x_name = X_AXES[experiment]
    varying = {
        "N": {"N", "dataset_id"},
        "D": {"D", "dataset_id"},
        "K": {"K", "dataset_id"},
        "dataset_id": {"dataset_id", "distribution"},
        "init": {"init"}, "threads_actual": {"threads_actual"},
    }
    fields = ("variant", "threads_actual", "N", "D", "K", "init", "init_seed",
              "distribution", "dataset_id", "tol", "max_iter", "initial_centers_sha256")
    series = defaultdict(list)
    for item in rows:
        key = tuple((name, item[name]) for name in fields if name in item and name not in varying[x_name])
        series[key].append(item)
    return series


def profile(directory, title, experiment, rows, metric, getter, ylabel, error_bars=False):
    axis = X_AXES[experiment]
    series = series_for(experiment, rows)
    varying_keys = {name for key in series for name, _ in key
                    if len({dict(other).get(name) for other in series}) > 1}
    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    plotted = False
    for key, samples in series.items():
        samples = sorted((sample for sample in samples if getter(sample) is not None),
                         key=lambda sample: sample[axis])
        if not samples:
            continue
        plotted = True
        x = [item[axis] for item in samples]
        label = ", ".join(f"{name}={value}" for name, value in key if name in varying_keys or name == "variant")
        if error_bars:
            estimates = [getter(item) for item in samples]
            median = [item["median"] for item in estimates]
            low = [value - item["min"] for item, value in zip(estimates, median)]
            high = [item["max"] - value for item, value in zip(estimates, median)]
            ax.errorbar(x, median, yerr=[low, high], marker="o", capsize=3, label=label)
        else:
            ax.plot(x, [getter(item) for item in samples], marker="o", label=label)
    if not plotted:
        plt.close(fig)
        return
    if axis in ("N", "D", "threads_actual"):
        ax.set_xscale("log", base=10 if axis == "N" else 2)
    ax.set(title=title, xlabel=axis.replace("_", " "), ylabel=ylabel)
    ax.grid(alpha=0.3)
    if len(series) > 1:
        ax.legend(fontsize=7, ncols=2 if len(series) > 5 else 1)
    save_figure(fig, directory, f"{experiment}-{metric}")


def convergence(directory, title, rows):
    rows = [row for row in rows if row["inertia_trace"]]
    if not rows:
        return
    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    for row in rows:
        trace = row["inertia_trace"]
        ax.plot(range(1, len(trace) + 1), trace,
                label=f"{row['variant']} p={row['threads_actual']} {row['init']} seed={row['init_seed']}")
    ax.set(title=title, xlabel="Iteration", ylabel="Median SSE")
    ax.legend(fontsize=6, ncols=2)
    ax.grid(alpha=0.3)
    save_figure(fig, directory, "E6-convergence")


def plot(results, algorithm, run_id):
    summary = read_summary(results, algorithm, run_id)
    if any(item["fixture"] for item in summary["configurations"]):
        raise ValueError("fixture datasets cannot produce experiment figures")
    destination = results / algorithm / "figures" / run_id
    summary_hash = digest(results / algorithm / "summary" / run_id / "summary.json")
    if destination.exists():
        read_figures(results, algorithm, run_id, summary_hash)
        return destination
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as tmp:
        staging = Path(tmp)
        for experiment in X_AXES:
            rows = [item for item in summary["configurations"] if experiment in item["experiments"]]
            if not rows:
                continue
            title = f"{algorithm} / {experiment} / {run_id}"
            for scope in ("compute", "total"):
                profile(staging, title, experiment, rows, f"{scope}-runtime",
                        lambda item: item["timing_ms"][scope], f"{scope} wall time (ms; min–max)", True)
                if experiment in ("E0", "E2"):
                    for metric in ("speedup", "efficiency_pct"):
                        profile(staging, title, experiment, rows, f"{scope}-{metric}",
                                lambda item: item[metric][scope], metric.replace("_pct", " (%)"))
            if experiment == "E5":
                for scope in ("assignment", "accumulation", "merge_update"):
                    profile(staging, title, experiment, rows, scope,
                            lambda item: item["timing_ms"][scope], f"{scope} (ms; min–max)", True)
            if experiment == "E6":
                for field in ("inertia", "iterations"):
                    profile(staging, title, experiment, rows, field,
                            lambda item: item[field], f"{field} (min–max)", True)
                profile(staging, title, experiment, rows, "init",
                        lambda item: item["timing_ms"]["init"], "Initialization time (ms; min–max)", True)
                convergence(staging, title, rows)
        files = {file.name: digest(file) for file in sorted(staging.iterdir())}
        if not files:
            raise ValueError("no recognized experiment rows to plot")
        write_json(staging / "manifest.json", {"schema_version": 1, "algorithm": algorithm,
                                              "run_id": run_id, "summary_sha256": summary_hash,
                                              "files": files})
        staging.rename(destination)
    return destination


def read_figures(results, algorithm, run_id, expected_sha):
    directory = results / algorithm / "figures" / identifier(run_id)
    manifest = load_json(directory / "manifest.json")
    if (manifest["schema_version"] != 1 or manifest["algorithm"] != algorithm
            or manifest["run_id"] != run_id or manifest["summary_sha256"] != expected_sha
            or not manifest["files"]):
        raise ValueError("figure provenance mismatch")
    for name, sha in manifest["files"].items():
        file = Path(name)
        if file.name != name or file.suffix not in (".pdf", ".png") or digest(directory / file) != sha:
            raise ValueError(f"invalid figure artifact: {name}")
    return directory, manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--algorithm", required=True, choices=ALGORITHMS)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--results-root", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    print(plot(args.results_root, args.algorithm, args.run_id))


if __name__ == "__main__":
    raise SystemExit(cli(main))
