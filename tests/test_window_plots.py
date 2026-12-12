"""Check pointwise replay, original formula binding and complete paired plots."""

import csv
import io
from collections import Counter
from pathlib import Path

import numpy as np
import pytest
from test_structure_proof import T, op, q

from ringdown_sr import main_study_inputs as inputs


@pytest.fixture
def plots(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import window_plots

    return window_plots


@pytest.fixture
def technical(plots):
    from window_sources import prepare

    return prepare(technical=True)[1][0]


def rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode())))


def test_technical_native_and_replay_stay_distinct(plots, technical):
    from window_assessment import assess

    # Manufactured separation between stored native and original-tree values.
    candidate = {
        "tree": q(0.125),
        "prediction": [0.12500000000000003] * 205,
        "display_equation": "0.12500000000000000",
    }
    record = assess(technical, candidate)
    files = plots.plot_files(technical, record)
    assert files == plots.plot_files(technical, record)
    assert set(files) == {"50ms.pdf", "50ms.csv", "50ms.formula.txt"}
    assert files["50ms.pdf"].startswith(b"%PDF-")
    assert b"/CreationDate" not in files["50ms.pdf"]
    assert files["50ms.formula.txt"] == candidate["display_equation"].encode()
    points = rows(files["50ms.csv"])
    assert Counter(r["grid"] for r in points) == {
        "training": 205,
        "main": 1024,
        "support": 1024,
        "endpoints": 2,
        "extra": 1024,
        "end_50": 1,
    }
    a = technical["arrays"]
    for row in points:
        i = int(row["index_zero_based"])
        if row["grid"] == "training":
            assert float(row["observed"]) == a["observed"][i]
            assert float(row["time_s"]) == i / 4096
            assert float(row["prediction"]) == candidate["prediction"][i]
        else:
            assert not row["observed"]
            assert float(row["prediction"]) == 0.125
        assert float(row["prediction"]) - float(row["truth"]) == float(row["residual"])
    assert [
        float(r["time_s"]) for r in points if r["grid"] in ("main", "extra")
    ] == list(a["full_time_s"])


def test_plot_preserves_failed_selection_and_isolated_undefined_point(plots, technical):
    from window_assessment import assess

    # Force just the 25-ms endpoint to be undefined without removing any row.
    times = technical["arrays"]["time_s"]
    candidate = {
        "tree": op("/", q(1), op("-", T, q(0.025))),
        "prediction": (1 / (times - 0.025)).tolist(),
        "display_equation": "1.0 / (t - 0.025)",
    }
    record = assess(technical, candidate)
    reason = "reference_width_exceeds_bound"
    missing = assess(technical, None, reason=reason)["long"]
    case = {
        **technical,
        "case_id": "signal_200_4ms-ar1-01",
        "short": {"original_candidate": None},
    }
    record.update(case_id=case["case_id"], short=missing)
    files = plots.plot_files(case, record)
    early = rows(files["25ms.csv"])
    assert len(early) == 103 + 1024 + 1024 + 2
    assert max(float(r["time_s"]) for r in early) == 0.025
    assert all(not r["prediction"] and r["reason"] == reason for r in early)
    assert reason.encode() in files["25ms.formula.txt"]
    assert sum(bool(r["observed"]) for r in early) == 103
    late = rows(files["50ms.csv"])
    (hole,) = [r for r in late if not r["prediction"]]
    assert (hole["grid"], hole["time_s"]) == ("endpoints", "0.025")
    assert hole["reason"] == "original_tree_prediction_nonfinite"
    assert files["50ms.formula.txt"] == b"1.0 / (t - 0.025)"
    assert float(late[-1]["prediction"]) == 40.0


def test_overview_retains_unavailable_pairs_and_full_range(plots):
    records = []
    for spec in inputs.case_specs():
        delta = {"short": 1.0, "long": 0.75, "value": -0.25, "reason": None}
        records.append({"case_id": spec["id"], "deltas": {"main": delta}})
    records[0]["deltas"]["main"].update(short=None, value=None, reason="unavailable")
    largest = float(np.finfo(float).max)
    records[-1]["deltas"]["main"].update(long=largest, value=largest)
    files = plots.summary_files(records)
    assert set(files) == {"deltas.pdf", "deltas.csv"}
    points = rows(files["deltas.csv"])
    assert len(points) == 80
    assert not points[0]["value"] and points[0]["reason"] == "unavailable"
    assert float(points[-1]["value"]) == largest
    assert [p["case_id"] for p in points] == [r["case_id"] for r in records]
    with pytest.raises(ValueError, match="inventory"):
        plots.summary_files(records[1:])
