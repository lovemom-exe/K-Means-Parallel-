"""Validate benchmark runs and derive per-configuration median/range/IQR."""

import argparse
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from data_io import ROOT, cli, digest, integer, load_json, parse_json, write_json
from experiment_io import (
    ALGORITHMS, MIN_REPETITIONS, SCOPES, canonical_id, read_run, validate, write_csv,
)


def describe(values):
    if not values:
        return None
    q1, median, q3 = np.percentile(values, [25, 50, 75], method="linear").tolist()
    return {"median": median, "min": min(values), "max": max(values),
            "q1": q1, "q3": q3, "iqr": q3 - q1}


def baseline_key(spec):
    return canonical_id({key: value for key, value in spec.items()
                         if key not in ("variant", "threads", "config_id", "experiments")})


def summarize_rows(algorithm, run_id, configuration, planned, rows):
    if configuration.get("study_mode", "").startswith("pilot_"):
        raise ValueError("pilot runs cannot form official summaries, even with >=5 trials")
    measured = defaultdict(list)
    valid = defaultdict(list)
    warmups_ok = defaultdict(set)
    traces = defaultdict(list)
    seen = set()
    repetitions = integer(configuration["repetitions"], "repetitions", MIN_REPETITIONS)
    warmups = integer(configuration["warmups"], "warmups", 0)
    for row in rows:
        config_id = row["config_id"]
        spec = planned[config_id]
        if row["run_id"] != run_id or type(row["warmup"]) is not bool:
            raise ValueError("inconsistent raw row identity")
        repetition = integer(row["repetition"], "repetition")
        limit = warmups if row["warmup"] else repetitions
        key = (config_id, row["warmup"], repetition)
        if key in seen or repetition > limit:
            raise ValueError(f"duplicate/out-of-range trial: {key}")
        seen.add(key)
        if not row["warmup"]:
            measured[config_id].append(row)
        status = row["status"]
        if status == "OK":
            if type(row["exit_code"]) is not int or row["exit_code"] != 0:
                raise ValueError("successful row has a failed process exit")
            output = row["output"]
            validate(output, spec, algorithm)
            if row["warmup"]:
                warmups_ok[config_id].add(repetition)
            else:
                valid[config_id].append(output)
                if "inertia_trace" in output:
                    traces[config_id].append(output["inertia_trace"])
        elif status not in ("ERROR", "TIMEOUT", "NOT_IMPLEMENTED") or row["output"] is not None:
            raise ValueError(f"invalid failed row: {status}")

    summaries = []
    for config_id, spec in planned.items():
        outcomes = valid[config_id]
        if (len(outcomes) < MIN_REPETITIONS or len(measured[config_id]) != repetitions
                or len(warmups_ok[config_id]) != warmups):
            raise ValueError(f"{spec['dataset_id']}/{spec['variant']}/{spec['threads']}: "
                             f"{len(outcomes)} valid/{len(measured[config_id])} attempted/{repetitions} "
                             f"planned measurements; {len(warmups_ok[config_id])}/{warmups} successful warmups")
        metrics = {scope: describe([outcome["timing_ms"][scope] for outcome in outcomes])
                   for scope in SCOPES[algorithm]}
        summary = dict(spec, valid=len(outcomes), failed=len(measured[config_id]) - len(outcomes),
                       threads_actual=outcomes[0]["threads_actual"], timing_ms=metrics)
        if algorithm == "kmeans":
            summary["inertia"] = describe([item["inertia"] for item in outcomes])
            summary["iterations"] = describe([item["iterations"] for item in outcomes])
            summary["converged_count"] = sum(item["converged"] for item in outcomes)
            # Keep genuine traces separate when run lengths or convergence differ.
            valid_traces = traces[config_id]
            summary["inertia_trace"] = (np.median(valid_traces, axis=0).tolist()
                                        if len(valid_traces) == len(outcomes) and
                                        len({len(trace) for trace in valid_traces}) == 1 else None)
        else:
            summary["result"] = describe([item["result"] for item in outcomes])
        summaries.append(summary)
    baselines = {baseline_key(planned[item["config_id"]]): item
                 for item in summaries if item["variant"] == "seq"}
    internal = {(baseline_key(planned[item["config_id"]]), item["variant"]): item
                for item in summaries if item["threads"] == 1}
    for item in summaries:
        own = internal.get((baseline_key(planned[item["config_id"]]), item["variant"]))
        item["internal_speedup"] = {}
        item["internal_efficiency_pct"] = {}
        for scope in ("compute", "total"):
            ratio = own["timing_ms"][scope]["median"] / item["timing_ms"][scope]["median"] if own else None
            item["internal_speedup"][scope] = ratio
            item["internal_efficiency_pct"][scope] = ratio/item["threads_actual"]*100 if ratio else None
        # Only fields in the original plan form the baseline identity.
        baseline = baselines.get(baseline_key(planned[item["config_id"]]))
        reference = item if item["variant"] == "seq" else baseline
        item["baseline_config_id"] = reference["config_id"] if reference else None
        item["speedup"] = {}
        item["efficiency_pct"] = {}
        for scope in ("compute", "total"):
            speedup = (reference["timing_ms"][scope]["median"] / item["timing_ms"][scope]["median"]
                       if reference else None)
            item["speedup"][scope] = speedup
            item["efficiency_pct"][scope] = speedup / item["threads_actual"] * 100 if speedup else None
    return summaries


def flatten(summary, run_id):
    row = {"run_id": run_id}
    for key, value in summary.items():
        if key == "timing_ms":
            for scope, stats in value.items():
                row.update({f"{scope}_ms_{stat}": number for stat, number in stats.items()})
        elif key == "experiments":
            row[key] = ",".join(value)
        elif key == "inertia_trace":
            continue
        elif isinstance(value, dict):
            row.update({f"{key}_{stat}": number for stat, number in value.items()})
        else:
            row[key] = value
    return row


def summarize(results, algorithm, run_id):
    root, manifest = read_run(results, algorithm, run_id)
    env = load_json(root / "env.json")
    configuration = load_json(root / "config.json")
    if (manifest["env_id"] != canonical_id(env) or configuration["algorithm"] != algorithm
            or configuration["schema_version"] != 1):
        raise ValueError("inconsistent run environment or config identity")
    if manifest["interrupted"] or manifest["binary_changed"] or manifest["missing_core"]:
        raise ValueError("run interrupted, binary changed, or core NOT_IMPLEMENTED")
    planned = load_json(root / "plan.json")["configurations"]
    if not planned:
        raise ValueError("no planned configurations")
    for config_id, spec in planned.items():
        hashed = {key: value for key, value in spec.items() if key not in ("config_id", "experiments")}
        if spec["config_id"] != config_id or canonical_id(hashed) != config_id:
            raise ValueError("configuration hash mismatch")
    with (root / "runs.jsonl").open(encoding="utf-8") as stream:
        summaries = summarize_rows(algorithm, run_id, configuration, planned,
                                   (parse_json(line) for line in stream))
    destination = results / algorithm / "summary" / run_id
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as tmp:
        staging = Path(tmp)
        rows = [flatten(item, run_id) for item in summaries]
        write_csv(staging / "summary.csv", rows, list(rows[0]))
        write_json(staging / "summary.json", {"schema_version": 1, "run_id": run_id,
                   "algorithm": algorithm, "env_id": manifest["env_id"],
                   "git": env["git"], "raw_manifest_sha256": digest(root / "manifest.json"),
                   "percentile_method": "linear", "configurations": summaries})
        write_json(staging / "manifest.json",
                   {"files": {name: digest(staging / name) for name in ("summary.json", "summary.csv")}})
        if destination.exists():
            if load_json(destination / "manifest.json") != load_json(staging / "manifest.json"):
                raise ValueError("existing summary differs; archive it or use a new run ID")
            for name in ("summary.csv", "summary.json"):
                if digest(destination / name) != digest(staging / name):
                    raise ValueError(f"existing summary is damaged: {name}")
        else:
            staging.rename(destination)
    return destination


def read_summary(results, algorithm, run_id):
    root, manifest = read_run(results, algorithm, run_id)
    if load_json(root / "config.json").get("study_mode", "").startswith("pilot_"):
        raise ValueError("pilot runs cannot be published as official results")
    location = results / algorithm / "summary" / run_id
    artifacts = load_json(location / "manifest.json")["files"]
    if set(artifacts) != {"summary.json", "summary.csv"}:
        raise ValueError("unexpected summary artifact list")
    for name, sha in artifacts.items():
        if digest(location / name) != sha:
            raise ValueError(f"summary artifact hash mismatch: {name}")
    summary = load_json(location / "summary.json")
    if (summary["schema_version"] != 1 or summary["algorithm"] != algorithm or summary["run_id"] != run_id
            or summary["env_id"] != manifest["env_id"] or manifest["missing_core"]
            or manifest["interrupted"] or manifest["binary_changed"]
            or summary["raw_manifest_sha256"] != digest(root / "manifest.json")
            or summary["git"] != load_json(root / "env.json")["git"]
            or not summary["configurations"]
            or any(item["valid"] < MIN_REPETITIONS for item in summary["configurations"])):
        raise ValueError("summary provenance or repetition gate failed")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--algorithm", required=True, choices=ALGORITHMS)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--results-root", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    print(summarize(args.results_root, args.algorithm, args.run_id))


if __name__ == "__main__":
    raise SystemExit(cli(main))
