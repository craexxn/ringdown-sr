"""Small detached controls for offline point galleries."""

import hashlib
import re
from pathlib import Path
from xml.etree import ElementTree

import pytest


@pytest.fixture
def view(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import gallery_views
    from thesis_export.book import Book
    from thesis_export.points import _compressed

    # Synthetic test-only rows, deliberately near a very tall isolated peak.
    counts = {"training": 3, "main": 3, "support": 3, "endpoints": 2}
    monkeypatch.setattr(gallery_views, "_COUNTS", counts)
    p = Book(tmp_path)

    def sample(selected=True):
        package = "1" * 64
        rows = []
        for role, n in counts.items():
            for i in range(n):
                y = 1e15 if role == "main" and i == 1 else 0
                rows.append(
                    {
                        "grid": role,
                        "index_zero_based": i,
                        "time_s": i * 0.025 / (n - 1),
                        "truth": 1 - i,
                        "observed": i / 2 if role == "training" else None,
                        "prediction": y if selected else None,
                        "residual": y - (1 - i) if selected else None,
                        "prediction_origin": "stored_native"
                        if role == "training"
                        else "read_only_original_binary_tree",
                        "status": "available" if selected else "not_available",
                        "reason": None if selected else "test_failure",
                    }
                )
        raw = _compressed(rows, package)
        name = "digital/punkte/signal_200_4ms-ar1-01__reference__ordinary.csv.gz"
        (p.root / name).parent.mkdir()
        (p.root / name).write_bytes(raw)
        meta = {
            "package_sha256": package,
            "case_id": "signal_200_4ms-ar1-01",
            "level": "reference",
            "sigma": 0.05,
            "status": "success" if selected else "failed",
            "formula": "<test>" if selected else None,
            "tree_sha256": "a" * 64 if selected else None,
        }
        p.datasets["packages"] = [
            {
                **meta,
                "series": "main",
                "method": "O",
                "package_id": "test",
                "reason": None if selected else "test_failure",
                "hz": 200,
                "noise": "ar1",
                "block": 1,
                **dict.fromkeys(
                    ("L_train", "L25", "L_support"), 0.5 if selected else None
                ),
            }
        ]
        p.datasets["point_index"] = [
            {
                **meta,
                "condition": "ordinary",
                "points": name,
                "rows": len(rows),
                "csv_sha256": hashlib.sha256(raw).hexdigest(),
            }
        ]
        return p

    return gallery_views, sample


@pytest.mark.parametrize("selected", [True, False])
def test_distinct_markers_for_every_sample_and_no_line_across_spike(view, selected):
    views, sample = view
    book = sample(selected)
    result = views.build(book, {})
    (filename,) = result.values()
    html = (book.root / filename).read_text()
    assert "<test>" not in html
    assert ("&lt;test&gt;" if selected else "Keine Auswahl · test_failure") in html
    assert ("Signal [10¹⁵]" in html) == selected
    assert 'href="../punkte/' in html
    svg = ElementTree.fromstring(re.search(r"<svg .*?</svg>", html).group())
    paths = [
        node.attrib["d"]
        for node in svg.iter("{http://www.w3.org/2000/svg}path")
        if "transform" in node.attrib
    ]
    assert sum(d.count("M") for d in paths) == 11 * (2 if selected else 1) + 3
    assert all(
        480 <= int(y) <= 1930 for d in paths for y in re.findall(r"M\d+ (\d+)", d)
    )


@pytest.mark.parametrize(
    "field",
    [
        "case_id",
        "formula",
        "tree_sha256",
        "package_sha256",
        "points",
        "csv_sha256",
        "level",
        "rows",
    ],
)
def test_changed_gallery_links_and_file_hashes_are_rejected(view, field):
    views, sample = view
    book = sample()
    book.datasets["point_index"][0][field] = "wrong"
    with pytest.raises(ValueError):
        views.build(book, {})
