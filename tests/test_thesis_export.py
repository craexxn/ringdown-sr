"""Small, synthetic and explicitly non-production thesis export controls."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import book, inputs, manuscript, packages, style, verify, views

    return SimpleNamespace(
        book=book,
        inputs=inputs,
        manuscript=manuscript,
        packages=packages,
        style=style,
        verify=verify,
        views=views,
    )


def test_sha_before_reader(api, tmp_path):
    with pytest.raises(ValueError, match="SHA-256"):
        api.inputs.checked_paths(tmp_path)
    for name, *_ in api.inputs.INPUTS.values():
        (tmp_path / name).write_bytes(b"not an archive")
    with pytest.raises(ValueError, match="SHA-256"):
        api.inputs.load(tmp_path, None, {})


@pytest.mark.parametrize(
    ("v", "text", "status"),
    [
        (0.0, "0,00000", "gleich"),
        (1.0, "–", "manuell"),
        (1.2e-33, "0,00000", "abweichend"),
        (-0.052399367971, "−0,05240", "Rundung"),
        (3.248437e9, "+3,2484 × 10⁹", "Rundung"),
        (None, "10", "fehlender Beleg"),
        ("23/30", "23 von 30", "gleich"),
        (12.3455, "12,35%", "Rundung"),
        (12.344, "12,35%", "abweichend"),
    ],
)
def test_comparison_at_issued_precision(api, v, text, status):
    assert api.manuscript.equivalent(v, text) == status


def test_presentation_is_not_data(api, tmp_path):
    assert "× 10" in api.style.fmt(2e-12, 5)
    assert api.style.fmt(None) == "–"
    with pytest.raises(ValueError):
        api.style.fmt(float("nan"))
    b = api.book.Book(tmp_path)
    values = [{"id": "test", "mean": -0.1234567890123456, "miss": None}]
    b.table("control", "A & B", values, source="fixture", rule="mean", digits=3)
    v = b.metrics["control.test.mean"]
    assert v["display"] == "−0,123"
    assert json.loads((tmp_path / "digital/control.json").read_bytes()) == values
    api.views.table(b, b.metadata["control"])
    html = (tmp_path / "haupttext/control.html").read_text()
    assert "A &amp; B" in html and "−0,123" in html and "–" in html
    with pytest.raises(ValueError, match="Duplicate"):
        b.metric("control.test.mean", 66, label="test", source="fixture", rule="mean")
    with pytest.raises(ValueError, match="duplicate"):
        b.table("twice", "bad", values * 2, source="fixture", rule="mean")


def test_foreign_revision_never_inherits_a_match(api, tmp_path):
    b = api.book.Book(tmp_path)
    b.metric(
        "fake",
        33,
        label="test",
        source="fixture",
        rule="constant",
        expected="33",
        page=12,
    )
    b.cell("fake", "33", 12)
    api.manuscript.compare(b)
    assert b.datasets["comparisons"] == []
    assert b.metrics["fake"]["page"] == []
    assert b.metrics["fake"]["expected"] == ""


def test_checked_short_import_needs_full_history(api):
    item = {
        "candidate": None,
        "source_identity": {"block": 3},
        "costs": {"worker_wall_seconds": 1.0},
        "errors": {},
        "origin": "fresh",
    }
    original = {**item, "matrix_origin": "fresh", "original_candidate": None}
    api.packages.check_short(item, original)
    for field in ("costs", "source_identity", "errors", "origin", "candidate"):
        with pytest.raises(ValueError):
            api.packages.check_short({**item, field: "substituted"}, original)


def test_mixed_up_plot_rejected(api):
    bad = b"grid,index_zero_based,prediction,case_id\ntraining,0,1.3,foo\n"
    with pytest.raises(ValueError, match="case ID"):
        api.inputs.check_plot(bad, None, "bar")
    with pytest.raises(ValueError, match="predictions"):
        api.inputs.check_plot(bad, {"prediction": [1.25]}, "foo")
    with pytest.raises(ValueError, match="Spurious"):
        api.inputs.check_plot(bad, None, "foo")
    with pytest.raises(ValueError, match="Incomplete"):
        api.inputs.check_plot(bad, {"prediction": [1.3]}, "foo")


def test_archive_tamper_and_incomplete_verification(api, tmp_path):
    path = tmp_path / "index.html"
    path.write_text("test")
    api.verify.seal(tmp_path)
    path.write_text("changed")
    with pytest.raises(ValueError, match="SHA-256"):
        api.verify.check(tmp_path)
    with pytest.raises(ValueError, match="getrennte"):
        api.verify.compare(tmp_path, tmp_path)
    (tmp_path / "extra").symlink_to(path)
    with pytest.raises(ValueError, match="externen"):
        api.verify.manifest(tmp_path)


def test_missing_package_not_zero(api):
    with pytest.raises(ValueError):
        api.packages.availability(None, [])
    with pytest.raises(ValueError):
        api.packages.only(["a", "a"])
    with pytest.raises(ValueError):
        api.verify.census([], [])


def test_missing_science_evidence_stays_missing(api, tmp_path):
    b = api.book.Book(tmp_path)
    b.pdf_pages = {33: "Tab. 5: unknown layout"}
    b.table(
        "availability",
        "test",
        [{"id": "row", "success": 0}],
        source="fixture",
        rule="test",
    )
    api.manuscript.availability_cells(b)
    assert not b.cells and b.issues[0]["blocking"]


@pytest.mark.parametrize("column", ["graphic", "points", "package_id"])
def test_swapped_valid_assets_are_rejected(api, column):
    def item(code):
        stem = f"digital/original/window/{code}/25ms"
        return {
            "case_id": code,
            "series": "window",
            "ms": 25,
            "use_id": code,
            "package_id": "old." + code,
            "graphic": stem + ".pdf",
            "points": stem + ".csv",
            "tree_sha256": "same",
            "formula": "t",
            "reason": None,
        }

    a, b = item("a"), item("b")
    sums = {
        f"digital/original/window/{code}/25ms.{ext}": "hash"
        for code in ("a", "b")
        for ext in ("csv", "pdf", "formula.txt")
    }
    api.verify.linked_record(a, a, {}, sums)
    with pytest.raises(ValueError, match="Grafikbindung"):
        api.verify.linked_record(a, {**a, column: b[column]}, {}, sums)


def test_count_and_error_units_are_distinct(api, tmp_path):
    b = api.book.Book(tmp_path)
    b.table(
        "h",
        "H1",
        [{"id": "f", "n": 7, "mean": 0.1}],
        source="example",
        rule="example",
        unit="L₂₅",
        units={"n": "Paare"},
    )
    assert b.metrics["h.f.n"]["unit"] == "Paare"
    assert b.metrics["h.f.mean"]["unit"] == "L₂₅"


def test_no_implicit_pilot_failure(api, tmp_path):
    b = api.book.Book(tmp_path)
    b.pdf_pages = {33: "Tab. 5: unknown layout"}
    b.table(
        "availability",
        "test",
        [{"id": "row", "success": 0}],
        source="fixture",
        rule="test",
    )
    b.table(
        "pilot_confirmation",
        "pilot",
        [{"id": "row", "n": None}],
        source="fixture",
        rule="test",
    )
    b.cell("pilot_confirmation.row.n", "10", 31, note="Beleg fehlt")
    assert api.manuscript.compare(b) == {"fehlender Beleg": 1}
