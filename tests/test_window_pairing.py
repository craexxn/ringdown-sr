"""Numerical controls for extending the frozen synthetic cases to 50 ms."""

import math
from pathlib import Path

import numpy as np
import pytest
from scipy.linalg import toeplitz

from ringdown_sr.main_study_inputs import case_specs


@pytest.fixture
def pairing(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import check_window_pairing

    return check_window_pairing


@pytest.mark.parametrize("model,rho", [("white", 0.0), ("ar1", 0.65)])
@pytest.mark.parametrize(
    "signal_id,frequency,tau,sigma",
    [
        ("signal_200_4ms", 200, 0.004, 0.05),
        ("signal_250_6ms", 250, 0.006, float.fromhex("0x1.e67c7fb9465c8p-5")),
    ],
)
def test_original_stream_then_matrix_scaling(
    pairing, signal_id, frequency, tau, sigma, model, rho
):
    spec = next(c for c in case_specs() if c["id"] == f"{signal_id}-{model}-01")
    arrays = pairing.extended_arrays(spec, sigma)
    rng = np.random.Generator(np.random.PCG64(spec["noise_seed"]))
    path = [rng.standard_normal()]
    for _ in range(204):
        path.append(rho * path[-1] + math.sqrt(1 - rho**2) * rng.standard_normal())
    # Scaling the original realization and K in two steps matters at 250 Hz.
    scale = sigma / 0.05
    noise = (np.array(path) * 0.05) * scale
    covariance = (0.05**2 * toeplitz(rho ** np.arange(205))) * (scale * scale)
    times = np.arange(205) / 4096
    truth = [math.exp(-t / tau) * math.cos(2 * math.pi * frequency * t) for t in times]
    np.testing.assert_array_equal(arrays["time_s"], times)
    np.testing.assert_allclose(arrays["signal"], truth, rtol=0, atol=1e-13)
    np.testing.assert_array_equal(arrays["noise"], noise)
    np.testing.assert_array_equal(arrays["observed"], arrays["signal"] + noise)
    np.testing.assert_array_equal(arrays["covariance_true"], covariance)


def test_prefix_rejects_one_bit_changes_in_every_role(pairing):
    long = pairing.extended_arrays(case_specs()[0], 0.05)
    short = {
        role: value[:103].copy() for role, value in long.items() if value.ndim == 1
    }
    short["covariance_true"] = long["covariance_true"][:103, :103].copy()
    pairing.check_prefix(short, long)
    for role, values in short.items():
        changed = values.copy()
        changed.view(np.uint64).flat[-1] ^= np.uint64(1)
        with pytest.raises(ValueError):
            pairing.check_prefix({**short, role: changed}, long)
    # Numerical equality alone cannot distinguish the two signs of zero.
    long["time_s"][0] = -0.0
    with pytest.raises(ValueError, match="time_s"):
        pairing.check_prefix(short, long)


def test_archive_must_be_bound_before_parsing(pairing, tmp_path):
    source = tmp_path / "fake.tar.gz"
    source.write_bytes(b"not a transfer")
    with pytest.raises(ValueError, match="SHA-256"):
        pairing.read_transfers(source, source)


@pytest.mark.parametrize("rho", [0.0, 0.65])
def test_information_matches_independent_cholesky(pairing, rho):
    j = np.arange(205)
    signal = np.exp(-j / 24) * np.cos(0.37 * j)
    covariance = toeplitz(rho**j)

    def information(n):
        factor = np.linalg.cholesky(covariance[:n, :n])
        white = np.linalg.solve(factor, signal[:n])
        return white @ white

    expected = 1 - information(103) / information(205)
    assert pairing.additional_information(signal, rho) == pytest.approx(
        expected, abs=2e-15
    )


def test_information_includes_innovation_across_the_boundary(pairing):
    rho = 0.65
    signal = np.zeros(205)
    signal[102] = 1
    # A zero tail contributes a nonzero first innovation at index 103.
    assert pairing.additional_information(signal, rho) == pytest.approx(
        rho**2 / (1 + rho**2), abs=1e-15
    )
    assert pairing.additional_information(signal, 0.0) == 0
    signal[102:104] = (0, 1)
    assert pairing.additional_information(signal, rho) == 1


def test_receipt_rejects_partial_or_altered_data(pairing, tmp_path):
    import hashlib
    import json

    import verify_window_pairing as verifier

    table = tmp_path / "blocks.csv"
    table.write_text("case_id\nexample\n")
    receipt = {
        "format": "ringdown-sr-window-pairing-audit-1",
        "main_sha256": pairing.MAIN,
        "matrix_sha256": pairing.MATRIX,
        "blocks_sha256": hashlib.sha256(table.read_bytes()).hexdigest(),
        "paired_blocks": 80,
        "replayed_main_inputs": 320,
        "matrix_inventory": 800,
        "replayed_reference_inputs": 240,
        "unavailable": {
            arm: {
                cid: "reference_width_exceeds_bound"
                for cid, method in verifier.MISSING
                if method == arm
            }
            for arm in verifier.ARMS
        },
    }
    path = tmp_path / "audit.json"
    path.write_text(json.dumps(receipt))
    args = tmp_path, pairing.MAIN, pairing.MATRIX
    rows = verifier.read_rows(*args)
    with pytest.raises(ValueError, match="block order"):
        verifier.verify(
            {"records": []}, {"case_order": [spec["id"] for spec in case_specs()]}, rows
        )
    path.write_text(json.dumps({**receipt, "unavailable": {}}))
    with pytest.raises(ValueError, match="missing packages"):
        verifier.read_rows(*args)
    path.write_text(json.dumps(receipt))
    table.write_text("case_id\nother\n")
    with pytest.raises(ValueError, match="audit binding"):
        verifier.read_rows(*args)
    with pytest.raises(FileExistsError):
        pairing.run(None, None, tmp_path)


def test_frozen_evaluation_grid_strata_and_rejection(pairing, monkeypatch):
    from fractions import Fraction

    import window_comparison_grid as grid

    from ringdown_sr import main_study_inputs as inputs

    early, _ = inputs._evaluation_grid(2026112702, 0.025, np.arange(103) / 4096)
    full = grid.evaluation_times(early)
    assert not full.flags.writeable
    np.testing.assert_array_equal(full[:1024], early)
    assert len(full) == 2048
    for i, t in enumerate(full):
        value = Fraction(float(t))
        assert Fraction(i, 40960) < value < Fraction(i + 1, 40960)
        assert (value * 4096).denominator != 1
    with pytest.raises(ValueError, match="historical main grid"):
        grid.evaluation_times(np.nextafter(early, np.inf))
    monkeypatch.setattr(grid, "SEED", case_specs()[0]["search_seeds"][0])
    with pytest.raises(ValueError, match="Repeated seed"):
        grid.evaluation_times(early)
