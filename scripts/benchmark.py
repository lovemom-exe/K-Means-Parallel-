"""Expand experiment sweeps and run validated CLI trials in serial."""

import argparse
from datetime import datetime, timezone
import itertools
import json
import os
from pathlib import Path
import random
import shlex
import subprocess
import sys

from capture_env import capture
from data_io import ROOT, cli, digest, identifier, integer, load_json, parse_json, verify_manifest, write_json
from experiment_io import MIN_REPETITIONS, SCOPES, VARIANTS, canonical_id, finite, validate, write_csv


def dataset_index(root, algorithm):
    index = {}
    for path in sorted((root / algorithm).glob("*/*/manifest.json")):
        if "inputs" not in load_json(path):
            continue
        name = path.parent.name
        if name in index:
            raise ValueError(f"duplicate dataset directory: {name}")
        index[name] = path
    return index


def build_plan(config, data_root, max_threads, base_dir):
    algorithm = config["algorithm"]
    if config.get("schema_version") != 1 or algorithm not in VARIANTS:
        raise ValueError("unsupported benchmark configuration")
    integer(config["repetitions"], "repetitions", 1 if config.get("study_mode", "").startswith("pilot_") else MIN_REPETITIONS)
    integer(config["warmups"], "warmups", 0)
    finite(config["timeout_s"], "timeout_s", 1)
    integer(config["order_seed"], "order_seed", 0)
    files = dataset_index(data_root, algorithm)
    manifests = {}
    planned = {}
    runtime_args = {}
    for sweep in config["sweeps"]:
        experiment = identifier(sweep["experiment"])
        if not sweep["datasets"] or not sweep["threads"] or not sweep["variants"]:
            raise ValueError(f"empty parameters in {experiment}")
        for name in sweep["datasets"]:
            identifier(name)
            if name not in files:
                raise ValueError(f"dataset not prepared: {name}")
            path = files[name]
            if name not in manifests:
                manifests[name] = verify_manifest(path)
            dataset = manifests[name]
            if dataset["dataset_id"] != name or dataset["algorithm"] != algorithm:
                raise ValueError(f"unexpected dataset identity: {name}")
            entries = dataset["inputs"]
            encoding, = set(entry["format"] for entry in entries.values())
            size = dataset["N"]
            case = {"dataset_id": name, "dataset_sha256": canonical_id(entries),
                    "dataset_manifest_sha256": digest(path), "fixture": dataset.get("fixture", False),
                    "distribution": dataset.get("distribution"), "data_seed": dataset.get("seed"), "N": size}
            paths = ["--format", encoding, "--n", str(size)]
            for key, entry in entries.items():
                option = "--input" if key == "points" else f"--{key}"
                paths += [option, str(path.parent / entry["file"])]
            for variant in sweep["variants"]:
                if variant not in VARIANTS[algorithm]:
                    raise ValueError(f"invalid variant: {variant}")
                requested = sorted(set(integer(p, "threads") for p in sweep["threads"]))
                supported = [p for p in requested if p <= max_threads]
                if variant != "seq" and not supported:
                    raise ValueError(f"{experiment} has no supported thread count for {variant}")
                for threads in ([1] if variant == "seq" else supported):
                    spec = dict(case, variant=variant, threads=threads)
                    options = paths + ["--variant", variant, "--threads", str(threads)]
                    if algorithm == "dot_product":
                        entries_for_variant = [(spec, options)]
                    else:
                        entries_for_variant = kmeans_cases(sweep, dataset, spec, options, base_dir)
                    for detail, args in entries_for_variant:
                        config_id = canonical_id(detail)
                        if config_id not in planned:
                            planned[config_id] = dict(detail, config_id=config_id, experiments=[])
                            runtime_args[config_id] = args
                        if experiment not in planned[config_id]["experiments"]:
                            planned[config_id]["experiments"].append(experiment)
    if not planned:
        raise ValueError("benchmark selected no configurations")
    return planned, runtime_args


def kmeans_cases(sweep, dataset, spec, options, base_dir):
    k = integer(sweep.get("K", dataset["K_reference"]), "K")
    d = dataset["D"]
    if k > dataset["N"]:
        raise ValueError("K exceeds N")
    max_iter = integer(sweep.get("max_iter", 100), "max_iter")
    tol = finite(sweep.get("tol", 1e-4), "tol", 0)
    centers = sweep.get("initial_centers")
    centers_sha = None
    if centers is not None:
        centers_path = base_dir / centers
        centers_sha = digest(centers_path)
        options = options + ["--initial-centers", str(centers_path)]
        if sweep.get("centers_format"):
            options += ["--centers-format", sweep["centers_format"]]
    inits = sweep.get("inits", ["random"])
    seeds = sweep.get("seeds", [123])
    if not inits or not seeds:
        raise ValueError("empty initializer or seed list")
    for init, seed in itertools.product(inits, seeds):
        if init not in ("random", "kmeans++"):
            raise ValueError(f"invalid initializer: {init}")
        if integer(seed, "init seed", 0) >= 2**64:
            raise ValueError("init seed outside uint64 range")
        detail = dict(spec, D=d, K=k, init=init, init_seed=seed, max_iter=max_iter, tol=tol,
                      initial_centers_sha256=centers_sha)
        if sweep.get("centers_format"):
            detail["initial_centers_format"] = sweep["centers_format"]
        if "fixed_iterations" in sweep:
            if type(sweep["fixed_iterations"]) is not bool:
                raise ValueError("fixed_iterations must be boolean")
            detail["fixed_iterations"]=sweep["fixed_iterations"]
        args = options + ["--d", str(d), "--k", str(k), "--init", init, "--seed", str(seed),
                          "--max-iter", str(max_iter), "--tol", str(tol)]
        if "fixed_iterations" in sweep:
            args += ["--fixed-iterations", "yes" if sweep["fixed_iterations"] else "no"]
        yield detail, args


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def invoke(binary, options, timeout, logs, trial, spec, algorithm):
    timestamp = now()
    stdout, stderr, exit_code, payload, error = "", "", None, None, None
    status = "ERROR"
    try:
        process = subprocess.run([str(binary), *options], capture_output=True, check=False,
                                 timeout=timeout, encoding="utf-8", errors="replace",
                                 env={**os.environ, "OMP_DYNAMIC": "FALSE"})
        stdout, stderr, exit_code = process.stdout, process.stderr, process.returncode
        parsed = parse_json(stdout)
        if not isinstance(parsed, dict):
            raise ValueError("CLI result must be a JSON object")
        if (exit_code == 78 and parsed.get("status") == "NOT_IMPLEMENTED" and
                parsed.get("algorithm") == algorithm and parsed.get("schema_version") == 1):
            status, error = "NOT_IMPLEMENTED", "student core is pending"
        elif exit_code != 0:
            error = f"CLI exited {exit_code}, status {parsed.get('status')!r}"
        else:
            validate(parsed, spec, algorithm)
            payload = parsed
            status = "OK"
    except subprocess.TimeoutExpired as exc:
        stdout = (exc.stdout or b"").decode("utf-8", errors="replace")
        stderr = (exc.stderr or b"").decode("utf-8", errors="replace")
        status, error = "TIMEOUT", f"CLI timeout after {timeout}s"
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as exc:
        error = f"CLI exit {exit_code}: {exc}" if exit_code is not None else str(exc)
    for stream, content in (("stdout", stdout), ("stderr", stderr)):
        (logs / f"{trial:06d}.{stream}").write_text(content, encoding="utf-8")
    return dict(timestamp=timestamp, status=status, exit_code=exit_code, error=error, output=payload,
                log_prefix=f"logs/{trial:06d}")


def flat(row, spec, env, env_id, algorithm):
    output = row["output"] or {}
    record = {key: value for key, value in row.items() if key != "output"}
    record.update(spec)
    record["experiments"] = ",".join(spec["experiments"])
    record.update(git_sha=env["git"]["sha"], git_dirty=env["git"]["dirty"], env_id=env_id)
    fields = ["threads_requested", "threads_actual", "result"] if algorithm == "dot_product" else [
        "threads_requested", "threads_actual", "iterations", "converged", "inertia"]
    record.update({key: output.get(key) for key in fields})
    record.update({f"{scope}_ms": output.get("timing_ms", {}).get(scope) for scope in SCOPES[algorithm]})
    return record


def run(args, config, planned, runtime_args, max_threads):
    algorithm = config["algorithm"]
    if not args.run_id:
        raise ValueError("--run-id is required for an executed run")
    run_id = identifier(args.run_id)
    binary = args.build_dir / algorithm
    if not binary.is_file() or not os.access(binary, os.X_OK):
        raise ValueError(f"executable missing: {binary}")

    env = capture(args.build_dir, algorithm, identifier(args.host_alias))
    if env["build"]["type"] != "Release" or not env["build"]["compile_commands"]:
        raise ValueError("benchmark needs a Release CMake build and compile_commands.json")
    env["omp_environment"]["OMP_DYNAMIC"] = "FALSE"
    env_id = canonical_id(env)
    binary_sha = digest(binary)
    destination = args.results_root / algorithm / "raw" / run_id
    destination.mkdir(parents=True)
    logs = destination / "logs"
    logs.mkdir()
    write_json(destination / "env.json", env)
    write_json(destination / "config.json", config)
    write_json(destination / "plan.json", {"configurations": planned, "max_threads": max_threads,
                                          "binary_sha256": binary_sha})
    rng = random.Random(config["order_seed"])
    rows = []
    trial = 0
    interrupted = False
    missing_core = False
    schedule = [(True, count) for count in range(1, config["warmups"] + 1)]
    schedule += [(False, count) for count in range(1, config["repetitions"] + 1)]
    with (destination / "runs.jsonl").open("x", encoding="utf-8") as stream:
        try:
            for warmup, repetition in schedule:
                keys = list(planned)
                rng.shuffle(keys)
                for config_id in keys:
                    trial += 1
                    row = invoke(binary, runtime_args[config_id], config["timeout_s"],
                                 logs, trial, planned[config_id], algorithm)
                    row.update(run_id=run_id, config_id=config_id, trial=trial,
                               warmup=warmup, repetition=repetition)
                    rows.append(row)
                    stream.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
                    stream.flush()
                    if row["status"] == "NOT_IMPLEMENTED":
                        missing_core = True
                        break
                if missing_core:
                    break
        except KeyboardInterrupt:
            interrupted = True
    csv_rows = [flat(row, planned[row["config_id"]], env, env_id, algorithm) for row in rows]
    fields = list(csv_rows[0]) if csv_rows else ["run_id", "status"]
    write_csv(destination / "runs.csv", csv_rows, fields)
    artifact_names = ("config.json", "env.json", "plan.json", "runs.jsonl", "runs.csv")
    binary_changed = digest(binary) != binary_sha
    write_json(destination / "manifest.json", {"schema_version": 1, "run_id": run_id, "algorithm": algorithm,
        "interrupted": interrupted, "missing_core": missing_core, "binary_changed": binary_changed,
        "env_id": env_id, "files": {name: digest(destination / name) for name in artifact_names}})
    print(destination)
    if missing_core:
        print("NOT_IMPLEMENTED: student core is pending", file=sys.stderr)
        return 78
    if interrupted:
        return 130
    if binary_changed or any(row["status"] != "OK" for row in rows):
        print("At least one trial or provenance check failed; inspect the run directory.", file=sys.stderr)
        return 1
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--run-id")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--data-root", type=Path, default=ROOT / "data")
    parser.add_argument("--results-root", type=Path, default=ROOT / "results")
    parser.add_argument("--build-dir", type=Path, default=ROOT / "build")
    parser.add_argument("--host-alias", default="local")
    parser.add_argument("--max-threads", type=int)
    args = parser.parse_args()
    args.build_dir = args.build_dir.resolve()
    args.data_root = args.data_root.resolve()
    config = load_json(args.config)
    available = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count() or 1
    ceiling = min(available, integer(args.max_threads, "max-threads")) if args.max_threads is not None else available
    planned, runtime_args = build_plan(config, args.data_root, ceiling, args.config.resolve().parent)
    if args.dry_run:
        print(f"DRY RUN {config['algorithm']}: {len(planned)} configurations, max_threads={ceiling}, "
              f"{config['warmups']} warmups + {config['repetitions']} measurements per configuration")
        for key, spec in planned.items():
            print(f"{','.join(spec['experiments'])} {shlex.join([config['algorithm'], *runtime_args[key]])}")
        return 0
    return run(args, config, planned, runtime_args, ceiling)


if __name__ == "__main__":
    raise SystemExit(cli(main))
