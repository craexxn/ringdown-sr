"""Exercise H1 graphics using generated values and the public schedule only."""

import csv
import io
from collections import Counter
from pathlib import Path

import numpy as np
import pytest
from test_structure_proof import T, op, q


@pytest.fixture
def plots(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import hanford_plots

    return hanford_plots


def _rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode())))


def _case(n, arm):
    t = np.arange(205) / 4096
    h = np.exp(-t / 0.004) * np.cos(2 * np.pi * 200 * t)
    return {
        "case_id": f"h1-00-f200-n{n}-{arm}",
        "block": 0,
        "frequency_hz": 200,
        "decay_time_s": 0.004,
        "gps_second": 1260703630,
        "sample_in_second": 0,
        "arm": arm,
        "n": n,
        "amplitude": 0.125,
        "reference_amplitude": -0.25,
        "arrays": {
            "time_s": t[:n],
            "truth": 0.125 * h[:n],
            "observed": -0.25 * h[:n],
            "covariance": np.eye(n),
        },
    }


def _candidate(case):
    t = case["arrays"]["time_s"]
    # Preserve the distinction between the native vector and the replayed tree.
    return {
        "tree": op("/", q(1), op("-", T, q(0.025))),
        "prediction": np.nextafter(1 / (t - 0.025), np.inf).tolist(),
        "display_equation": "1.0 / (t - 0.025000000000000000)",
    }


def test_original_formula_singularity_and_signed_reference(plots):
    case = _case(205, "E64")
    candidate = _candidate(case)
    record = plots.assessment.assess(case, candidate)
    files = plots.plot_files(case, record)
    assert files == plots.plot_files(case, record)
    assert set(files) == {"curve.formula.txt", "curve.pdf", "curve.csv"}
    assert files["curve.pdf"].startswith(b"%PDF-")
    assert b"/CreationDate" not in files["curve.pdf"]
    assert files["curve.formula.txt"] == candidate["display_equation"].encode()
    assert "Nennernullstelle" in plots._domain(record, "full", 50)
    points = _rows(files["curve.csv"])
    assert Counter(p["grid"] for p in points) == {
        "training": 205,
        "main": 1024,
        "support": 1024,
        "endpoints": 2,
        "extra": 1024,
        "end_50": 1,
    }
    (hole,) = [p for p in points if not p["prediction"]]
    assert (hole["grid"], hole["time_s"]) == ("endpoints", "0.025")
    assert hole["reason"] == "original_tree_prediction_nonfinite"
    for p in points:
        assert p["case_id"] == case["case_id"] and p["unit"] == "1e-20 strain"
        assert p["fit"] == "GLS" and float(p["reference"]) == -2 * float(p["truth"])
        t = float(p["time_s"])
        if p["grid"] == "training":
            i = int(p["index_zero_based"])
            assert t == i / 4096
            assert float(p["observed"]) == case["arrays"]["observed"][i]
            assert float(p["prediction"]) == candidate["prediction"][i]
        elif p is not hole:
            assert not p["observed"] and float(p["prediction"]) == 1 / (t - 0.025)
        if p is not hole:
            assert float(p["residual"]) == float(p["prediction"]) - float(p["truth"])


def test_failed_short_selection_retains_all_observations_and_ols(plots):
    case = _case(103, "O")
    reason = "reference_width_exceeds_bound"
    record = plots.assessment.assess(case, None, reason=reason)
    files = plots.plot_files(case, record)
    assert reason.encode() in files["curve.formula.txt"]
    points = _rows(files["curve.csv"])
    assert len(points) == 103 + 1024 + 1024 + 2
    assert max(float(p["time_s"]) for p in points) == 0.025
    assert all(
        not p["prediction"] and not p["residual"] and p["reason"] == reason
        for p in points
    )
    assert all(p["fit"] == "OLS" and p["reference"] for p in points)
    assert sum(bool(p["observed"]) for p in points) == 103
    with pytest.raises(ValueError, match="differ"):
        plots.plot_files(case, {**record, "arm": "E64"})


def _records():
    from hanford_case_plan import checked_schedule

    for b in checked_schedule()["blocks"]:
        for s in b["cases"]:
            for p in s["packages"]:
                x = b["block"] + (p["n"] == 205) + (p["arm"] == "O") / 2
                yield {
                    "case_id": p["id"],
                    **{k: b[k] for k in ("block", "gps_second", "sample_in_second")},
                    **{k: s[k] for k in ("frequency_hz", "decay_time_s")},
                    "arm": p["arm"],
                    "n": p["n"],
                    "errors": {"main": {"relative_l2": x}},
                    "reference_relative_l2": 0.25,
                }


def test_every_pair_preserving_failure_extreme_and_sign(plots):
    records = list(_records())
    records[0]["errors"]["main"]["relative_l2"] = None
    largest = float(np.finfo(float).max)
    records[-1]["errors"]["main"]["relative_l2"] = largest
    files = plots.summary_files(reversed(records))
    assert set(files) == {"deltas.pdf", "deltas.csv"}
    rows = _rows(files["deltas.csv"])
    assert (
        len(rows)
        == len({(p["frequency_hz"], p["contrast"], p["block"]) for p in rows})
        == 112
    )
    assert not rows[0]["right"] and not rows[0]["value"] and rows[0]["reason"]
    assert any(p["value"] and float(p["value"]) == largest for p in rows)
    contrasts = {r["contrast"]: float(r["value"]) for r in rows if r["block"] == "2"}
    assert contrasts == {
        "E64_minus_O_25": -0.5,
        "E64_minus_O_50": -0.5,
        "O_50_minus_25": 1,
        "E64_50_minus_25": 1,
        "O_minus_OLS_25": 2.25,
        "O_minus_OLS_50": 3.25,
        "E64_minus_GLS_25": 1.75,
        "E64_minus_GLS_50": 2.75,
    }
    with pytest.raises(ValueError, match="56"):
        plots.summary_files(records[1:])
