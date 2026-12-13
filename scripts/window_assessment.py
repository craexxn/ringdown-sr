"""Evaluate paired K selections on registered grids, without fitting or reselection."""

import copy
import math
from collections import Counter
from fractions import Fraction

import numpy as np
from matrix_supplement_package import _scientific_fields
from matrix_supplement_report import _validate_slot
from window_comparison_grid import FULL_SHA256

from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study_assessment as main
from ringdown_sr import main_study_inputs as inputs
from ringdown_sr import noise_pilot_assessment as pilot
from ringdown_sr.noise_background_plots import _replay
from ringdown_sr.signals import ringdown_signal
from ringdown_sr.structure_proof import assess_structure

SHORT, LONG = 103, 205
FULL_INTERVAL = (Fraction(0), Fraction(1, 20))
FORMAT = "ringdown-sr-window-assessment-1"


def _axes(case):
    """Retain the archived reference for the first half, including both endpoints."""
    a = case["arrays"]
    full = pilot._vector(a["full_time_s"], "full_time_s")
    if (
        sources.fingerprint(full)["sha256"] != FULL_SHA256
        or not np.array_equal(full[:1024], a["main_time_s"])
        or not np.array_equal(a["time_s"], np.arange(LONG) / 4096)
    ):
        raise ValueError("Unexpected window assessment grid.")
    prefix = {
        **a,
        **{key: a[key][:SHORT] for key in ("time_s", "observed", "signal")},
        "covariance_true": a["covariance_true"][:SHORT, :SHORT],
    }
    parameters = inputs.SIGNALS[case["signal"]]
    late = full[1024:]
    end = np.array([0.050])
    axes = {
        "extra": (late, ringdown_signal(late, **parameters)),
        "end_50": (end, ringdown_signal(end, **parameters)),
    }
    return prefix, axes


def _check_candidate(candidate, n, reason):
    if candidate is None:
        if type(reason) is not str or not reason:
            raise ValueError("Missing selected output requires a reason.")
        return
    if reason is not None or not isinstance(candidate.get("display_equation"), str):
        raise ValueError("Inconsistent original formula or failure status.")
    if pilot._vector(candidate["prediction"], "native prediction").shape != (n,):
        raise ValueError("Wrong length of selected native prediction.")


def _shared(candidate, prefix, reason, archived=None):
    """Use the original N103 evaluator, retaining the entire unmodified candidate."""
    selected = (
        None
        if candidate is None
        else {**candidate, "prediction": candidate["prediction"][:SHORT]}
    )
    fields = _scientific_fields(selected, prefix, 1.0, reason)
    if archived is not None:
        sources._same(
            fields,
            {k: archived[k] for k in fields},
            "Historical K assessment differs from the original record.",
        )
    return {
        "candidate": copy.deepcopy(candidate),
        "reason": reason,
        "errors": fields["errors"],
        "proofs": {"common": fields["supplemental"]},
        "topology_descriptor": fields["topology_descriptor"],
        "common_diagnostics": fields["diagnostics"],
        "common_references": fields["reference_binding"],
    }


def _early(case, prefix):
    old = case["short"]
    if old is None:
        if case["case_id"] != f"{case['signal']}-technical-ar1":
            raise ValueError("Missing historical K record.")
        return None
    spec = {
        "id": case["case_id"],
        "signal_id": case["signal"],
        "noise_model": case["noise"],
        "block": int(case["case_id"].rsplit("-", 1)[1]),
    }
    _validate_slot(spec, "reference", "known_covariance", old)
    candidate = old["original_candidate"]
    reason = old["primary"]["reason"] if candidate is None else None
    _check_candidate(candidate, SHORT, reason)
    return {
        **_shared(candidate, prefix, reason, old),
        "source_identity": copy.deepcopy(old["source_identity"]),
        "origin": old["matrix_origin"],
        "costs": copy.deepcopy(old["costs"]),
    }


def _amplitude(prediction, truth, reason):
    # Late errors deliberately have no normalization by the near-zero tail.
    if prediction is None:
        return pilot._unavailable(reason, amplitude=True)
    return pilot._amplitude_errors(prediction, truth, 1.0)


def _extended(case, prefix, axes, candidate, reason):
    _check_candidate(candidate, LONG, reason)
    result = _shared(candidate, prefix, reason)
    errors = result["errors"]
    a = case["arrays"]
    native = end = full = extra = None
    full_reason = extra_reason = end_reason = reason
    if candidate is not None:
        tree = candidate["tree"]
        native = np.asarray(candidate["prediction"])[SHORT:]
        extra, extra_reason = pilot._prediction(tree, axes["extra"][0])
        end, end_reason = pilot._prediction(tree, axes["end_50"][0])
        early, early_reason = pilot._prediction(tree, a["main_time_s"])
        full_reason = early_reason or extra_reason
        if full_reason is None:
            full = np.concatenate((early, extra))
        proof = sources.read_json(
            sources.json_bytes(assess_structure(tree, FULL_INTERVAL))
        )
        proof["physical_identification"] = {"status": "not_assessed"}
    else:
        proof = copy.deepcopy(result["proofs"]["common"])
    result["proofs"]["full"] = proof
    extra_truth = axes["extra"][1]
    full_truth = np.concatenate((a["main_truth"], extra_truth))
    errors["full"] = main.curve_metrics(full, full_truth, 1.0, reason=full_reason)
    errors["extra"] = _amplitude(extra, extra_truth, extra_reason)
    errors["extra_training"] = _amplitude(native, a["signal"][SHORT:], reason)
    # Check each edge separately even when another edge is singular.
    edges = {}
    for i, ms in enumerate((0, 25, 50)):
        if i < 2:
            t, h = a["endpoint_time_s"][i : i + 1], a["endpoint_truth"][i : i + 1]
            p, why = (
                (None, reason)
                if candidate is None
                else pilot._prediction(candidate["tree"], t)
            )
        else:
            t, h = axes["end_50"]
            p, why = end, end_reason
        edges[str(ms)] = {
            "time_s": float(t[0]),
            "truth": float(h[0]),
            "prediction": None if p is None else float(p[0]),
            **_amplitude(p, h, why),
        }
    result["edges_ms"] = edges
    result["full_reference"] = {
        "time_s": sources.fingerprint(a["full_time_s"]),
        "truth": sources.fingerprint(full_truth),
    }
    return result


def _delta(short, long):
    values = {}
    for key, error in (("short", short), ("long", long)):
        value = error["relative_l2"]
        if value is not None and (not pilot._finite(value) or value < 0):
            raise ValueError("Expected finite nonnegative relative error or null.")
        values[key] = value
    reason, diff = "one_or_both_endpoints_unavailable", None
    if None not in values.values():
        diff = values["long"] - values["short"]
        reason = None
        if not math.isfinite(diff):
            reason, diff = "paired_difference_out_of_range", None
    return {**values, "value": diff, "reason": reason}


def _deltas(short, long):
    return {
        role: _delta(short["errors"][role], long["errors"][role]) for role in main.ROLES
    }


def assess(case, candidate, *, reason=None):
    """Assess one verified long output and recheck all archived short metrics."""
    prefix, axes = _axes(case)
    for t, h in axes.values():
        inputs._truth_reference(t, h, inputs.SIGNALS[case["signal"]])
    short = _early(case, prefix)
    long = _extended(case, prefix, axes, candidate, reason)
    return {
        "format": FORMAT,
        "case_id": case["case_id"],
        "signal": case["signal"],
        "noise": case["noise"],
        "short": short,
        "long": long,
        "deltas": None if short is None else _deltas(short, long),
    }


def plot_data(case, record):
    """Return original predictions and failures for every planned plot point."""
    if any(record[key] != case[key] for key in ("case_id", "signal", "noise")):
        raise ValueError("Plot identity differs from assessment.")
    prefix, axes = _axes(case)
    a = case["arrays"]
    refs = main._references(prefix)
    result = {}
    for key in ("short", "long"):
        arm = record[key]
        if arm is None:
            result[key] = None
            continue
        grids = {k: (v["time_s"], v["truth"]) for k, v in refs.items()}
        if key == "long":
            grids.update(training=(a["time_s"], a["signal"]), **axes)
        plotted = {}
        candidate = arm["candidate"]
        for role, (times, truth) in grids.items():
            if candidate is None:
                prediction, reasons = None, [arm["reason"]] * len(times)
            elif role == "training":
                prediction = np.asarray(candidate["prediction"])
                reasons = [None] * len(times)
            else:
                prediction, reasons = _replay(candidate["tree"], times)
            plotted[role] = {
                "time_s": times,
                "truth": truth,
                "prediction": prediction,
                "reasons": reasons,
            }
            if role == "training":
                plotted[role]["observed"] = a["observed"][: len(times)]
        result[key] = plotted
    return result


def _contrast(records, role, primary):
    entries = [{"case_id": r["case_id"], **r["deltas"][role]} for r in records]
    n = len(entries)
    stats = pilot._stats(entries, n)
    stats.update(mcse=None, interval=None)
    if primary and stats["available"] == n:
        paired = main._paired_stats(entries, n, primary=True)
        stats.update(mcse=paired["mcse"], interval=paired["interval"])
        stats["interval"]["scope"] = "fixed_signal_and_grid_noise_and_search_variation"
    values = [e["value"] for e in entries if e["value"] is not None]
    span = max(values) - min(values) if values else None
    patterns = Counter((e["short"] is not None, e["long"] is not None) for e in entries)
    return {
        **stats,
        "is_primary": primary,
        "range": span if span is not None and math.isfinite(span) else None,
        "range_reason": "no_finite_pairs"
        if not values
        else (None if math.isfinite(span) else "nonfinite_range"),
        "negative": sum(v < 0 for v in values),
        "positive": sum(v > 0 for v in values),
        "equal": sum(v == 0 for v in values),
        "pair_availability": {
            "both_available": patterns[True, True],
            "only_short_available": patterns[True, False],
            "only_long_available": patterns[False, True],
            "both_unavailable": patterns[False, False],
        },
        "conditional_on_available_pairs": len(values) != n,
    }


def _group(records, model):
    def structure(key, interval):
        group = [
            {
                "supplemental": r[key]["proofs"][interval],
                "topology_descriptor": r[key]["topology_descriptor"],
            }
            for r in records
        ]
        return main._structure_counts(group, len(group))

    def errors(role, metric):
        entries = [
            {"case_id": r["case_id"], "value": r["long"]["errors"][role][metric]}
            for r in records
        ]
        return pilot._stats(entries, len(entries))

    return {
        "contrasts": {
            role: _contrast(records, role, role == "main" and model == "ar1")
            for role in main.ROLES
        },
        "short_common": structure("short", "common"),
        "long_common": structure("long", "common"),
        "long_full": structure("long", "full"),
        "long_errors": {
            "full": errors("full", "relative_l2"),
            **{
                role: {
                    metric: errors(role, metric)
                    for metric in ("rms_over_amplitude", "max_over_amplitude")
                }
                for role in ("extra", "extra_training")
            },
        },
    }


def summarize(records):
    """Reject missing, duplicate or unregistered slots before describing the pairs."""
    indexed = {}
    for record in records:
        cid = record["case_id"]
        if cid in indexed or record["format"] != FORMAT or record["short"] is None:
            raise ValueError("Unexpected or duplicate window assessment.")
        sources._same(
            record["deltas"],
            _deltas(record["short"], record["long"]),
            "Inconsistent paired differences.",
        )
        indexed[cid] = record
    expected = inputs.case_specs()
    if set(indexed) != {spec["id"] for spec in expected}:
        raise ValueError("Expected all 80 registered window assessments.")
    for spec in expected:
        record = indexed[spec["id"]]
        if (record["signal"], record["noise"]) != (
            spec["signal_id"],
            spec["noise_model"],
        ):
            raise ValueError("Signal or noise differs from the registered window case.")
    signals = {}
    for signal in main.SIGNALS:
        models = {}
        for model in main.PLANNED_BLOCKS:
            group = [
                indexed[s["id"]]
                for s in expected
                if s["signal_id"] == signal and s["noise_model"] == model
            ]
            models[model] = _group(group, model)
        signals[signal] = {"models": models}
    return {
        "format": FORMAT,
        "primary_endpoint": "main_relative_l2_long_minus_short",
        "primary_family_size": 2,
        "signals": signals,
        "planned_blocks": len(expected),
        "historical_package_costs": main.followup._cost_summary(
            [r["short"] for r in records]
        ),
    }
