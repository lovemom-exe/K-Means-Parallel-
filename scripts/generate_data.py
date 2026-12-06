"""Generate independent A1 vectors and labelled synthetic A2 input data."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from data_io import ROOT, cli, digest, identifier, integer, load_json, verify_manifest, write_array, write_json


GENERATOR_VERSION = 1
CASES = {
    "dp-known": ([1, 2, 3], [4, 5, 6], 32),
    "dp-negative": ([-1, 2, -3], [4, -5, 6], -32),
    "dp-zero": ([0, 0, 0], [1, -2, 3], 0),
    "dp-orthogonal": ([1, 1], [1, -1], 0),
}
KM_FIXTURE = [[0, 0], [0, 2], [10, 10], [10, 12]]


def make_arrays(spec):
    n, seed = spec["N"], spec["seed"]
    algorithm = spec["algorithm"]
    if spec.get("fixture"):
        name = spec["dataset_id"]
        if algorithm == "dot_product":
            left, right, expected = CASES[name]
            return {"left": np.array(left)[:, None], "right": np.array(right)[:, None]}, {"dot": expected}
        if name != "km-known":
            raise ValueError(f"unknown K-means fixture: {name}")
        return {"points": KM_FIXTURE}, {"labels": [0, 0, 1, 1]}
    rng = np.random.Generator(np.random.PCG64(seed))
    if algorithm == "dot_product":
        return {key: rng.uniform(-1, 1, (n, 1)) for key in ("left", "right")}, {}
    d, k, dist = spec["D"], spec["K_reference"], spec["distribution"]
    if dist == "uniform":
        return {"points": rng.uniform(-1, 1, (n, d))}, {}
    spacing = 0.5 if dist == "overlapping" else 4.0
    centers = rng.normal(0, spacing, (k, d))
    counts = np.full(k, n // k)
    counts[:n % k] += 1
    if dist == "imbalanced" and k > 1:
        major = min(int(n * 0.8), n - k + 1)
        remaining = n - major
        counts[0] = major
        counts[1:] = remaining // (k - 1)
        counts[1:1 + remaining % (k - 1)] += 1
    labels = np.repeat(np.arange(k), counts)
    rng.shuffle(labels)
    points = rng.standard_normal((n, d))
    # Chunk the temporary center lookup for on-demand XLarge.
    for start in range(0, n, 8192):
        stop = start + 8192
        points[start:stop] += centers[labels[start:stop]]
    return {"points": points}, {"labels": labels}


def generate(spec, data_root):
    name = identifier(spec["dataset_id"])
    algorithm = spec["algorithm"]
    if algorithm not in ("dot_product", "kmeans"):
        raise ValueError(f"unknown algorithm: {algorithm}")
    n = integer(spec["N"], "N")
    integer(spec["seed"], "seed", 0)
    dist = spec["distribution"]
    if algorithm == "dot_product" and dist != "uniform":
        raise ValueError("Dot Product requires uniform distribution")
    if algorithm == "kmeans":
        integer(spec["D"], "D")
        if integer(spec["K_reference"], "K_reference") > n:
            raise ValueError("K_reference exceeds N")
        if dist not in ("uniform", "balanced", "overlapping", "imbalanced"):
            raise ValueError(f"unknown distribution: {dist}")

    is_fixture = spec.get("fixture", False)
    directory = data_root / algorithm / ("samples" if is_fixture else "generated") / name
    manifest_path = directory / "manifest.json"
    metadata = dict(spec, schema_version=1, generator_version=GENERATOR_VERSION,
                    numpy_version=np.__version__, rng=None if is_fixture else "PCG64",
                    source="Group 89 source fixtures" if is_fixture else "Group 89 synthetic generator",
                    license="MIT", preprocessing="none")
    if not is_fixture:
        metadata["distribution_parameters"] = (
            {"low": -1, "high": 1} if dist == "uniform"
            else {"center_std": 0.5 if dist == "overlapping" else 4.0, "noise_std": 1.0,
                  "majority_fraction": 0.8 if dist == "imbalanced" else None})
    if directory.exists():
        old = verify_manifest(manifest_path)
        if any(old.get(key) != value for key, value in metadata.items()):
            raise ValueError(f"existing dataset has different provenance: {directory}")
        return manifest_path

    directory.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory.parent) as tmp:
        staging = Path(tmp)
        arrays, reference = make_arrays(spec)
        encoding = "csv" if is_fixture else "f64le"
        metadata["inputs"] = {key: write_array(staging, key, value, encoding)
                              for key, value in arrays.items()}
        metadata["attachments"] = {}
        if "labels" in reference:
            labels = staging / "labels.csv"
            np.savetxt(labels, reference["labels"], fmt="%d", header="label", comments="")
            metadata["attachments"]["labels"] = {"file": labels.name, "shape": [n, 1],
                "dtype": "int64", "bytes": labels.stat().st_size, "sha256": digest(labels)}
        if "dot" in reference:
            metadata["expected_dot"] = reference["dot"]
        write_json(staging / "manifest.json", metadata)
        verify_manifest(staging / "manifest.json")
        staging.rename(directory)
    return manifest_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--data-root", type=Path, default=ROOT / "data")
    parser.add_argument("--algorithm", choices=("dot_product", "kmeans"))
    parser.add_argument("--group", choices=("fixtures", "standard", "sweeps", "xlarge"))
    args = parser.parse_args()
    selected = [spec for spec in load_json(args.config)["datasets"]
                if (not args.algorithm or args.algorithm == spec["algorithm"])
                and (not args.group or args.group == spec["group"])]
    if not selected:
        raise ValueError("no datasets selected")
    for spec in selected:
        print(generate(spec, args.data_root), flush=True)


if __name__ == "__main__":
    raise SystemExit(cli(main))
