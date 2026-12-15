"""Manufactured controls for H1 assessments, without loading detector data."""

import json
import math
from pathlib import Path

import numpy as np
import pytest
from test_structure_proof import T, op, q

from ringdown_sr.signals import ringdown_signal


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import hanford_assessment

    return hanford_assessment


def _case(n=205, arm="O", frequency=200):
    t = np.arange(205) / 4096
    tau = {200: 0.004, 250: 0.006}[frequency]
    h = ringdown_signal(t, amplitude=1.0, frequency_hz=frequency, decay_time_s=tau)
    return {
        "case_id": f"h1-00-f{frequency}-n{n}-{arm}",
        "block": 0,
        "frequency_hz": frequency,
        "decay_time_s": tau,
        "gps_second": 1260703630,
        "sample_in_second": 0,
        "n": n,
        "arm": arm,
        "amplitude": 0.125,
        "reference_amplitude": -0.25,
        "arrays": {
            "time_s": t[:n],
            "truth": 0.125 * h[:n],
            "observed": -0.25 * h[:n],
            "covariance": np.eye(n),
        },
    }


def _zero(n):
    return {"tree": q(0), "prediction": [0.0] * n, "display_equation": "0.0"}


@pytest.mark.parametrize("n,arm", [(103, "O"), (205, "E64")])
def test_native_prefix_and_fixed_shape_with_signed_amplitude(api, n, arm):
    case = _case(n, arm)
    a = case["arrays"]
    # Keep the native vector distinct from an off-grid replay of the tree.
    candidate = _zero(n)
    candidate["prediction"] = [0.5] * 103 + [-0.75] * (n - 103)
    out = api.assess(case, candidate)
    assert out["candidate"] == candidate
    assert out["reference_method"] == ("OLS" if arm == "O" else "GLS")
    assert out["reference_relative_l2"] == 3
    errors = out["errors"]
    for role in ("main", "support", "endpoints"):
        assert errors[role]["relative_l2"] == 1
    s = a["truth"][:103]
    e = 0.5 - s
    assert errors["training"]["relative_l2"] == pytest.approx(
        math.hypot(*e) / math.hypot(*s)
    )
    assert out["constant_error_fraction"] == pytest.approx(
        103 * np.mean(e) ** 2 / (e @ e)
    )
    grids = api.plot_data(case, out)
    assert len(grids["training"]["observed"]) == n
    assert np.array_equal(grids["training"]["prediction"], candidate["prediction"])
    assert np.array_equal(grids["main"]["reference"], -2 * grids["main"]["truth"])
    if n == 103:
        assert set(grids) == {"training", "main", "support", "endpoints"}
        assert set(out["proofs"]) == set(out["rank"]["denominators"]) == {"common"}
        assert set(out["edges_ms"]) == {"0", "25"}
    else:
        assert errors["full"]["relative_l2"] == 1
        assert set(out["edges_ms"]) == {"0", "25", "50"}
        late = grids["extra"]["time_s"]
        truth = [math.exp(-t / 0.004) * math.cos(400 * math.pi * t) for t in late]
        for role, diff in (
            ("extra", truth),
            ("extra_training", (-0.75 - a["truth"][103:]) / 0.125),
        ):
            assert "relative_l2" not in errors[role]
            assert errors[role]["rms_over_amplitude"] == pytest.approx(
                math.hypot(*diff) / math.sqrt(len(diff))
            )
            assert errors[role]["max_over_amplitude"] == pytest.approx(
                max(map(abs, diff))
            )
    assert json.loads(json.dumps(out, allow_nan=False)) == out


def test_weighted_error_on_ordinary_output_uses_full_estimated_matrix(api):
    case = _case()
    a = case["arrays"]
    i = np.arange(205)
    c = a["covariance"] = 0.78 ** np.abs(i[:, None] - i)
    s = a["truth"]
    candidate = _zero(205)
    candidate["prediction"] = s.tolist()
    candidate["prediction"][104] = 0.4
    out = api.assess(case, candidate)
    assert out["constant_error_fraction"] is None
    assert out["constant_error_reason"] == "zero_error_energy"
    e = candidate["prediction"] - s
    full = s @ np.linalg.solve(c, s)
    short = s[:103] @ np.linalg.solve(c[:103, :103], s[:103])
    assert out["weighted_relative_l2"] == pytest.approx(
        math.sqrt((e @ np.linalg.solve(c, e)) / full), rel=1e-13
    )
    assert out["extra_information_fraction"] == pytest.approx(
        1 - short / full, abs=1e-14
    )


def test_one_missing_value_disables_only_affected_grids(api):
    case = _case()
    t = case["arrays"]["time_s"]
    extra = api.plot_data(case, api.assess(case, _zero(205)))["extra"]["time_s"]
    pole = extra[100]
    candidate = {
        "tree": op("/", q(1), op("-", T, q(pole))),
        "prediction": (1 / (t - pole)).tolist(),
        "display_equation": f"1.0 / (t - {pole!s})",
    }
    out = api.assess(case, candidate)
    assert out["errors"]["main"]["relative_l2"] is not None
    assert out["errors"]["extra"]["rms_over_amplitude"] is None
    assert out["errors"]["full"]["relative_l2"] is None
    assert out["errors"]["extra_training"]["max_over_amplitude"] is not None
    assert out["proofs"]["common"]["domain"]["status"] == "defined_everywhere"
    assert out["proofs"]["full"]["domain"]["status"] == "nonremovable_singularities"
    assert out["rank"]["denominators"]["full"]["status"] == "proven_zero"
    assert out["rank"]["status"] == "excluded"
    plotted = api.plot_data(case, out)["extra"]
    assert np.flatnonzero(~np.isfinite(plotted["prediction"])).tolist() == [100]
    assert plotted["reasons"][100]


def test_no_replacement_for_width_failure(api):
    case = _case()
    reason = "reference_width_exceeds_bound"
    out = api.assess(case, None, reason=reason)
    assert out["candidate"] is out["rank"] is out["weighted_relative_l2"] is None
    assert out["proofs"]["full"]["domain"]["status"] == "not_assessed"
    assert all(v["reason"] == reason for v in out["errors"].values())
    assert out["reference_relative_l2"] == 3
    for grid in api.plot_data(case, out).values():
        assert grid["prediction"] is None
        assert set(grid["reasons"]) == {reason}
    with pytest.raises(ValueError, match="requires a reason"):
        api.assess(case, None)
    with pytest.raises(ValueError, match="native prediction"):
        api.assess(case, _zero(103))
    case["arrays"]["truth"][0] += 1
    with pytest.raises(ValueError, match="truth"):
        api.assess(case, _zero(205))


def test_registered_pairs_all_availability_patterns_and_conditional_summary(api):
    rows = []
    for b in api.plan.checked_schedule()["blocks"]:
        for c in b["cases"]:
            for package in c["packages"]:
                n, arm, f = package["n"], package["arm"], c["frequency_hz"]
                case = _case(n, arm, f)
                case.update(
                    case_id=package["id"],
                    **{k: b[k] for k in ("block", "gps_second", "sample_in_second")},
                )
                block = b["block"]
                missing = (
                    f == 250 or n == 103 and block in ({2, 4} if arm == "O" else {3, 4})
                )
                row = (
                    api.assess(case, None, reason="package_failed")
                    if missing
                    else api.assess(case, _zero(n))
                )
                rows.append(row)
    index = api.index_records(rows)
    # Manufactured E64 error makes the sign and range independently checkable.
    index[200, 1, 103, "E64"]["errors"]["main"]["relative_l2"] = 0.25
    result = api.summarize(rows)
    assert json.loads(json.dumps(result, allow_nan=False)) == result
    assert result["primary_contrast"] == "E64_minus_O_25"
    contrasts = result["signals"]["200"]["contrasts"]
    primary = contrasts["E64_minus_O_25"]
    assert primary["pair_availability"] == {
        "both_available": 4,
        "only_left_available": 1,
        "only_right_available": 1,
        "both_unavailable": 1,
    }
    assert primary["conditional_on_available_pairs"]
    assert [p["value"] for p in primary["values"]] == [-0.75, None, None, None, 0, 0, 0]
    assert primary["mean"] == -0.75 / 4 and primary["median"] == 0
    assert primary["negative"] == 1 and primary["range"] == 0.75
    assert contrasts["E64_50_minus_25"]["values"][0]["value"] == 0.75
    assert contrasts["O_minus_OLS_50"]["mean"] == -2
    assert contrasts["E64_minus_GLS_25"]["values"][0]["value"] == -2.75
    assert contrasts["E64_minus_O_50"]["equal"] == 7
    assert "interval" not in primary and "mcse" not in primary
    empty = result["signals"]["250"]["contrasts"]["E64_minus_O_25"]
    assert empty["available"] == 0 and empty["median"] is empty["mean"] is None
    with pytest.raises(ValueError, match="56"):
        api.summarize(rows[:-1])
    with pytest.raises(ValueError, match="duplicate"):
        api.summarize(rows + [rows[0]])
    index[200, 1, 205, "O"]["prefix_sha256"] = "other"
    with pytest.raises(ValueError, match="pairing"):
        api.summarize(rows)


def test_late_error_preserves_one_ulp_before_normalizing(api):
    case = _case(frequency=250)
    amplitude = case["amplitude"] = 0.1063148235667921
    s = case["arrays"]["truth"] = amplitude * api.unit_signal(
        250, case["arrays"]["time_s"]
    )
    candidate = _zero(205)
    g = s.copy()
    g[125] = np.nextafter(s[125], np.inf)
    candidate["prediction"] = g.tolist()
    late = api.assess(case, candidate)["errors"]["extra_training"]
    expected = (g[125] - s[125]) / amplitude
    assert late["max_over_amplitude"] == expected > 0
    assert late["rms_over_amplitude"] == pytest.approx(
        expected / math.sqrt(102), rel=5e-16, abs=0
    )
