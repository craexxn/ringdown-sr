"""Shared publication settings. Numeric exports never use these display strings."""

import math
from numbers import Integral, Real

import matplotlib as mpl

COLORS = {
    "O": "#343a40",
    "K": "#075681",
    "E64": "#a33713",
    "E512": "#027465",
    "E4096": "#60318c",
    "25": "#16516e",
    "50": "#a33713",
    "OLS": "#575857",
    "GLS": "#00664c",
}
MARKERS = dict(zip(COLORS, ("o", "s", "^", "v", "D", "o", "^", "x", "P"), strict=True))
LINES = dict(
    zip(COLORS, ("-", "--", "-.", ":", "--", "-", "--", ":", "-."), strict=True)
)
WIDTH = 6.05
DPI = 320
DASH = "–"


def configure():
    mpl.use("Agg")
    mpl.rcParams.update(
        {
            "figure.figsize": [WIDTH, 3.8],
            "font.size": 9,
            "axes.labelsize": 9,
            "axes.titlesize": 10,
            "xtick.labelsize": 8,
            "ytick.labelsize": 8,
            "legend.fontsize": 8,
            "font.family": "DejaVu Sans",
            "pdf.fonttype": 42,
            "lines.linewidth": 1.4,
            "axes.spines.right": False,
            "axes.spines.top": False,
            "axes.grid": False,
            "axes.axisbelow": True,
            "savefig.facecolor": "white",
            "axes.unicode_minus": True,
        }
    )


def fmt(value, digits=5):
    if value is None:
        return DASH
    if isinstance(value, bool):
        return "ja" if value else "nein"
    if isinstance(value, Integral):
        return str(value).replace("-", "−")
    if not isinstance(value, Real):
        return str(value)
    if not math.isfinite(value):
        raise ValueError("Non-finite display value")
    if value == 0:
        value = 0.0
    s = f"{value:.{digits}f}"
    if value and (float(s) == 0 or abs(value) >= 1e6):
        base, exponent = f"{value:.{max(digits, 2)}e}".split("e")
        s = (
            base
            + " × 10"
            + str(int(exponent)).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
        )
    return s.replace(".", ",").replace("-", "−")


DOMAIN_COLORS = ("#163d58", "#b9722f", "#cad6da", "white")
