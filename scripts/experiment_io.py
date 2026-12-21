"""Result schema, output validation, and safe provenance checks."""

import csv
import math

import hashlib
import json

from data_io import digest, identifier, integer, load_json


ALGORITHMS = ("dot_product", "kmeans")
VARIANTS = {"dot_product": ("seq", "critical", "atomic", "reduction"),
            "kmeans": ("seq", "assignment", "critical", "atomic", "lock", "local", 'array_reduction', 'fused_reduction', 'cache_aware', 'simd', 'blocked', 'std_thread', 'tasks', 'persistent', 'hybrid')}
SCOPES = {"dot_product": ("load", "compute", "total"),
          "kmeans": ("load", "init", "assignment", "accumulation", "merge_update",
                     "iteration_wall", "compute", "total")}
MIN_REPETITIONS = 5


def canonical_id(obj):
    payload = json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(payload.encode()).hexdigest()


def finite(value, field, minimum=None):
    if (type(value) not in (float, int) or not math.isfinite(value)
            or (minimum is not None and value < minimum)):
        raise ValueError(f"invalid number: {field}={value!r}")
    return value


def validate(payload, spec, algorithm):
    if not isinstance(payload, dict):
        raise ValueError("CLI result must be an object")
    if type(payload.get("schema_version")) is not int or payload["schema_version"] != 1:
        raise ValueError("unsupported CLI schema version")
    if payload.get("status") != "OK":
        raise ValueError(f"CLI status: {payload.get('status')!r}")
    expected = {"algorithm": algorithm, "N": spec["N"], "variant": spec["variant"],
                "threads_requested": spec["threads"], "threads_actual": spec["threads"]}
    if algorithm == "kmeans":
        expected.update({key: spec[key] for key in ("D", "K", "init", "max_iter", "tol")})
        expected["seed"] = spec["init_seed"]
        if "fixed_iterations" in spec:
            expected["fixed_iterations"] = spec["fixed_iterations"]
    for field, value in expected.items():
        observed = payload[field]
        if observed != value or (type(value) in (int, bool) and type(observed) is not type(value)):
            raise ValueError(f"{field}={observed!r}, expected {value!r}")
    timing = payload["timing_ms"]
    for scope in SCOPES[algorithm]:
        finite(timing[scope], f"timing_ms.{scope}", 0)
    if timing["compute"] <= 0 or timing["total"] <= 0:
        raise ValueError("compute and total times must be positive")
    slack = 1e-6
    if timing["load"] + timing["compute"] > timing["total"] + slack:
        raise ValueError("load + compute exceeds total")
    if algorithm == "dot_product":
        finite(payload["result"], "result")
    else:
        finite(payload["tol"], "tol", 0)
        finite(payload["inertia"], "inertia", 0)
        if integer(payload["iterations"], "iterations") > spec["max_iter"]:
            raise ValueError("iterations exceeds max_iter")
        if type(payload["converged"]) is not bool:
            raise ValueError("converged must be a boolean")
        if timing["init"] + timing["iteration_wall"] > timing["compute"] + slack:
            raise ValueError("init + iteration wall exceeds compute")
        for scope in ("assignment", "accumulation", "merge_update"):
            if timing[scope] > timing["iteration_wall"] + slack:
                raise ValueError(f"{scope} exceeds iteration wall")
        if "inertia_trace" in payload:
            values = payload["inertia_trace"]
            if not isinstance(values, list) or len(values) != payload["iterations"]:
                raise ValueError("inertia_trace must contain one entry per iteration")
            for value in values:
                finite(value, "trace SSE", 0)


def read_run(results, algorithm, run_id):
    root = results / algorithm / "raw" / identifier(run_id)
    manifest = load_json(root / "manifest.json")
    if (manifest["schema_version"] != 1 or manifest["algorithm"] != algorithm
            or manifest["run_id"] != run_id):
        raise ValueError("run manifest identity mismatch")
    for name, sha in manifest["files"].items():
        if name not in ("runs.jsonl", "runs.csv", "plan.json", "env.json", "config.json"):
            raise ValueError(f"unexpected raw artifact: {name}")
        if digest(root / name) != sha:
            raise ValueError(f"raw hash mismatch: {name}")
    if len(manifest["files"]) != 5:
        raise ValueError("run manifest must sign five raw artifacts")
    return root, manifest


def write_csv(path, rows, fieldnames):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
