"""CTest: exercise the actual C++ loader and the CLI error contracts."""

import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory


def run(*args, expected=0):
    process = subprocess.run(args, capture_output=True, text=True, check=False)
    assert process.returncode == expected, (args, process.returncode, process.stderr)
    return process.stdout


loader, dot_product, kmeans = sys.argv[1:]
root = Path(__file__).resolve().parents[2]
with TemporaryDirectory() as tmp:
    data = Path(tmp) / "input.bin"
    data.write_bytes(struct.pack("<4d", 1.25, -2.5, 0, 0.125))
    assert run(loader, str(data), "f64le", "2", "2").split() == ["1.25", "-2.5", "0", "0.125"]
    run(loader, str(data), "f64le", "3", "2", expected=2)
    data.write_bytes(struct.pack("<d", float("nan")))
    run(loader, str(data), "f64le", "1", "1", expected=2)
    data.write_bytes(b"1.25,-2.5\r\n0,0.125\r\n")
    assert run(loader, str(data), "csv", "2", "2").split() == ["1.25", "-2.5", "0", "0.125"]
    data.write_text("1,2,\n")
    run(loader, str(data), "csv", "1", "2", expected=2)

for binary in (dot_product, kmeans):
    run(binary, "--help")
    assert json.loads(run(binary, "--unknown", "x", expected=2))["status"] == "ERROR"
