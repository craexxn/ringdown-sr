"""Register the prospective power-ratio matrix using only verified 002 inputs."""

from pathlib import Path

from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study as study

FORMAT = "ringdown-sr-main-study-matrix-supplement-plan-1"
METHOD_PLAN = "docs/main_study_matrix_supplement.md"
METHOD_PLAN_SHA256 = "02d5b2ebf8bcf754cb639ea752ac12d5c0a489c7a25d9c74b1e3b208bee0a19f"
SCIENCE_COMMIT = "b13a8eef308959bffcca4cf4ffa5cc11feebf781"
ANCHOR_SIGNAL = "signal_200_4ms"
DURATIONS = (64, 512, 4096)
LEVELS = ("reference", "higher_noise")
CONDITIONS = (
    "ordinary",
    "known_covariance",
    "estimated_64s",
    "estimated_512s",
    "estimated_4096s",
)


def slot_origin(signal_id, level, condition):
    """Classify a complete scientific slot without observing any search result."""
    if (
        signal_id not in study.SIGNALS
        or level not in LEVELS
        or condition not in CONDITIONS
    ):
        raise ValueError("Unregistered signal, level or method.")
    if signal_id == ANCHOR_SIGNAL and level == "reference" and condition in study.ARMS:
        return "main_002"
    return "fresh"


def _case_slots(spec):
    # Alternate levels and rotate methods within each signal/model stratum.
    # Each full ten-block cycle balances level and method order.
    position = spec["block"] - 1
    levels = LEVELS if position % 2 == 0 else LEVELS[::-1]
    slots = []
    for level in levels:
        shift = (position + (2 if level == "higher_noise" else 0)) % len(CONDITIONS)
        for condition in CONDITIONS[shift:] + CONDITIONS[:shift]:
            origin = slot_origin(spec["signal_id"], level, condition)
            source = None
            if origin == "main_002":
                source = {
                    "signal_id": spec["signal_id"],
                    "case_id": spec["id"],
                    "condition": condition,
                }
            slots.append(
                {
                    "level": level,
                    "condition": condition,
                    "origin": origin,
                    "source": source,
                }
            )
    return slots


def _protocol_digest():
    path = Path(__file__).resolve().parents[1] / METHOD_PLAN
    if (
        path.resolve() != path
        or sources.sha256(path.read_bytes()) != METHOD_PLAN_SHA256
    ):
        raise ValueError(
            "The prospective matrix protocol differs from its fixed digest."
        )
    return METHOD_PLAN_SHA256


def build_plan(prepared):
    """Bind the schedule and exact noise settings before reading any scientific outcome."""
    study._scientific(prepared)
    if (
        prepared.manifest.get("format") != study.inputs.FORMAT
        or prepared.manifest.get("status") != "prepared"
        or prepared.manifest.get("software", {}).get("software_commit")
        != SCIENCE_COMMIT
        or list(prepared.cases) != [spec["id"] for spec in prepared.cases.values()]
        or prepared.manifest.get("case_order") != list(prepared.cases)
    ):
        raise ValueError(
            "Expected the registered scientific input inventory of run 002."
        )
    protocol_sha256 = _protocol_digest()
    normalizations = {
        signal_id: study._signal_normalization(prepared, signal_id)
        for signal_id in study.SIGNALS
    }
    anchor = normalizations[ANCHOR_SIGNAL]
    anchor_rms = anchor["training_signal_rms"]
    anchor_sigma = anchor["noise_standard_deviation"]
    reference = (anchor_rms / anchor_sigma) ** 2
    power_ratios = {"reference": reference, "higher_noise": reference / 4}
    fingerprints = prepared.manifest["common"]["input_fingerprints"]
    signals = {}
    for signal_id, norm in normalizations.items():
        sources._same(
            norm["training_signal_fingerprint"],
            fingerprints[signal_id + "__signal"],
            "Power-ratio truth differs from the original measurement-grid input.",
        )
        sources._same(
            norm["training_time_s_fingerprint"],
            fingerprints["time_s"],
            "Changed measurement grid.",
        )
        rms = norm["training_signal_rms"]
        sigma = (rms / anchor_rms) * anchor_sigma
        signals[signal_id] = {
            "original_normalization": norm,
            "mean_signal_power": rms**2,
            "original_power_ratio": (rms / norm["noise_standard_deviation"]) ** 2,
            "levels": {
                level: {
                    "sigma": value,
                    "sigma_hex": value.hex(),
                    "marginal_variance": value**2,
                }
                for level, value in zip(LEVELS, (sigma, 2 * sigma), strict=True)
            },
        }
    cases = {}
    imported = fresh = 0
    for case_id, spec in prepared.cases.items():
        slots = _case_slots(spec)
        n_imported = sum(slot["origin"] == "main_002" for slot in slots)
        imported += n_imported
        fresh += len(slots) - n_imported
        cases[case_id] = {
            "signal_id": spec["signal_id"],
            "model": spec["noise_model"],
            "block": spec["block"],
            "noise_seed": spec["noise_seed"],
            "background_seed": spec["background_seed"],
            "search_seeds": list(spec["search_seeds"]),
            "slots": slots,
        }
    return {
        "format": FORMAT,
        "supplement_protocol_sha256": protocol_sha256,
        "preparation_sha256": study._binding(prepared),
        "original_protocol": prepared.manifest["protocol"],
        "scientific_commit": SCIENCE_COMMIT,
        "search_profile": study.search.PROFILE,
        "prediction_failure_policy": study.search.WIDTH_POLICY,
        "training_durations_seconds": list(DURATIONS),
        "power_ratio_definition": "mean_clean_signal_power_at_103_measurements_over_marginal_noise_variance",
        "anchor_signal": ANCHOR_SIGNAL,
        "power_ratios": power_ratios,
        "signals": signals,
        "case_order": list(cases),
        "cases": cases,
        "counts": {
            "blocks": len(cases),
            "packages": imported + fresh,
            "imported_packages": imported,
            "fresh_packages": fresh,
            "planned_new_searches": 4 * fresh,
        },
    }
