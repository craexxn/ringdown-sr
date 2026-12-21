"""Reproduce the manuscript's selected examples and their post-selection diagnostics."""

import copy
import math
import re
from fractions import Fraction

import matplotlib.pyplot as plt
import numpy as np
from check_window_pairing import extended_arrays
from window_assessment import plot_data
from window_comparison_grid import evaluation_times
from window_rank import BITS, _expression
from window_sources import SIGMA

from ringdown_sr import main_study_inputs as inputs
from ringdown_sr.main_study_assessment import curve_metrics
from ringdown_sr.signals import ringdown_signal
from ringdown_sr.structure import _validated_tree
from ringdown_sr.structure_algebra import Algebra
from ringdown_sr.symbolic import evaluate_tree

from .points import build_points
from .style import COLORS, LINES, MARKERS, WIDTH, fmt

_ALIAS = "signal_200_4ms-ar1-03"
_POLES = "signal_200_4ms-ar1-27"
_SPIKE = "signal_250_6ms-ar1-18"
_LATE = "signal_250_6ms-ar1-05"
_SOURCE = "002 und Ergänzung · reference · 200 Hz · AR(1) · E64/E4096"
_CODES = {"E64": "estimated_64s", "E4096": "estimated_4096s"}
_SELECTION = "Nachträglich größte Zunahme (3) und größte Abnahme (27) von L₂₅(E4096) − L₂₅(E64) unter den vollständigen Paaren dieser Gruppe."
_WINDOW = "Fenstervergleich · 250 Hz · AR(1) · K · Block 5"
_LATE_RULE = "Nachträglich größte absolute Abweichung an den 1.024 späten Prüfzeiten unter allen verfügbaren 50-ms-Formeln."
_GRID_RULE = "Punktwerte und Formeln im digitalen Nachweis. Zusatzpunkte der Kurven dienen allein der Darstellung."


# Only used as manuscript audit targets. A negative time offset denotes "before".
_EXPECTED = {
    "frequency": "8389,86",
    "alias": "197,86",
    "alias_training": "16,70",
    "alias_main": "17,62",
    "poles_E64": "12",
    "poles_E4096": "1",
    "near_E4096": "9,47895",
    "near_E64": "9,52497",
    "main_index": "391",
    "main_offset": "−1,562 × 10⁻⁸",
    "main_prediction": "−26,88666",
    "main_truth": "0,07645",
    "main_share": "99,96",
    "main_pole": "9,52497",
    "peak_ns": "15,62",
    "stop": "24,90",
    "included": "1020",
    "truncated": "413,64",
    "support_index": "916",
    "support_offset": "−1,133 × 10⁻⁷",
    "support_prediction": "−3,70086",
    "support_truth": "−0,00366",
    "support_share": "93,83",
    "support_pole": "22,26786",
    "matched_offset": "4,385 × 10⁻⁶",
    "matched_share": "0,07",
    "late_short": "14,15",
    "late_long": "12,60",
    "late_full": "75,04",
    "late_pole": "41,03369",
    "late_offset": "3,483 × 10⁻⁷",
    "late_value": "5,82345",
    "late_truth": "−0,00006",
    "late_late_share": "99,84",
    "late_share": "97,03",
    "late_training_max": "0,10996",
    "spike_training": "0,08876",
    "spike_main": "9,7452 × 10¹⁰",
}


def _metric(
    book,
    key,
    value,
    label,
    page,
    unit,
    rule,
    source,
    *,
    digits=5,
    evidence="digital/point_index.csv",
):
    book.metric(
        "example." + key,
        value,
        label=label,
        page=page,
        unit=unit,
        rule=rule,
        source=source,
        digits=digits,
        evidence=evidence,
        expected=_EXPECTED.get(key, ""),
    )


def _check_examples(reports):
    pairs = {}
    for d in reports["matrix"]["records"]:
        cid = d["matrix_case_id"]
        arm = d["matrix_condition"]
        if (
            cid.startswith("signal_200_4ms-ar1-")
            and d["matrix_level"] == "reference"
            and arm in _CODES.values()
        ):
            pairs.setdefault(cid, {})[arm] = d["primary"]["value"]
    contrasts = {
        k: v["estimated_4096s"] - v["estimated_64s"]
        for k, v in pairs.items()
        if set(v) == set(_CODES.values()) and None not in v.values()
    }
    if (
        not contrasts
        or max(contrasts, key=contrasts.get) != _ALIAS
        or min(contrasts, key=contrasts.get) != _POLES
    ):
        raise ValueError("Selected examples no longer match their stated extrema.")


def _grid(rows, role):
    r = [x for x in rows if x["grid"] == role]
    return {
        k: np.asarray([x[k] for x in r], dtype=float)
        for k in ("time_s", "prediction", "truth", "observed")
    }


def _share(g, i):
    errors = g["prediction"] - g["truth"]
    return float(100 * (errors[i] / math.hypot(*errors)) ** 2)


def _axis(ax, title, unit="Zeit [ms]"):
    ax.set_title(title, loc="left", fontsize=9, fontweight="bold")
    ax.set_xlabel(unit)
    ax.set_ylabel("Signal [1]")
    ax.grid(axis="y", color="#dddddd", linewidth=0.6)
    ax.margins(x=0.015)


def _draw(
    ax,
    table,
    panel,
    label,
    times,
    y,
    *,
    origin="Zeichenpunkte",
    reference=0.0,
    scale=1000.0,
    **style,
):
    x = (times - reference) * scale
    ax.plot(x, y, label=label, **style)
    table.extend(
        {
            "panel": panel,
            "label": label,
            "origin": origin,
            "time_s": float(t),
            "x": float(xv),
            "x_unit": {1000: "ms", 1e6: "µs", 1e9: "ns"}[scale],
            "x_reference_s": reference,
            "value": float(v),
        }
        for t, xv, v in zip(times, x, y, strict=True)
    )


def _curve(name):
    return {"linestyle": LINES[name], "color": COLORS[name]}


def _alias(tree):
    """Replace the sole inner cosine frequency in a copy used for display only."""
    other = copy.deepcopy(tree)

    def visit(node):
        if node.get("operator") == "cos":
            yield node
        for child in node.get("children", ()):
            yield from visit(child)

    (cos,) = visit(other)
    (linear,) = cos["children"]
    if linear["operator"] != "*" or linear["children"][0]["kind"] != "variable":
        raise ValueError("Expected a time-linear cosine phase.")
    coefficient = linear["children"][1]
    omega = float.fromhex(coefficient["value_hex"])
    f = abs(omega) / math.tau
    alias = f - 2 * inputs.SAMPLE_RATE
    if not 0 < alias < inputs.SAMPLE_RATE / 2:
        raise ValueError("Changed alias band.")
    coefficient["value_hex"] = math.copysign(math.tau * alias, omega).hex()
    return f, alias, other


def _alias_figure(book, example):
    d, rows = example["E4096"]
    f, alias, tree = _alias(d["original_candidate"]["tree"])
    src = _SOURCE + " · Block 3"
    for name, value, label, rule in (
        (
            "frequency",
            f,
            "Innerer Kosinus",
            "Betrag des Koeffizienten von t im Kosinus geteilt durch 2π.",
        ),
        (
            "alias",
            alias,
            "Aliasfrequenz",
            "Frequenz des inneren Kosinus minus zweimal die Abtastrate.",
        ),
    ):
        _metric(book, name, value, label, (40, 57), "Hz", rule, src, digits=2)
    fig, axes = plt.subplots(
        3, 1, figsize=(WIDTH, 6.7), layout="constrained", height_ratios=[1, 1, 1.3]
    )
    data = []
    for ax, code in zip(axes[:2], _CODES, strict=True):
        _record, points = example[code]
        train = _grid(points, "training")
        main = _grid(points, "main")
        name = code + " · 0–25 ms"
        _axis(ax, name)
        _draw(
            ax,
            data,
            name,
            "Reinsignal",
            main["time_s"],
            main["truth"],
            color="black",
            origin="main",
        )
        if code == "E64":
            _draw(
                ax,
                data,
                name,
                code,
                main["time_s"],
                main["prediction"],
                origin="main",
                **_curve(code),
            )
            _draw(
                ax,
                data,
                name,
                "Messung",
                train["time_s"],
                train["observed"],
                origin="training",
                color="#595959",
                marker="x",
                ms=3,
                linestyle="",
            )
        else:
            _draw(
                ax,
                data,
                name,
                code + " · Hauptraster",
                main["time_s"],
                main["prediction"],
                origin="main",
                ms=2,
                marker=".",
                linestyle="",
                color=COLORS[code],
            )
        ax.legend(ncol=3, loc="upper right", frameon=False)
    ax = axes[2]
    panel = "E4096 · Ausschnitt bis 1,25 ms"
    _axis(ax, panel)
    t = np.linspace(0, 0.00125, 1025)
    _draw(
        ax,
        data,
        panel,
        "Reinsignal",
        t,
        ringdown_signal(t, **inputs.SIGNALS["signal_200_4ms"]),
        color="black",
    )
    _draw(
        ax,
        data,
        panel,
        "E4096",
        t,
        evaluate_tree(d["original_candidate"]["tree"], t),
        color=COLORS["E4096"],
        linewidth=1.1,
    )
    _draw(ax, data, panel, "Aliasvergleich", t, evaluate_tree(tree, t), **_curve("K"))
    train = _grid(rows, "training")
    sel = train["time_s"] <= t[-1]
    _draw(
        ax,
        data,
        panel,
        "E4096 nativ",
        train["time_s"][sel],
        train["prediction"][sel],
        origin="training",
        marker="o",
        mfc="white",
        ms=4,
        color=COLORS["E4096"],
        linestyle="",
    )
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.35), frameon=False)
    for role in ("training", "main"):
        grid = _grid(rows, role)
        y = evaluate_tree(tree, grid["time_s"])
        loss = curve_metrics(y, grid["truth"], 1.0)["relative_l2"]
        _metric(
            book,
            "alias_" + role,
            loss * 100,
            "Aliasvergleich · " + role,
            57,
            "%",
            "Nachträglich nur den Kosinuskoeffizienten ersetzt. 100 × relativer L₂-Fehler der Vergleichskurve.",
            src,
            digits=2,
            evidence="digital/plot_example_alias.csv",
        )
        data.extend(
            {
                "panel": "Diagnose",
                "label": "Aliasvergleich",
                "origin": role,
                "time_s": float(ti),
                "x": float(ti * 1000),
                "x_unit": "ms",
                "x_reference_s": 0.0,
                "value": float(yi),
            }
            for ti, yi in zip(grid["time_s"], y, strict=True)
        )
    book.figure(
        "example_alias",
        fig,
        data,
        title="200 Hz · AR(1) · Block 3 am Referenzpegel",
        source=src,
        rule=_SELECTION
        + " Die Aliasvariante ist ein nachträglicher Vergleich. "
        + _GRID_RULE,
        page=57,
        number=8,
    )


def _witness(quotient, root, kind):
    """Bind the IVT and nonzero numerator to the same narrow interval."""
    top, bottom = quotient["children"]
    algebra = Algebra()

    def expr(node):
        return _expression(_validated_tree(node), algebra, [])

    lo, hi = (Fraction.from_float(root + offset) for offset in (-1e-14, 1e-14))
    den = expr(bottom)
    algebra.interval(den, BITS, time=(lo, hi))
    a = algebra.interval(den, BITS, time=(lo, lo))
    b = algebra.interval(den, BITS, time=(hi, hi))
    c = algebra.interval(expr(top), BITS, time=(lo, hi))
    if not (a[1] < 0 < b[0] or b[1] < 0 < a[0]) or c[0] <= 0 <= c[1]:
        raise ValueError("Unproven pole in selected example.")
    return {
        "method": kind,
        "time_s": root,
        "left_s": float(lo),
        "right_s": float(hi),
        "den_left_sign": 1 if a[0] > 0 else -1,
        "den_right_sign": 1 if b[0] > 0 else -1,
        "numerator_sign": 1 if c[0] > 0 else -1,
        "precision_bits": BITS,
    }


def _poles(tree, kind):
    """Solve the registered example denominators analytically, then enclose each root."""
    quotient = tree["children"][0 if kind == "50" else 1]
    if quotient["operator"] != "/":
        raise ValueError("Expected the selected quotient.")
    a, b = quotient["children"][1]["children"]

    def k(node):
        return float.fromhex(node["value_hex"])

    if kind == "E64":
        w = abs(k(b["children"][0]["children"][1]))
        if not abs(k(a)) < 1 or not w > 0:
            raise ValueError("Degenerate cosine denominator.")
        alpha = math.acos(-k(a))
        roots = sorted(
            t
            for j in range(math.ceil(0.025 * w / math.tau) + 1)
            for sign in (-1, 1)
            if 0 < (t := (j * math.tau + sign * alpha) / w) < 0.025
        )
    elif kind == "E4096":
        roots = [k(a)]
    elif kind == "50":
        roots = [math.log(k(b)) / k(a["children"][0]["children"][1])]
    else:
        raise ValueError("Unsupported pole.")
    return [_witness(quotient, r, kind) for r in roots]


def _near(ax, table, panel, tree, code, pole, span, *, scale=1e9, absolute=False):
    """Draw two disjoint open branches, omitting the root and a small display margin."""
    ref = 0.0 if absolute else pole
    ax.axvline((pole - ref) * scale, ls=":", color=COLORS[code], linewidth=1.1)
    for i, branch in enumerate(
        (np.linspace(-1, -0.001, 600), np.linspace(0.001, 1, 600))
    ):
        ts = pole + span * branch
        _draw(
            ax,
            table,
            panel,
            code,
            ts,
            evaluate_tree(tree, ts),
            reference=ref,
            scale=scale,
            origin="links" if i == 0 else "rechts",
            **_curve(code),
        )


def _scatter(ax, data, code, g, panel):
    _draw(
        ax,
        data,
        panel,
        code,
        g["time_s"],
        g["prediction"],
        origin="full" if code == "50" else "main",
        color=COLORS[code],
        marker=MARKERS[code],
        linestyle="",
        ms=2.2,
        alpha=0.8,
    )


def _poles_figure(book, example, proofs):
    src = _SOURCE + " · Block 27"
    fig = plt.figure(figsize=(WIDTH, 7.1), layout="constrained")
    layout = fig.add_gridspec(3, 2)
    top, mid, left, right = [
        fig.add_subplot(x)
        for x in (layout[0, :], layout[1, :], layout[2, 0], layout[2, 1])
    ]
    data = []
    roots = {}
    _axis(top, "Hauptraster · 0–25 ms")
    _axis(mid, "Ausschnitt · Polstellen von E4096 und E64")
    for code, (d, rows) in example.items():
        certs = _poles(d["original_candidate"]["tree"], code)
        proofs.extend(certs)
        roots[code] = [c["time_s"] for c in certs]
        g = _grid(rows, "main")
        _scatter(top, data, code, g, "Übersicht")
        _metric(
            book,
            "poles_" + code,
            len(certs),
            "Einfache Polstellen · " + code,
            58,
            "Stellen",
            "Alle Lösungen von cos(ωt) = −c bei |c| < 1 bzw. t = c im 25-ms-Fenster. Zähler und Nennerableitung ungleich null.",
            src,
            evidence="digital/example_roots.csv",
        )
    _draw(
        top,
        data,
        "Übersicht",
        "Reinsignal",
        g["time_s"],
        g["truth"],
        origin="main",
        color="black",
    )
    top.legend(ncol=3, frameon=False)
    (other,) = roots["E4096"]
    nearest = min(roots["E64"], key=lambda x: abs(x - other))
    for code, pole in (("E4096", other), ("E64", nearest)):
        _metric(
            book,
            "near_" + code,
            pole * 1000,
            "Polstelle im Ausschnitt · " + code,
            58,
            "ms",
            "E4096 mit der nächstgelegenen Polstelle von E64.",
            src,
            evidence="digital/example_roots.csv",
        )
        _near(
            mid,
            data,
            "Polstellen",
            example[code][0]["original_candidate"]["tree"],
            code,
            pole,
            1.5e-4,
            absolute=True,
            scale=1000,
        )
    t = np.linspace(0.0094, 0.0096, 300)
    _draw(
        mid,
        data,
        "Polstellen",
        "Reinsignal",
        t,
        ringdown_signal(t, **inputs.SIGNALS["signal_200_4ms"]),
        color="black",
    )
    mid.set(xlim=(9.4, 9.6), ylim=(-0.85, 0.85))
    tree = example["E64"][0]["original_candidate"]["tree"]
    for role, ax, title, span in (
        ("main", left, "Hauptraster", 80),
        ("support", right, "Zweites Raster", 500),
    ):
        g = _grid(example["E64"][1], role)
        i = int(np.argmax(abs(g["prediction"] - g["truth"])))
        at = g["time_s"][i]
        pole = min(roots["E64"], key=lambda p: abs(p - at))
        _axis(ax, title + " · E64", "Abstand zum Pol [ns]")
        _near(ax, data, title, tree, "E64", pole, span * 1e-9)
        _draw(
            ax,
            data,
            title,
            "Extremwert",
            g["time_s"][i : i + 1],
            g["prediction"][i : i + 1],
            reference=pole,
            scale=1e9,
            origin=role,
            marker="o",
            ms=5,
            color="black",
            linestyle="",
        )
        bound = abs(g["prediction"][i]) * 1.28
        ax.set(xlim=(-span, span), ylim=(-bound, bound))
        ax.annotate(
            fmt(g["prediction"][i], 2),
            xy=((at - pole) * 1e9, g["prediction"][i]),
            xytext=(-5, 4),
            textcoords="offset points",
            ha="right",
            fontsize=8,
        )
        rule = f"E64 · {role}. Größter Betrag des Fehlers, Index ab 1. Anteil an Σ(ŷ − h)² dieses Rasters."
        for label, key, value, unit, prec in (
            ("Position", "index", i + 1, "Punkt", 0),
            ("Zeitdifferenz zum Pol", "offset", float(at - pole), "s", 3),
            ("Vorhersage", "prediction", g["prediction"][i], "1", 5),
            ("Reinsignal", "truth", g["truth"][i], "1", 5),
            ("Anteil", "share", _share(g, i), "%", 2),
            ("Polstelle", "pole", pole * 1000, "ms", 5),
        ):
            _metric(
                book,
                role + "_" + key,
                value,
                "E64 · " + title + " · " + label,
                (
                    (41, 59)
                    if key == "share"
                    else 41
                    if key in ("truth", "prediction")
                    else (58, 59)
                    if key == "pole"
                    else 59
                )
                if role == "main"
                else 59,
                unit,
                rule,
                src,
                digits=prec,
            )
        if role == "main":
            _metric(
                book,
                "peak_ns",
                abs(at - pole) * 1e9,
                "Abstand des größten Fehlers zum Pol",
                41,
                "ns",
                rule,
                src,
                digits=2,
            )
            stop = _grid(example["E64"][1], "training")["time_s"][-1]
            mask = g["time_s"] <= stop
            err = curve_metrics(g["prediction"][mask], g["truth"][mask], 1.0)[
                "relative_l2"
            ]
            for key, v, label, u in (
                ("stop", stop * 1000, "Letzte Messzeit", "ms"),
                ("included", int(mask.sum()), "Enthaltene Prüfzeiten", "Punkte"),
                ("truncated", err * 100, "E64 · Beschränktes Hauptraster", "%"),
            ):
                _metric(
                    book,
                    key,
                    v,
                    label,
                    59,
                    u,
                    "Hauptraster bis einschließlich letzter Messzeit. L₂ in Prozent auf dieser Teilmenge.",
                    src,
                    digits=2,
                )
        else:
            j = int(np.argmin(abs(g["time_s"] - nearest)))
            rule = "E64 · Punkt des zweiten Rasters mit kleinstem Abstand zum im Hauptraster auffälligen Pol."
            _metric(
                book,
                "matched_offset",
                g["time_s"][j] - nearest,
                "Zeitdifferenz zum selben Pol",
                59,
                "s",
                rule,
                src,
                digits=3,
            )
            _metric(
                book,
                "matched_share",
                _share(g, j),
                "Anteil am quadratischen Fehler des zweiten Rasters",
                59,
                "%",
                rule,
                src,
                digits=2,
            )
    book.figure(
        "example_poles",
        fig,
        data,
        title="Block 27 · Polstellen und Einzelabweichungen",
        source=src,
        rule=_SELECTION
        + " Oben alle Hauptprüfwerte. Darunter begrenzte Ausschnitte mit punktierten Polstellen und markierten größten Abweichungen. "
        + _GRID_RULE,
        page=58,
        number=9,
    )


def _window_figure(book, reports, common, proofs):
    record = max(
        reports["window"]["records"],
        key=lambda d: d["long"]["errors"]["extra"]["max_over_amplitude"] or -1,
    )
    if record["case_id"] != _LATE:
        raise ValueError("Selected window example no longer matches the late maximum.")
    spec = next(s for s in inputs.case_specs() if s["id"] == _LATE)
    arrays = inputs.common_for_case(common, spec)
    arrays.update(extended_arrays(spec, SIGMA[spec["signal_id"]]))
    arrays["full_time_s"] = evaluation_times(arrays["main_time_s"])
    case = {k: record[k] for k in ("case_id", "signal", "noise")}
    points = plot_data({**case, "arrays": arrays}, record)
    short, long = points["short"], points["long"]
    tree = record["long"]["candidate"]["tree"]
    (certificate,) = _poles(tree, "50")
    proofs.append(certificate)
    pole = certificate["time_s"]
    late = long["extra"]
    at = int(np.argmin(abs(late["time_s"] - pole)))
    if at != int(np.argmax(abs(late["prediction"] - late["truth"]))):
        raise ValueError("Peak and nearest late sample differ.")
    full = {
        k: np.concatenate([long["main"][k], late[k]])
        for k in ("time_s", "prediction", "truth")
    }
    role = "full"
    if (
        curve_metrics(full["prediction"], full["truth"], 1.0)
        != record["long"]["errors"][role]
    ):
        raise ValueError("Wrong 50 ms grid for the example.")
    for key, label, value, unit, digits in (
        (
            "short",
            "L₂₅ · 25 ms",
            100 * record["short"]["errors"]["main"]["relative_l2"],
            "%",
            2,
        ),
        (
            "long",
            "L₂₅ · 50 ms",
            100 * record["long"]["errors"]["main"]["relative_l2"],
            "%",
            2,
        ),
        ("full", "L₅₀", 100 * record["long"]["errors"]["full"]["relative_l2"], "%", 2),
        ("pole", "Einfache Polstelle", pole * 1000, "ms", 5),
        ("offset", "Zeitabstand vom Pol", late["time_s"][at] - pole, "s", 3),
        ("value", "Vorhersage", late["prediction"][at], "1", 5),
        ("truth", "Reinsignal", late["truth"][at], "1", 5),
        ("late_share", "Anteil · späte Hälfte", _share(late, at), "%", 2),
        (
            "share",
            "Anteil · gesamtes Fenster",
            _share(full, len(long["main"]["time_s"]) + at),
            "%",
            2,
        ),
        (
            "training_max",
            "Größter absoluter Fehler · späte Messungen",
            float(
                max(
                    abs(
                        long["training"]["prediction"][103:]
                        - long["training"]["truth"][103:]
                    )
                )
            ),
            "1",
            5,
        ),
    ):
        _metric(
            book,
            "late_" + key,
            value,
            label,
            63,
            unit,
            _LATE_RULE
            + " Pol bei ln(c)/a für exp(at) = c. Anteile am jeweiligen Σ(ŷ − h)² für den nächsten Prüfpunkt.",
            _WINDOW,
            digits=digits,
            evidence="digital/plot_example_extension.csv",
        )
    fig = plt.figure(figsize=(WIDTH, 7.0), layout="constrained")
    layout = fig.add_gridspec(3, 2)
    ax, overview, left, right = [
        fig.add_subplot(k)
        for k in (layout[0, :], layout[1, :], layout[2, 0], layout[2, 1])
    ]
    data = []
    _axis(ax, "Gemeinsamer Bewertungszeitraum · K")
    _draw(
        ax,
        data,
        "Früh",
        "Reinsignal",
        short["main"]["time_s"],
        short["main"]["truth"],
        origin="main",
        color="black",
    )
    for code, arm in [("25", short), ("50", long)]:
        _draw(
            ax,
            data,
            "Früh",
            code + " ms",
            arm["main"]["time_s"],
            arm["main"]["prediction"],
            origin="main",
            marker=MARKERS[code],
            ms=2.8,
            markevery=48,
            **_curve(code),
        )
    _draw(
        ax,
        data,
        "Früh",
        "Messung",
        short["training"]["time_s"],
        short["training"]["observed"],
        origin="training",
        marker="x",
        ms=3,
        color="#555555",
        linestyle="",
    )
    ax.legend(ncol=4, frameon=False)
    _axis(overview, "Alle 2.048 Prüfzeiten · 50 ms")
    _draw(
        overview,
        data,
        "Gesamt",
        "Reinsignal",
        full["time_s"],
        full["truth"],
        origin="full",
        color="black",
    )
    _scatter(overview, data, "50", full, "Gesamt")
    overview.axvline(pole * 1000, ls=":", color=COLORS["50"])
    _axis(left, "Ausschnitt am Pol · 50 ms")
    _near(
        left, data, "Ausschnitt", tree, "50", pole, 1.3e-4, absolute=True, scale=1000.0
    )
    for g, k, marker in [(late, "extra", "."), (long["training"], "training", "x")]:
        mask = abs(g["time_s"] - pole) <= 1.3e-4
        field = "prediction" if k == "extra" else "observed"
        _draw(
            left,
            data,
            "Ausschnitt",
            "Prüfwert" if k == "extra" else "Messung",
            g["time_s"][mask],
            g[field][mask],
            origin=k,
            marker=marker,
            color="black",
            linestyle="",
            ms=5,
        )
    left.set_ylim(-0.19, 0.19)
    handles, labels = left.get_legend_handles_labels()
    left.legend(
        handles[-2:],
        labels[-2:],
        ncol=1,
        frameon=False,
        loc="upper left",
        columnspacing=0.5,
        handletextpad=0.1,
    )
    _axis(right, "Nächster Prüfwert · 50 ms", "Abstand zum Pol [µs]")
    _near(right, data, "Detail", tree, "50", pole, 2e-6, scale=1e6)
    _draw(
        right,
        data,
        "Detail",
        "Prüfwert",
        late["time_s"][at : at + 1],
        late["prediction"][at : at + 1],
        origin="extra",
        reference=pole,
        scale=1e6,
        marker="o",
        ms=4,
        color="black",
        linestyle="",
    )
    right.set_ylim(-8, 8)
    right.annotate(
        fmt(late["prediction"][at]),
        xy=((late["time_s"][at] - pole) * 1e6, late["prediction"][at]),
        xytext=(5, 0),
        textcoords="offset points",
        va="center",
        fontsize=8,
    )
    book.figure(
        "example_extension",
        fig,
        data,
        title="250 Hz · AR(1) · Block 5 im Fenstervergleich",
        source=_WINDOW,
        rule=_LATE_RULE
        + " Punktierte Linie am Pol. Untere Ausschnitte sind in beiden Achsen begrenzt. "
        + _GRID_RULE,
        page=63,
        number=11,
    )


def _spike(book, example):
    d, rows = example
    src = "002 · 250 Hz · σ = 0,05 · AR(1) · Block 18 · E4096"
    for role in ("training", "main", "support"):
        _metric(
            book,
            "spike_" + role,
            d["errors"][role]["relative_l2"],
            "Block 18 · " + role,
            42 if role != "support" else None,
            "1",
            "Relativer L₂-Fehler der vollständigen Formel auf dem bezeichneten Raster.",
            src,
            digits=4 if role == "main" else 5,
        )
    fig, axes = plt.subplots(2, 1, figsize=(WIDTH, 4.6), layout="constrained")
    data = []
    for ax, role, panel in zip(
        axes,
        ("main", "training"),
        ("Hauptraster · alle Prüfwerte", "Alle Messzeitpunkte · eigene Werteskala"),
        strict=True,
    ):
        _axis(ax, panel)
        g = _grid(rows, role)
        _draw(
            ax,
            data,
            panel,
            "Reinsignal",
            g["time_s"],
            g["truth"],
            origin=role,
            color="black",
        )
        _draw(
            ax,
            data,
            panel,
            "E4096",
            g["time_s"],
            g["prediction"],
            origin=role,
            linestyle="",
            marker=".",
            ms=4,
            color=COLORS["E4096"],
        )
        ax.legend(ncol=2, loc="upper center", frameon=False)
    book.figure(
        "example_spike",
        fig,
        data,
        title="Extremwert zwischen Messpunkten bei 250 Hz",
        source=src,
        rule="Nachträglicher Vorschlag. Größter Hauptfehler bei E4096 unter AR(1) in 002 für 250 Hz. Vorhersagen nur an den jeweiligen Rasterpunkten.",
    )


def build(book, reports):
    _check_examples(reports)
    spike = (_SPIKE, "original", "estimated_4096s")
    keys = {
        (cid, "reference", arm) for cid in (_ALIAS, _POLES) for arm in _CODES.values()
    }
    cases, common = build_points(book, reports, keys | {spike})
    examples = {
        cid: {code: cases[cid, "reference", arm] for code, arm in _CODES.items()}
        for cid in (_ALIAS, _POLES)
    }
    rows = []
    for group in examples.values():
        for code, (d, _) in group.items():
            rows.append(
                {
                    "id": f"{d['source_identity']['block']}.{code}",
                    **{
                        k: 100 * d["errors"][k]["relative_l2"]
                        for k in ("training", "main", "support")
                    },
                }
            )
    book.table(
        "example_grids",
        "Relative L₂-Fehler bei 200 Hz unter AR(1)-Rauschen",
        rows,
        page=56,
        number=18,
        source=_SOURCE,
        rule=_SELECTION
        + " Je Raster 100 × Norm der Abweichung geteilt durch Norm des Reinsignals.",
        unit="%",
        digits=2,
        labels={
            "id": "Block · Methode",
            "training": "Messzeiten [%]",
            "main": "Hauptraster [%]",
            "support": "Zweites Raster [%]",
        },
        evidence="digital/point_index.csv",
    )
    for metric in book.metrics.values():
        if metric["table"] == "example_grids":
            pages = metric["page"]
            if metric["column"] == "main":
                pages.append(40)
            if metric["column"] == "training" and metric["row"] in (
                "3.E4096",
                "27.E64",
            ):
                pages.append(41)
            if metric["row"] == "3.E4096" and metric["column"] != "support":
                pages.append(57)
            if metric["row"] == "27.E64" and metric["column"] != "training":
                pages.append(59)
            pages.sort()
    if book.pdf_pages:
        _audit_table(book)
    _alias_figure(book, examples[_ALIAS])
    proofs = []
    _poles_figure(book, examples[_POLES], proofs)
    _window_figure(book, reports, common, proofs)
    book.data(
        "example_roots",
        proofs,
        "Nachprüfungen der Originalbäume. E64 und E4096 in Block 27, K bei 50 ms in Block 5. "
        "Polstelle in Sekunden. Zeitintervall ±10⁻¹⁴ s zur Prüfung der Nennervorzeichen und des "
        "Zählerbereichs durch gerichtete MPFR-Intervalle. Einfache Nullstellen bei cos(ωt) = −c "
        "mit |c| < 1, linearem Nenner oder exp(at) = c mit a ≠ 0, c > 0. Die übrigen Terme "
        "sind dort endlich, der äußere Exponentialfaktor von K ist positiv.",
    )
    _spike(book, cases[spike])
    _constants(book, examples, reports)


def _audit_table(book):
    """Match the four rows by block and arm independently of line order."""
    rows = re.findall(
        r"^\s*(\d+)\s+(E\d+)\s+(\d+,\d+)\s*%\s+(\d+,\d+)\s*%\s+(\d+,\d+)\s*%\s*$",
        book.pdf_pages[56],
        re.MULTILINE,
    )
    if len(rows) != 4 or {b + "." + code for b, code, *_ in rows} != {
        r["id"] for r in book.tables["example_grids"]
    }:
        book.issue(
            "example_grids",
            "Fallzuordnung der vier Zeilen in Tab. 18 unvollständig.",
            page=56,
        )
        return
    for block, code, *values in rows:
        for column, token in zip(("training", "main", "support"), values, strict=True):
            book.cell(f"example_grids.{block}.{code}.{column}", token, 56)


def _constants(book, examples, reports):
    """Compare coefficients in manuscript order, including elementary sign rewrites."""

    def constants(node):
        if node["kind"] == "constant":
            yield float.fromhex(node["value_hex"])
        for child in node.get("children", ()):
            yield from constants(child)

    long = next(r for r in reports["window"]["records"] if r["case_id"] == _LATE)

    def candidate(cid, code):
        return examples[cid][code][0]["original_candidate"]

    for cid, code, selected, page, items in (
        (
            _ALIAS,
            "E4096",
            candidate(_ALIAS, "E4096"),
            57,
            (
                (0, 1, "−78,57648"),
                (1, -1, "52715,07373"),
                (2, 1, "0,76987"),
                (3, 1, "0,02684"),
                (4, 1, "−309,86662"),
            ),
        ),
        (
            _POLES,
            "E64",
            candidate(_POLES, "E64"),
            58,
            (
                (0, 1, "1261,27148"),
                (1, 1, "−222,15478"),
                (2, 1, "0,02508"),
                (3, 1, "0,000622304"),
                (5, 1, "1479,22219"),
                (4, -1, "0,0475973"),
            ),
        ),
        (
            _POLES,
            "E4096",
            candidate(_POLES, "E4096"),
            58,
            ((-2, 1, "0,00000472944"), (-1, 1, "0,00947895")),
        ),
        (
            _LATE,
            "K50",
            long["long"]["candidate"],
            63,
            (
                (0, -1, "270,29143"),
                (1, 1, "−6,00046"),
                (4, 1, "−278,33246"),
                (2, 1, "−72,36639"),
                (3, 1, "0,05133102"),
            ),
        ),
    ):
        vals = list(constants(selected["tree"]))
        for index, sign, printed in items:
            position = index % len(vals) + 1
            book.metric(
                f"example.constant.{cid}.{code}.{position}",
                sign * vals[index],
                label=f"{cid} · {code} · Konstante {position} in Baumreihenfolge",
                page=page,
                source=cid + " · " + code + " · tree.value_hex",
                rule=f"Konstante {position} in Tiefensuche von links, mit Faktor {sign} für die Schreibweise im Manuskript. t in Sekunden.",
                digits=len(printed.split(",")[1]),
                expected=printed,
                evidence="digital/point_index.csv"
                if code != "K50"
                else "digital/original/window/" + cid + "/50ms.formula.txt",
            )
