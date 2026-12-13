"""Versioned input manifests shared by generators, downloader and benchmark."""

import hashlib
import json
from pathlib import Path
import re
import sys
import struct

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
DTYPE = np.dtype("<f8")


def parse_json(text):
    def invalid(value):
        raise ValueError(f"invalid JSON number: {value}")
    return json.loads(text, parse_constant=invalid)


def load_json(path):
    return parse_json(path.read_text(encoding="utf-8"))


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                    encoding="utf-8")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", value):
        raise ValueError(f"invalid identifier: {value!r}")
    return value


def integer(value, name, minimum=1):
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return value


def write_array(directory, name, array, encoding):
    array = np.asarray(array, dtype=DTYPE, order="C")
    if array.ndim != 2 or not min(array.shape) or not np.isfinite(array).all():
        raise ValueError(f"invalid array: {name}")
    path = directory / f"{name}.{encoding}"
    if encoding == "csv":
        np.savetxt(path, array, fmt="%.17g", delimiter=",")
    else:
        array.tofile(path)
    return {"file": path.name, "shape": list(array.shape), "dtype": "<f8", "format": encoding,
            "bytes": path.stat().st_size, "sha256": digest(path)}


def verify_manifest(path, *, scan_arrays=False):
    manifest = load_json(path)
    algorithm = manifest["algorithm"]
    identifier(manifest["dataset_id"])
    if manifest["schema_version"] != 1 or algorithm not in ("dot_product", "kmeans"):
        raise ValueError(f"invalid dataset manifest: {path}")
    n = integer(manifest["N"], "N")
    if algorithm == "dot_product":
        shapes = {"left": [n, 1], "right": [n, 1]}
    else:
        shapes = {"points": [n, integer(manifest["D"], "D")]}
        if not 1 <= integer(manifest["K_reference"], "K_reference") <= n:
            raise ValueError("K_reference exceeds N")
    if set(manifest["inputs"]) != set(shapes):
        raise ValueError(f"unexpected dataset inputs: {path}")
    for key, shape in shapes.items():
        entry = manifest["inputs"][key]
        file = path.parent / entry["file"]
        encoding = entry["format"]
        if (file.name != entry["file"] or encoding not in ("csv", "f64le", "u8bin") or
                entry["shape"] != shape or entry["dtype"] != ("|u1" if encoding == "u8bin" else "<f8")):
            raise ValueError(f"invalid array metadata: {file.name}")
        if encoding == "f64le" and entry["bytes"] != shape[0] * shape[1] * DTYPE.itemsize:
            raise ValueError(f"invalid binary size in metadata: {file.name}")
        if encoding == "u8bin":
            with file.open("rb") as stream:
                header = stream.read(8)
            if len(header) != 8:
                raise ValueError("missing u8bin header")
            rows, dims = struct.unpack("<II", header)
            if rows < shape[0] or dims != shape[1] or entry["bytes"] != 8+rows*dims:
                raise ValueError("u8bin header/view mismatch")
        if scan_arrays:
            values = (np.loadtxt(file, dtype=DTYPE, delimiter=",", ndmin=2)
                      if encoding == "csv"
                      else np.memmap(file, dtype="u1", mode="r", offset=8, shape=tuple(shape)) if encoding == "u8bin"
                      else np.memmap(file, dtype=DTYPE, mode="r", shape=tuple(shape)))
            if list(values.shape) != shape or not np.isfinite(values).all():
                raise ValueError(f"invalid shape or values: {file.name}")
    for entry in [*manifest["inputs"].values(), *manifest.get("attachments", {}).values()]:
        file = path.parent / entry["file"]
        if file.name != entry["file"] or file.stat().st_size != entry["bytes"] or digest(file) != entry["sha256"]:
            raise ValueError(f"size or checksum mismatch: {file}")
    if "labels" in manifest.get("attachments", {}) and scan_arrays:
        labels = manifest["attachments"]["labels"]
        import csv
        with (path.parent / labels["file"]).open(newline="", encoding="utf-8") as stream:
            reader = csv.reader(stream)
            if len(next(reader, [])) != 1:
                raise ValueError("invalid label header")
            count = 0
            for row in reader:
                if len(row) != 1 or not row[0]:
                    raise ValueError("invalid label row")
                count += 1
            if count != n or labels["shape"] != [n, 1]:
                raise ValueError("unexpected label count")
    return manifest


def cli(main):
    try:
        return main()
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, OverflowError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
