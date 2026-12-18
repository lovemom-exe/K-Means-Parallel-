"""Correctness and contract tests for A1 (dot_product) — Task H-01.

Verifies:
1. All four tracked fixtures in data/dot_product/samples/* using manifest.json.
2. Edge and numerical cases using temporary files (non-divisible N, cancellation,
   larger N=10000 in both csv and f64le formats).
3. Cross-variant agreement (critical, atomic, reduction vs seq) with explicit atol/rtol.
4. JSON output schema contract (docs/DESIGN.md).
5. CLI/input error contract (exit code 2, status == "ERROR").

Does NOT modify or replicate any dot_product kernel; analytical expected values
come solely from closed-form vector structures, and random vectors are cross-checked
against the seq baseline.
"""

from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import random
import struct
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SAMPLES_DIR = ROOT / "data" / "dot_product" / "samples"
FIXTURES = ("dp-known", "dp-negative", "dp-orthogonal", "dp-zero")
PARALLEL_VARIANTS = ("critical", "atomic", "reduction")
PARALLEL_THREADS = (1, 2, 4)
ALL_CONFIGS = (("seq", 1),) + tuple(
    (variant, threads) for variant in PARALLEL_VARIANTS for threads in PARALLEL_THREADS
)

# Closed-form periodic vector pattern (length 4):
# elementwise products are [3, -2, -2, -2], cycle sum is -3, prefix sums are [0, 3, 1, -1].
PERIOD_LEFT = (1.0, 2.0, -1.0, -2.0)
PERIOD_RIGHT = (3.0, -1.0, 2.0, 1.0)
PERIOD_SUM = -3.0
PERIOD_PREFIX = (0.0, 3.0, 1.0, -1.0)

# Configured via --binary CLI option or GROUP89_DOT_PRODUCT_BIN env var.
_BINARY_OVERRIDE: Path | None = None


def resolve_binary() -> Path:
    if _BINARY_OVERRIDE is not None:
        return _BINARY_OVERRIDE
    env_bin = os.environ.get("GROUP89_DOT_PRODUCT_BIN")
    if env_bin:
        return Path(env_bin)
    for name in ("dot_product", "dot_product.exe"):
        candidate = ROOT / "build" / name
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(
        "dot_product binary not found. Pass --binary PATH or set GROUP89_DOT_PRODUCT_BIN."
    )


def parse_strict_json(text: str) -> dict:
    def reject_constant(token: str) -> None:
        raise ValueError(f"non-finite JSON constant: {token}")

    payload = json.loads(text, parse_constant=reject_constant)
    if not isinstance(payload, dict):
        raise AssertionError(f"expected JSON object, got {type(payload).__name__}")
    return payload


def is_exact_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def is_finite_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def assert_close(actual: float, expected: float, *, atol: float, rtol: float, msg: str = "") -> None:
    diff = abs(actual - expected)
    bound = atol + rtol * max(abs(actual), abs(expected))
    if diff > bound:
        prefix = f"{msg}: " if msg else ""
        raise AssertionError(
            f"{prefix}actual={actual!r}, expected={expected!r}, "
            f"diff={diff:.3e} > bound={bound:.3e} (atol={atol:.3e}, rtol={rtol:.3e})"
        )


def write_vector(path: Path, values: list[float], fmt: str) -> None:
    if fmt == "csv":
        with path.open("w", encoding="utf-8", newline="\n") as handle:
            for value in values:
                handle.write(f"{repr(float(value))}\n")
    elif fmt == "f64le":
        path.write_bytes(struct.pack(f"<{len(values)}d", *values))
    else:
        raise ValueError(f"unsupported format: {fmt}")


def periodic_vectors(n: int) -> tuple[list[float], list[float], float]:
    left = [PERIOD_LEFT[i % 4] for i in range(n)]
    right = [PERIOD_RIGHT[i % 4] for i in range(n)]
    q, r = divmod(n, 4)
    expected = PERIOD_SUM * q + PERIOD_PREFIX[r]
    return left, right, expected


def run_cli(
    binary: Path,
    left: Path | str,
    right: Path | str,
    fmt: str,
    n: int | str,
    variant: str,
    threads: int | str,
) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["OMP_DYNAMIC"] = "FALSE"
    cmd = [
        str(binary),
        "--left",
        str(left),
        "--right",
        str(right),
        "--format",
        fmt,
        "--n",
        str(n),
        "--variant",
        variant,
        "--threads",
        str(threads),
    ]
    return subprocess.run(cmd, env=env, capture_output=True, text=True, check=False)


class DotProductCorrectnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.binary = resolve_binary()
        if not cls.binary.is_file():
            raise FileNotFoundError(f"dot_product binary does not exist: {cls.binary}")

    def assert_ok_contract(
        self,
        proc: subprocess.CompletedProcess[str],
        *,
        variant: str,
        n: int,
        threads: int,
        context: str,
    ) -> dict:
        self.assertEqual(
            proc.returncode,
            0,
            f"{context}: expected exit 0, got {proc.returncode}; "
            f"stdout={proc.stdout!r}, stderr={proc.stderr!r}",
        )
        data = parse_strict_json(proc.stdout)
        self.assertTrue(is_exact_int(data.get("schema_version")), f"{context}: schema_version type")
        self.assertEqual(data["schema_version"], 1, f"{context}: schema_version")
        self.assertEqual(data.get("algorithm"), "dot_product", f"{context}: algorithm")
        self.assertEqual(data.get("status"), "OK", f"{context}: status")
        self.assertEqual(data.get("variant"), variant, f"{context}: variant")
        self.assertTrue(is_exact_int(data.get("N")), f"{context}: N type")
        self.assertEqual(data["N"], n, f"{context}: N")
        self.assertTrue(is_exact_int(data.get("threads_requested")), f"{context}: threads_requested type")
        self.assertEqual(data["threads_requested"], threads, f"{context}: threads_requested")
        self.assertTrue(is_exact_int(data.get("threads_actual")), f"{context}: threads_actual type")
        self.assertEqual(data["threads_actual"], threads, f"{context}: threads_actual")
        self.assertTrue(is_finite_number(data.get("result")), f"{context}: result must be finite number")

        timing = data.get("timing_ms")
        self.assertIsInstance(timing, dict, f"{context}: timing_ms must be object")
        for key in ("load", "compute", "total"):
            self.assertTrue(
                is_finite_number(timing.get(key)),
                f"{context}: timing_ms.{key} must be finite number, got {timing.get(key)!r}",
            )
        self.assertGreaterEqual(timing["load"], 0.0, f"{context}: timing_ms.load >= 0")
        self.assertGreater(timing["compute"], 0.0, f"{context}: timing_ms.compute > 0")
        self.assertGreater(timing["total"], 0.0, f"{context}: timing_ms.total > 0")
        return data

    def assert_error_contract(self, proc: subprocess.CompletedProcess[str], context: str) -> None:
        self.assertEqual(
            proc.returncode,
            2,
            f"{context}: expected exit 2, got {proc.returncode}; "
            f"stdout={proc.stdout!r}, stderr={proc.stderr!r}",
        )
        data = parse_strict_json(proc.stdout)
        self.assertTrue(is_exact_int(data.get("schema_version")), f"{context}: schema_version type")
        self.assertEqual(data["schema_version"], 1, f"{context}: schema_version")
        self.assertEqual(data.get("algorithm"), "dot_product", f"{context}: algorithm")
        self.assertEqual(data.get("status"), "ERROR", f"{context}: status")

    def run_all_configs(
        self,
        left_path: Path,
        right_path: Path,
        fmt: str,
        n: int,
        *,
        expected: float | None,
        atol: float,
        rtol: float,
        label: str,
    ) -> float:
        seq_result: float | None = None
        for variant, threads in ALL_CONFIGS:
            context = f"{label}[fmt={fmt},n={n},variant={variant},t={threads}]"
            proc = run_cli(self.binary, left_path, right_path, fmt, n, variant, threads)
            data = self.assert_ok_contract(proc, variant=variant, n=n, threads=threads, context=context)
            value = float(data["result"])
            if expected is not None:
                assert_close(value, expected, atol=atol, rtol=rtol, msg=f"{context} vs analytical")
            if variant == "seq":
                seq_result = value
            else:
                assert seq_result is not None
                assert_close(value, seq_result, atol=atol, rtol=rtol, msg=f"{context} vs seq")
        assert seq_result is not None
        return seq_result

    def test_tracked_fixtures(self) -> None:
        for fixture in FIXTURES:
            fixture_dir = SAMPLES_DIR / fixture
            manifest = parse_strict_json((fixture_dir / "manifest.json").read_text(encoding="utf-8"))
            n = int(manifest["N"])
            expected = float(manifest["expected_dot"])
            left_info = manifest["inputs"]["left"]
            right_info = manifest["inputs"]["right"]
            self.assertEqual(
                left_info["format"],
                right_info["format"],
                f"{fixture}: left and right formats differ in manifest",
            )
            fmt = str(left_info["format"])
            left_path = fixture_dir / left_info["file"]
            right_path = fixture_dir / right_info["file"]
            with self.subTest(fixture=fixture):
                self.run_all_configs(
                    left_path,
                    right_path,
                    fmt,
                    n,
                    expected=expected,
                    atol=1e-12,
                    rtol=1e-12,
                    label=f"fixture:{fixture}",
                )

    def test_non_divisible_lengths(self) -> None:
        sizes = (1, 3, 5, 7, 1003)
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            for n in sizes:
                left, right, expected = periodic_vectors(n)
                for fmt in ("csv", "f64le"):
                    ext = "csv" if fmt == "csv" else "f64le"
                    left_path = tmp_dir / f"nondiv_{n}_left.{ext}"
                    right_path = tmp_dir / f"nondiv_{n}_right.{ext}"
                    write_vector(left_path, left, fmt)
                    write_vector(right_path, right, fmt)
                    with self.subTest(n=n, fmt=fmt):
                        self.run_all_configs(
                            left_path,
                            right_path,
                            fmt,
                            n,
                            expected=expected,
                            atol=1e-12,
                            rtol=1e-12,
                            label="non_divisible",
                        )

    def test_cancellation_power_of_two_exact(self) -> None:
        # Power-of-two large values (2^36) cancel out to 0; even if all positive terms
        # are accumulated first (8 * 2^36 = 2^39, ulp = 2^-13), residuals 3.25, -0.75, 1.5
        # are exact multiples of 2^-2 so the analytical sum 4.0 is preserved in any order.
        big = float(2**36)
        left = [3.25] + [big, -big] * 4 + [-0.75] + [big, -big] * 4 + [1.5]
        right = [1.0] * len(left)
        expected = 4.0
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            for fmt in ("csv", "f64le"):
                ext = "csv" if fmt == "csv" else "f64le"
                left_path = tmp_dir / f"cancel_pow2_left.{ext}"
                right_path = tmp_dir / f"cancel_pow2_right.{ext}"
                write_vector(left_path, left, fmt)
                write_vector(right_path, right, fmt)
                with self.subTest(case="pow2", fmt=fmt):
                    self.run_all_configs(
                        left_path,
                        right_path,
                        fmt,
                        len(left),
                        expected=expected,
                        atol=1e-12,
                        rtol=1e-12,
                        label="cancel_pow2",
                    )

    def test_cancellation_decimal_large_pairs(self) -> None:
        # 200 pairs of (+1e8, -1e8) plus 42.5 -> worst-case partial sum scale ~2e10,
        # IEEE-754 ulp(2e10) ~ 3.8e-6; tolerance atol=1e-3, rtol=1e-10 detects any
        # missing pair, sign error, or residual corruption while allowing rounding noise.
        pairs = 200
        left = [42.5] + [1e8, -1e8] * pairs
        right = [1.0] * len(left)
        expected = 42.5
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            for fmt in ("csv", "f64le"):
                ext = "csv" if fmt == "csv" else "f64le"
                left_path = tmp_dir / f"cancel_dec_left.{ext}"
                right_path = tmp_dir / f"cancel_dec_right.{ext}"
                write_vector(left_path, left, fmt)
                write_vector(right_path, right, fmt)
                with self.subTest(case="decimal", fmt=fmt):
                    self.run_all_configs(
                        left_path,
                        right_path,
                        fmt,
                        len(left),
                        expected=expected,
                        atol=1e-3,
                        rtol=1e-10,
                        label="cancel_decimal",
                    )

    def test_larger_vectors_analytical_csv_and_f64le(self) -> None:
        n = 10000
        left, right, expected = periodic_vectors(n)
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            for fmt in ("csv", "f64le"):
                ext = "csv" if fmt == "csv" else "f64le"
                left_path = tmp_dir / f"large_analytical_left.{ext}"
                right_path = tmp_dir / f"large_analytical_right.{ext}"
                write_vector(left_path, left, fmt)
                write_vector(right_path, right, fmt)
                with self.subTest(n=n, fmt=fmt):
                    self.run_all_configs(
                        left_path,
                        right_path,
                        fmt,
                        n,
                        expected=expected,
                        atol=1e-9,
                        rtol=1e-12,
                        label="large_analytical",
                    )

    def test_larger_vectors_random_cross_variant_and_format(self) -> None:
        n = 10000
        rng = random.Random(42)
        left = [rng.uniform(-1.0, 1.0) for _ in range(n)]
        right = [rng.uniform(-1.0, 1.0) for _ in range(n)]
        seq_results: dict[str, float] = {}
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            for fmt in ("csv", "f64le"):
                ext = "csv" if fmt == "csv" else "f64le"
                left_path = tmp_dir / f"large_rand_left.{ext}"
                right_path = tmp_dir / f"large_rand_right.{ext}"
                write_vector(left_path, left, fmt)
                write_vector(right_path, right, fmt)
                with self.subTest(n=n, fmt=fmt):
                    # No dot-product reference loop in helper; compare parallel variants against seq.
                    seq_results[fmt] = self.run_all_configs(
                        left_path,
                        right_path,
                        fmt,
                        n,
                        expected=None,
                        atol=1e-9,
                        rtol=1e-12,
                        label="large_random",
                    )
        assert_close(
            seq_results["csv"],
            seq_results["f64le"],
            atol=1e-12,
            rtol=1e-12,
            msg="large_random csv vs f64le (seq)",
        )

    def test_error_contracts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            valid_left = tmp_dir / "valid_left.csv"
            valid_right = tmp_dir / "valid_right.csv"
            write_vector(valid_left, [1.0, 2.0, 3.0], "csv")
            write_vector(valid_right, [4.0, 5.0, 6.0], "csv")

            valid_left_bin = tmp_dir / "valid_left.f64le"
            valid_right_bin = tmp_dir / "valid_right.f64le"
            write_vector(valid_left_bin, [1.0, 2.0, 3.0], "f64le")
            write_vector(valid_right_bin, [4.0, 5.0, 6.0], "f64le")

            short_csv = tmp_dir / "short.csv"
            write_vector(short_csv, [1.0, 2.0], "csv")
            long_csv = tmp_dir / "long.csv"
            write_vector(long_csv, [1.0, 2.0, 3.0, 4.0], "csv")
            extra_col_csv = tmp_dir / "extra_col.csv"
            extra_col_csv.write_text("1.0,2.0\n3.0,4.0\n5.0,6.0\n", encoding="utf-8", newline="\n")

            short_bin = tmp_dir / "short.f64le"
            write_vector(short_bin, [1.0, 2.0], "f64le")
            long_bin = tmp_dir / "long.f64le"
            write_vector(long_bin, [1.0, 2.0, 3.0, 4.0], "f64le")

            nan_csv = tmp_dir / "nan.csv"
            nan_csv.write_text("1.0\nnan\n3.0\n", encoding="utf-8", newline="\n")
            inf_csv = tmp_dir / "inf.csv"
            inf_csv.write_text("1.0\ninf\n3.0\n", encoding="utf-8", newline="\n")
            ninf_csv = tmp_dir / "ninf.csv"
            ninf_csv.write_text("1.0\n-inf\n3.0\n", encoding="utf-8", newline="\n")

            nan_bin = tmp_dir / "nan.f64le"
            nan_bin.write_bytes(struct.pack("<3d", 1.0, float("nan"), 3.0))
            inf_bin = tmp_dir / "inf.f64le"
            inf_bin.write_bytes(struct.pack("<3d", 1.0, float("inf"), 3.0))
            ninf_bin = tmp_dir / "ninf.f64le"
            ninf_bin.write_bytes(struct.pack("<3d", 1.0, float("-inf"), 3.0))

            missing = tmp_dir / "does_not_exist.csv"

            cases = (
                ("seq_threads_2", valid_left, valid_right, "csv", 3, "seq", 2),
                ("seq_threads_4", valid_left, valid_right, "csv", 3, "seq", 4),
                ("invalid_variant", valid_left, valid_right, "csv", 3, "parallel", 1),
                ("threads_zero", valid_left, valid_right, "csv", 3, "reduction", 0),
                ("threads_negative", valid_left, valid_right, "csv", 3, "atomic", -1),
                ("n_zero", valid_left, valid_right, "csv", 0, "seq", 1),
                ("missing_left", missing, valid_right, "csv", 3, "seq", 1),
                ("missing_right", valid_left, missing, "csv", 3, "seq", 1),
                ("csv_short", short_csv, valid_right, "csv", 3, "seq", 1),
                ("csv_long", long_csv, valid_right, "csv", 3, "seq", 1),
                ("csv_extra_col", extra_col_csv, valid_right, "csv", 3, "seq", 1),
                ("bin_short", short_bin, valid_right_bin, "f64le", 3, "seq", 1),
                ("bin_long", valid_left_bin, long_bin, "f64le", 3, "seq", 1),
                ("csv_nan", nan_csv, valid_right, "csv", 3, "seq", 1),
                ("csv_inf", inf_csv, valid_right, "csv", 3, "seq", 1),
                ("csv_ninf", valid_left, ninf_csv, "csv", 3, "seq", 1),
                ("bin_nan", nan_bin, valid_right_bin, "f64le", 3, "seq", 1),
                ("bin_inf", inf_bin, valid_right_bin, "f64le", 3, "seq", 1),
                ("bin_ninf", valid_left_bin, ninf_bin, "f64le", 3, "seq", 1),
            )
            for name, left, right, fmt, n, variant, threads in cases:
                with self.subTest(case=name):
                    proc = run_cli(self.binary, left, right, fmt, n, variant, threads)
                    self.assert_error_contract(proc, name)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run A1 dot_product correctness tests.")
    parser.add_argument(
        "--binary",
        type=Path,
        default=None,
        help="Path to the Release dot_product executable (or set GROUP89_DOT_PRODUCT_BIN).",
    )
    args, remaining = parser.parse_known_args()
    global _BINARY_OVERRIDE
    _BINARY_OVERRIDE = args.binary
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(DotProductCorrectnessTests)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
