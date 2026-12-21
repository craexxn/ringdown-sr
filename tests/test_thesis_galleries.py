"""Small in-memory gallery contracts, without a scientific bundle or a renderer."""

from pathlib import Path
from zipfile import ZipFile

import pytest

from ringdown_sr import assessment_sources as sources


@pytest.fixture
def gallery(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import galleries as g
    from thesis_export.book import Book

    book = Book(tmp_path / "out")
    book.full_archives = {}
    book.datasets["uses"] = []
    reports = {
        "main": {"sections": {"sig": {"assessments": []}}},
        "matrix": {"records": []},
    }
    return g, book, reports


def _fixture(gallery, monkeypatch, series, *, changed=None, failed=False):
    """Provide one test-only archive, with pins scoped to the current test."""
    g, book, reports = gallery
    matrix = series == "matrix"
    name = g.MATRIX_ARCHIVE if matrix else g.MAIN_ARCHIVE
    folder = "final/" if matrix else "continuation/final/"
    path = book.root.parent / name
    source = {"case_id": "demo", "condition": "ordinary", "package_sha256": "a" * 64}
    cand = None if failed else {"display_equation": "cos(t)"}
    status = "failed" if failed else "success"
    record = {
        "source_identity": source,
        "original_candidate": cand,
        "primary": {"reason": "unavailable" if failed else None},
    }
    uid = "matrix.demo.reference.ordinary" if matrix else "main.demo.ordinary"
    book.datasets["uses"].append(
        {
            "series": series,
            "use_id": uid,
            "status": status,
            "package_id": "main.demo.ordinary",
            "package_sha256": "a" * 64,
        }
    )
    stem = "demo-reference-ordinary" if matrix else "demo-ordinary"
    images = {stem + ext: sources.sha256(ext.encode()) for ext in (".svg", ".png")}
    points = sources.sha256(b".csv")
    meta = {"candidate": cand, "status": status}
    if matrix:
        record.update(matrix_origin="main_002", matrix_level="reference")
        reports[series]["records"].append(record)
        meta.update(
            format=g.matrix.FORMAT + "-slot",
            source_identity=source,
            level="reference",
            origin="main_002",
            points_sha256=points,
            images_sha256=images,
            original_assessment_sha256=sources.sha256(sources.json_bytes(record)),
        )
    else:
        reports[series]["sections"]["sig"]["assessments"].append(record)
        meta.update(
            format=g.main.FORMAT,
            technical=False,
            identity=source,
            points_csv_sha256=points,
        )
    formula = (
        "cos(t)"
        if not failed
        else (
            "Keine Originalformel verfügbar (unavailable)."
            if matrix
            else "Keine Originalformel verfügbar: unavailable"
        )
    )
    raw = sources.json_bytes(reports[series])
    root = folder + "plots/"
    with ZipFile(path, "x") as archive:
        archive.writestr(folder + "results.json", raw)
        archive.writestr(root + "index.html", b"index")
        if not matrix:
            archive.writestr(root + g.publication.MANIFEST, sources.json_bytes(images))
        for ext, content in [
            (".json", sources.json_bytes(meta)),
            (".formula.txt", formula.encode()),
            (".csv", b".csv"),
            (".svg", b".svg"),
            (".png", b".png"),
        ]:
            archive.writestr(
                root + stem + ext, b"changed" if changed == ext else content
            )
    book.full_archives[name] = path
    monkeypatch.setitem(g.FULL, name, sources.sha256(path.read_bytes()))
    monkeypatch.setitem(g.INPUTS, series, ("fixture", "unused", sources.sha256(raw)))


def test_missing_galleries_are_optional(gallery):
    g, book, reports = gallery
    assert g.build(book, reports) == {}
    assert {item["need"] for item in book.issues} == {g.MAIN_ARCHIVE, g.MATRIX_ARCHIVE}
    assert not any(item["blocking"] for item in book.issues)


@pytest.mark.parametrize("failed", [True, False])
def test_both_uses_keep_their_own_binding(gallery, monkeypatch, failed):
    g, book, reports = gallery
    for series in ("main", "matrix"):
        _fixture(gallery, monkeypatch, series, failed=failed)
    assert g.build(book, reports) == {
        "main.demo.ordinary": "continuation.zip!continuation/final/plots/demo-ordinary.svg"
    }
    a, b = book.datasets["galleries"]
    assert a["package_id"] == b["package_id"] and a["use_id"] != b["use_id"]
    assert b["points"] == "final/plots/demo-reference-ordinary.csv"


@pytest.mark.parametrize(
    "series,ext", [("main", ".svg"), ("matrix", ".csv"), ("main", ".formula.txt")]
)
def test_wrong_gallery_members_fail_even_in_hash_bound_zip(
    gallery, monkeypatch, series, ext
):
    g, book, reports = gallery
    _fixture(gallery, monkeypatch, series, changed=ext)
    with pytest.raises(
        ValueError, match="Gallery member checksum|Unexpected gallery selection"
    ):
        g.build(book, reports)


def test_invalid_archive_is_never_opened_as_zip(gallery):
    g, book, reports = gallery
    path = book.root.parent / g.MAIN_ARCHIVE
    path.write_bytes(b"invalid")
    book.full_archives[g.MAIN_ARCHIVE] = path
    with pytest.raises(ValueError, match="Gallery SHA-256"):
        g.build(book, reports)
