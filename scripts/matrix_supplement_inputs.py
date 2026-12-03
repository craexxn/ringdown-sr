"""Derive paired duration/variance inputs from one verified, original main-study block."""

import math

import numpy as np
from scipy.linalg.blas import dsyrk

from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study_inputs as inputs
from ringdown_sr import noise_followup_covariance as covariance
from ringdown_sr import noise_pilot_inputs as pilot
from ringdown_sr.covariance_estimation import CovarianceEstimationError


def _raw_moment(train, n_rows, n_samples, chunk_samples, scale, clock):
    """Scale individual samples in bounded chunks in the pinned reduction order."""
    stop = n_rows * n_samples
    if scale == 1.0:
        if clock is not None:
            clock.check()
        return covariance.empirical_from_series(
            train[:stop], n_samples=n_samples, chunk_samples=chunk_samples
        )
    triangle = np.zeros((n_samples, n_samples), dtype=np.float64)
    try:
        with np.errstate(over="raise", invalid="raise", under="ignore"):
            for start in range(0, stop, chunk_samples):
                if clock is not None:
                    clock.check()
                chunk = train[start : min(start + chunk_samples, stop)] * scale
                if not np.isfinite(chunk).all():
                    raise ValueError("Nonfinite training samples in verified prefix.")
                rows = chunk.reshape(-1, n_samples)
                triangle += dsyrk(1.0 / n_rows, rows, trans=1, lower=0)
    except FloatingPointError as error:
        raise CovarianceEstimationError("Unrepresentable training moment.") from error
    if not np.isfinite(triangle).all():
        raise CovarianceEstimationError("Nonfinite training moment.")
    row, col = np.triu_indices(n_samples)
    triangle[col, row] = triangle[row, col]
    return pilot._freeze(triangle)


def _estimate(case, common, train, seconds, scale, clock):
    spec = case.spec
    n_samples = inputs.N_SAMPLES
    count = seconds * inputs.SAMPLE_RATE
    n_rows, tail = divmod(count, n_samples)
    chunk_samples = spec["covariance_chunk_samples"]
    if n_rows < 1 or chunk_samples < n_samples or chunk_samples % n_samples:
        raise ValueError("Invalid covariance prefix or reduction chunk.")
    raw = estimated = None
    reason = None
    try:
        raw = _raw_moment(train, n_rows, n_samples, chunk_samples, scale, clock)
        fitted = covariance.estimate_from_raw(
            raw,
            common["background_validation"],
            n_train=n_rows,
            structural_rank_bound=n_rows,
            **spec["covariance_estimation"],
        )
        estimated = fitted.covariance
        estimation = pilot._estimate_record(estimate=fitted)
    except CovarianceEstimationError as error:
        reason = "covariance_estimation_failed"
        estimation = pilot._estimate_record(error=error)
        estimation.update(
            method=covariance.METHOD,
            n_train=n_rows,
            n_validation=len(common["background_validation"]),
            error={"type": type(error).__name__, "message": str(error)},
        )
    arrays = {
        **common,
        "covariance_raw": raw,
        "covariance_estimated": estimated,
        "covariance": estimated,
    }
    return arrays, {
        "status": "ready" if reason is None else "not_run",
        "reason": reason,
        "background_prefix": {
            "source_sha256": case.record["random"]["train"]["file_sha256"],
            "sample_start": 0,
            "sample_stop": count,
            "estimation_sample_stop": n_rows * n_samples,
            "n_nonoverlapping_blocks": n_rows,
            "archived_unused_tail_samples": tail,
            "covariance_chunk_samples": chunk_samples,
        },
        "covariance_estimation": estimation,
        "covariance_diagnostics": pilot.covariance_diagnostics(
            arrays, "covariance_failed" if reason else "ready"
        ),
    }


def derive(prepared, case, sigma, durations, *, clock=None):
    """Build control and requested estimated arms after independent source replay.

    The caller selects the absolute sigma for this signal and level. All
    noise roles share the original standardized draws of this same block.
    """
    if type(sigma) not in (int, float) or not math.isfinite(sigma) or sigma <= 0:
        raise ValueError("Expected a finite, positive noise standard deviation.")
    durations = tuple(durations)
    if any(type(s) is not int or not 0 < s <= max(inputs.DURATIONS) for s in durations):
        raise ValueError(
            "Duration must use an available positive integer-second prefix."
        )
    if len(set(durations)) != len(durations):
        raise ValueError("Duplicate training duration.")
    source_sigma = case.spec["standard_deviation"]
    if source_sigma != inputs.SIGMA:
        raise ValueError(
            "Original noise standard deviation differs from the main study."
        )
    scale = sigma / source_sigma
    if not math.isfinite(scale) or scale == 0:
        raise ValueError("Unrepresentable noise scale.")
    if clock is not None:
        clock.check()
    common = inputs.common_for_case(prepared, case)
    source = case.arrays
    sources._same(
        sources.fingerprint(common["signal"] + source["noise"]),
        sources.fingerprint(source["observed"]),
        "Original observation differs from its clean signal plus archived noise.",
    )
    with np.errstate(over="raise", invalid="raise", under="ignore"):
        for key in ("noise", "background_validation", "background_check"):
            common[key] = (
                source[key] if scale == 1.0 else pilot._freeze(source[key] * scale)
            )
        common["observed"] = (
            source["observed"]
            if scale == 1.0
            else pilot._freeze(common["signal"] + common["noise"])
        )
        common["covariance_true"] = (
            source["covariance_true"]
            if scale == 1.0
            else pilot._freeze(source["covariance_true"] * (scale * scale))
        )
    control = {"status": "ready", "reason": None}
    arms = {
        "ordinary": ({**common, "covariance": None}, dict(control)),
        "known_covariance": (
            {**common, "covariance": common["covariance_true"]},
            dict(control),
        ),
    }
    if durations:
        with inputs.open_training(case) as train:
            if train.size != max(inputs.DURATIONS) * inputs.SAMPLE_RATE:
                raise ValueError("Unexpected source training series length.")
            for seconds in durations:
                arm = f"estimated_{seconds}s"
                arrays, info = _estimate(case, common, train, seconds, scale, clock)
                if scale == 1.0 and seconds in inputs.DURATIONS:
                    sources._same(
                        info["status"],
                        case.record["arm_status"][arm],
                        "Original arm status differs.",
                    )
                    for field in ("covariance_estimation", "covariance_diagnostics"):
                        sources._same(
                            info[field],
                            case.record[field][arm],
                            "Original estimator evidence differs.",
                        )
                    for role in ("raw", "estimated"):
                        expected = source.get(f"covariance_{role}_{seconds}s")
                        actual = arrays[f"covariance_{role}"]
                        if (expected is None) != (actual is None) or (
                            expected is not None
                            and sources.fingerprint(expected)
                            != sources.fingerprint(actual)
                        ):
                            raise ValueError(
                                "Covariance differs from the verified original arm."
                            )
                arms[arm] = arrays, info
    for _, info in arms.values():
        info.update(
            target_sigma_hex=float(sigma).hex(), noise_multiplier_hex=scale.hex()
        )
    if clock is not None:
        clock.check()
    return arms
