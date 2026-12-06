"""Verify input formats, finite values, label counts and manifest SHA-256."""

import argparse
from pathlib import Path

from data_io import cli, verify_manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()
    for path in args.paths:
        manifest = verify_manifest(path, scan_arrays=True)
        inputs = ", ".join(f"{key}={entry['sha256']}" for key, entry in manifest["inputs"].items())
        print(f"{manifest['dataset_id']}: N={manifest['N']} D={manifest.get('D', '-')} "
              f"seed={manifest['seed']} {inputs}")


if __name__ == "__main__":
    raise SystemExit(cli(main))
