"""Original H1 calibration roles, reading horizon, spectral bands and hard gates."""

import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipExtFile, ZipFile

import numpy as np
import pytest


@pytest.fixture
def calibration(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import hanford_case_calibration

    return hanford_case_calibration


def archive(tmp_path, calibration, monkeypatch, *, missing=None, strain=None):
    path = tmp_path / "synthetic.zip"
    with ZipFile(path, "w") as out:
        for key, bits in (("dq", 119), ("inj", 31)):
            flags = np.zeros(295, dtype="<u4")
            flags[32:279] = bits
            if missing and missing[0] == key:
                flags[missing[1]] ^= 1 << missing[2]
            with out.open(f"1260703366/{key}.npy", "w") as stream:
                np.save(stream, flags)
        if strain is not None:
            with out.open("1260703366/strain.npy", "w") as stream:
                np.save(stream, strain)
    monkeypatch.setattr(
        calibration, "SOURCE", hashlib.sha256(path.read_bytes()).hexdigest()
    )
    return path


def test_all_eleven_clearances_even_in_gaps_and_at_reserve_end(
    calibration, tmp_path, monkeypatch
):
    for name, bits in (("dq", (0, 1, 2, 4, 5, 6)), ("inj", range(5))):
        for second in (32, 173, 278):
            for bit in bits:
                path = archive(
                    tmp_path, calibration, monkeypatch, missing=(name, second, bit)
                )
                with pytest.raises(ValueError, match=f"{name} clearance"):
                    calibration.calibrate(path)
    path.write_bytes(b"changed")
    with pytest.raises(ValueError, match="SHA-256"):
        calibration.calibrate(path)


def test_archive_read_stops_before_development_and_reserve(
    calibration, tmp_path, monkeypatch
):
    strain = np.arange(295 * 4096, dtype="<f8") * 1e-20
    strain[256 * 4096 :] = np.nan
    path = archive(tmp_path, calibration, monkeypatch, strain=strain)
    horizon = 128 + 256 * 4096 * 8  # NumPy 1.0 header for this fixture plus the prefix.
    seen = []
    read = ZipExtFile.read

    def guard(stream, n=-1):
        if stream.name.endswith("strain.npy"):
            assert n >= 0 and stream.tell() + n <= horizon
            seen.append(stream.tell() + n)
        return read(stream, n)

    monkeypatch.setattr(ZipExtFile, "read", guard)
    roles = calibration._read(path)
    assert max(seen) == horizon
    for role, a, b in (
        ("train", 32, 96),
        ("validation", 104, 136),
        ("control", 224, 256),
    ):
        np.testing.assert_array_equal(roles[role], strain[a * 4096 : b * 4096] * 1e20)


def test_prefix_rejects_wrong_endian_and_truncation(calibration):
    stream = io.BytesIO()
    np.save(stream, np.zeros(295 * 4096, dtype=">f8"))
    stream.seek(0)
    with pytest.raises(ValueError, match="layout"):
        calibration._prefix(stream)
    stream = io.BytesIO()
    np.lib.format.write_array_header_1_0(
        stream, {"descr": "<f8", "fortran_order": False, "shape": (295 * 4096,)}
    )
    stream.seek(0)
    with pytest.raises(ValueError, match="Incomplete"):
        calibration._prefix(stream)


def test_band_medians_and_half_open_edges(calibration):
    # At integer frequencies a periodic Hann puts power in three bins, 1:4:1.
    # A tone on the lower edge retains 5/6. On the excluded upper edge it retains 1/6.
    t = np.arange(4096) / 4096
    a = np.repeat(np.arange(1, 17), 8)
    b = a[::-1]
    seconds = (
        17
        + np.outer(a, np.cos(2 * np.pi * 180 * t))
        + np.outer(b, np.sin(2 * np.pi * 270 * t))
    )
    seconds[64:96] = (
        17
        + np.outer(a[64:96], np.cos(2 * np.pi * 200 * t))
        + np.outer(b[64:96], np.sin(2 * np.pi * 250 * t))
    )
    bands = calibration._bands(
        {"train": seconds[:64], "validation": seconds[64:96], "control": seconds[96:]}
    )
    for key, expected, retained in (
        ("f200", np.arange(1, 17) / 4.5, 5 / 6),
        ("f250", np.arange(16, 0, -1) / 12.5, 1 / 6),
    ):
        expected[8:12] /= np.sqrt(retained)
        np.testing.assert_allclose(bands[key], expected, atol=0, rtol=1e-12)


def test_inclusive_gates_and_preserved_diagnostics(calibration):
    summary = {
        "cases": {
            str(n): {
                "q_per_sample": q,
                "constant": {"z_mean": 99},
                "f200": {"z_mean": -0.3, "z2_mean": 0.6},
                "f250": {"z_mean": 0.3, "z2_mean": 1.4},
            }
            for n, q in ((103, 0.75), (205, 1.25))
        },
        "band_ratios": {"f200": [0.75] * 16, "f250": [1.25] * 16},
    }
    calibration._check(summary)
    assert summary["passed"] and not summary["failures"]
    summary["cases"]["103"]["q_per_sample"] = np.nextafter(0.75, 0)
    summary["cases"]["205"]["f200"]["z_mean"] = np.nextafter(-0.3, -1)
    summary["cases"]["205"]["f250"]["z2_mean"] = np.nextafter(1.4, 2)
    summary["band_ratios"]["f200"][-1] = np.nextafter(1.25, 2)
    with pytest.raises(calibration.CalibrationError) as err:
        calibration._check(summary)
    assert err.value.summary is summary and not summary["passed"]
    assert summary["failures"] == [
        "103.q_per_sample",
        "205.f200.z_mean",
        "205.f250.z2_mean",
        "f200.band_ratios",
    ]


def test_unshifted_original_roles_and_full_training_variance(calibration, monkeypatch):
    # Pure noise, including the final training remainder. No injection or fit to a signal.
    rng = np.random.Generator(np.random.PCG64(20261212))
    roles = {
        k: rng.standard_normal(4096 * n)
        for k, n in (("train", 64), ("validation", 32), ("control", 32))
    }
    monkeypatch.setattr(calibration, "_read", lambda _: roles)
    fit, summarize = calibration.fit, calibration.summarize

    def checked_fit(train, validation):
        n = train.shape[1]
        np.testing.assert_array_equal(
            train.ravel(), roles["train"][: (262144 // n) * n]
        )
        np.testing.assert_array_equal(
            validation,
            roles["validation"][np.arange(128)[:, None] * 1024 + np.arange(n)],
        )
        return fit(train, validation)

    def checked_summary(control, matrix):
        np.testing.assert_array_equal(
            control,
            roles["control"][
                np.arange(128)[:, None] * 1024 + np.arange(matrix.shape[0])
            ],
        )
        return summarize(control, matrix)

    monkeypatch.setattr(calibration, "fit", checked_fit)
    monkeypatch.setattr(calibration, "summarize", checked_summary)
    report, matrices = calibration.calibrate(None)
    assert json.loads(json.dumps(report, allow_nan=False)) == report
    assert report["variance"] == np.var(roles["train"])
    assert report["passed"] and set(matrices) == {103, 205}
    for n, count, rest in ((103, 2545, 9), (205, 1278, 154)):
        result = report["cases"][str(n)]
        assert (result["train_count"], result["train_remainder"]) == (count, rest)
        assert [x["alpha"] for x in result["grid"]] == report["alpha_candidates"]
        assert matrices[n].shape == (n, n)
