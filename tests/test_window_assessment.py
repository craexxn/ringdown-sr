"""Numerical, mathematical and inventory controls for the K window comparison."""

import copy
import json
import math
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import t as student_t
from test_structure_proof import T, op, q

from ringdown_sr import main_study_inputs as inputs
from ringdown_sr.signals import ringdown_signal


@pytest.fixture
def assessment(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import window_assessment

    return window_assessment


def constant(value, n=205):
    return {
        "tree": q(value),
        "display_equation": str(value),
        "prediction": np.full(n, value, dtype=float).tolist(),
    }


@pytest.fixture(scope="module")
def common():
    return inputs.derive_common_inputs()[0]


@pytest.fixture
def case(assessment, common):
    from matrix_supplement_package import _scientific_fields
    from window_comparison_grid import evaluation_times

    spec = inputs.case_specs()[0]
    cid, signal = spec["id"], spec["signal_id"]
    t = np.arange(205) / 4096
    h = ringdown_signal(t, **spec["signal"])
    old = inputs.common_for_case(common, spec)
    candidate = constant(0.0, 103)
    fields = _scientific_fields(
        candidate,
        {**old, "observed": h[:103], "covariance_true": np.eye(103)},
        1.0,
        None,
    )
    return {
        "case_id": cid,
        "signal": signal,
        "noise": "ar1",
        "arrays": {
            **old,
            "time_s": t,
            "signal": h,
            "observed": h.copy(),
            "covariance_true": np.eye(205),
            "full_time_s": evaluation_times(old["main_time_s"]),
        },
        "short": {
            **fields,
            "matrix_case_id": cid,
            "matrix_level": "reference",
            "matrix_condition": "known_covariance",
            "matrix_origin": "main_002",
            "source_identity": {
                "case_id": cid,
                "signal_id": signal,
                "model": "ar1",
                "block": 1,
                "condition": "known_covariance",
            },
            "status": "success",
            "background_duration_seconds": None,
            "planned_members": 4,
            "search_calls": 4,
            "original_candidate": candidate,
            "costs": {"worker_wall_seconds": 2.5},
        },
    }


def test_full_grid_and_native_prefix_are_distinct(assessment, case):
    selected = constant(0.0)
    # A deliberately different native vector checks that there is no replacement.
    selected["prediction"] = [1.0] * 103 + [2.0] * 102
    r = assessment.assess(case, selected)
    assert r["long"]["candidate"] == selected
    assert r["deltas"]["main"]["value"] == 0
    assert r["deltas"]["support"]["value"] == 0
    assert r["deltas"]["endpoints"]["value"] == 0
    errors = r["long"]["errors"]
    assert errors["full"]["relative_l2"] == 1
    truth = case["arrays"]["signal"]
    assert r["deltas"]["training"]["value"] == pytest.approx(
        math.hypot(*(truth[:103] - 1)) / math.hypot(*truth[:103]) - 1
    )
    extra = case["arrays"]["full_time_s"][1024:]
    h = [math.exp(-t / 0.004) * math.cos(400 * math.pi * t) for t in extra]
    for key, values in (("extra_training", 2 - truth[103:]), ("extra", h)):
        assert "relative_l2" not in errors[key]
        assert errors[key]["rms_over_amplitude"] == pytest.approx(
            math.hypot(*values) / math.sqrt(len(values)), rel=2e-14, abs=0
        )
        assert errors[key]["max_over_amplitude"] == pytest.approx(
            max(map(abs, values)), rel=2e-14, abs=0
        )
    plots = assessment.plot_data(case, r)
    assert set(plots["short"]) == {"training", "main", "support", "endpoints"}
    assert len(plots["short"]["training"]["prediction"]) == 103
    assert len(plots["long"]["training"]["observed"]) == 205
    np.testing.assert_array_equal(
        plots["long"]["training"]["prediction"], selected["prediction"]
    )
    np.testing.assert_array_equal(plots["long"]["extra"]["time_s"], extra)
    assert json.loads(json.dumps(r, allow_nan=False)) == r


def test_finite_grid_does_not_hide_a_pole_outside_the_common_domain(assessment, case):
    shift = 0.03
    candidate = {
        "tree": op("/", q(1), op("-", T, q(shift))),
        "display_equation": "1 / (t - 0.03)",
        "prediction": (1 / (case["arrays"]["time_s"] - shift)).tolist(),
    }
    out = assessment.assess(case, candidate)["long"]
    assert out["proofs"]["common"]["domain"]["status"] == "defined_everywhere"
    assert out["proofs"]["full"]["domain"]["status"] == "nonremovable_singularities"
    assert out["proofs"]["full"]["original_family"]["status"] == "proven_nonmember"
    assert out["proofs"]["full"]["physical_identification"]["status"] == "not_assessed"
    t = case["arrays"]["full_time_s"]
    truth = np.exp(-t / 0.004) * np.cos(400 * math.pi * t)
    expected = math.hypot(*(1 / (t - shift) - truth)) / math.hypot(*truth)
    assert out["errors"]["full"]["relative_l2"] == pytest.approx(expected, rel=1e-14)


def test_late_hole_invalidates_whole_late_grid_but_not_early_error(assessment, case):
    shift = case["arrays"]["full_time_s"][-1]
    candidate = {
        "tree": op("/", q(1), op("-", T, q(shift))),
        "display_equation": f"1 / (t - {shift!s})",
        "prediction": (1 / (case["arrays"]["time_s"] - shift)).tolist(),
    }
    record = assessment.assess(case, candidate)
    errors = record["long"]["errors"]
    assert errors["full"]["relative_l2"] is None
    assert errors["extra"]["rms_over_amplitude"] is None
    assert record["deltas"]["main"]["value"] > 0
    points = assessment.plot_data(case, record)["long"]["extra"]
    assert np.isfinite(points["prediction"][:-1]).all()
    assert np.isnan(points["prediction"][-1]) and points["reasons"][-1]
    json.dumps(record, allow_nan=False)


def test_endpoint_failure_keeps_other_edge_values(assessment, case):
    selected = {
        "tree": op("/", q(1), op("-", T, q(0.025))),
        "display_equation": "1 / (t - 0.025)",
        "prediction": (1 / (case["arrays"]["time_s"] - 0.025)).tolist(),
    }
    record = assessment.assess(case, selected)
    assert record["deltas"]["endpoints"]["value"] is None
    edges = record["long"]["edges_ms"]
    assert edges["0"]["prediction"] == -40
    assert edges["25"]["prediction"] is None and edges["25"]["reason"]
    assert edges["50"]["prediction"] == 40


def test_withheld_package_has_no_fallback_or_extrapolation(assessment, case):
    reason = "reference_width_exceeds_bound"
    r = assessment.assess(case, None, reason=reason)
    assert r["deltas"]["main"]["short"] == 1
    assert r["deltas"]["main"]["value"] is None
    assert r["long"]["errors"]["extra_training"]["reason"] == reason
    assert r["long"]["proofs"]["full"]["domain"]["status"] == "not_assessed"
    plots = assessment.plot_data(case, r)
    assert plots["long"]["training"]["prediction"] is None
    assert plots["long"]["training"]["reasons"] == [reason] * 205
    case["short"] = None
    with pytest.raises(ValueError, match="Missing historical"):
        assessment.assess(case, constant(0.0))
    case["case_id"] = f"{case['signal']}-technical-ar1"
    technical = assessment.assess(case, constant(0.0))
    assert technical["short"] is technical["deltas"] is None
    assert assessment.plot_data(case, technical)["short"] is None


def test_changed_grid_or_archived_secondary_error_stops_replay(assessment, case):
    with pytest.raises(ValueError, match="reason"):
        assessment.assess(case, None)
    with pytest.raises(ValueError, match="length"):
        assessment.assess(case, constant(0.0, 103))
    case["short"]["errors"]["support"]["relative_l2"] = np.nextafter(1.0, 2.0)
    with pytest.raises(ValueError, match="Historical K"):
        assessment.assess(case, constant(0.0))
    altered = case["arrays"]["full_time_s"].copy()
    altered[-1] = np.nextafter(altered[-1], 1.0)
    case["arrays"]["full_time_s"] = altered
    with pytest.raises(ValueError, match="grid"):
        assessment.assess(case, constant(0.0))


def test_planned_groups_missing_patterns_extremes_and_intervals(assessment, case):
    template = assessment.assess(case, constant(0.0))
    records = []
    for spec in inputs.case_specs():
        record = copy.deepcopy(template)
        record.update(
            case_id=spec["id"], signal=spec["signal_id"], noise=spec["noise_model"]
        )
        i = spec["block"]
        if spec["noise_model"] == "ar1":
            short, long = 15.0, float(i)
            if spec["signal_id"] == "signal_250_6ms" and i in (18, 28):
                short = None
        elif spec["signal_id"] == "signal_200_4ms":
            short, long = None, None
        else:
            short, long = (None if i == 1 else 0.0), (None if i >= 3 else 1e240)
        for key, value in (("short", short), ("long", long)):
            record[key]["errors"]["main"]["relative_l2"] = value
        record["deltas"] = assessment._deltas(record["short"], record["long"])
        records.append(record)
    summary = assessment.summarize(records)
    assert summary["historical_package_costs"]["worker_wall_seconds"]["total"] == 200
    groups = summary["signals"]
    ar = groups["signal_200_4ms"]["models"]["ar1"]["contrasts"]
    primary = ar["main"]
    assert (primary["negative"], primary["equal"], primary["positive"]) == (14, 1, 15)
    assert primary["mean"] == primary["median"] == 0.5
    assert (primary["minimum"], primary["maximum"]) == (-14, 15)
    assert primary["range"] == 29 and primary["range_reason"] is None
    assert primary["sample_sd"] == pytest.approx(math.sqrt(30 * 31 / 12))
    assert primary["mcse"] == pytest.approx(math.sqrt(31 / 12))
    for bound, p in (("lower", 0.0125), ("upper", 0.9875)):
        q = (primary["interval"][bound] - 0.5) / primary["mcse"]
        assert student_t.cdf(q, 29) == pytest.approx(p, abs=1e-12)
    assert ar["training"]["interval"] is None
    incomplete = groups["signal_250_6ms"]["models"]["ar1"]["contrasts"]["main"]
    assert incomplete["available"] == 28 and incomplete["sample_sd"] is not None
    assert incomplete["mcse"] is incomplete["interval"] is None
    empty = groups["signal_200_4ms"]["models"]["white"]["contrasts"]["main"]
    assert (
        empty["available"] == 0 and empty["pair_availability"]["both_unavailable"] == 10
    )
    assert empty["mean"] is empty["sample_sd"] is empty["median"] is None
    assert empty["range"] is None and empty["range_reason"] == "no_finite_pairs"
    single = groups["signal_250_6ms"]["models"]["white"]["contrasts"]["main"]
    assert single["range"] == 0
    assert single["pair_availability"] == {
        "both_available": 1,
        "only_short_available": 8,
        "only_long_available": 1,
        "both_unavailable": 0,
    }
    assert single["mean"] == single["median"] == 1e240 and single["sample_sd"] is None
    assert single["interval"] is None
    json.dumps(summary, allow_nan=False)
    with pytest.raises(ValueError, match="80"):
        assessment.summarize(records[:-1])
    with pytest.raises(ValueError, match="duplicate"):
        assessment.summarize(records + [records[0]])
    records[-1]["deltas"]["main"]["value"] = 1.0
    with pytest.raises(ValueError, match="paired differences"):
        assessment.summarize(records)
