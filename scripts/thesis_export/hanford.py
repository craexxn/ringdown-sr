"""H1 is descriptive: seven placements in one epoch, with paired 25/50 ms inputs."""

import io
import tarfile
from contextlib import redirect_stdout
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

import hanford_assessment as assessment
import verify_hanford_metrics as independent
from check_hanford_case import DEVELOPMENT
from check_hanford_transfer import LOGS, RUN
from check_window_transfer import LOG, LOG_SHA256

from .inputs import INPUTS
from .pilot import MEASUREMENTS
from .style import COLORS, MARKERS

E64 = "hanford-e64-001.zip"
HLOG = next(name for name in LOGS if name.startswith(RUN))
OPTIONAL = {E64: DEVELOPMENT, LOG: LOG_SHA256, HLOG: LOGS[HLOG]}
SOURCE = "H1 Manjaro 001 · final/results.json · records, errors.main.relative_l2 und reference_relative_l2. Sieben Zeitpunkte in einem H1-Abschnitt."
RULE = "Paarweise Differenz links minus rechts auf den ersten 25 ms. Negativ begünstigt links. Ausfall bleibt leer, Gleichstand zählt separat. Nur deskriptiv."


def verify(book):
    paths = book.pilot_archives
    if E64 not in paths or MEASUREMENTS not in paths:
        book.issue(
            "h1_raw",
            "Unabhängige Kontrolle am H1-Rohsignal und an den E64-Eingaben ausstehend.",
            need=f"{E64}, {MEASUREMENTS}",
        )
        return
    with TemporaryDirectory() as tmp:
        final = Path(tmp).resolve()
        with tarfile.open(paths[E64].parent / INPUTS["h1"][0], "r:gz") as t:
            for info in t:
                if not info.isfile():
                    continue
                relative = (
                    Path(info.name).relative_to(RUN + "/final")
                    if info.name.startswith(RUN + "/final/")
                    else None
                )
                if relative is None or relative.suffix not in (".csv", ".json"):
                    continue
                dest = final / relative
                if not dest.resolve().is_relative_to(final):
                    raise ValueError("Unsafe member")
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(t.extractfile(info).read())
        log = io.StringIO()
        with redirect_stdout(log):
            independent.verify(final, paths[MEASUREMENTS], paths[E64])
        (book.root / "pruefung" / "hanford.txt").write_text(
            log.getvalue(), encoding="utf-8"
        )


def build(book, reports):
    import matplotlib.pyplot as plt

    report = reports["h1"]
    summary = assessment.summarize(report["records"])
    if summary != report["summary"]:
        raise ValueError("H1 summary differs")
    pairs = []
    stats = []
    rows = []
    med = []
    primary = []
    for f, group in summary["signals"].items():
        for key, d in group["contrasts"].items():
            for p in d["values"]:
                pairs.append(
                    dict(
                        hz=int(f),
                        contrast=key,
                        primary=key == summary["primary_contrast"],
                        **p,
                    )
                )
            stats.append(
                {
                    "id": f"{f} · {key.replace('_minus_', ' − ').replace('_', ' ')}",
                    **{
                        k: d[k]
                        for k in (
                            "planned",
                            "available",
                            "negative",
                            "positive",
                            "equal",
                            "mean",
                            "median",
                            "minimum",
                            "maximum",
                        )
                    },
                }
            )
        for n in (103, 205):
            for arm in ("O", "E64"):
                g = []
                for r in report["records"]:
                    if (r["frequency_hz"], r["n"], r["arm"]) != (int(f), n, arm):
                        continue
                    record = {
                        k: r[k]
                        for k in (
                            "case_id",
                            "frequency_hz",
                            "block",
                            "gps_second",
                            "sample_in_second",
                            "arm",
                            "n",
                            "amplitude",
                            "weighted_relative_l2",
                            "constant_error_fraction",
                            "reference_amplitude",
                            "reference_method",
                            "reference_relative_l2",
                            "extra_information_fraction",
                            "reason",
                            "edges_ms",
                            "errors",
                        )
                    }
                    record.update(
                        L25=r["errors"]["main"]["relative_l2"],
                        measurement=r["errors"]["training"]["relative_l2"],
                        support=r["errors"]["support"]["relative_l2"],
                    )
                    rows.append(record)
                    g.append(record)

                def mid(k, g=g):
                    return median(r[k] for r in g if r[k] is not None)

                med.append(
                    {
                        "id": f"{f} · {25 if n == 103 else 50} · {arm}",
                        "count": f"{sum(r['L25'] is not None for r in g)}/{len(g)}",
                        "L25": mid("L25"),
                        "better": sum(r["L25"] is not None and r["L25"] < 1 for r in g),
                        "W": mid("weighted_relative_l2"),
                        "offset": 100 * mid("constant_error_fraction"),
                        "ref": g[0]["reference_method"],
                        "classic": mid("reference_relative_l2"),
                        "better_ref": sum(r["reference_relative_l2"] < 1 for r in g),
                    }
                )
        for p in group["contrasts"][summary["primary_contrast"]]["values"]:
            refs = {
                r["reference_method"]: r["reference_relative_l2"]
                for r in rows
                if r["frequency_hz"] == int(f)
                and r["block"] == p["block"]
                and r["n"] == 103
            }
            primary.append(
                dict(
                    id=f"{f} · {p['block']}",
                    O=p["right"],
                    E64=p["left"],
                    delta=p["value"],
                    **refs,
                )
            )
    book.data(
        "h1_blocks",
        pairs,
        RULE + " Angabe des Suchfensters jeweils in ms, L25 dimensionslos.",
    )
    book.data(
        "h1_metrics",
        rows,
        "H1 · Strain in 10⁻²⁰, t ab Injektion in s. Messung, Gewichtung und Amplitudenreferenz getrennt. Auch die 56 klassischen Schätzungen.",
    )
    book.table(
        "h1_primary",
        "Hanford bei 25 ms und bekannter Form als Referenz",
        primary,
        source=SOURCE,
        rule=RULE + " Δ = E64 − O. OLS und GLS schätzen nur die Amplitude.",
        labels={"id": "Hz · Block", "delta": "Δ"},
        evidence="digital/h1_blocks.csv",
        unit="L₂₅",
    )
    book.table(
        "h1_contrasts",
        "Hanford · alle vorab festgelegten Vergleiche",
        stats,
        source=SOURCE,
        rule=RULE,
        main=False,
        unit="L₂₅",
        units={
            k: "Paare"
            for k in ("planned", "available", "negative", "positive", "equal")
        },
        evidence="digital/h1_blocks.csv",
        labels={
            "id": "Hz · Kontrast",
            "planned": "Plan",
            "available": "Paare",
            "negative": "−",
            "positive": "+",
            "equal": "=",
            "mean": "Mittel",
            "median": "Median",
            "minimum": "Min.",
            "maximum": "Max.",
        },
    )
    book.table(
        "h1_group",
        "Hanford · Mediane, Grundpegel und Vergleich zur Nullkurve",
        med,
        source=SOURCE,
        rule="Median über verfügbare Ausgaben. W über volle Länge, K₀ konstanter Anteil am quadratischen Fehler auf 103 Messpunkten. Referenz jeweils über alle sieben Platzierungen.",
        main=False,
        evidence="digital/h1_metrics.csv",
        labels={
            "id": "Hz · ms · Arm",
            "count": "n/Plan",
            "better": "L₂₅ < 1",
            "offset": "K₀ %",
            "ref": "Ref.",
            "classic": "L₂₅ Ref.",
            "better_ref": "Ref. < 1",
        },
    )
    for arm in ("O", "E64"):
        g = [r for r in rows if r["arm"] == arm]
        for field in ("L25", "weighted_relative_l2", "reference_relative_l2"):
            available = [r[field] for r in g if r[field] is not None]
            label = (
                g[0]["reference_method"] if field == "reference_relative_l2" else arm
            )
            book.metric(
                "h1.below." + arm + "." + field,
                f"{sum(v < 1 for v in available)}/{len(available)}",
                label=f"H1 · {label} · {field} unter eins",
                source=SOURCE,
                rule="Beide Längen, verfügbare Fehler kleiner als die Nullkurve. Gemeinsame Blöcke.",
                evidence="digital/h1_metrics.csv",
            )
    fig, axes = plt.subplots(
        1, 2, sharey=True, layout="constrained", figsize=(6.05, 3.55)
    )
    plot = [p for p in pairs if p["primary"]]
    for ax, f in zip(axes, (200, 250), strict=True):
        ax.set(title=f"{f} Hz", yscale="log", xlabel="Platzierung", xticks=range(1, 8))
        ax.axhline(1, linestyle=":", color=".25", label="Nullkurve")
        g = [p for p in plot if p["hz"] == f]
        ax.vlines(
            [p["block"] for p in g],
            [p["left"] for p in g],
            [p["right"] for p in g],
            color=".55",
            lw=1,
        )
        for key, m in (("right", "O"), ("left", "E64")):
            ax.scatter(
                [p["block"] for p in g],
                [p[key] for p in g],
                color=COLORS[m],
                marker=MARKERS[m],
                label=m,
                zorder=3,
            )
    axes[0].set_ylabel("Relativer Fehler L₂₅ (logarithmisch)")
    fig.legend(
        *axes[0].get_legend_handles_labels(),
        loc="outside upper center",
        ncols=3,
        frameon=False,
    )
    book.figure(
        "h1_pairs",
        fig,
        plot,
        title="Hanford · Gewichtung bei 25 ms",
        source=SOURCE,
        rule="Alle 14 primären Paare. Senkrechte Linien verbinden dieselbe Injektion unter beiden Gewichtungen.",
    )
    verify(book)
