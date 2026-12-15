"""Synthetic H1 records only. Never open a measured detector archive in tests."""

import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
import pytest


@pytest.fixture
def inputs(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import hanford_inputs

    return hanford_inputs


def _write_measurements(inputs, tmp_path, monkeypatch, strain):
    path = tmp_path / "synthetic.zip"
    with (
        ZipFile(path, "w", ZIP_DEFLATED) as out,
        out.open("1260703366/strain.npy", "w") as stream,
    ):
        np.save(stream, strain)
    monkeypatch.setattr(
        inputs.calibration, "SOURCE", hashlib.sha256(path.read_bytes()).hexdigest()
    )
    return path


@pytest.fixture
def synthetic(inputs, monkeypatch):
    # The mask, calibration and exact ZIP readers have independent tests.
    matrices = {n: np.diag(np.linspace(1.0, 3.0, n)) for n in (103, 205)}
    monkeypatch.setattr(
        inputs.calibration, "calibrate", lambda _: ({"variance": 4.0}, matrices)
    )
    data = {
        "noise": np.linspace(-1.0, 1.0, 205),
        **{f"covariance_{n}": m.copy() for n, m in matrices.items()},
    }
    for f in (200, 250):
        data["time_s"], data[f"observed_{f}"], data[f"truth_{f}"], _ = (
            inputs.control.inject(data["noise"], f, matrices[103])
        )
    monkeypatch.setattr(inputs.control, "development", lambda _: data)
    return data


def test_eight_technical_inputs_and_no_science_read(
    inputs, synthetic, monkeypatch, capsys
):
    def forbidden(*args):
        pytest.fail("A technical check cannot request held-out samples.")

    monkeypatch.setattr(inputs, "_windows", forbidden)
    manifest, cases = inputs.prepare(
        technical=True, measurements=None, development=None
    )
    assert manifest["technical"] and len(cases) == 8
    seeds = set()
    for case in cases:
        f, n, arm = case["frequency_hz"], case["n"], case["arm"]
        assert (case["block"], case["gps_second"], case["sample_in_second"]) == (
            0,
            1260703630,
            0,
        )
        assert case["case_id"] == f"h1-00-f{f}-n{n}-{arm}"
        assert np.array_equal(
            case["arrays"]["observed"], synthetic[f"observed_{f}"][:n]
        )
        assert (
            case["reference_amplitude"]
            == manifest["development"][str(f)]["packages"][f"{n}-{arm}"]["amplitude"]
        )
        (seed,) = case["seeds"]
        raw = f"hanford-case-001/technical/{f}/{n}/{arm}".encode()
        assert seed == 1 + int(hashlib.sha256(raw).hexdigest()[:8], 16) % (2**31 - 1)
        seeds.update((seed, inputs.backend_seed(seed)))
    assert len(seeds) == 16 and seeds.isdisjoint(inputs.design._forbidden())
    for block in manifest["schedule"]["blocks"]:
        for signal in block["cases"]:
            assert seeds.isdisjoint(signal["seeds"] + signal["backend_seeds"])
    costs = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert [r["scope"] for r in costs] == [
        "hanford_calibration_and_development",
        "hanford_reference_fits",
    ]
    assert all(r["status"] == "completed" for r in costs)
    monkeypatch.setattr(inputs, "backend_seed", lambda _: 0)
    with pytest.raises(ValueError, match="technical seed collision"):
        inputs.prepare(technical=True, measurements=None, development=None)


def test_science_requires_explicit_mode_and_exact_development_first(
    inputs, synthetic, monkeypatch
):
    monkeypatch.setattr(inputs, "_windows", lambda *_: pytest.fail("Unexpected read"))
    with pytest.raises(ValueError, match="execution mode"):
        inputs.prepare(technical=0, measurements=None, development=None)
    synthetic["truth_250"][0] = np.nextafter(synthetic["truth_250"][0], 0)
    with pytest.raises(ValueError, match="truth_250"):
        inputs.prepare(technical=False, measurements=None, development=None)


def test_one_injection_per_signal_and_block_correct_samples_and_fits(
    inputs, synthetic, tmp_path, monkeypatch
):
    offsets = (1248, 1427, 2045, 2804, 2276, 1094, 2536)
    strain = np.full(295 * 4096, np.nan)
    for i, offset in enumerate(offsets):
        j = (272 + i) * 4096 + offset
        strain[j : j + 205] = (np.arange(205) / 205 + i) * 1e-20
    path = _write_measurements(inputs, tmp_path, monkeypatch, strain)
    inject = inputs.control.inject
    calls = []

    def spy(noise, f, matrix):
        calls.append((noise.copy(), f))
        return inject(noise, f, matrix)

    monkeypatch.setattr(inputs.control, "inject", spy)
    manifest, cases = inputs.prepare(
        technical=False, measurements=path, development=None
    )
    assert not manifest["technical"] and len(cases) == 56
    assert len(calls) == 2 + 14  # Historical replay and the seven paired blocks.
    assert sum(len(c["seeds"]) for c in cases) == 224
    order = [
        p["id"]
        for row in inputs.design.checked_schedule()["blocks"]
        for signal in row["cases"]
        for p in signal["packages"]
    ]
    assert manifest["case_order"] == order == [c["case_id"] for c in cases]
    assert (
        manifest["measurements_sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    )
    for case in cases:
        f, n, b = case["frequency_hz"], case["n"], case["block"]
        offset = offsets[b - 1]
        assert case["gps_second"] == 1260703637 + b
        assert case["sample_in_second"] == offset
        j = (271 + b) * 4096 + offset
        x = strain[j : j + n] * 1e20
        y = x + synthetic[f"truth_{f}"][:n]
        arrays = case["arrays"]
        assert all(not a.flags.writeable for a in arrays.values())
        assert arrays["observed"].tobytes() == y.tobytes()
        assert arrays["truth"].tobytes() == synthetic[f"truth_{f}"][:n].tobytes()
        assert np.array_equal(arrays["time_s"], np.arange(n) / 4096)
        assert np.array_equal(arrays["covariance"], synthetic[f"covariance_{n}"])
        assert case["amplitude"] == synthetic[f"truth_{f}"][0]
        signal = manifest["schedule"]["blocks"][b - 1]["cases"][int(f == 250)]
        assert case["seeds"] == signal["seeds"]
        # Diagonal test covariance gives a direct independent weighted projection.
        t = np.arange(n) / 4096
        h = np.cos(2 * np.pi * f * t) * np.exp(-t / {200: 0.004, 250: 0.006}[f])
        w = h / np.linspace(1, 3, n) if case["arm"] == "E64" else h
        assert case["reference_amplitude"] == pytest.approx(
            (w @ y) / (w @ h), rel=1e-13
        )
        assert manifest["cases"][case["case_id"]] == inputs.fingerprint(case)
    second, _ = inputs.prepare(technical=False, measurements=path, development=None)
    assert inputs.sources.json_bytes(manifest) == inputs.sources.json_bytes(second)
    cases[0]["seeds"][0] += 1
    assert inputs.fingerprint(cases[0]) != manifest["cases"][order[0]]


def test_reject_changed_archive_invalid_position_and_nonfinite_data(
    inputs, tmp_path, monkeypatch
):
    blocks = inputs.design.checked_schedule()["blocks"]
    strain = np.zeros(295 * 4096)
    strain[blocks[-1]["start_sample"] + 204] = np.nan
    path = _write_measurements(inputs, tmp_path, monkeypatch, strain)
    with pytest.raises(ValueError, match="Nonfinite"):
        inputs._windows(path, blocks)
    blocks[0]["start_sample"] += 1
    with pytest.raises(ValueError, match="position"):
        inputs._windows(path, blocks)
    path.write_bytes(b"changed")
    with pytest.raises(ValueError, match="Changed H1 archive"):
        inputs._windows(path, blocks)
