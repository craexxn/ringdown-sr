"""Verify duration-prefix and paired-noise transformations independently of search."""

import importlib
from pathlib import Path

import numpy as np
import pytest

from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study_inputs as inputs
from ringdown_sr.covariance_estimation import CovarianceEstimationError


@pytest.fixture
def extension(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    return importlib.import_module("matrix_supplement_inputs")


@pytest.fixture
def evidence(tmp_path, monkeypatch):
    # Keep the original N103 draw and estimator, with a much shorter raw fixture.
    monkeypatch.setattr(inputs, "SAMPLE_RATE", 64)
    monkeypatch.setattr(inputs, "EVALUATION_POINTS", 12)
    spec = inputs.case_specs(purpose="technical")[0]
    common, _ = inputs.derive_common_inputs()
    case = inputs.derive_case(spec, common, tmp_path / "train.npy", write=True)
    return common, case


def test_original_level_reproduces_both_archived_endpoints_and_truth(
    extension, evidence
):
    common, case = evidence
    before = inputs.stream_sha256(case.train_path)
    replay = extension.derive(common, case, 0.05, [64, 4096])
    assert set(replay) == set(inputs.ARMS)
    for arm, (arrays, info) in replay.items():
        original = inputs.arm_arrays(common, case, arm)
        assert info["status"] == case.record["arm_status"][arm]
        assert info["reason"] is None
        assert info["noise_multiplier_hex"] == (1.0).hex()
        for key in (
            *inputs.AXIS_TRUTH_ROLES,
            *inputs.AXIS_TRUTH_ROLES.values(),
            "observed",
            "noise",
            "covariance_true",
        ):
            assert sources.fingerprint(arrays[key]) == sources.fingerprint(
                original[key]
            )
        if arm == "ordinary":
            assert arrays["covariance"] is None
        else:
            assert sources.fingerprint(arrays["covariance"]) == sources.fingerprint(
                original["covariance"]
            )
        if arm in inputs.ESTIMATED_ARMS:
            assert (
                info["covariance_estimation"]
                == case.record["covariance_estimation"][arm]
            )
            assert (
                info["covariance_diagnostics"]
                == case.record["covariance_diagnostics"][arm]
            )
            assert info["background_prefix"]["source_sha256"] == before
    assert inputs.stream_sha256(case.train_path) == before


@pytest.mark.parametrize("factor", [2.0, 0.743])
def test_changed_level_uses_archived_noise_draws_and_complete_prefix_rows(
    extension, evidence, factor
):
    common, case = evidence
    sigma = factor * case.spec["standard_deviation"]
    ratio = sigma / case.spec["standard_deviation"]
    replay = extension.derive(common, case, sigma, [512])
    assert set(replay) == {"ordinary", "known_covariance", "estimated_512s"}
    arrays, info = replay["estimated_512s"]
    original = inputs.common_for_case(common, case)
    for key in ("noise", "background_validation", "background_check"):
        np.testing.assert_array_equal(arrays[key], ratio * case.arrays[key])
        assert not arrays[key].flags.writeable
    assert arrays["main_truth"] is original["main_truth"]
    np.testing.assert_array_equal(
        arrays["observed"], original["signal"] + ratio * case.arrays["noise"]
    )
    np.testing.assert_array_equal(
        replay["known_covariance"][0]["covariance"],
        ratio**2 * case.arrays["covariance_true"],
    )
    assert replay["ordinary"][0]["covariance"] is None

    sample_count = 512 * inputs.SAMPLE_RATE
    rows, tail = divmod(sample_count, inputs.N_SAMPLES)
    with inputs.open_training(case) as train:
        direct = np.asarray(train[: rows * inputs.N_SAMPLES]) * ratio
        direct = direct.reshape(rows, inputs.N_SAMPLES)
        expected = direct.T @ direct / rows
    np.testing.assert_allclose(
        arrays["covariance_raw"], expected, rtol=2e-13, atol=2e-17
    )
    selected = info["covariance_estimation"]["alpha_selected"]
    shrinkage = (1 - selected) * expected + selected * np.trace(
        expected
    ) / inputs.N_SAMPLES * np.eye(inputs.N_SAMPLES)
    np.testing.assert_allclose(arrays["covariance"], shrinkage, rtol=2e-13, atol=2e-17)
    assert info["covariance_estimation"]["n_train"] == rows
    assert info["background_prefix"]["archived_unused_tail_samples"] == tail
    assert info["background_prefix"]["sample_stop"] == sample_count
    assert (
        info["covariance_diagnostics"]["background_check"]["estimated"]["status"]
        == "available"
    )
    assert info["target_sigma_hex"] == sigma.hex()


def test_failed_estimate_keeps_controls_and_records_the_failure(
    extension, evidence, monkeypatch
):
    common, case = evidence

    def fail(raw, *_args, **_kwargs):
        raise CovarianceEstimationError("test validation failed", raw_covariance=raw)

    monkeypatch.setattr(extension.covariance, "estimate_from_raw", fail)
    arms = extension.derive(common, case, 0.07, [512])
    arrays, info = arms["estimated_512s"]
    assert (
        info["status"] == "not_run" and info["reason"] == "covariance_estimation_failed"
    )
    assert info["covariance_estimation"]["error"]["message"] == "test validation failed"
    assert (
        info["covariance_diagnostics"]["relative_frobenius_error"]["status"]
        == "unavailable"
    )
    assert arrays["covariance"] is arrays["covariance_estimated"] is None
    assert arrays["covariance_raw"] is not None
    assert all(
        arms[k][1]["status"] == "ready" for k in ("ordinary", "known_covariance")
    )


def test_controls_only_do_not_open_training_and_bad_durations_stop(
    extension, evidence, monkeypatch
):
    common, case = evidence
    monkeypatch.setattr(
        inputs, "open_training", lambda _: pytest.fail("unnecessary training read")
    )
    controls = extension.derive(common, case, 0.05, [])
    assert set(controls) == {"ordinary", "known_covariance"}
    for sigma, durations in [
        (0, []),
        (float("nan"), []),
        (0.05, [4097]),
        (0.05, [64, 64]),
        (0.05, [True]),
    ]:
        with pytest.raises(ValueError):
            extension.derive(common, case, sigma, durations)


def test_original_level_disagrees_with_corrupted_covariance_evidence(
    extension, evidence
):
    common, case = evidence
    impostor = case.arrays["covariance_estimated_64s"].copy()
    impostor[0, 0] += 1.0
    changed = inputs.PreparedCase(
        case.spec,
        {**case.arrays, "covariance_estimated_64s": impostor},
        case.record,
        case.train_path,
    )
    with pytest.raises(ValueError, match="verified original arm"):
        extension.derive(common, changed, 0.05, [64])
