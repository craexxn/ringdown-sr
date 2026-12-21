"""Numerical checks and evidence boundaries of the thesis methods chapter."""

import hashlib
import io
import json
import math
import subprocess
import tarfile
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def setup(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import methods
    from thesis_export.book import Book

    return methods, Book(tmp_path)


def test_levels_and_wrong_normalization(setup):
    methods, book = setup
    m = methods.inputs
    common, _ = m.derive_common_inputs()
    prep = SimpleNamespace(common=common, cases={s["id"]: s for s in m.case_specs()})
    report = {
        "sections": {
            key: {
                "signal_normalization": methods.main_study._signal_normalization(
                    prep, key
                )
            }
            for key in m.SIGNALS
        }
    }
    methods._levels(book, report)
    expected = []
    for f, tau in [(200, 0.004), (250, 0.006)]:
        power = (
            math.fsum(
                (math.exp(-j / 4096 / tau) * math.cos(2 * math.pi * f * j / 4096)) ** 2
                for j in range(103)
            )
            / 103
        )
        expected.append(power / 0.05**2)
    for row, ratio in zip(book.tables["signal_levels"], expected, strict=True):
        # Independent scalar evaluation vs the registered vectorized truth.
        # The existing N103 truth check permits 1e-13 in normalized amplitude.
        assert row["ratio"] == pytest.approx(ratio, rel=1e-13, abs=0)
        assert row["reference"] == pytest.approx(
            0.05 * math.sqrt(ratio / expected[0]), rel=1e-13, abs=0
        )
        assert row["higher_noise"] == 2 * row["reference"]
    assert [r["count"] for r in book.tables["background_windows"]] == [
        2545,
        20360,
        162885,
    ]
    report["sections"]["signal_250_6ms"]["signal_normalization"][
        "noise_standard_deviation"
    ] = 0.1
    with pytest.raises(ValueError, match="normalization"):
        methods._levels(book, report)


def test_kernel_references_do_not_claim_julia_execution(setup):
    methods, book = setup
    methods._controls(book)
    rows = {r["id"]: r for r in book.tables["pilot_kernel"]}
    assert len(rows) == 10 and all(r["julia"] is None for r in rows.values())
    eps = math.ulp(1.0)
    for name, value in [
        ("orientation", 0.25),
        ("same_sign", 1 / 3),
        ("opposite_sign", 1.0),
    ]:
        assert rows[name]["python"] == pytest.approx(value, rel=32 * eps, abs=0)
    assert rows["zero"]["python"] == 0
    assert book.metrics["pilot_control.wrong_transpose"]["value"] == pytest.approx(
        1 / 5, rel=32 * eps, abs=0
    )
    opt = {r["id"]: r for r in book.tables["pilot_optimizer"]}
    assert opt["constant.full"]["intercept"] == pytest.approx(
        7 / 5, rel=32 * eps, abs=0
    )
    assert opt["constant.diagonal"]["intercept"] == pytest.approx(
        11 / 7, rel=32 * eps, abs=0
    )
    assert book.metrics["pilot_control.fit_tests"]["value"] is None


def test_wrong_checksums_block_reuse(setup, tmp_path):
    methods, book = setup
    fake = tmp_path / "test.dat"
    fake.write_bytes(b"fixture")
    book.pilot_archives[methods.pilot.JULIA] = fake
    with pytest.raises(ValueError, match="Julia evidence"):
        methods._controls(book)
    with pytest.raises(ValueError, match="Changed pilot"):
        methods.pilot.read_reports(fake, methods.pilot.CONFIRM)


def test_empty_pilot_is_an_open_evidence_request(setup):
    methods, book = setup
    methods.pilot.build(book)
    assert methods.pilot.CONFIRM in {i["need"] for i in book.issues if i["blocking"]}
    assert all(
        r["restart"] is None and r["long"] is None
        for r in book.tables["pilot_confirmation"]
    )
    assert "pilot_confirmation_blocks" not in book.datasets
    assert any(
        "restart-budget-confirmation-manjaro-001" == r["series"]
        for r in book.datasets["series_inventory"]
    )


def test_layout_mapping_never_reads_results_from_draft(setup):
    methods, book = setup
    book.tables["signal_levels"] = [
        {
            "id": "fixture",
            "frequency": 3,
            "tau": 9,
            "ratio": 1.1,
            "reference": 0.3,
            "higher_noise": 0.6,
        }
    ]
    book.tables["pilot_confirmation"] = [
        {"id": "x", "hz": 1.1, "restart": None, "long": None, "planned": 2}
    ]
    book.pdf_pages = {20: "3Hz 9ms 4,44 0,7 1,4", 31: "1,1Hz 2 von 2 1 von 2"}
    methods._table_cells(book)
    assert book.tables["signal_levels"][0]["ratio"] == 1.1
    assert book.cells[2]["printed"] == "4,44"
    assert book.cells[6]["note"]
    assert book.tables["pilot_confirmation"][0]["restart"] is None
    book.pdf_pages[20] = "different layout"
    methods._table_cells(book)
    assert book.issues[-1]["key"] == "layout_signal_levels"


def test_reject_incomplete_pilot_archive_even_under_fixture_digest(
    setup, tmp_path, monkeypatch
):
    methods, book = setup
    pilot = methods.pilot
    fixture = tmp_path / "fixture.tar.gz"
    with tarfile.open(fixture, "w:gz") as t:
        entry = tarfile.TarInfo("fixture/completion/assessment_report.json")
        data = b'{"format":"ringdown-sr-restart-budget-confirmation-1","scope":"technical"}'
        entry.size = len(data)
        t.addfile(entry, io.BytesIO(data))
    monkeypatch.setitem(
        pilot.PILOT_ARCHIVES,
        pilot.CONFIRM,
        hashlib.sha256(fixture.read_bytes()).hexdigest(),
    )
    book.pilot_archives[pilot.CONFIRM] = fixture
    with pytest.raises(ValueError, match="Incomplete pilot confirmation"):
        pilot.build(book)


@pytest.mark.parametrize(
    "kind", ["single", "archive", "both", "missing", "seed", "duplicate", "changed"]
)
def test_technical_identity_and_transport(setup, tmp_path, monkeypatch, kind):
    methods, book = setup
    pilot = methods.pilot
    arms = methods.inputs.ARMS
    members = {
        f"{s['id']}/{arm}": {
            "status": "completed",
            "technical": True,
            "requested_iterations": 10,
            "seed": s["search_seeds"][0],
        }
        for s in methods.inputs.case_specs(purpose="technical")
        for arm in arms
    }
    if kind == "missing":
        members.popitem()
    if kind == "seed":
        next(iter(members.values()))["seed"] += 1
    data = json.dumps(
        {
            "format": pilot.main_study_technical.FORMAT,
            "status": "completed",
            "technical": True,
            "scientific_success_assessed": False,
            "arms": list(arms),
            "search_calls": 8,
            "n_samples": 103,
            "members": members,
        }
    ).encode()
    monkeypatch.setitem(
        pilot.PILOT_ARCHIVES, pilot.PREFLIGHT, hashlib.sha256(data).hexdigest()
    )
    fixture = tmp_path / "fixture.tar.gz"
    if kind != "single":
        with tarfile.open(fixture, "w:gz") as t:
            for _ in range(2 if kind == "duplicate" else 1):
                entry = tarfile.TarInfo(pilot.PREFLIGHT_MEMBER)
                entry.size = len(data)
                t.addfile(entry, io.BytesIO(data))
        book.pilot_archives[pilot.SHARED] = fixture
    if kind in {"single", "both", "changed"}:
        single = tmp_path / pilot.PREFLIGHT
        single.write_bytes(data + (b" " if kind == "changed" else b""))
        book.pilot_archives[pilot.PREFLIGHT] = single
    if kind in {"missing", "seed", "duplicate", "changed"}:
        with pytest.raises(ValueError, match="N103 preflight"):
            pilot._technical(book)
        assert "pilot_n103" not in book.tables
    else:
        pilot._technical(book)
        assert len(book.tables["pilot_n103"]) == 8
        assert {r["id"] for r in book.tables["pilot_n103"]} == set(members)
        assert ("Einzelbericht" in book.metadata["pilot_n103"]["source"]) == (
            kind == "single"
        )


@pytest.mark.parametrize("kind", ["direct", "archive"])
def test_local_technical_copy_checks_digest_and_never_overwrites(setup, tmp_path, kind):
    methods, _ = setup
    pilot = methods.pilot
    data = b'{"fixture":true}'
    source = tmp_path / "source tree"
    original = source / pilot.PREFLIGHT_MEMBER
    original.parent.mkdir(parents=True)
    original.write_bytes(data)
    source = source / "main-study-manjaro-002"
    if kind == "archive":
        source = tmp_path / pilot.SHARED
        with tarfile.open(source, "w:gz") as packed:
            packed.add(original, arcname=pilot.PREFLIGHT_MEMBER)
    target = tmp_path / "input folder"
    script = Path(__file__).resolve().parents[1] / "scripts/copy_thesis_preflight.sh"
    test_script = tmp_path / "test-only.sh"
    digest = pilot.PILOT_ARCHIVES[pilot.PREFLIGHT]
    assert digest in script.read_text()
    test_script.write_text(
        script.read_text().replace(digest, hashlib.sha256(data).hexdigest())
    )
    dest = target / pilot.PREFLIGHT

    def run(file):
        return subprocess.run(
            ["bash", file, source, target], capture_output=True, check=False
        ).returncode

    assert run(script) != 0 and not dest.exists()
    assert run(test_script) == 0 and dest.read_bytes() == data
    assert run(test_script) == 0
    dest.write_bytes(b"keep")
    assert run(test_script) != 0 and dest.read_bytes() == b"keep"
    assert list(target.iterdir()) == [dest]


def test_development_error_decomposition_does_not_change_selection(setup):
    methods, _book = setup
    diagnostic = methods.pilot._residual
    truth = [2.0] * 103
    prediction = [5.0] * 103 + [1e9] * 102
    r = diagnostic(prediction, truth, 1.5)
    assert r["relative"] == pytest.approx(1.5)
    assert r["constant_percent"] == pytest.approx(100)
    assert r["rest"] == 0 and prediction[0] == 5
    with pytest.raises(ValueError, match="curve error"):
        diagnostic(prediction, truth, 0)
    with pytest.raises(ValueError, match="Incomplete H1"):
        diagnostic([5], truth, 1.5)


def test_pilot_catalog_includes_portability_and_archive_sources(setup):
    methods, book = setup
    methods.pilot.inventory(book)
    rows = {r["series"]: r for r in book.datasets["series_inventory"]}
    assert "wsl2:estimated-ar1-wsl2-001" in rows
    row = rows["restart-budget-confirmation-manjaro-001"]
    assert row["archive"] == methods.pilot.CONFIRM
    assert row["archive_sha256"] == methods.PILOT_ARCHIVES[row["archive"]]


@pytest.mark.parametrize("second", [False, True])
def test_confirmation_replays_archived_selection_on_separate_fixtures(setup, second):
    import test_restart_budget_confirmation
    import test_restart_confirmation

    methods, book = setup
    fixture = test_restart_budget_confirmation if second else test_restart_confirmation
    entries = []
    for signal in fixture.profile.names():
        cells = fixture.cells(signal)
        for cell in cells:
            # One selected R result keeps its curve success but lacks the family proof.
            if cell["plan"]["arm"] == "R" and cell["plan"]["block"] == 2:
                cell.update(
                    A_and_original_family=False, original_family_status="unresolved"
                )
        report = {
            "format": fixture.confirmation.FORMAT,
            "signal": signal,
            "scope": "scientific",
            "cells": cells,
            "comparison": fixture.confirmation.comparison(cells, signal),
        }
        entries.append(("fixture", report))
    methods.pilot.confirmations(book, entries, second=second)
    key = "pilot_confirmation" if second else "pilot_restart"
    assert len(book.datasets[key + "_blocks"]) == 60
    for row in book.tables[key]:
        assert row["long"] == row["planned"] == 10
        assert row["restart"] == 9
        assert book.metrics[f"{key}.{row['id']}.curve"]["value"] == 10
    entries[0][1]["comparison"]["totals"]["R"]["A_and_original_family"] += 1
    with pytest.raises(ValueError, match="cell comparison"):
        methods.pilot.confirmations(book, entries, second=second)
