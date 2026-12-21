"""Reproduce the covariance diagnostics and render within-block comparisons."""

from collections import Counter
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from check_window_pairing import index_reports
from matrix_supplement_plan import DURATIONS, LEVELS
from run_matrix_supplement import _binding_for, _check_import, derive

from ringdown_sr import main_study as study
from ringdown_sr import main_study_inputs as inputs

from .style import COLORS, WIDTH, fmt

SOURCE = (
    "Hauptserie 002 und Ergänzung, final/results.json, source_identity.input_sha256, "
    "Registrierung und inputs.json der Ergänzung. Nachrechnung mit main_study_inputs "
    "und matrix_supplement_inputs, Abgleich der registrierten SHA-256-Werte einschließlich "
    "estimator_sha256. Kennzahlen aus covariance_estimation und covariance_diagnostics."
)
PROOF = "digital/covariance_checks.csv"
GROUPS = (("ar1", 200), ("ar1", 250), ("white", 200), ("white", 250))
MODELS = {"ar1": "AR(1)", "white": "Weiß"}
STEPS = ((64, 512), (512, 4096), (64, 4096))


def _diagnostic(spec, record, level, seconds, evidence, binding):
    arm = f"estimated_{seconds}s"
    estimate = evidence["covariance_estimation"]
    diag = evidence["covariance_diagnostics"]
    error = diag["relative_frobenius_error"]
    check = diag["background_check"]["estimated"]
    if error["status"] != "available" or check["status"] != "available":
        raise ValueError(
            f"Missing covariance diagnostic for {spec['id']} {level} {arm}"
        )
    score = check["value"]
    candidates = [c for c in estimate["candidates"] if c["score"] is not None]
    best = min(candidates, key=lambda x: (x["score"], x["alpha"]))
    if (
        best["alpha"] != estimate["alpha_selected"]
        or score["score"] != score["log_determinant"] + score["quadratic_mean"]
        or score["n_windows"] != spec["background_check_windows"]
        or estimate["n_validation"] != spec["background_validation_windows"]
    ):
        raise ValueError("Inconsistent hold-out roles or scores")
    return {
        "series": "main" if level == "sigma" else "matrix",
        "case_id": spec["id"],
        "hz": int(spec["signal"]["frequency_hz"]),
        "model": spec["noise_model"],
        "block": spec["block"],
        "level": level,
        "duration_s": seconds,
        "method": arm,
        "origin": record.get("matrix_origin", "main_002"),
        "package_status": record["status"],
        "package_sha256": record["source_identity"]["package_sha256"],
        "input_sha256": record["source_identity"]["input_sha256"],
        "supplement_input_sha256": binding.get("input_sha256"),
        "estimator_sha256": binding.get("estimator_sha256"),
        "train_vectors": estimate["n_train"],
        "validation_windows": estimate["n_validation"],
        "alpha": best["alpha"],
        "validation_score": best["score"],
        "relative_frobenius": error["value"],
        "control_windows": score["n_windows"],
        "control_logdet": score["log_determinant"],
        "control_quadratic": score["quadratic_mean"],
        "control_score": score["score"],
    }


def replay(reports, root):
    """Match all input bindings, including imported packages without estimator records."""
    plan, bindings = reports["plan"], reports["bindings"]
    specs = {s["id"]: s for s in inputs.case_specs()}
    common, _ = inputs.derive_common_inputs()
    baseline, indexed = index_reports(
        reports["main"], reports["matrix"], plan, bindings, specs, common
    )
    rows = []
    for cid, spec in specs.items():
        with TemporaryDirectory(dir=root) as work:
            case = inputs.derive_case(
                spec, common, Path(work) / "train.npy", write=True
            )
            for arm in inputs.ARMS:
                record = baseline[cid, arm]
                if (
                    study._input_hash(inputs.arm_arrays(common, case, arm))
                    != record["source_identity"]["input_sha256"]
                ):
                    raise ValueError(
                        f"002 input replay differs for {cid} {arm}. Check OPENBLAS_CORETYPE=Haswell and single-thread settings."
                    )
            for seconds, arm in zip(
                inputs.DURATIONS, inputs.ESTIMATED_ARMS, strict=True
            ):
                evidence = {
                    k: case.record[k][arm]
                    for k in ("covariance_estimation", "covariance_diagnostics")
                }
                rows.append(
                    _diagnostic(
                        spec, baseline[cid, arm], "sigma", seconds, evidence, {}
                    )
                )
            levels = plan["signals"][spec["signal_id"]]["levels"]
            pairs = {
                level: derive(common, case, levels[level]["sigma"], DURATIONS)
                for level in LEVELS
            }
            bound = _binding_for(pairs)
            if bound != bindings["cases"][cid]:
                raise ValueError(f"Matrix input or estimator replay differs for {cid}")
            for level, arms in pairs.items():
                for arm, (arrays, evidence) in arms.items():
                    record = indexed[cid, level, arm]
                    if record["matrix_origin"] == "main_002":
                        _check_import(common, case, arm, arrays, record)
                    if seconds := record["background_duration_seconds"]:
                        rows.append(
                            _diagnostic(
                                spec,
                                record,
                                level,
                                seconds,
                                evidence,
                                bound[level][arm],
                            )
                        )
    return rows


def _group(rows):
    """Collapse levels only after checking exact equality on each paired block."""
    blocks = {}
    for r in rows:
        key = r["case_id"], r["level"]
        cell = blocks.setdefault(key, {})
        if r["duration_s"] in cell:
            raise ValueError(f"Duplicate covariance diagnostic {key}")
        cell[r["duration_s"]] = r
    joint = []
    for (cid, level), block in blocks.items():
        if level != "reference":
            continue
        high = blocks.get((cid, "higher_noise"), {})
        if set(block) != set(DURATIONS) or set(high) != set(DURATIONS):
            raise ValueError(f"Incomplete covariance pairing {cid}")
        for s in DURATIONS:
            for field in ("alpha", "relative_frobenius", "block", "model", "hz"):
                if block[s][field] != high[s][field]:
                    raise ValueError(f"Level mismatch {cid} {s} {field}")
        joint.append(block)
    if {cid for cid, level in blocks if level == "higher_noise"} != {
        cid for cid, level in blocks if level == "reference"
    }:
        raise ValueError("Unpaired background block")
    return joint


def _smaller(blocks, field, a, b):
    return sum(g[b][field] < g[a][field] for g in blocks)


def _select(blocks, model, hz=None):
    return [
        b
        for b in blocks
        if b[64]["model"] == model and (hz is None or b[64]["hz"] == hz)
    ]


def _tables(book, rows, blocks):
    table, shrinkage, checks = [], [], []
    for model, hz in GROUPS:
        group = _select(blocks, model, hz)
        table.append(
            {
                "id": f"{hz}.{MODELS[model]}",
                **{
                    f"e{s}": median(b[s]["relative_frobenius"] for b in group) * 100
                    for s in DURATIONS
                },
                **{
                    f"n{a}_{b}": f"{_smaller(group, 'relative_frobenius', a, b)}/{len(group)}"
                    for a, b in STEPS
                },
            }
        )
    for model, label in MODELS.items():
        group = _select(blocks, model)
        for seconds in DURATIONS:
            counts = Counter(b[seconds]["alpha"] for b in group)
            shrinkage.append(
                {
                    "id": f"{label}.{seconds}",
                    **{f"a{i}": counts[a] for i, a in enumerate(inputs.ALPHAS)},
                    "n": len(group),
                }
            )
        for level, durations in (
            ("reference", DURATIONS),
            ("higher_noise", DURATIONS),
            ("sigma", inputs.DURATIONS),
        ):
            grouped = {}
            for r in rows:
                if r["model"] == model and r["level"] == level:
                    grouped.setdefault(r["case_id"], {})[r["duration_s"]] = r
            for a, b in STEPS:
                if {a, b} <= set(durations):
                    which = {
                        "reference": "Ref",
                        "higher_noise": "Ref/4",
                        "sigma": "σ 0,05",
                    }[level]
                    checks.append(
                        dict(
                            id=f"{label} · {which} · {a}→{b}",
                            n=len(grouped),
                            **{
                                k: _smaller(grouped.values(), k, a, b)
                                for k in (
                                    "relative_frobenius",
                                    "alpha",
                                    "control_score",
                                )
                            },
                            same_alpha=sum(
                                v[a]["alpha"] == v[b]["alpha"] for v in grouped.values()
                            ),
                        )
                    )

    book.table(
        "covariance",
        "Median des relativen Frobeniusfehlers und Blöcke mit kleinerem Fehler",
        table,
        page=(35, 36),
        number=6,
        digits=3,
        source=SOURCE,
        evidence=PROOF,
        rule="Je Block eine Schätzung pro Dauer nach exaktem Pegelabgleich, einschließlich Formelausfällen. Anteil kleinerer Fehler bei längerer Dauer an allen Blöcken.",
        labels={
            "id": "Hz · Rauschen",
            **{f"e{s}": f"{s} s (%)" for s in DURATIONS},
            **{f"n{a}_{b}": f"{a}→{b} s" for a, b in STEPS},
        },
    )
    book.table(
        "shrinkage",
        "Häufigkeiten der gewählten Regularisierungsstärken α",
        shrinkage,
        page=37,
        number=7,
        source=SOURCE,
        evidence=PROOF,
        rule="Beide Signale zusammen, je Block und Dauer nach Pegelabgleich einmal gezählt. Auswahl nach kleinstem Validierungskriterium, bei Gleichstand kleinstes α.",
        labels={
            "id": "Rauschen · s",
            **{
                f"a{i}": f"{a:g}".replace(".", ",") for i, a in enumerate(inputs.ALPHAS)
            },
            "n": "Gesamt",
        },
    )
    book.table(
        "control_checks",
        "Blockvergleiche der Schätzer und des nachträglichen Kontrollkriteriums",
        checks,
        page=(35, 37, 38),
        main=False,
        source=SOURCE,
        evidence=PROOF,
        rule="Blöcke beider Signale mit niedrigerem Fehler, kleinerem α, kleinerem Kontrollwert J oder unverändertem α. J = log det Ĉ + mittlere quadratische Form auf 256 separaten Kontrollfenstern. σ 0,05 bezeichnet die Hauptserie 002. Überschneidungen zwischen den Zeilen werden nicht summiert.",
        labels={
            "id": "Modell · Pegel · Dauer (s)",
            "n": "Blöcke",
            "relative_frobenius": "Fehler ↓",
            "alpha": "α ↓",
            "control_score": "J ↓",
            "same_alpha": "α gleich",
        },
    )


# Comparison targets transcribed from the 21 December 2026 draft. Number
# words are normalized to integer tokens. These must never define the estimate.
_TEXT_TARGETS = {
    "all": "480",
    "failed": "4",
    "matching": "240",
    "ar1.all.decreasing": "60",
    "white.all.decreasing": "11",
    "white.200.decreasing": "7",
    "white.250.decreasing": "4",
    "ar1.64.min": "12,306",
    "ar1.64.max": "13,716",
    "ar1.512.min": "4,323",
    "ar1.512.max": "4,839",
    "ar1.4096.min": "1,573",
    "ar1.4096.max": "1,902",
    "white.example.64.relative_frobenius": "0,156",
    "white.example.512.relative_frobenius": "3,562",
    "white.example.4096.relative_frobenius": "0,004",
    "white.example.64.alpha": "1",
    "white.example.512.alpha": "0,5",
    "white.example.4096.alpha": "1",
    "white.reversal": "4",
    "white.one": "55",
    "white.less": "5",
    "white.increase.all": "10",
    "white.increase.switched": "5",
    "white.increase.same": "5",
}


def _text(book, rows, blocks):
    def register(
        key, value, page, label, rule, *, unit="Blöcke", digits=0, expected=None
    ):
        book.metric(
            f"covariance.{key}",
            value,
            page=page,
            label=label,
            rule=rule,
            source=SOURCE,
            evidence=PROOF,
            unit=unit,
            digits=digits,
            expected=_TEXT_TARGETS.get(key, "") if expected is None else expected,
        )

    matrix = [r for r in rows if r["series"] == "matrix"]
    register(
        "all",
        len(matrix),
        35,
        "Verfügbare Matrixfehler",
        "Beide gemeinsamen Pegel einschließlich der Übernahmen",
        unit="Schätzungen",
    )
    register(
        "failed",
        sum(r["package_status"] != "success" for r in matrix),
        35,
        "Matrixfehler ohne ausgewählte Formel",
        "Status des geschätzten Methodenpakets ungleich success, beide gemeinsamen Pegel",
        unit="Schätzungen",
    )
    register(
        "matching",
        len(blocks) * len(DURATIONS),
        35,
        "Identische α und Matrixfehler",
        "Beide Pegel je Block und Dauer vor Rundung verglichen",
        unit="Paare",
    )
    ar = _select(blocks, "ar1")
    white = _select(blocks, "white")
    for model, label in MODELS.items():
        group = _select(blocks, model)
        for hz in (None, 200, 250):
            chosen = group if hz is None else _select(group, model, hz)
            n = sum(
                g[64]["relative_frobenius"]
                > g[512]["relative_frobenius"]
                > g[4096]["relative_frobenius"]
                for g in chosen
            )
            signal = f"{hz} Hz" if hz else "beide Signale"
            register(
                f"{model}.{hz or 'all'}.decreasing",
                n,
                35 if not hz else 36,
                f"Beide Schritte verbessern den Matrixfehler · {label}, {signal}",
                f"Strikte Abnahme 64 → 512 → 4096 s bei {len(chosen)} Blöcken",
            )
    for s in DURATIONS:
        for name, fn in (("min", min), ("max", max)):
            register(
                f"ar1.{s}.{name}",
                fn(b[s]["relative_frobenius"] for b in ar) * 100,
                36,
                f"AR(1), {s} s · {name}",
                "Relativer Frobeniusfehler über beide Signale",
                unit="%",
                digits=3,
            )
    for row in book.tables["covariance"]:
        if row["id"].endswith("AR(1)"):
            register(
                "factor." + row["id"],
                row["e64"] / row["e4096"],
                36,
                f"{row['id']} · Faktor der Mediane bei 64 und 4096 s",
                "Median(64 s) / Median(4096 s) vor Rundung. Prüft die Näherung eines Achtels über ihren Kehrwert.",
                unit="Faktor",
                expected="8",
            )
    # Use the same values for body text and appendix.
    controls = {row["id"]: row for row in book.tables["control_checks"]}
    for model, duration, field, page, expected in (
        ("AR(1)", "64→512", "alpha", 37, "60"),
        ("AR(1)", "512→4096", "alpha", 37, "26"),
        ("AR(1)", "512→4096", "same_alpha", 37, "34"),
        ("AR(1)", "64→512", "control_score", 38, "60"),
        ("AR(1)", "512→4096", "control_score", 38, "60"),
        ("AR(1)", "64→4096", "relative_frobenius", 38, "60"),
        ("Weiß", "64→512", "control_score", 38, "10"),
        ("Weiß", "512→4096", "control_score", 38, "8"),
        ("Weiß", "64→512", "relative_frobenius", 38, "14"),
        ("Weiß", "512→4096", "relative_frobenius", 38, "16"),
        ("Weiß", "64→4096", "relative_frobenius", 37, "15"),
    ):
        row = controls[f"{model} · Ref · {duration}"]
        label = book.metadata["control_checks"]["labels"][field]
        register(
            f"check.{model}.{duration}.{field}",
            row[field],
            page,
            f"{model} · {duration} s · {label}",
            f"Aus {row['n']} Blöcken der Zeile {row['id']} in control_checks. Beide Pegel separat geprüft.",
            expected=expected,
        )

    example = next(b for b in white if b[64]["hz"] == 200 and b[64]["block"] == 1)
    for s in DURATIONS:
        for k, m, u, places in (
            ("relative_frobenius", 100, "%", 3),
            ("alpha", 1, "", 0 if example[s]["alpha"] == 1 else 1),
        ):
            register(
                f"white.example.{s}.{k}",
                example[s][k] * m,
                37,
                f"Weiß, 200 Hz, Block 1, {s} s · {k}",
                "Einzelwert nach Pegelabgleich",
                unit=u,
                digits=places,
            )
    register(
        "white.reversal",
        sum(
            b[64]["relative_frobenius"] > b[4096]["relative_frobenius"]
            and any(
                b[y]["relative_frobenius"] > b[x]["relative_frobenius"]
                for x, y in STEPS[:2]
            )
            for b in white
        ),
        37,
        "Weiß, niedrigere Endwerte mit zwischenzeitlicher Zunahme",
        "64 s schlechter als 4096 s und Anstieg bei mindestens einem Teilschritt",
    )
    selected = [b[s]["alpha"] for b in white for s in DURATIONS]
    for key, n, label in (
        ("one", selected.count(1), "α = 1"),
        ("less", sum(a < 1 for a in selected), "α < 1"),
    ):
        register(
            f"white.{key}",
            n,
            37,
            f"Weiß, {label}",
            f"Beide Signale, alle drei Dauern, {len(selected)} Kombinationen",
            unit="Schätzungen",
        )
    increases = [
        (b[x]["alpha"], b[y]["alpha"])
        for b in white
        for x, y in STEPS[:2]
        if b[x]["relative_frobenius"] < b[y]["relative_frobenius"]
    ]
    for key, n, label in (
        ("all", len(increases), "alle"),
        ("switched", sum(x == 1 and y < 1 for x, y in increases), "α von 1 auf < 1"),
        ("same", increases.count((1, 1)), "beide α = 1"),
    ):
        register(
            f"white.increase.{key}",
            n,
            37,
            f"Weiß, Anstiege des Matrixfehlers · {label}",
            "Strikte Zunahme, beide benachbarten Dauerschritte je Block",
            unit="Vergleiche",
        )


def _label(model, hz):
    return f"{hz} Hz  ·  {MODELS[model]}"


def _legend(fig, handles):
    fig.legend(
        handles=list(handles.values()),
        labels=list(handles),
        loc="outside upper center",
        ncols=len(handles),
        frameon=False,
        columnspacing=1.3,
        handletextpad=0.45,
    )


def _plot_covariance(book, blocks):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(
        2, 2, figsize=(WIDTH, 5.25), layout="constrained", sharey="row"
    )
    handles = {}
    data = []
    for ax, (model, hz) in zip(axes.flat, GROUPS, strict=True):
        group = _select(blocks, model, hz)
        ax.set_title(_label(model, hz))
        ax.grid(axis="y", color="0.88", lw=0.6)
        ax.set_xticks(range(len(DURATIONS)), DURATIONS)
        ax.set_xlim(-0.15, 2.2)
        if model == "white":
            ax.set_yscale("log")
            ax.set_yticks(
                [0.001, 0.01, 0.1, 1, 10], ["0,001", "0,01", "0,1", "1", "10"]
            )
            y = [
                100 * b[s]["relative_frobenius"]
                for b in _select(blocks, model)
                for s in DURATIONS
            ]
            ax.set_ylim(min(min(y) * 0.63, 0.001), max(max(y) * 1.6, 10))
        else:
            maximum = max(
                100 * b[s]["relative_frobenius"]
                for b in _select(blocks, model)
                for s in DURATIONS
            )
            ax.set_ylim(0, maximum * 1.1)
        if hz == 200:
            ax.set_ylabel(
                "Matrixfehler (%)" + ("\nlogarithmisch" if model == "white" else "")
            )
        medians = next(
            row
            for row in book.tables["covariance"]
            if row["id"] == f"{hz}.{MODELS[model]}"
        )
        for b in group:
            y = [100 * b[s]["relative_frobenius"] for s in DURATIONS]
            (handles["Versuchsblock"],) = ax.plot(
                range(3), y, ".-", color="0.62", lw=0.65, ms=3
            )
            for x, s in enumerate(DURATIONS):
                highlight = model == "white" and b[s]["alpha"] < 1
                data.append(
                    dict(
                        **b[s],
                        error_pct=y[x],
                        median_pct=medians[f"e{s}"],
                        diamond=highlight,
                    )
                )
                if highlight:
                    handles["Weiß, α < 1"] = ax.scatter(
                        x, y[x], s=22, marker="D", c=COLORS["E64"], zorder=4
                    )
                    # Label the two stacked high values on opposite sides vertically.
                    offset = (
                        -10
                        if model == "white" and hz == 250 and s == 4096 and y[x] < 2
                        else 4
                    )
                    ax.annotate(
                        f"B{b[s]['block']}",
                        (x, y[x]),
                        xytext=(-4, offset),
                        textcoords="offset points",
                        ha="right",
                        fontsize=8,
                    )
        (handles["Median"],) = ax.plot(
            range(3),
            [medians[f"e{s}"] for s in DURATIONS],
            "s-",
            color=COLORS["K"],
            ms=4,
            zorder=3,
        )
    fig.supxlabel("Dauer des Trainingshintergrunds (s)", fontsize=9)
    _legend(fig, handles)
    book.figure(
        "covariance_blocks",
        fig,
        data,
        page=36,
        number=2,
        title="Relativer Frobeniusfehler in den einzelnen Versuchsblöcken",
        source=SOURCE,
        rule="Beide Pegel nach Gleichheitsprüfung einmal dargestellt. B nennt die Weißrauschblöcke mit α < 1. Untere Zeile logarithmisch.",
    )


PAIR_SOURCE = "Ergänzung, records[].primary.value, Blockzuordnung und Einzelwerte in digital/synthetic_pairs.csv."


def _plot_duration(book, rows):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(
        2, 2, figsize=(WIDTH, 6.45), layout="constrained", sharex=True, sharey=True
    )
    handles = {}
    points = [
        v * 100 for r in rows if r["value"] is not None for v in (r["left"], r["right"])
    ]
    if not points or min(points) <= 0:
        raise ValueError("Logarithmic axes require positive paired errors.")
    bounds = (min(min(points) * 0.83, 1.2), max(max(points) * 1.2, 510))
    for ax, (model, hz) in zip(axes.flat, GROUPS, strict=True):
        group = [r for r in rows if r["hz"] == hz and r["model"] == model]
        complete = [r for r in group if r["value"] is not None]
        ax.set_title(f"{_label(model, hz)}  ·  {len(complete)}/{len(group)}")
        ax.set(xscale="log", yscale="log", xlim=bounds, ylim=bounds, aspect="equal")
        ticks = [2, 5, 10, 20, 50, 100, 200, 500]
        ax.set_xticks(ticks, ticks)
        ax.set_yticks(ticks, ticks)
        ax.grid(color=".86", lw=0.55)
        (handles["Gleicher Fehler"],) = ax.plot(bounds, bounds, "--", lw=0.9, c="0.3")
        for level, color, marker, label in zip(
            LEVELS, ("25", "50"), ("o", "D"), ("Ref", "Ref/4"), strict=True
        ):
            part = [r for r in complete if r["level"] == level]
            handles[label] = ax.scatter(
                [r["right"] * 100 for r in part],
                [r["left"] * 100 for r in part],
                color=COLORS[color],
                marker=marker,
                s=16,
                edgecolors="white",
                linewidth=0.45,
                zorder=3,
            )
            if (model, hz, level) == ("ar1", 200, "reference"):
                for r in part:
                    if r["block"] in (3, 27):
                        first = r["block"] == 3
                        ax.annotate(
                            f"B{r['block']}",
                            (r["right"] * 100, r["left"] * 100),
                            xytext=(3, 3) if first else (-4, -8),
                            textcoords="offset points",
                            ha="left" if first else "right",
                            fontsize=8,
                        )
    fig.supxlabel("Relativer L₂-Fehler E64 (%)", fontsize=9)
    fig.supylabel("Relativer L₂-Fehler E4096 (%)", fontsize=9)
    _legend(fig, handles)
    book.figure(
        "duration_blocks",
        fig,
        rows,
        page=(39, 40),
        number=3,
        title="Gepaarte Kurvenfehler bei 64 und 4096 Sekunden Hintergrund",
        source=PAIR_SOURCE,
        rule="Je Pegel ein Punkt pro vollständigem Paar. Beide Achsen logarithmisch, Werte in Prozent. Titel nennen vollständige und geplante Paare beider Pegel. B3 und B27 sind die im Text erläuterten Extremfälle bei 200 Hz, AR(1), Referenzpegel.",
    )


def _plot_interaction(book, rows):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 4, figsize=(WIDTH, 6.6), layout="constrained")
    handles = {}
    values = [r["value"] for r in rows if r["value"] is not None]
    span = max(values) - min(values)
    bounds = (min(values) - span * 0.09, max(values) + span * 0.09)
    zoom = 0.25
    for hz, panels in zip((200, 250), (axes[:2], axes[2:]), strict=True):
        group = [r for r in rows if r["hz"] == hz]
        central = [
            r for r in group if r["value"] is not None and abs(r["value"]) <= zoom
        ]
        book.metric(
            f"interaction.zoom.{hz}",
            len(central),
            page=(43, 44),
            label=f"{hz} Hz, AR(1) · Änderungen im Ausschnitt",
            rule="Vollständige Vierergruppen mit −0,25 ≤ I ≤ 0,25",
            source=PAIR_SOURCE,
            unit="Blöcke",
            evidence="digital/plot_interaction_blocks.csv",
            expected={200: "23", 250: "22"}[hz],
        )
        for detail, ax in enumerate(panels):
            ax.set_title(
                f"{hz} Hz\n" + ("Ausschnitt" if detail else "Gesamt"), fontsize=9
            )
            ax.set_xlim((-zoom, zoom) if detail else bounds)
            ax.set_ylim(len(group) + 0.6, 0.4)
            ax.set_yticks(range(1, len(group) + 1))
            ax.tick_params(axis="y", labelleft=not detail, length=0)
            if detail:
                ax.set_xticks([-zoom, 0, zoom], [fmt(-zoom, 2), "0", fmt(zoom, 2)])
            else:
                ax.set_xticks([-2, 0, 2, 4])
            ax.axvline(0, color="0.33", lw=0.8)
            ax.spines["left"].set_visible(False)
            for r in group:
                block, x = r["block"], r["value"]
                if not block % 2:
                    ax.axhspan(block - 0.5, block + 0.5, zorder=-2, color=".93", lw=0)
                if x is None:
                    ax.text(
                        0,
                        block,
                        "fehlt",
                        fontsize=8,
                        ha="center",
                        va="center",
                        backgroundcolor="white",
                    )
                elif not detail or abs(x) <= zoom:
                    label, color, marker = _direction(x)
                    ax.hlines(block, 0, x, color=color, lw=1)
                    handles[label] = ax.scatter(
                        x, block, color=color, marker=marker, s=17, zorder=4
                    )
    axes[0].set_ylabel("Versuchsblock")
    fig.supxlabel("Änderung der Fehlerdifferenz I (dimensionslos)", fontsize=9)
    _legend(fig, handles)
    book.figure(
        "interaction_blocks",
        fig,
        rows,
        page=(43, 44),
        number=4,
        title="Änderung der Fehlerdifferenz unter AR(1)",
        source=PAIR_SOURCE,
        rule="I = D(Ref/4) − D(Ref) mit D = L₂₅(E4096) − L₂₅(E64). Negative Werte verschieben D zugunsten von E4096. Leere Zeilen im Ausschnitt liegen außerhalb von [−0,25, +0,25].",
    )


def _direction(value):
    if value is None:
        return "Fehlt", COLORS["O"], "x"
    if value < 0:
        return "Negativ", COLORS["25"], "o"
    if value > 0:
        return "Positiv", COLORS["50"], "^"
    return "Gleich", COLORS["O"], "s"


def _plot_weighted(book, rows):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 1, figsize=(WIDTH, 4.35), layout="constrained")
    methods = ("K", "E64", "E512", "E4096")
    handles = {}
    for hz, ax in zip((200, 250), axes, strict=True):
        group = [r for r in rows if r["hz"] == hz]
        ax.set_title(f"{hz} Hz  ·  AR(1)")
        ax.set_xlim(0.5, 30.5)
        ax.set_ylim(7.5, -0.5)
        ax.set_yticks(
            range(8),
            [f"{label}  ·  {m}" for label in ("Ref", "Ref/4") for m in methods],
        )
        ax.set_xticks(range(1, 31))
        ax.tick_params(length=0)
        for start in range(1, 31, 10):
            ax.axvspan(start - 0.5, start + 4.5, color=".92", zorder=-1)
        ax.axhline(3.5, lw=0.7, c=".5")
        for r in group:
            y = LEVELS.index(r["level"]) * len(methods) + methods.index(
                r["contrast"].split("-")[0]
            )
            label, color, marker = _direction(r["value"])
            legend = {
                "Negativ": "Kleiner als O",
                "Positiv": "Größer als O",
                "Gleich": "Gleich O",
                "Fehlt": "Paar fehlt",
            }[label]
            (handles[legend],) = ax.plot(
                r["block"], y, marker=marker, color=color, ms=4, linestyle="none"
            )
    fig.supxlabel("Versuchsblock", fontsize=9)
    _legend(fig, handles)
    book.figure(
        "weighted_blocks",
        fig,
        rows,
        page=(47, 48),
        number=5,
        title="Gewichtete Varianten gegenüber O unter AR(1)",
        source=PAIR_SOURCE,
        rule="Vorzeichen von L₂₅(gewichtet) − L₂₅(O). Bei negativem Wert ist die gewichtete Variante genauer. Fehlende Paare sind gekennzeichnet.",
    )


def _cells(book):
    """Match the two tables by row and duration labels in the pinned PDF only."""
    if not book.pdf_pages:
        return
    columns = {
        "covariance": [f"e{s}" for s in DURATIONS] + [f"n{x}_{y}" for x, y in STEPS],
        "shrinkage": [f"a{i}" for i in range(len(inputs.ALPHAS))] + ["n"],
    }
    alpha_labels = [f"{a:g}".replace(".", ",") for a in inputs.ALPHAS]
    has_alpha_header = any(
        line.split()[2:-1] == alpha_labels for line in book.pdf_pages[37].splitlines()
    )
    extracted = {}
    for page in (35, 36, 37):
        for line in book.pdf_pages[page].splitlines():
            fields = line.split()
            if len(fields) < 2:
                continue
            first, second, *values = fields
            if page in (35, 36) and first.endswith("Hz") and second in MODELS.values():
                key, row = "covariance", f"{first[:-2]}.{second}"
            elif (
                page == 37
                and first in MODELS.values()
                and second.endswith("s")
                and has_alpha_header
            ):
                key, row = "shrinkage", f"{first}.{second[:-1]}"
            else:
                continue
            extracted.setdefault((key, row), []).append((page, values))

    for key, names in columns.items():
        for row in book.tables[key]:
            code = row["id"]
            matches = extracted.get((key, code), [])
            if len(matches) != 1 or len(matches[0][1]) != len(names):
                book.issue(
                    f"{key}.{code}",
                    "Keine eindeutige Zuordnung der Tabellenzeile im PDF.",
                    page=37 if key == "shrinkage" else (35, 36),
                    need="Spalten und Werte von Hand abgleichen.",
                )
                continue
            page, values = matches[0]
            for name, value in zip(names, values, strict=True):
                book.cell(f"{key}.{code}.{name}", value, page)


def build(book, reports):
    rows = replay(reports, book.root)
    book.data(
        "covariance_checks",
        rows,
        "Nachgerechnete Kovarianzdiagnostik je Paket inklusive Formelausfällen. σ = 0,05 in 002 separat, teils wiederverwendet. Dauer in s, relativer Frobeniusfehler als Anteil. Die Scores enthalten log det plus mittlere Quadratik.",
    )
    blocks = _group(rows)
    _tables(book, rows, blocks)
    _cells(book)
    _text(book, rows, blocks)
    _plot_covariance(book, blocks)
    pairs = [p for p in book.datasets["synthetic_pairs"] if p["series"] == "matrix"]
    _plot_duration(book, [p for p in pairs if p["contrast"] == "E4096-E64"])
    ar = [p for p in pairs if p["model"] == "ar1"]
    _plot_interaction(book, [p for p in ar if p["contrast"] == "I"])
    _plot_weighted(book, [p for p in ar if p["contrast"].endswith("-O")])
