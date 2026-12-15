"""Use manufactured preflight records only, without any detector archive."""

import csv
import io
from pathlib import Path

import numpy as np
import pytest

from ringdown_sr import assessment_sources as sources


@pytest.fixture
def control(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from plot_hanford_case_control import plot_files

    report = {
        "format": "ringdown-sr-hanford-case-001-preflight",
        "development_gps": 1260703630,
        "searches_performed": 0,
        "development": {},
    }
    t = np.arange(205) / 4096
    data = {"time_s": t, "noise": 2000 * t - 40}
    for f, tau in ((200, 0.004), (250, 0.006)):
        truth = 0.125 * (np.exp(-t / tau) * np.cos(2 * np.pi * f * t))
        data[f"truth_{f}"] = truth
        data[f"observed_{f}"] = y = data["noise"] + truth
        packages = {}
        for n in (103, 205):
            for arm, amplitude in (("O", -n / 32), ("E64", n / 1024)):
                packages[f"{n}-{arm}"] = {
                    "amplitude": amplitude,
                    "input_sha256": {
                        "time_s": sources.fingerprint(t[:n]),
                        "observed": sources.fingerprint(y[:n]),
                    },
                }
        report["development"][str(f)] = {"amplitude": 0.125, "packages": packages}
    return plot_files, report, data


def test_deterministic_pdf_and_exact_control_samples(control):
    plot, report, data = control
    raw = sources.json_bytes(report)
    files = plot(raw, data)
    assert files == plot(raw, data)
    assert set(files) == {"development.pdf", "development.csv"}
    pdf = files["development.pdf"]
    assert pdf.startswith(b"%PDF-") and b"/CreationDate" not in pdf
    assert pdf.count(b"/Type /Page ") == 2
    rows = list(csv.DictReader(io.StringIO(files["development.csv"].decode())))
    assert len(rows) == 2 * (103 + 205)
    for f in (200, 250):
        for n, ms in ((103, 25), (205, 50)):
            part = [
                r
                for r in rows
                if (int(r["frequency_hz"]), int(r["window_ms"])) == (f, ms)
            ]
            assert [int(r["sample_index"]) for r in part] == list(range(n))
            for i, r in enumerate(part):
                assert float(r["time_s"]) == i / 4096
                assert float(r["observed"]) == data[f"observed_{f}"][i]
                assert float(r["truth"]) == data[f"truth_{f}"][i]
                h = float(r["truth"]) / 0.125
                assert float(r["ols"]) == (-n / 32) * h
                assert float(r["gls"]) == (n / 1024) * h
                assert r["unit"] == "1e-20 strain"
                assert r["development_gps"] == "1260703630"


def test_reject_other_times_and_changed_or_unpaired_observations(control):
    plot, report, data = control
    with pytest.raises(ValueError, match="technical development"):
        plot(sources.json_bytes({**report, "development_gps": 0}), data)
    changed = {**data, "truth_200": data["truth_200"] + 1}
    with pytest.raises(ValueError, match="development inputs"):
        plot(sources.json_bytes(report), changed)
    report["development"]["200"]["packages"]["103-E64"]["input_sha256"]["observed"] = {}
    with pytest.raises(ValueError, match="Different H1 observations"):
        plot(sources.json_bytes(report), data)
