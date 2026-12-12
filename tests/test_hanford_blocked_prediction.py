"""Checks of the blocked Hanford residual covariance comparison."""

import importlib.util
from pathlib import Path

import numpy as np
import pytest

EDGES = (0, 122, 244, 366, 488, 610, 732, 853, 974)


@pytest.fixture
def driver(monkeypatch):
    path = (
        Path(__file__).resolve().parents[1]
        / "scripts"
        / "hanford_blocked_prediction.py"
    )
    monkeypatch.syspath_prepend(str(path.parent))
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_folds_leave_out_every_row_once_and_guard_both_edges(driver):
    groups = list(driver.folds())
    assert len(groups) == 8
    for i, (start, stop, keep) in enumerate(groups):
        assert (start, stop) == EDGES[i : i + 2]
        assert keep.dtype == np.bool_
        expected = [j < start - 122 or j >= stop + 122 for j in range(974)]
        np.testing.assert_array_equal(keep, expected)


def test_cross_fit_refits_each_grid_without_held_or_guard_rows(driver, monkeypatch):
    train = np.arange(974 * 269, dtype=float).reshape(974, 269)
    validation = np.full((128, 269), -1.0)
    fits = []

    def fit(subset, external):
        np.testing.assert_array_equal(external, validation)
        i = len(fits)
        start, stop = EDGES[i : i + 2]
        expected = np.concatenate((train[: max(0, start - 122)], train[stop + 122 :]))
        np.testing.assert_array_equal(subset, expected)
        # A distinct forecast for each fold. Only the last pre-sample predicts x[0].
        joint = np.eye(269)
        joint[63, 64] = joint[64, 63] = (i + 1) / 16
        meta = {"alpha": i / 16, "grid": [{"alpha": i / 16}]}
        fits.append((joint, len(expected), meta))
        return joint, meta

    monkeypatch.setattr(driver, "fit", fit)
    residuals, records, matrices = driver.cross_fit(train, validation)
    assert len(records) == len(fits) == 8
    expected = train[:, 64:].copy()
    for i, (joint, count, meta) in enumerate(fits):
        start, stop = EDGES[i : i + 2]
        expected[start:stop, 0] -= train[start:stop, 63] * ((i + 1) / 16)
        record = {"start": start, "stop": stop, "fit_count": count, **meta}
        assert record.items() <= records[i].items()
        np.testing.assert_array_equal(matrices[f"fold_joint_{i}"], joint)
        np.testing.assert_array_equal(matrices[f"fold_forecast_{i}"], joint[64:, :64])
    np.testing.assert_array_equal(residuals, expected)


def test_only_residual_training_changes_between_arms(driver, monkeypatch):
    blocks = {
        role: np.full((size, 269), value)
        for role, size, value in (
            ("train", 974, 2.0),
            ("validation", 128, 4.0),
            ("control", 128, 6.0),
        )
    }

    def fit(train, validation):
        n = train.shape[1]
        matrix = np.eye(n)
        if n == 269:
            # Full forecast removes half of x[0]. Fold forecasts remove nothing.
            np.testing.assert_array_equal(train, 2)
            np.testing.assert_array_equal(validation, blocks["validation"])
            if len(train) == 974:
                matrix[63, 64] = matrix[64, 63] = 0.5
        else:
            expected = np.full((128, n), 4.0)
            expected[:, 0] = 2
            np.testing.assert_array_equal(validation, expected)
            # Encode the residual training input in the returned covariance.
            np.testing.assert_array_equal(train[:, 1:], 2)
            matrix *= train[:, 0].mean()
        return matrix, {"alpha": 0.0, "grid": [{"alpha": 0.0}]}

    monkeypatch.setattr(driver, "fit", fit)
    report, _, rows = driver.diagnose(blocks)
    assert len(rows) == 4 * 128
    for n in (103, 205):
        for arm, scale in (("linear", 1), ("blocked", 2)):
            case = report["cases"][f"{arm}_{n}"]
            assert case["total_rms"] ** 2 == pytest.approx((9 + (n - 1) * 36) / n)
            assert case["q_per_sample"] == pytest.approx(case["total_rms"] ** 2 / scale)


@pytest.mark.parametrize("side", [-1, 1])
def test_warning_limits_are_inclusive_and_all_violations_survive(driver, side):
    names = ("constant", "f200", "f250")
    summary = {"q_per_sample": 0.75 if side < 0 else 1.25}
    for name in names:
        summary[name] = {"z_mean": side * 0.3, "z2_mean": 0.6 if side < 0 else 1.4}
    assert driver.warnings(summary) == []
    summary["q_per_sample"] = np.nextafter(summary["q_per_sample"], side * np.inf)
    expected = ["q_per_sample"]
    for name in names:
        for key, value in summary[name].items():
            summary[name][key] = np.nextafter(value, side * np.inf)
            expected.append(f"{name}.{key}")
            assert driver.warnings(summary) == expected


def test_blocked_export_and_independent_audit(driver, tmp_path, monkeypatch):
    import hashlib
    import json

    import verify_hanford_preprocessing as verifier

    t = np.arange(295 * 4096) / 4096
    rng = np.random.default_rng(20261212)
    strain = 1e-20 * (
        np.sin(2 * np.pi * 6.51 * t)
        + 0.42 * np.cos(2 * np.pi * 11.87 * t)
        + 0.0004 * rng.standard_normal(len(t))
    )
    monkeypatch.setattr(driver, "read_strain", lambda path: strain)
    monkeypatch.setattr(verifier, "read_strain", driver.read_strain)
    output = tmp_path / "output"
    source = tmp_path / "synthetic"
    driver.run(output, source)
    assert verifier.audit(source, output, blocked=True)["rows"] == 512
    with pytest.raises(FileExistsError):
        driver.run(output, source)

    # Replacing a checksum must not hide an incorrect guard or block assignment.
    report = output / "summary.json"
    checks = output / "SHA256SUMS"
    before = hashlib.sha256(report.read_bytes()).hexdigest()
    data = json.loads(report.read_text())
    data["folds"][0]["fit_count"] += 1
    report.write_text(json.dumps(data))
    after = hashlib.sha256(report.read_bytes()).hexdigest()
    checks.write_text(checks.read_text().replace(before, after))
    with pytest.raises(ValueError, match="fold 0 assignment"):
        verifier.audit(source, output, blocked=True)
