"""Independent controls for the Hanford pre-onset noise diagnostic."""

import importlib.util
from pathlib import Path

import numpy as np
import pytest


@pytest.fixture(scope="module")
def diagnostic():
    path = Path(__file__).resolve().parents[1] / "scripts" / "hanford_preprocessing.py"
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_roles_include_history_and_exclude_gaps_injection_and_reserve(diagnostic):
    strain = np.full(295 * 4096, np.nan)
    positions = {}
    for role, begin, count, step in (
        ("train", 32, 974, 269),
        ("validation", 104, 128, 1024),
        ("control", 224, 128, 1024),
    ):
        starts = begin * 4096 + np.arange(count) * step
        indices = starts[:, None] + np.arange(269)
        positions[role] = indices
        strain[indices] = indices * 1e-20

    blocks = diagnostic.windows(strain)
    assert blocks.keys() == positions.keys()
    for role, indices in positions.items():
        np.testing.assert_array_equal(blocks[role], strain[indices] * 1e20)
    for index in (positions["train"][0, 0], positions["control"][-1, -1]):
        strain[index] = np.inf
        with pytest.raises(ValueError):
            diagnostic.windows(strain)
        strain[index] = index * 1e-20


def test_mean_cancels_offset_but_keeps_drift(diagnostic):
    j = np.arange(-64, 205, dtype=float)
    blocks = np.stack((np.full_like(j, 8), 3 + 2 * j))
    np.testing.assert_array_equal(diagnostic.transform(blocks, None), blocks[:, 64:])
    expected = np.stack((np.zeros(205), 2 * (np.arange(205) + 32.5)))
    np.testing.assert_array_equal(diagnostic.transform(blocks, "mean"), expected)


def test_white_noise_acquires_common_baseline_uncertainty(diagnostic):
    # Each input coordinate contributes independently with unit variance.
    responses = diagnostic.transform(np.eye(269), "mean")
    np.testing.assert_array_equal(responses.T @ responses, np.eye(205) + 1 / 64)
    np.testing.assert_array_equal(diagnostic.prediction_matrix(np.eye(269)), 0)


def test_ar1_forecast_and_unmodified_causal_signal(diagnostic):
    # In a stationary AR(1) process only the very last sample predicts the future.
    rho = 0.75
    j = np.arange(269)
    predictor = diagnostic.prediction_matrix(rho ** np.abs(j[:, None] - j))
    expected = np.zeros((205, 64))
    expected[:, -1] = rho ** np.arange(1, 206)
    np.testing.assert_allclose(predictor, expected, rtol=0, atol=2e-15)

    signal = np.exp(-np.arange(205) / (4096 * 0.004)) * np.cos(
        2 * np.pi * 200 * np.arange(205) / 4096
    )
    blocks = np.zeros((2, 269))
    blocks[0, 63] = 2
    blocks[1, 64:] = signal
    residuals = diagnostic.transform(blocks, predictor)
    np.testing.assert_allclose(residuals[0], -2 * expected[:, -1], rtol=0, atol=4e-15)
    for method in (None, "mean", predictor):
        np.testing.assert_array_equal(diagnostic.transform(blocks, method)[1], signal)


@pytest.mark.parametrize("n", [103, 205])
@pytest.mark.parametrize("frequency", [0, 1, 5, 10, 15, 20, 64])
def test_phase_averaged_tone_gain(diagnostic, frequency, n):
    # Quadrature phases integrate every second moment of a sinusoid exactly.
    phase = 2 * np.pi * frequency * np.arange(-64, n) / 4096
    tones = np.stack((np.sin(phase), np.cos(phase)))
    residuals = tones[:, 64:] - tones[:, :64].mean(axis=1, keepdims=True)
    gain = np.linalg.norm(residuals) / np.linalg.norm(tones[:, 64:])
    assert diagnostic.tone_gain(frequency, n) == pytest.approx(gain, abs=1e-14)


def test_control_summary_matches_direct_gls(diagnostic):
    j = np.arange(205)
    covariance = 0.6 ** np.abs(j[:, None] - j)
    control = np.stack((np.sin(j / 13), np.cos(j / 9), np.ones(205)))
    result, points = diagnostic.summarize(control, covariance)
    assert result["total_rms"] ** 2 == pytest.approx(
        result["centered_rms"] ** 2 + result["mean_rms"] ** 2
    )
    solved = np.linalg.solve(covariance, control.T)
    expected_q = np.sum(solved.T * control, axis=1) / 205
    np.testing.assert_allclose(points["q_per_sample"], expected_q, rtol=1e-13)
    for name, f, tau in (
        ("constant", 0, np.inf),
        ("f200", 200, 0.004),
        ("f250", 250, 0.006),
    ):
        u = np.exp(-j / (4096 * tau)) * np.cos(2 * np.pi * f * j / 4096)
        info = u @ np.linalg.solve(covariance, u)
        short = u[:103] @ np.linalg.solve(covariance[:103, :103], u[:103])
        z = u @ solved / np.sqrt(info)
        np.testing.assert_allclose(points[f"z_{name}"], z, atol=1e-13, rtol=1e-13)
        assert result[name] == pytest.approx(
            {
                "z_mean": z.mean(),
                "z2_mean": np.mean(z**2),
                "amplitude_rms": np.sqrt(np.mean(z**2) / info),
                "information": info,
                "extra_fraction": (info - short) / info,
            },
            abs=1e-13,
            rel=1e-13,
        )


def test_archive_binding_before_parsing_and_no_overwrite(diagnostic, tmp_path):
    path = tmp_path / "fake.zip"
    path.write_bytes(b"not H1 data")
    with pytest.raises(ValueError, match="SHA-256"):
        diagnostic.read_strain(path)
    with pytest.raises(FileExistsError):
        diagnostic.run(tmp_path, None)
    assert list(tmp_path.iterdir()) == [path]


def test_paired_export_and_independent_audit(diagnostic, tmp_path, monkeypatch):
    import hashlib
    import sys

    monkeypatch.setitem(sys.modules, "hanford_preprocessing", diagnostic)
    path = Path(diagnostic.__file__).with_name("verify_hanford_preprocessing.py")
    spec = importlib.util.spec_from_file_location(path.stem, path)
    verifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(verifier)

    # Model slow motion plus independent noise, with a large condition number.
    t = np.arange(295 * 4096) / 4096
    rng = np.random.default_rng(20261212)
    strain = 1e-20 * (
        np.sin(2 * np.pi * 6.51 * t)
        + 0.42 * np.cos(2 * np.pi * 11.87 * t)
        + 0.0004 * rng.standard_normal(len(t))
    )
    monkeypatch.setattr(diagnostic, "read_strain", lambda path: strain)
    monkeypatch.setattr(verifier, "read_strain", diagnostic.read_strain)
    output = tmp_path / "output"
    source = tmp_path / "synthetic"
    diagnostic.run(output, source)
    assert verifier.audit(source, output)["rows"] == 768

    checks = output / "SHA256SUMS"

    def update_hash(file, old_bytes):
        before = hashlib.sha256(old_bytes).hexdigest()
        after = hashlib.sha256(file.read_bytes()).hexdigest()
        checks.write_text(checks.read_text().replace(before, after))

    # A tiny change on the scale of the largest entry can reverse definiteness.
    archive = output / "matrices.npz"
    original = archive.read_bytes()
    with np.load(archive, allow_pickle=False) as data:
        matrices = dict(data)
    matrix = matrices["raw_103"]
    eigen, vectors = np.linalg.eigh(matrix)
    perturbation = eigen[0] * np.outer(vectors[:, 0], vectors[:, 0])
    for factor, expected in ((-2, "positive definite"), (0.01, "directional_error")):
        matrices["raw_103"] = matrix + factor * perturbation
        np.savez(archive, **matrices)
        update_hash(archive, original)
        with pytest.raises(ValueError, match=expected):
            verifier.audit(source, output)
        changed = archive.read_bytes()
        archive.write_bytes(original)
        update_hash(archive, changed)

    # An updated checksum cannot legitimize a duplicated control window.
    table = output / "controls.csv"
    before = table.read_bytes()
    lines = table.read_text().splitlines()
    lines[7] = lines[6]
    table.write_text("\n".join(lines) + "\n")
    with pytest.raises(ValueError, match="checksums"):
        verifier.audit(source, output)
    update_hash(table, before)
    with pytest.raises(ValueError, match="indices"):
        verifier.audit(source, output)


def test_december_masks_cover_all_used_roles(diagnostic, tmp_path, monkeypatch):
    import hashlib
    import io
    from zipfile import ZIP_STORED, ZipFile

    source = tmp_path / "source.zip"
    dq = np.full(295, 119, dtype="<u4")  # All required bits, no CBC_CAT3.
    inj = np.full(295, 31, dtype="<u4")
    arrays = {"strain": np.zeros(295 * 4096), "dq": dq, "inj": inj}

    def load():
        with ZipFile(source, "w", compression=ZIP_STORED) as archive:
            for name, array in arrays.items():
                data = io.BytesIO()
                np.save(data, array)
                archive.writestr(f"1260703366/{name}.npy", data.getvalue())
        monkeypatch.setattr(
            diagnostic, "SOURCE", hashlib.sha256(source.read_bytes()).hexdigest()
        )
        return diagnostic.read_strain(source)

    np.testing.assert_array_equal(load(), arrays["strain"])
    for name, second, bit in (("dq", 32, 6), ("inj", 104, 3), ("inj", 255, 4)):
        arrays[name][second] ^= 1 << bit
        with pytest.raises(ValueError, match="clearance"):
            load()
        arrays[name][second] ^= 1 << bit
