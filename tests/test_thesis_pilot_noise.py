"""Authenticated pilot fixtures with distinct original and verification paths."""

import hashlib
import io
import json
import tarfile
from pathlib import Path

import pytest


@pytest.fixture
def setup(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import pilot
    from thesis_export.book import Book

    return pilot, Book(tmp_path)


def archive(pilot, path, monkeypatch, duration, fault=None):
    import test_noise_followup_assessment as follow
    import test_noise_pilot_assessment as noise

    name = pilot.FOLLOW if duration else pilot.NOISE
    root = "noise-followup-manjaro-001" if duration else "noise-pilot-manjaro-001"
    series = "duration" if duration else "series"
    replay = "verification-duration" if duration else "verification/completion"
    adapter = pilot.noise_followup if duration else pilot.noise_pilot
    records = follow.records("duration") if duration else noise.records()
    cases = {}
    for item in records:
        meta = item["source_identity"]
        cid = f"{meta['model']}-{meta['block']:02d}"
        cases.setdefault(cid, []).append(item)
    hashes = {}
    report = {
        "format": adapter.FORMAT,
        "technical": False,
        "status": "completed",
        "block": series,
        "preparation_sha256": "a" * 64,
        "case_reports_sha256": hashes,
        "assessments": records,
        "summary": adapter.assessment.summary(
            records, **({"block": series} if duration else {})
        ),
    }
    with tarfile.open(path, "w:gz") as packed:

        def add(directory, raw):
            entry = tarfile.TarInfo(f"{root}/{directory}/assessment_report.json")
            entry.size = len(raw)
            packed.addfile(entry, io.BytesIO(raw))

        for cid, items in cases.items():
            short = {"relative_frobenius_error": {"value": 0.5}}
            long = {"relative_frobenius_error": {"value": 0.25}}
            covariance = (
                {"estimated_64s": short, "estimated_4096s": long} if duration else short
            )
            case = {
                "case": {"id": cid},
                "format": adapter.CASE_FORMAT,
                "preparation_sha256": report["preparation_sha256"],
                "status": "completed",
                "block": series,
                "assessments": items,
                "preparation_record": {"covariance_diagnostics": covariance},
                "reference": {
                    "arms": {a: {"status": "success"} for a in noise.assessment.ARMS}
                },
            }
            raw = json.dumps(case).encode()
            hashes[cid] = hashlib.sha256(raw).hexdigest()
            add(f"{series}/cases/{cid}/completion", raw)
        if fault == "case":
            hashes["ar1-01"] = hashes["ar1-02"]
        raw = json.dumps(report).encode()
        # A verification copy must not replace the original even if encountered first.
        add(replay, raw + (b"\n" if fault == "changed" else b""))
        if fault != "absent":
            add(f"{series}/completion", raw)
    monkeypatch.setitem(
        pilot.PILOT_ARCHIVES, name, hashlib.sha256(path.read_bytes()).hexdigest()
    )
    return pilot.read_reports(path, name)


@pytest.mark.parametrize("duration", [False, True])
def test_verified_noise_reports_count_once(setup, tmp_path, monkeypatch, duration):
    pilot, book = setup
    docs = archive(pilot, tmp_path / "fixture.tar.gz", monkeypatch, duration)
    assert len(docs) == (27 if duration else 13)
    pilot._noise(book, docs, duration=duration)
    key = "pilot_duration" if duration else "pilot_noise"
    rows = book.datasets[key + "_blocks"]
    assert len(rows) == (104 if duration else 36)
    assert len({row["case_report_sha256"] for row in rows}) == len(docs) - 1
    if duration:
        assert book.metrics["pilot_duration.matrix"]["value"] == 20
    else:
        assert book.metrics["pilot_noise.fits"]["value"] == 36


@pytest.mark.parametrize("duration", [False, True])
@pytest.mark.parametrize(
    ("fault", "reason"),
    [
        ("absent", "Incomplete noise"),
        ("changed", "verification differs"),
        ("case", "case binding"),
    ],
)
def test_wrong_noise_archive_binding_rejected(
    setup, tmp_path, monkeypatch, duration, fault, reason
):
    pilot, book = setup
    with pytest.raises(ValueError, match=reason):
        docs = archive(pilot, tmp_path / "fixture.tar.gz", monkeypatch, duration, fault)
        pilot._noise(book, docs, duration=duration)
    assert not book.datasets
