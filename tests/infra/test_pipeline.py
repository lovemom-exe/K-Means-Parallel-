"""Test-only JSON metrics. These values are never measured or published."""

from pathlib import Path
from types import SimpleNamespace

import pytest

from benchmark import build_plan, invoke
from data_io import load_json, parse_json
from experiment_io import validate
from plot_results import series_for
from summarize import summarize_rows
from update_latex import notes, tex


ROOT = Path(__file__).resolve().parents[2]
SPEC = {"dataset_id": "TEST-FIXTURE", "N": 3, "variant": "seq", "threads": 1, "fixture": True,
        "experiments": ["E0"], "config_id": "serial"}


def output(spec, compute=8):
    return {"schema_version": 1, "algorithm": "dot_product", "status": "OK",
            "N": spec["N"], "variant": spec["variant"], "threads_requested": spec["threads"],
            "threads_actual": spec["threads"], "result": 32,
            "timing_ms": {"load": 1, "compute": compute, "total": compute + 2}}


def test_validator_rejects_invalid():
    for change in ({"status": "NOT_IMPLEMENTED"}, {"threads_actual": True}, {"threads_actual": 2},
                   {"result": float("nan")}, {"timing_ms": {"load": 1, "compute": 3, "total": 1}}):
        with pytest.raises(ValueError):
            validate(dict(output(SPEC), **change), SPEC, "dot_product")
    with pytest.raises(ValueError, match="invalid JSON number"):
        parse_json('{"ignored": NaN}')


def test_runner_records_core_pending(tmp_path, monkeypatch):
    process = SimpleNamespace(
        stdout='{"schema_version":1,"algorithm":"dot_product","status":"NOT_IMPLEMENTED"}',
        stderr="", returncode=78,
    )
    monkeypatch.setattr("benchmark.subprocess.run", lambda *args, **kwargs: process)
    row = invoke(Path("unused"), [], 1, tmp_path, 1, SPEC, "dot_product")
    assert row["exit_code"] == 78 and row["status"] == "NOT_IMPLEMENTED"
    assert row["output"] is None
    assert (tmp_path / "000001.stdout").read_text() == process.stdout


def test_stats_baseline_median_iqr_and_minimum():
    parallel = dict(SPEC, variant="reduction", threads=2, config_id="parallel")
    unpaired = dict(parallel, dataset_id="UNPAIRED-FIXTURE", config_id="unpaired")
    planned = {spec["config_id"]: spec for spec in (SPEC, parallel, unpaired)}
    config = {"repetitions": 5, "warmups": 1}
    rows = []
    for trial in range(6):
        for key, spec in planned.items():
            compute = (100 if trial == 0 else 8 + trial - 3) / spec["threads"]
            rows.append({"run_id": "TEST", "config_id": key, "warmup": trial == 0,
                         "repetition": trial or 1, "status": "OK", "exit_code": 0,
                         "output": output(spec, compute)})
    _, summary, without_baseline = summarize_rows("dot_product", "TEST", config, planned, rows)
    assert summary["timing_ms"]["compute"] == {
        "median": 4., "min": 3., "max": 5., "q1": 3.5, "q3": 4.5, "iqr": 1.,
    }
    assert summary["speedup"] == {"compute": 2., "total": 10 / 6}
    assert summary["efficiency_pct"]["compute"] == 100.
    assert without_baseline["speedup"]["compute"] is None
    with pytest.raises(ValueError, match="4 valid"):
        summarize_rows("dot_product", "TEST", config, planned, rows[:-1])
    with pytest.raises(ValueError, match="duplicate"):
        summarize_rows("dot_product", "TEST", config, planned, rows + rows[:1])


def test_plan_and_plot_grouping():
    config = load_json(ROOT / "configs/kmeans_smoke.json")
    planned, arguments = build_plan(config, ROOT / "data", 1, ROOT / "configs")
    key, = planned
    assert planned[key]["init_seed"] == 123
    assert "--input" in arguments[key] and "--labels" not in arguments[key]
    sample = dict(SPEC, threads_actual=1, distribution="uniform")
    second = dict(sample, dataset_id="TEST-FIXTURE-2", threads_actual=2)
    assert len(series_for("E0", [sample, second])) == 2


def test_note_review_and_tex_escaping(tmp_path):
    path = tmp_path / "TEST.md"
    fields = "run_id: TEST\nalgorithm: dot_product\nstatus: {}\nreviewer: TV1\n\nTest % _ \\run.\n"
    path.write_text(fields.format("DRAFT"))
    with pytest.raises(ValueError, match="REVIEWED"):
        notes(path, "dot_product", "TEST")
    path.write_text(fields.format("REVIEWED"))
    reviewer, paragraphs = notes(path, "dot_product", "TEST")
    assert reviewer == "TV1"
    assert tex(paragraphs[0]) == r"Test \% \_ \textbackslash{}run."


def test_pilot_cannot_become_official_summary():
    from summarize import summarize_rows
    import pytest
    with pytest.raises(ValueError,match='pilot runs'):
        summarize_rows('kmeans','pilot',{'study_mode':'pilot_example','repetitions':5}, {}, [])
