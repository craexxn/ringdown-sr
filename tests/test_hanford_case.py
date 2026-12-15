"""Controls for the H1 protocol, held-out schedule and development replay."""

import hashlib
import time
from pathlib import Path

import numpy as np
import pytest


@pytest.fixture
def case(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import check_hanford_case

    return check_hanford_case


def test_seven_seconds_four_packages_per_signal_and_backend_seeds(case):
    table = case.design.checked_schedule()
    offsets = (1248, 1427, 2045, 2804, 2276, 1094, 2536)
    ids, seeds, backend = set(), set(), set()
    for b, (offset, row) in enumerate(zip(offsets, table["blocks"], strict=True), 1):
        assert row["block"] == b and row["gps_second"] == 1260703637 + b
        assert row["sample_in_second"] == offset
        assert row["start_sample"] == (271 + b) * 4096 + offset
        assert (
            272 * 4096 <= row["start_sample"] < row["start_sample"] + 205 < 279 * 4096
        )
        for f, signal in zip((200, 250), row["cases"], strict=True):
            assert signal["frequency_hz"] == f
            assert signal["decay_time_s"] == (0.004 if f == 200 else 0.006)
            assert {(p["arm"], p["n"]) for p in signal["packages"]} == {
                (a, n) for a in ("O", "E64") for n in (103, 205)
            }
            ids.update(p["id"] for p in signal["packages"])
            for i, (seed, native) in enumerate(
                zip(signal["seeds"], signal["backend_seeds"], strict=True), 1
            ):
                key = f"hanford-case-001/search/{b}/{f}/{i}".encode()
                word = int.from_bytes(hashlib.sha256(key).digest()[:4], "big")
                assert seed == 1 + word % (2**31 - 1)
                assert np.random.RandomState(seed).randint(0, 2**31 - 1) == native
                seeds.add(seed)
                backend.add(native)
    assert len(ids) == len(seeds) == len(backend) == 56
    assert not seeds & backend


def test_changes_to_protocol_table_and_derived_schedule_fail(
    case, monkeypatch, tmp_path
):
    design = case.design
    path = tmp_path / "changed"
    path.write_bytes(b"edited")
    for attr in ("PROTOCOL", "PLAN"):
        with monkeypatch.context() as patch:
            patch.setattr(design, attr, path)
            with pytest.raises(ValueError, match="Changed H1 case"):
                design.checked_schedule()
    monkeypatch.setattr(design, "backend_seed", lambda _: 123)
    with pytest.raises(ValueError, match="collision"):
        design.schedule()


@pytest.mark.parametrize("frequency", [200, 250])
def test_one_injection_per_frequency_and_no_oracle_data_for_workers(case, frequency):
    x = np.linspace(-1, 0.5, 205)
    old = x.copy()
    c = {103: np.eye(103) * 4, 205: np.eye(205) * 9}
    t, y, s, amplitude = case.inject(x, frequency, c[103])
    assert np.array_equal(old, x) and not np.shares_memory(x, y)
    assert np.linalg.norm(s[:103]) / 2 == pytest.approx(10, rel=1e-14)
    assert np.array_equal(s, amplitude * case.unit_signal(frequency, t))
    arms = {(n, a): case.worker_inputs(t, y, c, n, a) for n in c for a in ("O", "E64")}
    for (n, a), values in arms.items():
        assert set(values) == (
            {"time_s", "observed"} if a == "O" else {"time_s", "observed", "covariance"}
        )
        assert values["observed"].tobytes() == (old + s)[:n].tobytes()
        assert values["time_s"].tobytes() == (np.arange(n) / 4096).tobytes()
        assert all(not v.flags.writeable for v in values.values())
        if a == "E64":
            np.testing.assert_array_equal(values["covariance"], c[n])
    with pytest.raises(ValueError, match="package"):
        case.worker_inputs(t, y, c, 103, "K")
    with pytest.raises(ValueError, match="times"):
        case.worker_inputs(t + 0.001, y, c, 103, "O")
    x[-1] = np.nan
    with pytest.raises(ValueError, match="finite"):
        case.inject(x, frequency, c[103])


def test_signed_references_have_distinct_analytical_solutions(case):
    h = np.array([1.0, 2.0])
    y = np.array([-3.0, 1.0])
    matrix = np.array([[2.0, 1.0], [1.0, 2.0]])
    assert case.fit_amplitude(h, y) == pytest.approx(-1 / 5)
    # C^-1 h = (0,1).
    assert case.fit_amplitude(h, y, matrix) == pytest.approx(0.5)
    with pytest.raises(ValueError, match="Degenerate"):
        case.fit_amplitude(h * 0, y)
    with pytest.raises(ValueError, match="Invalid"):
        case.fit_amplitude(h, np.array([1.0, np.nan]))


def test_development_binds_the_original_arrays_and_both_windows(case, tmp_path):
    wrong = tmp_path / "wrong.zip"
    wrong.write_bytes(b"untrusted")
    with pytest.raises(ValueError, match="Wrong E64"):
        case.development(wrong)
    matrices = {n: np.eye(n) for n in (103, 205)}
    data = {
        "noise": np.zeros(205),
        **{f"covariance_{n}": m.copy() for n, m in matrices.items()},
    }
    for f in (200, 250):
        data["time_s"], data[f"observed_{f}"], data[f"truth_{f}"], _ = case.inject(
            data["noise"], f, matrices[103]
        )
    report = case.check_development(data, matrices, 1)
    for result in report.values():
        for package in result["packages"].values():
            assert abs(package["signed_relative_error"]) < 1e-14
    for name in (
        "time_s",
        "observed_200",
        "truth_250",
        "covariance_103",
        "covariance_205",
    ):
        changed = data[name].copy()
        changed.flat[-1] = np.nextafter(changed.flat[-1], np.inf)
        with pytest.raises(ValueError, match=name):
            case.check_development({**data, name: changed}, matrices, 1)


def test_control_replay_checks_every_output_and_is_read_only(case, tmp_path):
    root = tmp_path / "preflight"
    files = {
        "preflight.json": b"{}",
        "development.pdf": b"PDF",
        "development.csv": b"table",
    }

    def run(verify):
        case.export(
            root,
            files,
            verify=verify,
            start=time.perf_counter(),
            cpu=time.process_time(),
        )

    run(False)
    before = {p: p.stat().st_mtime_ns for p in root.iterdir()}
    run(True)
    assert before == {p: p.stat().st_mtime_ns for p in root.iterdir()}
    with pytest.raises(FileExistsError):
        run(False)
    for key in (*files, "SHA256SUMS"):
        p = root / key
        old = p.read_bytes()
        p.write_bytes(old + b"changed")
        with pytest.raises(ValueError, match=key):
            run(True)
        p.write_bytes(old)
    (root / "unexpected").touch()
    with pytest.raises(ValueError, match="inventory"):
        run(True)
