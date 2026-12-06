from http.client import IncompleteRead
from io import BytesIO
from pathlib import Path

import numpy as np
import pytest

from data_io import load_json, verify_manifest
from download_datasets import retrieve_csv
from generate_data import generate


ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize("algorithm,distribution", [
    ("dot_product", "uniform"), ("kmeans", "balanced"), ("kmeans", "overlapping"),
    ("kmeans", "imbalanced"), ("kmeans", "uniform"),
])
def test_regeneration(tmp_path, algorithm, distribution):
    spec = dict(algorithm=algorithm, N=19, seed=42, dataset_id="infra-test", distribution=distribution)
    if algorithm == "kmeans":
        spec.update(D=3, K_reference=4)
    first = generate(spec, tmp_path / "first")
    original = verify_manifest(first, scan_arrays=True)
    again = generate(spec, tmp_path / "second")
    assert original == verify_manifest(again, scan_arrays=True)
    assert generate(spec, tmp_path / "first") == first
    changed = generate(dict(spec, seed=43), tmp_path / "third")
    assert original["inputs"] != verify_manifest(changed)["inputs"]
    if distribution == "imbalanced":
        labels = np.loadtxt(first.parent / "labels.csv", dtype=int, skiprows=1)
        assert np.bincount(labels).tolist() == [15, 2, 1, 1]


def test_fixture_roundtrip(tmp_path):
    for spec in load_json(ROOT / "configs/smoke.json")["datasets"]:
        output = generate(spec, tmp_path)
        tracked = ROOT / "data" / spec["algorithm"] / "samples" / spec["dataset_id"] / "manifest.json"
        assert verify_manifest(output, scan_arrays=True) == verify_manifest(tracked, scan_arrays=True)


def test_checksum_and_invalid_configuration(tmp_path):
    spec = dict(algorithm="kmeans", N=3, D=2, K_reference=4, seed=42, dataset_id="infra-test",
                distribution="balanced")
    with pytest.raises(ValueError, match="K_reference exceeds N"):
        generate(spec, tmp_path)
    manifest = generate(dict(spec, K_reference=2), tmp_path)
    file = manifest.parent / "points.f64le"
    file.write_bytes(b"X" + file.read_bytes()[1:])
    with pytest.raises(ValueError, match="checksum"):
        verify_manifest(manifest)


def test_downloader_restarts_truncated_source(tmp_path, monkeypatch):
    class Interrupted(BytesIO):
        def read(self, size=-1):
            raise IncompleteRead(b"partial")

    source = BytesIO(b"feature,label\n1,class-a\n")
    source.headers = {"Content-Length": str(len(source.getvalue()))}
    responses = iter([Interrupted(), source])
    monkeypatch.setattr("download_datasets.urlopen", lambda *args, **kwargs: next(responses))
    monkeypatch.setattr("download_datasets.sleep", lambda seconds: None)
    destination = tmp_path / "uci-data.csv"
    retrieve_csv("https://example.invalid/fixture", destination, None)
    assert destination.read_bytes() == b"feature,label\n1,class-a\n"
