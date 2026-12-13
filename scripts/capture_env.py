"""Capture machine/build metadata without hostname, username or remote URL."""

import argparse
from datetime import datetime
import hashlib
from importlib.metadata import PackageNotFoundError, version
import os
from pathlib import Path
import platform
import re
import subprocess

import psutil

from data_io import ROOT, cli, digest, identifier, load_json, write_json


def command(*args, cwd=ROOT):
    try:
        output = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=10, check=True)
    except (OSError, subprocess.SubprocessError):
        return ""
    return output.stdout.strip().replace(str(ROOT), "<repo>")


def git_state():
    sha = command("git", "rev-parse", "HEAD")
    if not sha:
        return {"sha": None, "dirty": None, "changes_sha256": None}
    status = command("git", "status", "--porcelain=v1", "--untracked-files=all")
    if not status:
        return {"sha": sha, "dirty": False, "changes_sha256": None}
    change_hash = hashlib.sha256()
    change_hash.update(command("git", "diff", "--binary", "HEAD", "--").encode())
    for name in subprocess.check_output(
            ["git", "ls-files", "--others", "--exclude-standard", "-z"], cwd=ROOT).split(b"\x00"):
        if name:
            path = ROOT / os.fsdecode(name)
            change_hash.update(name)
            content = os.readlink(path) if path.is_symlink() else digest(path)
            change_hash.update(content.encode())
    return {"sha": sha, "dirty": True, "changes_sha256": change_hash.hexdigest()}


def first_line(*args):
    lines = command(*args).splitlines()
    return lines[0] if lines else None


def get_version(name):
    try:
        return version(name)
    except PackageNotFoundError:
        return None


def build_environment(build, algorithm):
    database = build / "compile_commands.json"
    entries = []
    if database.is_file():
        for row in load_json(database):
            source = Path(row["file"])
            if algorithm and not (source.is_relative_to(ROOT / "src" / algorithm) or source.parent.name == "common"):
                continue
            entries.append({"source": str(source).replace(str(ROOT) + "/", ""),
                            "command": row["command"].replace(str(ROOT), "<repo>")})
    cache = build / "CMakeCache.txt"
    compiler = None
    release = None
    if cache.is_file():
        settings = dict(re.findall(r"^([^#/:\n][^:\n]*):[^=\n]+=(.*)$", cache.read_text(), re.MULTILINE))
        compiler = settings.get("CMAKE_CXX_COMPILER")
        release = settings.get("CMAKE_BUILD_TYPE")
    runtime = {}
    targets = (algorithm,) if algorithm else ("dot_product", "kmeans")
    for target in (*targets, "openmp_probe"):
        binary = build / target
        if binary.is_file():
            libraries = subprocess.run(["ldd", str(binary)], capture_output=True, text=True,
                                       timeout=10, check=False).stdout
            runtime[target] = [{"name": soname, "sha256": digest(Path(path))}
                               for soname, path in re.findall(r"(lib(?:gomp|omp)[^ ]*)\s*=>\s*(/[^ ]+)", libraries)
                               if Path(path).is_file()]
    return {
        "type": release, "compiler": first_line(compiler or "c++", "--version"),
        "compile_commands": entries, "openmp_shared_libraries": runtime,
        "openmp_probe": first_line("env", "OMP_DYNAMIC=FALSE", "OMP_THREAD_LIMIT=2", str(build / "openmp_probe"))
        if (build / "openmp_probe").is_file() else None,
    }


def capture(build, algorithm=None, alias="local"):
    cpu = platform.processor() or platform.machine()
    info = Path("/proc/cpuinfo")
    if info.is_file():
        match = re.search(r"^model name\s*:\s*(.+)$", info.read_text(), re.MULTILINE)
        if match:
            cpu = match[1]
    try:
        affinity = sorted(os.sched_getaffinity(0))
    except AttributeError:
        affinity = None
    limits = ["OMP_DYNAMIC", "OMP_PROC_BIND", "OMP_PLACES", "OMP_THREAD_LIMIT",
              "OMP_SCHEDULE", "OMP_WAIT_POLICY", "GOMP_CPU_AFFINITY"]
    font_match = "%{family} %{fontversion}"
    try:
        load = os.getloadavg()
    except OSError:
        load = None
    governors = {p.read_text().strip() for p in
                 Path("/sys/devices/system/cpu/cpufreq").glob("policy*/scaling_governor")}
    return {
        "schema_version": 1, "captured_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "host_alias": alias, "os": platform.freedesktop_os_release().get("PRETTY_NAME"),
        "kernel": platform.release(), "architecture": platform.machine(), "cpu": cpu,
        "physical_cores": psutil.cpu_count(logical=False), "logical_cores": psutil.cpu_count(),
        "affinity": affinity, "ram_bytes": psutil.virtual_memory().total, "gpu": "N/A (CPU only)",
        "load_average": load, "cpu_governors": sorted(governors),
        "git": git_state(), "build": build_environment(build, algorithm),
        "omp_environment": {key: os.getenv(key) for key in limits},
        "python": platform.python_version(), "cmake": first_line("cmake", "--version"),
        "libraries": {name: get_version(name) for name in (
            "numpy", "pandas", "matplotlib", "scikit-learn", "ucimlrepo", "psutil", "pytest")},
        "latex": {"xelatex": first_line("xelatex", "--version"),
                  "latexmk": first_line("latexmk", "--version"),
                  "fonts": {family: command("fc-match", "--format", font_match, family)
                            for family in ("Noto Sans", "Noto Serif")}},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--build-dir", type=Path, default=ROOT / "build")
    parser.add_argument("--host-alias", default="local")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    write_json(args.output, capture(args.build_dir.resolve(), alias=identifier(args.host_alias)))
    print(args.output)


if __name__ == "__main__":
    raise SystemExit(cli(main))
