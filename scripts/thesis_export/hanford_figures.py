"""Descriptive H1 figure checks from the locked records and their ordered syntax."""

import csv
import math
from fractions import Fraction
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from verify_window_metrics import Comparisons

from ringdown_sr.structure import _validated_tree

from .book import digest
from .style import COLORS

SOURCE = "H1 Manjaro 001 · final/results.json, records nach case_id. Originale je Fall unter digital/original/h1/<case_id>/curve.csv und curve.formula.txt."
UNIT = "10⁻²⁰ Strain"
BLUE = COLORS["25"]
RED = COLORS["E64"]
GREY = "#597281"


def _slots(records):
    slots = {(r["frequency_hz"], r["n"], r["arm"], r["block"]): r for r in records}
    expected = {
        (f, n, a, b)
        for f in (200, 250)
        for n in (103, 205)
        for a in ("O", "E64")
        for b in range(1, 8)
    }
    if len(slots) != len(records) or slots.keys() != expected:
        raise ValueError("Missing or repeated H1 slot")
    for (f, n, a, b), r in slots.items():
        if r["case_id"] != f"h1-{b:02d}-f{f}-n{n}-{a}":
            raise ValueError("H1 case mismatch")
    return slots


def _identity(r):
    cid = r["case_id"]
    return {
        "case_id": cid,
        "use_id": "h1." + cid,
        "package_id": "h1." + cid,
        "source": f"digital/original/h1/{cid}/curve.csv",
        "hz": r["frequency_hz"],
        "method": r["arm"],
        "n": r["n"],
        "block": r["block"],
    }


def _plot_pairs(book, slots):
    fig, axes = plt.subplots(
        2, 2, sharex="col", figsize=(6.1, 4.1), layout="constrained"
    )
    other, pair = plt.subplots(
        1, 2, sharey=True, figsize=(6.1, 3.05), layout="constrained"
    )
    panel_rows = []
    window_rows = []
    blocks = range(1, 8)
    for i, f in enumerate((200, 250)):
        for j, title in enumerate(("Ungewichtet", "Kovarianzgewichtet")):
            ax = axes[i, j]
            if j == 0:
                ax.set_xscale("log")
                ticks = [0.5, 1, 3, 10, 30, 100, 300, 1000]
                ax.set_xticks(ticks, [str(v).replace(".", ",") for v in ticks])
                ax.set_ylabel(f"{f} Hz · Block")
            if i == 0:
                ax.set_title(title)
            ax.set_yticks(list(blocks))
            ax.invert_yaxis()
            ax.grid(axis="x", color="#dee4e9")
            ax.axvline(1, ls="--", color=GREY, lw=1)
            for block in blocks:
                vals = []
                for arm in ("O", "E64"):
                    r = slots[f, 103, arm, block]
                    val = (
                        r["weighted_relative_l2"]
                        if j
                        else r["errors"]["training"]["relative_l2"]
                    )
                    panel_rows.append(
                        {
                            **_identity(r),
                            "panel": f"{f} Hz · {title}",
                            "grid": "training",
                            "error": val,
                            "reference": 1,
                        }
                    )
                    vals.append(val)
                ax.plot(vals, [block] * 2, color=GREY, lw=1)
                for v, m, c in zip(vals, ("o", "D"), (BLUE, RED), strict=True):
                    ax.plot(v, block, m, color=c, mec="white", mew=0.55, ms=5)
        ax = pair[i]
        ax.set_title(f"{f} Hz")
        ax.set_xlabel("Block")
        ax.set_yscale("log")
        ticks = [0.5, 1, 3, 10, 30, 100, 300, 1000]
        ax.set_yticks(ticks, [str(v).replace(".", ",") for v in ticks])
        ax.set_xticks(list(blocks))
        ax.grid(axis="y", color="#dee4e9")
        ax.axhline(1, ls="--", color=GREY, lw=1)
        for block in blocks:
            vals = []
            for n in (103, 205):
                r = slots[f, n, "E64", block]
                v = r["errors"]["main"]["relative_l2"]
                window_rows.append(
                    {
                        **_identity(r),
                        "panel": f"{f} Hz",
                        "grid": "main",
                        "error": v,
                        "reason": r["reason"],
                        "reference": 1,
                    }
                )
                vals.append(v)
            x = block - 0.15, block + 0.15
            ax.plot(x, vals, color=GREY, lw=1)
            for xx, v, m, c in zip(x, vals, ("o", "D"), (BLUE, RED), strict=True):
                if v is not None:
                    ax.plot(xx, v, m, color=c, mec="white", mew=0.55, ms=5)
            if vals[1] is None:
                ax.annotate(
                    "nur 25 ms",
                    (x[0], vals[0]),
                    xytext=(0, 7),
                    textcoords="offset points",
                    ha="center",
                    fontsize=8,
                )
    pair[0].set_ylabel("Relativer L₂-Fehler")
    for chart, labels in ((fig, ("O", "E64")), (other, ("25 ms", "50 ms"))):
        chart.legend(
            [
                plt.Line2D([], [], marker="o", ls="", color=BLUE),
                plt.Line2D([], [], marker="D", ls="", color=RED),
                plt.Line2D([], [], ls="--", color=GREY),
            ],
            [*labels, "Nullkurve"],
            loc="outside lower center",
            ncols=3,
            frameon=False,
        )
    book.figure(
        "h1_measurements",
        fig,
        panel_rows,
        title="Fehler am H1-Messraster",
        source=SOURCE,
        number=12,
        rule="Je Block mit 103 Messzeiten. Links relativer Fehler zum Reinsignal auf logarithmischer Achse, rechts dieselbe Referenz nach E64-Transformation beider Residuen und des Reinsignals. Ein gemeinsamer Abschnitt.",
    )
    book.figure(
        "h1_windows",
        other,
        window_rows,
        title="Fensterlängen in H1 mit E64",
        source=SOURCE,
        number=13,
        rule="Je Block beide Suchfenster auf denselben 1.024 Prüfzeiten bis 25 ms. Logarithmische Fehlerachse. Der Ausfall bleibt ungepaart.",
    )


def _points(root, r):
    file = root / _identity(r)["source"]
    grids = {"main": [], "extra": [], "training": []}
    with file.open(encoding="utf-8", newline="") as stream:
        for x in csv.DictReader(stream):
            grid = x["grid"]
            if grid not in grids:
                continue
            if x["case_id"] != r["case_id"] or int(x["index_zero_based"]) != len(
                grids[grid]
            ):
                raise ValueError("H1 figure grid mismatch")
            row = {
                k: float(x[k]) if x[k] else None
                for k in ("time_s", "prediction", "truth", "observed", "reference")
            }
            grids[grid].append({**row, "grid": grid, "index": len(grids[grid])})
    if [len(g) for g in grids.values()] != [1024, 1024, 205]:
        raise ValueError("Incomplete 50 ms grid")
    return grids


def _constants(node, pattern):
    """Match ordered prefix notation; bind unrounded binary constants only."""

    def traverse(n):
        if n.kind == "constant":
            constants.append(n.value)
            return "C"
        if n.kind == "variable":
            return "t"
        return n.operator + "".join(traverse(c) for c in n.children)

    constants = []
    if traverse(node) != pattern:
        raise ValueError("H1 formula structure mismatch")
    return constants


def _metric(book, key, id_, value, label, rule, unit="", digits=5):
    book.metric(
        key + "." + id_,
        value,
        label=label,
        unit=unit,
        rule=rule,
        digits=digits,
        source=SOURCE,
        evidence=f"digital/plot_{key}.csv",
        target=f"abbildungen/{key}.pdf",
    )


def _gap_coordinates(r):
    coeff = _constants(
        _validated_tree(r["candidate"]["tree"]), "/cos/cos-C*CtC/cos*tC-*tCC"
    )
    omega, m, b = coeff[3:]
    exclusions = r["proofs"]["full"]["domain"]["exclusions"]
    proof = {u["kind"]: u for u in exclusions}
    if set(proof) != {"removable", "nonremovable"} or len(exclusions) != 2:
        raise ValueError("Expected two H1 exclusions")

    def fraction(x):
        return Fraction(int(x["numerator_hex"], 16), int(x["denominator_hex"], 16))

    factor, pi = proof["nonremovable"]["point"]["children"]
    if (
        pi["kind"] != "pi"
        or fraction(factor) != 1 / (2 * omega)
        or fraction(proof["removable"]["point"]) != b / m
        or fraction(proof["removable"]["limit"]) != 0
    ):
        raise ValueError("Tree roots disagree with H1 exclusion witnesses")
    return tuple(map(float, coeff)), math.pi / (2 * float(omega)), float(b / m)


def _gap(book, r):
    key = "h1_gap"
    coeff, pole, gap = _gap_coordinates(r)
    u, k, c, w, m, b = coeff

    def model(t):
        return math.cos(math.cos(u - k * t) / c) / (math.cos(t * w) / (t * m - b))

    grids = _points(book.root, r)
    full = grids["main"] + grids["extra"]
    lo = max((x for x in full if x["time_s"] < pole), key=lambda x: x["time_s"])
    hi = min((x for x in full if x["time_s"] > pole), key=lambda x: x["time_s"])
    left, right = lo["time_s"], hi["time_s"]
    if not left < pole < gap < right:
        raise ValueError("Unbracketed H1 exclusions")
    norm = math.sqrt(
        math.fsum((x["prediction"] - x["truth"]) ** 2 for x in full)
        / math.fsum(x["truth"] ** 2 for x in full)
    )
    Comparisons()("H1 50 ms", norm, r["errors"]["full"]["relative_l2"])
    rule = "Block 6, 200 Hz, O, 50 ms. Konstanten in Baumreihenfolge. Pol bei π/(2 c₃), hebbare Lücke bei c₅/c₄. Belege in proofs.full.domain.exclusions. Ausschnitt mit begrenzter Ordinate, getrennte Kurvenstücke. Die 2.048 diskreten Prüfzeiten bleiben unverändert."
    for j, value in enumerate(coeff):
        _metric(
            book,
            key,
            "c" + str(j),
            value,
            f"H1 · Konstante {j} der Formel mit Polstelle",
            rule,
        )
    for name, value, label, unit in (
        ("pole_ms", pole * 1000, "Polstelle", "ms"),
        ("removable_ms", gap * 1000, "Hebbare Lücke", "ms"),
        ("left_ms", left * 1000, "Linker Prüfpunkt", "ms"),
        ("right_ms", right * 1000, "Rechter Prüfpunkt", "ms"),
        ("distance_us", 1e6 * (gap - pole), "Abstand", "µs"),
        ("distance_s", gap - pole, "Abstand", "s"),
        ("L50", norm, "Relativer Fehler über 50 ms", ""),
    ):
        _metric(book, key, name, value, "H1 · " + label, rule, unit)
    fig, ax = plt.subplots(figsize=(6.1, 3), layout="constrained")
    identity = _identity(r)
    rows = []
    pad = (right - left) / 8
    for part, (start, end) in enumerate(
        ((left - pad, pole), (pole, gap), (gap, right + pad))
    ):
        ts = np.linspace(start, end, 513)[1:-1]
        ys = [model(t) for t in ts]
        ax.plot(
            1000 * ts, ys, color=BLUE, label="Originalformel" if part == 0 else None
        )
        rows.extend(
            {**identity, "part": part, "time_s": t, "prediction": v}
            for t, v in zip(ts, ys, strict=True)
        )
    for x in (lo, hi):
        Comparisons()("H1 gap neighbour", model(x["time_s"]), x["prediction"])
        rows.append({**identity, **x, "part": "Prüfpunkt"})
    for t, name in ((gap, "hebbare Lücke"), (pole, "Polstelle")):
        rows.append(
            {**identity, "part": name, "time_s": t, "limit": 0 if t == gap else None}
        )
    ax.scatter(
        [left * 1000, right * 1000],
        [lo["prediction"], hi["prediction"]],
        color=RED,
        marker="D",
        label="Prüfpunkt",
        zorder=4,
    )
    ax.axvline(1000 * pole, color=GREY, ls="--", lw=1, label="Polstelle")
    ax.scatter(
        1000 * gap, 0, facecolor="white", edgecolor=BLUE, zorder=4, label="Grenzwert"
    )
    ax.set_ylim(-6, 10)
    ax.grid(axis="y", color="#dee4e9")
    ax.ticklabel_format(useOffset=False, axis="x")
    ax.set_xlabel("Zeit seit Signalbeginn in ms")
    ax.set_ylabel("Strain in 10⁻²⁰")
    fig.legend(loc="outside lower center", ncols=4, frameon=False)
    book.figure(
        key,
        fig,
        rows,
        title="Polstelle und hebbare Lücke in H1",
        source=SOURCE,
        number=14,
        rule=rule,
    )


def _rmse(points, column):
    return math.sqrt(
        math.fsum((x[column] - x["observed"]) ** 2 for x in points) / len(points)
    )


def _curves(ax, grids, r, panel, show_observed):
    ref = r["reference_method"]
    rows = []
    for grid in ("training", "main", "extra"):
        for x in grids[grid]:
            mark = show_observed and grid == "training" and x["time_s"] < 0.025
            rows.append(
                {
                    **_identity(r),
                    **x,
                    "panel": panel,
                    "fit": ref,
                    "observed_drawn": mark,
                    "curve_drawn": grid == "main",
                }
            )
    obs = [x for x in rows if x["observed_drawn"]]
    if obs:
        ax.scatter(
            [1000 * x["time_s"] for x in obs],
            [x["observed"] for x in obs],
            s=7,
            color=GREY,
            label="Messwerte",
        )
    main = grids["main"]
    for field, name, color, ls in (
        ("truth", "Reinsignal", BLUE, "-"),
        ("prediction", r["arm"], RED, "-"),
        ("reference", ref, COLORS["GLS"], "--"),
    ):
        ax.plot(
            [1000 * x["time_s"] for x in main],
            [x[field] for x in main],
            color=color,
            ls=ls,
            label=name,
        )
    return rows


def _factor(book, ax, r, main, rule):
    key = "h1_example_250"
    a, k, b, w, rate = map(
        float,
        _constants(
            _validated_tree(r["candidate"]["tree"]), "**+Cexp*cos*CtCcos*tCexp*Ct"
        ),
    )
    if not rate < 0 or a < 0:
        raise ValueError("Unexpected amplitude factor")
    for j, value in enumerate((a, b, abs(k), rate)):
        _metric(book, key, "c" + str(j), value, f"H1 · B(t), Konstante {j}", rule)
    _metric(book, key, "omega", abs(w), "H1 · Betrag der Kreisfrequenz", rule, "rad/s")
    _metric(
        book,
        key,
        "frequency",
        abs(w) / (2 * math.pi),
        "H1 · Frequenz des Kosinus",
        rule,
        "Hz",
        2,
    )
    _metric(
        book,
        key,
        "tau_ms",
        -1000 / rate,
        "H1 · Zeitkonstante nur des äußeren Exponentialfaktors",
        rule,
        "ms",
        2,
    )
    rows = []
    check = Comparisons()
    for x in [*main, {"time_s": 0.005}, {"time_s": 0.010}]:
        t = x["time_s"]
        factor = (a + math.exp(math.cos(k * t) * b)) * math.exp(rate * t)
        env = r["amplitude"] * math.exp(-t / r["decay_time_s"])
        mark = "prediction" not in x
        if not mark:
            check("H1 product", factor * math.cos(w * t), x["prediction"])
            check(
                "H1 reference",
                env * math.cos(2 * math.pi * r["frequency_hz"] * t),
                x["truth"],
            )
        else:
            ms = int(1000 * t)
            for name, v, label, color in (
                ("B", factor, "Faktor B(t)", RED),
                ("envelope", env, "Einhüllende", BLUE),
            ):
                _metric(
                    book,
                    key,
                    name + str(ms),
                    v,
                    f"H1 · {label} bei {ms} ms",
                    rule,
                    UNIT,
                )
                ax.scatter(ms, v, color=color, edgecolor="white", lw=0.6, zorder=4)
        rows.append(
            {
                **_identity(r),
                "time_s": t,
                "panel": "b",
                "envelope": env,
                "B": factor,
                "mark": mark,
            }
        )
    for field, label, color in (
        ("envelope", "Einhüllende", BLUE),
        ("B", "Faktor B(t)", RED),
    ):
        ax.plot(
            [1000 * x["time_s"] for x in rows if not x["mark"]],
            [x[field] for x in rows if not x["mark"]],
            color=color,
            label=label,
        )
    return rows


def _example(book, slots, hz):
    key = f"h1_example_{hz}"
    rule = "Block 2, 50-ms-Suche, nachträglich ausgewähltes Beispiel. Darstellung auf den ersten 1.024 Prüfzeiten bis 25 ms. Strain in 10⁻²⁰. Zeit in den Plotdaten in s. "
    fig, (top, bottom) = plt.subplots(
        2, 1, sharex=True, figsize=(6.1, 4.7), layout="constrained"
    )
    r = slots[hz, 205, "E64", 2]
    weighted = _points(book.root, r)
    if hz == 200:
        rule += "In a zusätzlich die ersten 103 Messzeiten. RMSE gegen die Messwerte ist die Wurzel des Mittels der 205 quadrierten Residuen. Amplitudenverhältnis Â(OLS)/A. Minimum und Maximum aus Teil b an 1.024 Prüfzeiten."
        ordinary = slots[hz, 205, "O", 2]
        points = _points(book.root, ordinary)
        rows = _curves(top, points, ordinary, "a", True) + _curves(
            bottom, weighted, r, "b", False
        )
        for column, name in (("prediction", "O"), ("reference", "OLS")):
            _metric(
                book,
                key,
                "rmse_" + name,
                _rmse(points["training"], column),
                "H1 · RMSE " + name,
                rule,
                UNIT,
            )
        _metric(
            book,
            key,
            "amplitude_ratio",
            ordinary["reference_amplitude"] / ordinary["amplitude"],
            "H1 · Amplitudenverhältnis OLS",
            rule,
            "",
            2,
        )
        for fn in (min, max):
            _metric(
                book,
                key,
                fn.__name__ + "_E64",
                fn(x["prediction"] for x in weighted["main"]),
                "H1 · E64 " + fn.__name__,
                rule,
                UNIT,
            )
    else:
        rule += "B(t) aus Originalkonstanten (c₀ + exp(c₁ cos(c₂ t))) exp(c₃ t). Der Kosinus ist gerade. Frequenz |ω|/(2π), Zeitkonstante −1/c₃ nur des Faktors exp(c₃ t). Einhüllende A exp(−t/τ). Zusätzliche Marken bei 5 und 10 ms. Fehlerdifferenz E64 minus GLS."
        rows = _curves(top, weighted, r, "a", False) + _factor(
            book, bottom, r, weighted["main"], rule
        )
        _metric(
            book,
            key,
            "delta",
            r["errors"]["main"]["relative_l2"] - r["reference_relative_l2"],
            "H1 · Differenz E64 − GLS",
            rule,
        )
    _metric(
        book,
        key,
        "amplitude",
        r["amplitude"],
        f"H1 · injizierte Amplitude bei {hz} Hz",
        rule,
        UNIT,
    )
    _metric(
        book, key, "GLS", r["reference_amplitude"], f"H1 · GLS bei {hz} Hz", rule, UNIT
    )
    for panel, ax in (("a", top), ("b", bottom)):
        ax.set_title(f"{panel})", loc="left")
        ax.legend(ncols=4, frameon=False, loc="lower right", bbox_to_anchor=(1, 1))
        ax.set_xlim(0, 25)
        ax.grid(axis="y", color="#dee4e9")
        ax.set_ylabel("Strain in 10⁻²⁰")
    bottom.set_xlabel("Zeit seit Signalbeginn in ms")
    book.figure(
        key,
        fig,
        rows,
        title=f"H1 · Block 2 bei {hz} Hz",
        source=SOURCE,
        number=15 if hz == 200 else 16,
        rule=rule,
    )


def build(book, reports):
    slots = _slots(reports["h1"]["records"])
    _plot_pairs(book, slots)
    _gap(book, slots[200, 205, "O", 6])
    for hz in (200, 250):
        _example(book, slots, hz)


# Questions follow the bound plot, independently of manuscript renumbering.
_QUESTIONS = {
    "search_workflow": "Stimmen die Reihenfolge der Schritte, die Richtung der Pfeile und der Ort der Konstantenoptimierung?",
    "covariance_blocks": "Sind die Hintergrundlängen und Rauschtypen den richtigen Blöcken zugeordnet? Stimmt die Normierung der Kovarianzfehler?",
    "duration_blocks": "Sind die beiden Hintergrundlängen je Block korrekt gepaart? Welche Blöcke haben nur einen Wert?",
    "interaction_blocks": "In welcher Reihenfolge werden die beiden Pegel und die Verfahren subtrahiert? Stimmen die Vorzeichen auf beiden Seiten der Nulllinie?",
    "weighted_blocks": "Wo liegt die Referenz O und welche gewichteten Verfahren liegen je Block darüber oder darunter?",
    "pattern_examples": "Sind Frequenz, Rauschprozess, Pegel und Verfahren gleich? Stimmen Strukturmuster und zugehörige Formeln überein?",
    "domains": "Wie werden Polstellen, hebbare Lücken und offene Nachweise unterschieden? Sind alle Verfahren und Pegel enthalten?",
    "example_alias": "Stimmen die gemeinsamen Messpunkte und die Unterschiede der beiden Schätzungen zwischen den Messzeiten überein?",
    "example_poles": "Sind die Polstellen getrennt gezeichnet und die größten Abweichungen dem richtigen Prüfraster zugeordnet?",
    "window_pairs": "Beziehen sich beide Suchfenster auf dieselben ersten 25 ms? Stimmen Paarungen, Fehlerachse und Ausfälle?",
    "example_extension": "Welche der beiden Formeln zeigt die Polstelle? Stimmen Ausschnitte und Zeitgrenzen mit den vollständigen Plotdaten überein?",
    "h1_measurements": "Sind je Signal alle sieben Blöcke enthalten? Sind Fehlermaß und Suchverfahren eindeutig getrennt und liegt die Nullkurve bei eins?",
    "h1_windows": "Ist der Ausfall als ungepaarter Wert zu erkennen? Sind beide Suchlängen auf denselben 1.024 Prüfzeiten verglichen?",
    "h1_gap": "Liegen Polstelle und hebbare Lücke in der richtigen Reihenfolge zwischen denselben zwei Prüfzeiten? Bleibt der Grenzwert offen?",
    "h1_example_200": "Sind Messwerte, O und OLS im oberen Teil sowie E64 und GLS im unteren Teil richtig zugeordnet? Stimmen die unterschiedlichen Ordinatenskalen?",
    "h1_example_250": "Sind die beiden Kurven unten als Faktor und Einhüllende ausgewiesen? Stimmen die Markierungen bei 5 und 10 ms?",
}


def compare_images(root: Path, item: dict, plot: dict) -> dict[str, str]:
    """Describe raster differences, never infer scientific correctness or approval."""
    plot = plot or {}
    result = {
        "Prüffrage": _QUESTIONS.get(
            plot.get("key"),
            "Stimmen Bildinhalt, Beschriftung, Achsen, Einheiten, Fallauswahl und Legende mit dem Beleg überein?",
        ),
        "Vergleich": "Nur Rasterbilder ohne Größenanpassung. Ausschnitt, Position und Beschriftung auf der PDF-Seite gesondert prüfen.",
        "Pixelgleichheit (RGBA)": "Nicht prüfbar",
    }
    if item.get("vector_sha256"):
        result["SHA-256 der Word-Vektorgrafik"] = item["vector_sha256"]
    target = plot.get("target")
    images = []
    for label, rel in (
        ("Word", item.get("image")),
        ("Export", Path(target).with_suffix(".png") if target else None),
    ):
        if not rel:
            result[label] = "Kein zugeordnetes Rasterbild"
            continue
        path = (root / rel).resolve()
        if not path.is_relative_to(root.resolve()) or not path.is_file():
            result[label] = "Bild im Export nicht verfügbar"
            continue
        result[f"SHA-256 {label}"] = digest(path)
        try:
            with Image.open(path, formats=("PNG", "JPEG")) as img:
                result[f"Pixel {label}"] = f"{img.width} × {img.height}"
                if img.width * img.height > 25_000_000:
                    result[label] = "Über 25 Megapixel, nur Dateivergleich"
                    continue
                images.append(img.convert("RGBA"))
        except (OSError, ValueError, Image.DecompressionBombError):
            result[label] = "Rasterbild nicht lesbar"
    if len(images) == 2:
        first, second = images
        if first.size != second.size:
            verdict = "Nein, verschiedene Auflösungen"
        elif first.tobytes() == second.tobytes():
            verdict = "Ja, exakt gleiche Pixel"
        else:
            verdict = "Nein, abweichende Pixel bei gleicher Auflösung"
        result["Pixelgleichheit (RGBA)"] = verdict
    return result
