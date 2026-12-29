"""Small artificial cases for the figure and manual-reading checks."""

from fractions import Fraction
from itertools import product
from math import pi, sqrt
from pathlib import Path
from types import SimpleNamespace

import pytest
from PIL import Image


@pytest.fixture
def figures(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import hanford_figures

    return hanford_figures


def test_slots_and_missing_pair(figures):
    records = [
        {
            "frequency_hz": f,
            "n": n,
            "arm": a,
            "block": b,
            "case_id": f"h1-{b:02d}-f{f}-n{n}-{a}",
            "errors": {"training": {"relative_l2": 2}, "main": {"relative_l2": 3}},
            "weighted_relative_l2": 4,
            "reason": None,
        }
        for f, n, a, b in product((200, 250), (103, 205), ("O", "E64"), range(1, 8))
    ]
    slots = figures._slots(records)
    slots[200, 205, "E64", 1]["errors"]["main"]["relative_l2"] = None
    slots[200, 205, "E64", 1]["reason"] = "toy failure"
    plots = {}

    def capture(key, figure, data, **kwargs):
        figures.plt.close(figure)
        plots[key] = data

    figures._plot_pairs(SimpleNamespace(figure=capture), slots)
    rows = plots["h1_windows"]
    assert len(rows) == 28
    assert [r["reason"] for r in rows if r["error"] is None] == ["toy failure"]
    assert {r["error"] for r in plots["h1_measurements"]} == {2, 4}
    for bad in (records[1:], [*records, records[0]]):
        with pytest.raises(ValueError, match="slot"):
            figures._slots(bad)
    records[0]["case_id"] = records[1]["case_id"]
    with pytest.raises(ValueError, match="mismatch"):
        figures._slots(records)


def test_constants_and_observation_error(figures):
    a = SimpleNamespace(kind="constant", value=Fraction(8, 3))
    b = SimpleNamespace(kind="variable")
    node = SimpleNamespace(kind="operator", operator="/", children=[a, b])
    assert figures._constants(node, "/Ct") == [Fraction(8, 3)]
    with pytest.raises(ValueError, match="structure"):
        figures._constants(node, "/tC")
    points = [{"prediction": 4, "observed": 1}, {"prediction": -3, "observed": 1}]
    assert figures._rmse(points, "prediction") == sqrt(25 / 2)


def test_gap_checks_both_exclusion_witnesses(figures, monkeypatch):
    monkeypatch.setattr(figures, "_validated_tree", lambda tree: tree)
    monkeypatch.setattr(figures, "_constants", lambda tree, _: tree)

    def rational(num, den):
        return {"numerator_hex": hex(num), "denominator_hex": hex(den)}

    exclusions = [
        {"kind": "removable", "point": rational(1, 2), "limit": rational(0, 1)},
        {
            "kind": "nonremovable",
            "point": {"children": [rational(1, 10), {"kind": "pi"}]},
        },
    ]
    record = {
        "candidate": {"tree": list(map(Fraction, [8, 3, 7, 5, 2, 1]))},
        "proofs": {"full": {"domain": {"exclusions": exclusions}}},
    }
    _, pole, gap = figures._gap_coordinates(record)
    assert (pole, gap) == (pi / 10, 0.5)
    exclusions[0]["limit"] = rational(1, 1)
    with pytest.raises(ValueError, match="witnesses"):
        figures._gap_coordinates(record)


def test_pixel_comparison_is_independent_of_encoding(figures, tmp_path):
    raw = Image.new("RGB", (4, 3), "orange")
    raw.save(tmp_path / "word.png")
    raw.convert("RGBA").save(tmp_path / "chart.png")

    def compare():
        return figures.compare_images(
            tmp_path, {"image": "word.png"}, {"key": "h1_gap", "target": "chart.pdf"}
        )

    out = compare()
    assert out["SHA-256 Word"] != out["SHA-256 Export"]
    assert out["Pixelgleichheit (RGBA)"].startswith("Ja")
    assert out["Pixel Word"] == "4 × 3" and "Polstelle" in out["Prüffrage"]
    raw.putpixel((0, 0), (0, 0, 0))
    raw.save(tmp_path / "chart.png")
    assert "abweichende Pixel" in compare()["Pixelgleichheit (RGBA)"]
    raw.resize((3, 4)).save(tmp_path / "chart.png")
    assert "Auflösungen" in compare()["Pixelgleichheit (RGBA)"]
    assert (
        figures.compare_images(tmp_path, {}, {})["Pixelgleichheit (RGBA)"]
        == "Nicht prüfbar"
    )
