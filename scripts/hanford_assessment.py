"""Post-selection H1 case-study assessment on the registered real-time grids."""

import copy
import math
from collections import Counter
from fractions import Fraction
from functools import cache

import hanford_case_plan as plan
import numpy as np
import window_rank
from check_hanford_case import unit_signal
from hanford_case_calibration import FS, LONG, SHORT
from window_assessment import FULL_INTERVAL, _check_candidate
from window_comparison_grid import evaluation_times

from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study_assessment as main
from ringdown_sr import main_study_inputs as inputs
from ringdown_sr import noise_pilot_assessment as pilot
from ringdown_sr.losses import CovarianceLoss
from ringdown_sr.noise_background_plots import _replay
from ringdown_sr.structure_proof import assess_structure

FORMAT = "ringdown-sr-hanford-case-001-assessment"
IDENTITY = (
    "case_id",
    "block",
    "frequency_hz",
    "decay_time_s",
    "gps_second",
    "sample_in_second",
    "arm",
    "n",
    "amplitude",
    "reference_amplitude",
)


@cache
def _times():
    common, _ = inputs.derive_common_inputs()
    full = evaluation_times(common["main_time_s"])
    return {
        "main": full[:1024],
        "support": common["support_time_s"],
        "endpoints": common["endpoint_time_s"],
        "extra": full[1024:],
        "end_50": np.array([0.05]),
    }


def _points(case, candidate, reason):
    """Keep the original native vector and replay all other times without refits."""
    n, f, a = case["n"], case["frequency_hz"], case["arrays"]
    amplitude, ref = case["amplitude"], case["reference_amplitude"]
    if (
        (n, case["arm"]) not in plan.ORDER
        or case["decay_time_s"] != plan.SIGNALS.get(f)
        or not pilot._finite(amplitude)
        or amplitude <= 0
        or not pilot._finite(ref)
        or not np.array_equal(a["time_s"], np.arange(n) / FS)
        or pilot._vector(a["observed"], "observed").shape != (n,)
    ):
        raise ValueError("Invalid H1 assessment inputs.")
    _check_candidate(candidate, n, reason)
    points = {}
    for role, t in {"training": a["time_s"], **_times()}.items():
        if role in ("extra", "end_50") and n == SHORT:
            continue
        # The injection is computed at N205 before either prefix is taken.
        h = (
            unit_signal(f, np.arange(LONG) / FS)[:n]
            if role == "training"
            else unit_signal(f, t)
        )
        truth = amplitude * h
        if candidate is None:
            prediction, reasons = None, [reason] * len(t)
        elif role == "training":
            prediction, reasons = np.asarray(candidate["prediction"]), [None] * n
        else:
            prediction, reasons = _replay(candidate["tree"], t)
        points[role] = {
            "time_s": t,
            "truth": truth,
            "reference": ref * h,
            "prediction": prediction,
            "reasons": reasons,
        }
    if not np.array_equal(points["training"]["truth"], a["truth"]):
        raise ValueError("H1 truth differs from the original scaled injection.")
    points["training"]["observed"] = a["observed"]
    return points


def plot_data(case, record):
    """Expose the exact plotted values, including isolated undefined samples."""
    if any(record[key] != case[key] for key in IDENTITY):
        raise ValueError("H1 plot and assessment differ.")
    return _points(case, record["candidate"], record["reason"])


def _errors(points, amplitude):
    def metric(*roles, part=slice(None), late=False):
        # A hole invalidates the entire specified discrete grid, never just one row.
        selected = [points[k] for k in roles]
        reason = next((r for p in selected for r in p["reasons"][part] if r), None)
        truth = np.concatenate([p["truth"][part] for p in selected])
        prediction = (
            None
            if reason
            else np.concatenate([p["prediction"][part] for p in selected])
        )
        if not late:
            return main.curve_metrics(prediction, truth, amplitude, reason=reason)
        if reason:
            return pilot._unavailable(reason, amplitude=True)
        # Reuse power-of-two scaling before subtracting near-equal binary64
        # values. A relative L2 error is not an endpoint for these grids.
        result = main.curve_metrics(prediction, truth, amplitude)
        rms, peak = result["rms_over_amplitude"], result["max_over_amplitude"]
        available = rms is not None and peak is not None
        return {
            "status": "available" if available else "numerical_unresolved",
            "reason": None if available else "amplitude_error_out_of_range",
            "rms_over_amplitude": rms,
            "max_over_amplitude": peak,
        }

    errors = {
        role: metric(role, part=slice(SHORT) if role == "training" else slice(None))
        for role in main.ROLES
    }
    edges = {
        "0": metric("endpoints", part=slice(1), late=True),
        "25": metric("endpoints", part=slice(1, 2), late=True),
    }
    if "extra" in points:
        errors.update(
            full=metric("main", "extra"),
            extra=metric("extra", late=True),
            extra_training=metric("training", part=slice(SHORT, None), late=True),
        )
        edges["50"] = metric("end_50", late=True)
    return errors, edges


def _diagnostics(training, weight, reason):
    """Use the first 103 points for the offset, the entire window for whitening."""
    g, s = training["prediction"], training["truth"]
    fraction = weighted = None
    offset_reason = weighted_reason = reason
    if g is not None:
        # Exact binary rationals avoid squaring extreme native errors in Float64.
        e = [
            Fraction(float(x)) - Fraction(float(y))
            for x, y in zip(g[:SHORT], s[:SHORT], strict=True)
        ]
        sq = sum(x * x for x in e)
        if sq:
            fraction = float(sum(e) ** 2 / (SHORT * sq))
        else:
            offset_reason = "zero_error_energy"
        peak = max(float(np.max(np.abs(g))), float(np.max(np.abs(s))))
        scale = math.ldexp(1.0, math.frexp(peak)[1] - 1)
        z = weight.whiten(g / scale - s / scale)
        weighted = main._norm_ratio(
            math.hypot(*z), scale, math.hypot(*weight.whiten(s)), 1.0
        )
        if weighted is None:
            weighted_reason = "weighted_relative_l2_out_of_range"
    return {
        "constant_error_fraction": fraction,
        "constant_error_reason": offset_reason,
        "weighted_relative_l2": weighted,
        "weighted_relative_l2_reason": weighted_reason,
    }


def _proofs(candidate, long):
    intervals = {"common": main.MAIN_INTERVAL}
    if long:
        intervals["full"] = FULL_INTERVAL
    rank = (
        None if candidate is None else window_rank.check(candidate["tree"], long=long)
    )
    proofs = {}
    for name, interval in intervals.items():
        if candidate is None:
            proof = {
                k: {"status": "not_assessed"}
                for k in (
                    "algebraic_identity",
                    "domain",
                    "original_family",
                    "continuous_extension",
                )
            }
        else:
            proof = sources.read_json(
                sources.json_bytes(assess_structure(candidate["tree"], interval))
            )
            hole = rank["denominators"][name]["status"] == "proven_zero"
            if (hole and proof["domain"]["status"] == "defined_everywhere") or (
                (hole or rank["status"] == "excluded")
                and proof["original_family"]["status"] == "proven_member"
            ):
                raise ValueError("Contradictory H1 structure and interval proofs.")
        proof["physical_identification"] = {"status": "not_assessed"}
        proofs[name] = proof
    return proofs, rank


def assess(case, candidate, *, reason=None):
    """Assess one verified output or retained failure, including its matching fit."""
    points = _points(case, candidate, reason)
    a, n = case["arrays"], case["n"]
    weight = CovarianceLoss(a["covariance"])
    if weight.n_samples != n:
        raise ValueError("Wrong H1 covariance dimension.")
    info = None
    if n == LONG:
        # The first block of the same lower Cholesky factor whitens C205[:103,:103].
        z = weight.whiten(unit_signal(case["frequency_hz"], a["time_s"]))
        info = float(z[SHORT:] @ z[SHORT:] / (z @ z))
    errors, edges = _errors(points, case["amplitude"])
    proofs, rank = _proofs(candidate, n == LONG)
    ref = abs(case["reference_amplitude"] / case["amplitude"] - 1)
    return {
        "format": FORMAT,
        **{key: case[key] for key in IDENTITY},
        "candidate": copy.deepcopy(candidate),
        "reason": reason,
        "errors": errors,
        "edges_ms": edges,
        "reference_method": "OLS" if case["arm"] == "O" else "GLS",
        "reference_relative_l2": ref if math.isfinite(ref) else None,
        "reference_reason": None
        if math.isfinite(ref)
        else "reference_error_out_of_range",
        "extra_information_fraction": info,
        **_diagnostics(points["training"], weight, reason),
        "proofs": proofs,
        "rank": rank,
        "observation_sha256": sources.fingerprint(a["observed"])["sha256"],
        "prefix_sha256": sources.fingerprint(a["observed"][:SHORT])["sha256"],
        "covariance_sha256": sources.fingerprint(a["covariance"])["sha256"],
    }


def index_records(records):
    """Validate all 56 registered slots independently of the execution order."""
    expected = {}
    for block in plan.checked_schedule()["blocks"]:
        for case in block["cases"]:
            for package in case["packages"]:
                key = (
                    case["frequency_hz"],
                    block["block"],
                    package["n"],
                    package["arm"],
                )
                expected[key] = (
                    package["id"],
                    case["decay_time_s"],
                    block["gps_second"],
                    block["sample_in_second"],
                )
    index = {}
    for r in records:
        key = r["frequency_hz"], r["block"], r["n"], r["arm"]
        identity = (
            r["case_id"],
            r["decay_time_s"],
            r["gps_second"],
            r["sample_in_second"],
        )
        if key in index or expected.get(key) != identity:
            raise ValueError("Unexpected or duplicate H1 assessment.")
        index[key] = r
    if index.keys() != expected.keys():
        raise ValueError("Expected 56 H1 assessments, including failures.")
    return index


def _contrast(left, right, *, reference=False):
    pairs = []
    patterns = Counter()
    for a, b in zip(left, right, strict=True):
        x = a["errors"]["main"]["relative_l2"]
        y = (
            b["reference_relative_l2"]
            if reference
            else b["errors"]["main"]["relative_l2"]
        )
        if any(v is not None and (not pilot._finite(v) or v < 0) for v in (x, y)):
            raise ValueError("Invalid H1 relative error.")
        patterns[x is not None, y is not None] += 1
        diff, reason = None, "one_or_both_endpoints_unavailable"
        if x is not None and y is not None:
            diff, reason = x - y, None
            if not math.isfinite(diff):
                diff, reason = None, "paired_difference_out_of_range"
        pairs.append(
            {
                "block": a["block"],
                "left": x,
                "right": y,
                "value": diff,
                "reason": reason,
            }
        )
    stats = pilot._stats(pairs, len(pairs))
    values = [p["value"] for p in pairs if p["value"] is not None]
    span = max(values) - min(values) if values else None
    return {
        **stats,
        "negative": sum(v < 0 for v in values),
        "positive": sum(v > 0 for v in values),
        "equal": sum(v == 0 for v in values),
        "range": span if span is not None and math.isfinite(span) else None,
        "range_reason": "no_finite_pairs"
        if not values
        else (None if math.isfinite(span) else "range_out_of_range"),
        "conditional_on_available_pairs": len(values) != len(pairs),
        "pair_availability": {
            "both_available": patterns[True, True],
            "only_left_available": patterns[True, False],
            "only_right_available": patterns[False, True],
            "both_unavailable": patterns[False, False],
        },
    }


def contrasts(index, f):
    groups = {
        (n, arm): [index[f, b, n, arm] for b in range(1, 8)] for n, arm in plan.ORDER
    }
    result = {}
    for n, ms in ((SHORT, 25), (LONG, 50)):
        result[f"E64_minus_O_{ms}"] = _contrast(groups[n, "E64"], groups[n, "O"])
        for arm, ref in (("O", "OLS"), ("E64", "GLS")):
            result[f"{arm}_minus_{ref}_{ms}"] = _contrast(
                groups[n, arm], groups[n, arm], reference=True
            )
    for arm in ("O", "E64"):
        result[f"{arm}_50_minus_25"] = _contrast(groups[LONG, arm], groups[SHORT, arm])
    return result


def summarize(records):
    """Describe paired L25 contrasts without assuming independent placements."""
    index = index_records(records)
    signals = {}
    for f in plan.SIGNALS:
        group = [r for (freq, *_), r in index.items() if freq == f]
        if len({r["amplitude"] for r in group}) != 1:
            raise ValueError("H1 amplitude changed between slots.")
        for b in range(1, 8):
            block = [index[f, b, n, arm] for n, arm in plan.ORDER]
            if len({r["prefix_sha256"] for r in block}) != 1 or any(
                index[f, b, n, "O"]["observation_sha256"]
                != index[f, b, n, "E64"]["observation_sha256"]
                for n in (SHORT, LONG)
            ):
                raise ValueError("H1 observation pairing failed.")
        (info,) = {r["extra_information_fraction"] for r in group if r["n"] == LONG}
        signals[str(f)] = {
            "contrasts": contrasts(index, f),
            "extra_information_fraction": info,
            "unavailable_packages": sum(r["candidate"] is None for r in group),
        }
    for n in (SHORT, LONG):
        if len({r["covariance_sha256"] for r in records if r["n"] == n}) != 1:
            raise ValueError("H1 covariance changed between slots.")
    return {
        "format": FORMAT,
        "primary_endpoint": main.PRIMARY_ENDPOINT,
        "primary_contrast": "E64_minus_O_25",
        "null_relative_l2": 1.0,
        "signals": signals,
    }
