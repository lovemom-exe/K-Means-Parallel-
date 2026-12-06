"""Download UCI source CSVs by ID and export feature-only f64le matrices."""

import argparse
from http.client import HTTPException
import json
from pathlib import Path
import shutil
import ssl
import sys
from time import sleep
from tempfile import TemporaryDirectory
from urllib.request import urlopen

import certifi
import numpy as np
import pandas as pd

from data_io import ROOT, cli, digest, verify_manifest, write_array, write_json


UCI = "https://archive.ics.uci.edu"
CATALOG = {
    "iris": (53, 150, 4, 3, "10.24432/C56C76"),
    "pendigits": (81, 10992, 16, 10, "10.24432/C5MG6K"),
    "covertype": (31, 581012, 54, 7, "10.24432/C50K5N"),
}


def attachment(path, **metadata):
    return {"file": path.name, "bytes": path.stat().st_size, "sha256": digest(path), **metadata}


def retrieve_csv(url, destination, context):
    for attempt in range(1, 4):
        try:
            with urlopen(url, timeout=90, context=context) as response, destination.open("wb") as output:
                shutil.copyfileobj(response, output)
                length = response.headers.get("Content-Length")
                if length is not None and output.tell() != int(length):
                    raise HTTPException("source CSV was truncated")
            return
        except (OSError, HTTPException) as error:
            if attempt == 3:
                raise RuntimeError(f"UCI source CSV failed after {attempt} attempts: {error}") from error
            print(f"UCI source read failed (attempt {attempt}/3): {error}; retrying",
                  file=sys.stderr, flush=True)
            sleep(attempt)


def download(name, target):
    uci_id, n, d, k, doi = CATALOG[name]
    directory = target / name
    path = directory / "manifest.json"
    if directory.exists():
        existing = verify_manifest(path)
        if (existing["dataset_id"], existing["uci_id"], existing["N"], existing["D"],
                existing["K_reference"]) != (name, uci_id, n, d, k):
            raise ValueError(f"cached dataset differs from the UCI catalog: {name}")
        return path

    context = ssl.create_default_context(cafile=certifi.where())
    metadata_url = f"{UCI}/api/dataset?id={uci_id}"
    source_url = f"{UCI}/static/public/{uci_id}/data.csv"
    with urlopen(metadata_url, timeout=60, context=context) as response:
        metadata = json.load(response)["data"]
    if metadata["data_url"] != source_url:
        raise ValueError(f"unexpected UCI data URL for {name}")
    features = [item["name"] for item in metadata["variables"] if item["role"] == "Feature"]
    labels = [item["name"] for item in metadata["variables"] if item["role"] == "Target"]
    if len(set(features)) != d or len(labels) != 1 or labels[0] in features:
        raise ValueError(f"unexpected feature/target metadata for {name}")

    target.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target) as tmp:
        staging = Path(tmp)
        raw = staging / "uci-data.csv"
        retrieve_csv(source_url, raw, context)
        frame = pd.read_csv(raw)
        x = frame[features].to_numpy(dtype=np.float64)
        y = frame[labels]
        if x.shape != (n, d) or y.shape != (n, 1) or y.isna().any().any() or y.nunique().iloc[0] != k:
            raise ValueError(f"unexpected UCI row count, feature count or labels for {name}")
        if pd.api.types.is_numeric_dtype(y.iloc[:, 0]) and not np.isfinite(y.to_numpy(dtype=float)).all():
            raise ValueError(f"non-finite UCI targets for {name}")
        label_file = staging / "labels.csv"
        y.to_csv(label_file, index=False, lineterminator="\n")
        manifest = {
            "schema_version": 1, "dataset_id": name, "algorithm": "kmeans",
            "N": n, "D": d, "K_reference": k, "seed": None, "uci_id": uci_id,
            "citation_doi": doi, "license": "CC-BY-4.0",
            "license_url": "https://creativecommons.org/licenses/by/4.0/",
            "source": metadata["repository_url"], "source_file": source_url, "metadata_url": metadata_url,
            "feature_names": features, "label_name": labels[0], "numpy_version": np.__version__,
            "pandas_version": pd.__version__, "preprocessing": "select UCI Feature columns, cast to float64",
            "inputs": {"points": write_array(staging, "points", x, "f64le")},
            "attachments": {"raw": attachment(raw), "labels": attachment(
                label_file, dtype=str(y.dtypes.iloc[0]), shape=[n, 1])},
        }
        write_json(staging / "manifest.json", manifest)
        verify_manifest(staging / "manifest.json")
        staging.rename(directory)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", nargs="+", choices=CATALOG, default=list(CATALOG))
    parser.add_argument("--data-root", type=Path, default=ROOT / "data")
    args = parser.parse_args()
    failures = []
    for name in args.dataset:
        try:
            print(download(name, args.data_root / "kmeans/public"), flush=True)
        except (OSError, ValueError, KeyError, TypeError, RuntimeError, HTTPException) as error:
            failures.append(f"{name}: {error}")
    if failures:
        raise ValueError("; ".join(failures))


if __name__ == "__main__":
    raise SystemExit(cli(main))
