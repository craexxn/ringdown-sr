"""Verify the frozen supplement against independently derived slot and power counts."""

import importlib
import json
import math
import sys
from collections import Counter
from dataclasses import replace
from pathlib import Path

import pytest

from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study_inputs as inputs


@pytest.fixture(scope="module")
def matrix():
    scripts = str(Path(__file__).resolve().parents[1] / "scripts")
    sys.path.insert(0, scripts)
    try:
        yield importlib.import_module("matrix_supplement_plan")
    finally:
        sys.path.remove(scripts)


@pytest.fixture(scope="module")
def prepared(tmp_path_factory):
    arrays, common = inputs.derive_common_inputs()
    cases = {spec["id"]: spec for spec in inputs.case_specs(purpose="scientific")}
    return inputs.PreparedInputs(
        tmp_path_factory.mktemp("matrix-input-references"),
        {
            "format": inputs.FORMAT,
            "purpose": "scientific",
            "status": "prepared",
            "technical": False,
            "software": {"software_commit": "b13a8eef308959bffcca4cf4ffa5cc11feebf781"},
            "common": common,
            "case_order": list(cases),
            "protocol": {"commit": inputs.PLAN_COMMIT},
        },
        arrays,
        cases,
    )


def test_noise_ratios_use_equal_weight_clean_samples_and_marginal_variance(
    matrix, prepared
):
    plan = matrix.build_plan(prepared)
    powers = {}
    for signal, (frequency, decay) in {
        "signal_200_4ms": (200, 0.004),
        "signal_250_6ms": (250, 0.006),
    }.items():
        # A scalar calculation from the model and grid, independent of stored RMS.
        powers[signal] = (
            math.fsum(
                math.exp(-2 * j / (4096 * decay))
                * math.cos(2 * math.pi * frequency * j / 4096) ** 2
                for j in range(103)
            )
            / 103
        )
        assert plan["signals"][signal]["mean_signal_power"] == pytest.approx(
            powers[signal], rel=2e-15
        )
    expected_ref = powers["signal_200_4ms"] / 0.05**2
    for signal, power in powers.items():
        for level, ratio in (
            ("reference", expected_ref),
            ("higher_noise", expected_ref / 4),
        ):
            settings = plan["signals"][signal]["levels"][level]
            assert settings["sigma"] == float.fromhex(settings["sigma_hex"])
            assert power / settings["sigma"] ** 2 == pytest.approx(ratio, rel=2e-15)
            assert plan["power_ratios"][level] == pytest.approx(ratio, rel=2e-15)
    assert plan["signals"]["signal_200_4ms"]["levels"]["reference"]["sigma"] == 0.05
    assert plan["signals"]["signal_200_4ms"]["levels"]["higher_noise"]["sigma"] == 0.1
    assert plan["signals"]["signal_250_6ms"]["original_power_ratio"] == pytest.approx(
        26.088625, abs=1e-6
    )
    assert plan["signals"]["signal_250_6ms"]["levels"]["reference"]["sigma"] != 0.05
    assert plan["training_durations_seconds"] == [64, 512, 4096]


def test_every_planned_slot_unique_with_precise_002_overlap_and_seed_binding(
    matrix, prepared
):
    plan = matrix.build_plan(prepared)
    assert json.loads(sources.json_bytes(plan)) == plan
    assert plan["case_order"] == list(prepared.cases)
    assert plan["counts"] == {
        "blocks": 80,
        "packages": 800,
        "imported_packages": 160,
        "fresh_packages": 640,
        "planned_new_searches": 2560,
    }
    counts = Counter()
    first_level_counts = Counter()
    first_method_counts = Counter()
    for cid, spec in prepared.cases.items():
        case = plan["cases"][cid]
        assert [case[k] for k in ("noise_seed", "background_seed", "search_seeds")] == [
            spec[k] for k in ("noise_seed", "background_seed", "search_seeds")
        ]
        assert len(case["search_seeds"]) == 4
        assert (
            len(case["slots"])
            == len({(s["level"], s["condition"]) for s in case["slots"]})
            == 10
        )
        signal, model = spec["signal_id"], spec["noise_model"]
        first_level_counts[signal, model, case["slots"][0]["level"]] += 1
        for level in ("reference", "higher_noise"):
            group = [slot for slot in case["slots"] if slot["level"] == level]
            assert {s["condition"] for s in group} == {
                "ordinary",
                "known_covariance",
                "estimated_64s",
                "estimated_512s",
                "estimated_4096s",
            }
            first_method_counts[signal, model, level, group[0]["condition"]] += 1
            for slot in group:
                imported = (
                    signal == "signal_200_4ms"
                    and level == "reference"
                    and slot["condition"] != "estimated_512s"
                )
                assert slot["origin"] == ("main_002" if imported else "fresh")
                assert slot["source"] == (
                    {
                        "case_id": cid,
                        "signal_id": signal,
                        "condition": slot["condition"],
                    }
                    if imported
                    else None
                )
                counts[signal, level, slot["origin"]] += 1
    assert counts == {
        ("signal_200_4ms", "reference", "main_002"): 160,
        ("signal_200_4ms", "reference", "fresh"): 40,
        ("signal_200_4ms", "higher_noise", "fresh"): 200,
        ("signal_250_6ms", "reference", "fresh"): 200,
        ("signal_250_6ms", "higher_noise", "fresh"): 200,
    }
    for (_, model, _), n in first_level_counts.items():
        assert n == (15 if model == "ar1" else 5)
    for (_, model, _, _), n in first_method_counts.items():
        assert n == (6 if model == "ar1" else 2)


def test_changed_preparation_or_protocol_stops_registration(
    matrix, prepared, monkeypatch
):
    assert matrix.build_plan(prepared)["preparation_sha256"] == sources.sha256(
        sources.json_bytes(prepared.manifest)
    )
    for change in (
        {"purpose": "technical"},
        {"software": {"software_commit": "f" * 40}},
        {"case_order": list(reversed(prepared.cases))},
    ):
        with pytest.raises(ValueError):
            matrix.build_plan(
                replace(prepared, manifest={**prepared.manifest, **change})
            )
    name = "signal_200_4ms__signal"
    corrupt = {**prepared.common, name: prepared.common[name] * 1.01}
    with pytest.raises(ValueError, match="Power-ratio truth"):
        matrix.build_plan(replace(prepared, common=corrupt))
    monkeypatch.setattr(matrix, "METHOD_PLAN_SHA256", "0" * 64)
    with pytest.raises(ValueError, match="prospective matrix protocol"):
        matrix.build_plan(prepared)
