"""Rebuild the registered K window contrasts, supplemental proofs and exhibits."""

import json
import math
import statistics
from collections import Counter

import verify_window_rank as independent
import window_assessment
import window_rank

from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study_assessment as main
from ringdown_sr import main_study_inputs as inputs
from ringdown_sr.noise_pilot_assessment import evaluate_tree

from .packages import costrow
from .style import COLORS, MARKERS, WIDTH

SOURCE = "Fenstervergleich Manjaro 001, final/results.json, records, K am Referenzpegel"
RULE = (
    "Δ = L₂₅(50 ms) − L₂₅(25 ms) innerhalb desselben Blocks. "
    "Negative Differenzen begünstigen 50 ms, Gleichstand bei exakt null. "
    "Nur vollständige Paare für die Statistik. "
    "Primär ist das Hauptraster unter AR(1), weißes Rauschen ist deskriptiv."
)
EVIDENCE = "digital/window_blocks.csv"
ROLES = {
    "main": "Hauptraster",
    "training": "Messung",
    "support": "Stützraster",
    "endpoints": "Ränder",
}
IDS = {"ar1": "AR1", "white": "weiß"}
WAVE = {
    int(parameters["frequency_hz"]): name for name, parameters in inputs.SIGNALS.items()
}


def _group(signal, noise):
    return f"{int(inputs.SIGNALS[signal]['frequency_hz'])}.{IDS[noise]}"


def _block_rows(records):
    """Keep both endpoints and their separate unavailability reasons."""
    for r in records:
        for role, name in ROLES.items():
            entry = r["deltas"][role]
            baseline = r["deltas"]["main"]["value"]
            delta = entry["value"]
            change = (
                None
                if baseline is None or delta is None
                else (baseline < 0 < delta or delta < 0 < baseline)
            )
            yield {
                "case_id": r["case_id"],
                "group": _group(r["signal"], r["noise"]),
                "short_use": f"window.{r['case_id']}.short",
                "long_use": f"window.{r['case_id']}.long",
                "signal": r["signal"],
                "noise": r["noise"],
                "block": int(r["case_id"].split("-")[-1]),
                "grid": role,
                "grid_label": name,
                "points": r["short"]["common_references"][role]["time_s"]["shape"][0],
                "short": entry["short"],
                "long": entry["long"],
                "delta": delta,
                "reason": entry["reason"],
                "short_reason": r["short"]["errors"][role]["relative_l2_reason"]
                or r["short"]["reason"],
                "long_reason": r["long"]["errors"][role]["relative_l2_reason"]
                or r["long"]["reason"],
                "sign_change": change,
            }


def _long_row(r):
    errors = r["long"]["errors"]
    return {
        "case_id": r["case_id"],
        "group": _group(r["signal"], r["noise"]),
        "full": errors["full"]["relative_l2"],
        "rms_late": errors["extra"]["rms_over_amplitude"],
        "max_late": errors["extra"]["max_over_amplitude"],
        "rms_measured": errors["extra_training"]["rms_over_amplitude"],
        "max_measured": errors["extra_training"]["max_over_amplitude"],
        "reason": r["long"]["reason"],
        **{
            f"error_{k}ms": edge["max_over_amplitude"]
            for k, edge in r["long"]["edges_ms"].items()
        },
    }


def _paired_mean(stats, arm):
    values = [e[arm] for e in stats["values"] if e["value"] is not None]
    return statistics.fmean(values) if values else None


def _tables(book, summary, extended):
    primary_rows, availability, precision = [], [], []
    grids, all_grids, late, edges = [], [], [], []
    fields = (
        "negative",
        "positive",
        "mean",
        "median",
        "sample_sd",
        "minimum",
        "maximum",
    )
    for noise in IDS:
        for signal in WAVE.values():
            group = _group(signal, noise)
            section = summary["signals"][signal]["models"][noise]
            contrasts = section["contrasts"]
            s = contrasts["main"]
            primary_rows.append(
                {
                    "id": group,
                    "pairs": f"{s['available']}/{s['planned']}",
                    **{k: s[k] for k in fields},
                }
            )
            p = s["pair_availability"]
            availability.append(
                {
                    "id": group,
                    "planned": s["planned"],
                    "pairs": s["available"],
                    "only_short": p["only_short_available"],
                    "only_long": p["only_long_available"],
                    "neither": p["both_unavailable"],
                    "ties": s["equal"],
                }
            )
            iv = s["interval"] or {}
            precision.append(
                {
                    "id": group,
                    "short": _paired_mean(s, "short"),
                    "long": _paired_mean(s, "long"),
                    "mcse": s["mcse"],
                    "lower": iv.get("lower"),
                    "upper": iv.get("upper"),
                    "range": s["range"],
                }
            )
            grid_row = {"id": group, "pairs": s["available"]}
            for role, grid_name in ROLES.items():
                contrast = contrasts[role]
                grid_row[role + "_count"] = contrast["negative"]
                grid_row[role + "_median"] = contrast["median"]
                if role != "main":
                    additional = ("planned", "available", *fields, "equal", "range")
                    all_grids.append(
                        {
                            "id": f"{group}.{grid_name}",
                            **{k: contrast[k] for k in additional},
                        }
                    )
            grids.append(grid_row)
            ext = section["long_errors"]
            edges.append(
                {
                    "id": group,
                    "n": ext["extra_training"]["max_over_amplitude"]["available"],
                    "peak": ext["extra_training"]["max_over_amplitude"]["median"],
                    **{
                        field: statistics.median(
                            r[field]
                            for r in extended
                            if r["group"] == group and r[field] is not None
                        )
                        for field in ("error_0ms", "error_25ms", "error_50ms")
                    },
                }
            )
            late.append(
                {
                    "id": group,
                    "n": ext["full"]["available"],
                    "full": ext["full"]["median"],
                    "rms_late": ext["extra"]["rms_over_amplitude"]["median"],
                    "max_late": ext["extra"]["max_over_amplitude"]["median"],
                    "rms_measured": ext["extra_training"]["rms_over_amplitude"][
                        "median"
                    ],
                }
            )
    meta = {
        "source": SOURCE + ", short/long.errors[Raster].relative_l2",
        "evidence": EVIDENCE,
    }
    book.table(
        "window_delta",
        "Gepaarte Differenzen bei Verlängerung des Suchfensters mit K",
        primary_rows,
        labels={
            "id": "Hz · Rauschen",
            "pairs": "Paare",
            "negative": "Δ < 0",
            "positive": "Δ > 0",
            "mean": "Mittel",
            "median": "Median",
            "sample_sd": "s",
            "minimum": "Min.",
            "maximum": "Max.",
        },
        page=59,
        number=19,
        rule=RULE
        + " Spalte Paare in der Reihenfolge verfügbar/geplant. s ist die Stichprobenstandardabweichung.",
        **meta,
    )
    book.table(
        "window_availability",
        "Verfügbarkeit beider K-Ausgaben für das Hauptraster",
        availability,
        labels={
            "id": "Hz · Rauschen",
            "planned": "Geplant",
            "pairs": "Beide",
            "only_short": "Nur 25 ms",
            "only_long": "Nur 50 ms",
            "neither": "Keine",
            "ties": "Δ = 0",
        },
        main=False,
        rule=RULE,
        **meta,
    )
    book.table(
        "window_precision",
        "Mittel von L₂₅ und Unsicherheit der mittleren Differenz",
        precision,
        labels={
            "id": "Hz · Rauschen",
            "short": "25 ms",
            "long": "50 ms",
            "mcse": "MCSE",
            "lower": "Untere Grenze",
            "upper": "Obere Grenze",
            "range": "Spannweite Δ",
        },
        main=False,
        rule=RULE
        + " Nur bei allen 30 AR(1)-Paaren MCSE = s/√30 und approximatives zweiseitiges 97,5-%-t-Intervall für den Mittelwert von Δ mit 29 Freiheitsgraden. Bonferroni für beide primären Vergleiche.",
        **meta,
    )
    book.table(
        "window_grids",
        "K-Verlängerung auf den vier Rastern der ersten 25 ms",
        grids,
        page=(61, 62),
        number=20,
        labels={
            "id": "Hz · Rauschen",
            "pairs": "Paare",
            **{
                k + suffix: f"{label} {name}"
                for k, label in ROLES.items()
                for suffix, name in (("_count", "Δ < 0"), ("_median", "Median"))
            },
        },
        rule=RULE
        + " Die beiden Randpunkte sind 0 und 25 ms. Auf jedem Raster ist der Nenner die Norm des Reinsignals auf diesem Raster.",
        **meta,
    )
    book.table(
        "window_grid_details",
        "Verteilung der gepaarten Differenzen auf den drei ergänzenden Rastern",
        all_grids,
        main=False,
        rule=RULE,
        labels={
            "id": "Hz · Rauschen · Raster",
            "planned": "Plan",
            "available": "Paare",
            "negative": "Δ < 0",
            "positive": "Δ > 0",
            "equal": "Δ = 0",
            "mean": "Mittel",
            "median": "Median",
            "sample_sd": "s",
            "minimum": "Min.",
            "maximum": "Max.",
            "range": "Spanne",
        },
        **meta,
    )
    book.table(
        "window_late",
        "Mediane der Vollfenster- und Spätfehler bei 50 ms",
        late,
        labels={
            "id": "Hz · Rauschen",
            "n": "Formeln",
            "full": "L₂ über 50 ms",
            "rms_late": "RMSE/A Prüfung",
            "max_late": "Max./A Prüfung",
            "rms_measured": "RMSE/A Messung",
        },
        page=62,
        number=21,
        rule="Alle verfügbaren langen Formeln, auch ohne kurze Auswahl. L₂ relativ auf 2.048 Prüfzeiten. Spätfehler jeweils auf 1.024 Prüfzeiten oder 102 Messzeiten der zweiten Hälfte, normiert mit A = 1.",
        source=SOURCE + ", long.errors.full, extra, extra_training",
        evidence="digital/window_extended.csv",
    )

    book.table(
        "window_edges",
        "Späte Messzeiten und einzelne Ränder bei 50 ms",
        edges,
        labels={
            "id": "Hz · Rauschen",
            "n": "Formeln",
            "peak": "Max./A Messung",
            "error_0ms": "0 ms",
            "error_25ms": "25 ms",
            "error_50ms": "50 ms",
        },
        rule="Median je Gruppe über die verfügbaren langen Formeln. Je Formel größter absoluter Fehler an den 102 späten Messzeiten sowie die Beträge der Fehler an drei Randpunkten, jeweils geteilt durch A = 1.",
        source=SOURCE + ", long.errors.extra_training und long.edges_ms",
        main=False,
        evidence="digital/window_extended.csv",
    )


def _rank_rows(records):
    """Use both existing certificate generation and the independent interval verifier."""
    iv = independent.MPIntervalContext()
    iv.dps = 80
    independent.controls(iv)
    counts, holes, lines = Counter(), Counter(), []
    for record in records:
        cid = record["case_id"]
        for side, length in (("short", 25), ("long", 50)):
            arm = record[side]
            if arm["candidate"] is None:
                continue
            tree = arm["candidate"]["tree"]
            proof = window_rank.check(tree, long=side == "long")
            independent.rank(iv, tree, proof, side, cid, counts)
            independent.domains(
                iv, tree, arm["proofs"], proof["denominators"], side, cid, holes, lines
            )
            for interval, witness in proof["denominators"].items():
                old = arm["proofs"][interval]
                yield {
                    "case_id": cid,
                    "search_ms": length,
                    "end_ms": 25 if interval == "common" else 50,
                    "tree_sha256": proof["tree_sha256"],
                    "original_family": old["original_family"]["status"],
                    "original_domain": old["domain"]["status"],
                    "denominator": witness["status"],
                    "denominator_witness": json.dumps(witness, sort_keys=True),
                    "family_posthoc": proof["status"],
                    **{
                        grid: cert["status"]
                        for grid, cert in proof["certificates"].items()
                    },
                    "rank_evidence": json.dumps(proof["certificates"], sort_keys=True),
                }


def _domain(rows, search, end):
    selected = [r for r in rows if (r["search_ms"], r["end_ms"]) == (search, end)]
    counts = Counter(r["original_domain"] for r in selected)
    if set(counts) - {"defined_everywhere", "nonremovable_singularities", "unresolved"}:
        raise ValueError("Unexpected original window domain status")
    return {
        "id": f"{search} / 0–{end}",
        "n": len(selected),
        "defined": counts["defined_everywhere"],
        "nonremovable": counts["nonremovable_singularities"],
        "open": counts["unresolved"],
        "confirmed": sum(
            r["original_domain"] == "unresolved" and r["denominator"] == "proven_zero"
            for r in selected
        ),
    }


def _proofs(book, records):
    rows = list(_rank_rows(records))
    book.data(
        "window_proofs",
        rows,
        "K je Originalbaum und Prüfbereich. Ursprüngliche Familien- und Domainprüfung, nachträglich MPFR-Rangprüfung auf zwei Rastern und Nullstellennachweise mit unabhängiger mpmath-Intervallprüfung. Exakte Bruchgrenzen in hexadezimaler Form.",
    )
    domains = [_domain(rows, *p) for p in ((25, 25), (50, 25), (50, 50))]
    source = SOURCE + ", short/long.proofs, candidate.tree, window_rank.check"
    evidence = "digital/window_proofs.csv"
    book.table(
        "window_domain",
        "Definitionsbereich der unveränderten K-Formeln",
        domains,
        page=(63, 64),
        number=22,
        labels={
            "id": "Suche / Prüfung (ms)",
            "n": "Formeln",
            "defined": "Definiert",
            "nonremovable": "Nicht hebbar",
            "open": "Offen",
            "confirmed": "Davon Lücke belegt",
        },
        source=source,
        evidence=evidence,
        rule="Erstbefund je Formel und Bereich. Letzte Spalte zählt nur anfangs offene Fälle mit nachträglichem Vorzeichenwechsel eines stetigen Nenners. Das entscheidet weder Hebbarkeit noch Anzahl der Lücken.",
    )
    common = [r for r in rows if r["end_ms"] == 25]
    for ms, expected in ((25, "13"), (50, "4")):
        book.metric(
            f"window_initial_exclusions_{ms}",
            sum(
                r["search_ms"] == ms and r["original_family"] == "proven_nonmember"
                for r in common
            ),
            label=f"Ursprüngliche Familienausschlüsse bei {ms} ms",
            page=64,
            expected=expected,
            source=source,
            evidence=evidence,
            rule="Erstbefund proven_nonmember auf dem gemeinsamen Bereich.",
        )
    book.metric(
        "window_both_determinants",
        sum(r["hankel"] == r["sum_grid"] == "excluded" for r in common),
        label="K-Formeln mit nachträglichem Ausschluss auf beiden Rastern",
        page=64,
        expected="157",
        source=source,
        evidence=evidence,
        rule="Beide Determinantenintervalle schließen null aus. Je Formel nur den gemeinsamen Bereich zählen.",
    )
    book.metric(
        "window_total_holes",
        sum(
            r["end_ms"] == 50
            and (
                r["original_domain"] == "nonremovable_singularities"
                or r["denominator"] == "proven_zero"
            )
            for r in rows
        ),
        label="Lange K-Formeln mit belegter Lücke über 50 ms",
        page=64,
        expected="18",
        source=source,
        evidence=evidence,
        rule="Jede Formel mit ursprünglicher nicht hebbarer Singularität oder nachgewiesener Nennernullstelle nur einmal zählen.",
    )


def _peak_rows(record):
    """Locate the peak in the unrounded original main-grid evaluation."""
    arrays = inputs.common_for_case(
        inputs.derive_common_inputs()[0], {"signal_id": record["signal"]}
    )
    times, truth = arrays["main_time_s"], arrays["main_truth"]
    for side, ms in (("short", 25), ("long", 50)):
        arm = record[side]
        references = {
            "time_s": sources.fingerprint(times),
            "truth": sources.fingerprint(truth),
        }
        sources._same(
            references, arm["common_references"]["main"], "Wrong window peak grid"
        )
        prediction = evaluate_tree(arm["candidate"]["tree"], times)
        sources._same(
            main.curve_metrics(prediction, truth, 1.0),
            arm["errors"]["main"],
            "Wrong window peak formula",
        )
        residual = prediction - truth
        squared = residual**2
        total = math.fsum(squared)
        peak = int(squared.argmax())
        for j, t in enumerate(times):
            yield {
                "case_id": record["case_id"],
                "search_ms": ms,
                "index_zero_based": j,
                "time_s": float(t),
                "truth": float(truth[j]),
                "prediction": float(prediction[j]),
                "squared_error": float(squared[j]),
                "share_pct": 100 * float(squared[j]) / total,
                "peak": j == peak,
            }


def _text(book, summary, records, blocks, extended):
    def metric(
        key, value, page, label, rule, expected="", digits=5, unit="", evidence=EVIDENCE
    ):
        book.metric(
            "window_" + key,
            value,
            label=label,
            page=page,
            source=SOURCE,
            rule=rule,
            expected=expected,
            digits=digits,
            unit=unit,
            evidence=evidence,
        )

    def contrast(hz, noise="ar1"):
        return summary["signals"][WAVE[hz]]["models"][noise]["contrasts"]["main"]

    for hz, noise, page, expected in (
        (200, "ar1", 59, "23/30"),
        (200, "white", 61, "8/10"),
        (250, "white", 61, "9/10"),
    ):
        stats = contrast(hz, noise)
        label = "AR(1)" if noise == "ar1" else "weiß"
        metric(
            f"improved_{hz}_{noise}",
            f"{stats['negative']}/{stats['available']}",
            page,
            f"{hz} Hz, {label} · Paare mit kleinerem Fehler bei 50 ms",
            RULE
            + f" Gruppe {hz}.{IDS[noise]}, grid = main, Δ < 0 / vollständige Paare.",
            expected,
        )
    for hz, page, expected in ((200, 60, "−0,05240"), (250, 61, "0,00292")):
        metric(
            f"paired_delta_{hz}",
            contrast(hz)["mean"],
            page,
            f"{hz} Hz, AR(1) · mittleres Δ",
            RULE,
            expected,
        )
    primary = contrast(200)
    interval = primary["interval"]
    for key, label, value, expected in [
        ("mcse", "Monte-Carlo-Standardfehler", primary["mcse"], "0,01856"),
        ("lower", "Untere Intervallgrenze", interval["lower"], "−0,09627"),
        ("upper", "Obere Intervallgrenze", interval["upper"], "−0,00853"),
    ]:
        metric(
            key,
            value,
            60,
            f"200 Hz, AR(1) · {label}",
            RULE
            + " MCSE = s/√30. Zweiseitiges 97,5-%-t-Intervall, 29 Freiheitsgrade und Bonferroni für zwei Primärvergleiche.",
            expected,
        )
    metric(
        "mean_points",
        100 * primary["mean"],
        60,
        "200 Hz, AR(1) · mittlere Änderung",
        RULE + " Mittelwert von Δ mal 100.",
        digits=2,
        unit="Prozentpunkte",
    )
    for hz, short, long in ((200, "22,77", "17,53"), (250, "21,51", "21,80")):
        stats = contrast(hz)
        for side, ms, expected in (("short", 25, short), ("long", 50, long)):
            metric(
                f"paired_{hz}_{ms}",
                100 * _paired_mean(stats, side),
                59,
                f"{hz} Hz, AR(1) · L₂₅ bei {ms} ms",
                RULE + " Arithmetisches Mittel des Einzelarms in Prozent.",
                expected,
                2,
                "%",
            )
    for block, expected in ((19, "−0,39244"), (25, "−0,37191")):
        cid = f"{WAVE[200]}-ar1-{block}"
        metric(
            f"delta_{block}",
            records[cid]["deltas"]["main"]["value"],
            60,
            f"{cid} · Δ",
            RULE,
            expected,
        )
    total = math.fsum(e["value"] for e in primary["values"])
    subset = math.fsum(
        records[f"{WAVE[200]}-ar1-{i}"]["deltas"]["main"]["value"] for i in (19, 25)
    )
    metric(
        "two_share",
        100 * subset / total,
        60,
        "200 Hz, AR(1) · Beitrag der Blöcke 19 und 25",
        "Summe der beiden Δ geteilt durch die vorzeichenbehaftete Summe aller Δ, in Prozent.",
        "48,62",
        2,
        "%",
    )
    missing = {("short", 18): "18", ("short", 28): "28", ("long", 12): "12"}
    for row in blocks:
        if row["grid"] != "main" or row["delta"] is not None:
            continue
        cid = row["case_id"]
        for side, ms in (("short", 25), ("long", 50)):
            if row[side] is None:
                metric(
                    f"missing_{ms}_{row['block']}",
                    row["block"],
                    60,
                    f"{cid} · fehlende K-Auswahl {ms} ms",
                    "Blockkennung aus case_id. Begründung aus " + side + ".reason.",
                    missing[(side, row["block"])],
                    0,
                )
                if side == "long":
                    (member,) = records[cid]["package"]["reference_width_members"]
                    metric(
                        "width_member",
                        member + 1,
                        60,
                        f"{cid} · Suchstart mit zu breiter Referenz",
                        "package.reference_width_members, Index plus eins.",
                        "3",
                        0,
                    )
    for i in (15, 23, 16, 25):
        cid = f"{WAVE[250]}-ar1-{i}"
        value = records[cid]["deltas"]["main"]["value"] * 100
        decrease = i in (15, 23)
        if not (value < -129 if decrease else value > 126):
            book.issue(
                "window_threshold_" + str(i),
                f"Die für {cid} genannte Schwelle in Prozentpunkten wurde nicht überschritten.",
                page=61,
            )
        metric(
            f"delta_points_{i}",
            value,
            61,
            f"{cid} · Änderung",
            RULE
            + " Δ mal 100. Geprüfte Aussage im Text "
            + ("Δ < −129" if decrease else "Δ > 126")
            + " Prozentpunkte.",
            digits=2,
            unit="Prozentpunkte",
        )
    for hz, noise, block, role, page, short, long in (
        (200, "white", 10, "main", 61, "1573,36", "10,13"),
        (250, "white", 4, "main", 61, "265,94", "11,82"),
        (200, "ar1", 19, "main", 62, "188,20", "148,96"),
        (200, "ar1", 19, "support", 62, "24,12", "140,89"),
    ):
        cid = f"{WAVE[hz]}-{noise}-{block:02}"
        for side, ms, expected in (("short", 25, short), ("long", 50, long)):
            metric(
                f"single_{hz}_{block}_{role}_{ms}",
                records[cid]["deltas"][role][side] * 100,
                page,
                f"{cid} · {ROLES[role]} bei {ms} ms",
                f"{side}.errors.{role}.relative_l2 mal 100.",
                expected,
                2,
                "%",
            )
    metric(
        "complete",
        sum(row["grid"] == "main" and row["delta"] is not None for row in blocks),
        61,
        "Vollständige K-Paare",
        "Alle Blöcke mit beiden endlichen Hauptfehlern und endlicher Differenz.",
        "77",
        0,
    )
    for role, expected in (("training", "8"), ("support", "3"), ("endpoints", "37")):
        changes = [r for r in blocks if r["grid"] == role and r["sign_change"]]
        metric(
            "flip_" + role,
            len(changes),
            (61, 62) if role == "support" else 61,
            "Vorzeichenwechsel · " + ROLES[role],
            "Entgegengesetzte strikte Vorzeichen von Δ auf dem Hauptraster und dem Vergleichsraster im selben Block.",
            expected,
            0,
        )
    for key, label, quantity, expected in [
        (
            "available_long",
            "Verfügbare lange Formeln",
            sum(r["full"] is not None for r in extended),
            "79",
        ),
        (
            "long_only",
            "Verfügbare lange Formeln ohne kurze Ausgabe",
            sum(
                r["grid"] == "main" and r["short"] is None and r["long"] is not None
                for r in blocks
            ),
            "2",
        ),
    ]:
        metric(
            key,
            quantity,
            62,
            label,
            "Alle K-Blöcke mit verfügbarer langer Formel. Bei fehlendem kurzem Partner bleibt die lange Bewertung erhalten.",
            expected,
            0,
        )
    peaks = list(_peak_rows(records[WAVE[200] + "-ar1-19"]))
    book.data(
        "window_peak",
        peaks,
        "200 Hz AR(1), Block 19. Alle 1.024 Hauptprüfwerte je Suche und Einzelanteile an der Fehlerquadratsumme. Größte Verbesserung auf dem Hauptraster mit Richtungswechsel am Stützraster.",
    )
    for row in peaks:
        if row["peak"]:
            ms = row["search_ms"]
            metric(
                f"peak_share_{ms}",
                row["share_pct"],
                62,
                f"200 Hz, AR(1), Block 19 · größter Anteil bei {ms} ms",
                "Größte quadratische Abweichung dividiert durch die Fehlerquadratsumme auf dem Hauptraster, mal 100.",
                "81,07" if ms == 25 else "3,70",
                2,
                "%",
                "digital/window_peak.csv",
            )
            if ms == 25:
                metric(
                    "peak_time",
                    1000 * row["time_s"],
                    62,
                    "200 Hz, AR(1), Block 19 · Zeitpunkt der größten Abweichung bei 25 ms",
                    "Prüfzeit des Maximums der quadrierten Einzelabweichungen, mal 1.000.",
                    "22,82311",
                    5,
                    "ms",
                    "digital/window_peak.csv",
                )
    for key, name, expected in (
        ("max_late", "Prüfzeiten", "7"),
        ("max_measured", "Messzeiten", "0"),
    ):
        metric(
            "above_" + key,
            sum(r[key] is not None and r[key] > 1 for r in extended),
            62,
            "Spätfehler über A · " + name,
            "Anzahl langer Formeln mit maximalem absolutem Fehler geteilt durch A > 1 in der zweiten Fensterhälfte.",
            expected,
            0,
            evidence="digital/window_extended.csv",
        )


def _times(book, records):
    totals = {}
    uses = [r for r in book.datasets["uses"] if r["series"] == "window"]
    for ms in (25, 50):
        group = [r for r in uses if r["ms"] == ms]
        if len(group) != len(records) or {r["case_id"] for r in group} != {
            r["case_id"] for r in records
        }:
            raise ValueError("Incomplete window costs")
        stats = costrow("window", group)
        totals[ms] = stats["worker_h"]
        for key, label, v, unit, expected in (
            ("starts", "Suchstarts", stats["starts"], "Starts", "320"),
            (
                "wall",
                "Workerzeit",
                stats["worker_h"],
                "h",
                "26,63" if ms == 25 else "38,39",
            ),
            ("cpu", "CPU-Zeit", stats["cpu_h"], "h", "26,52" if ms == 25 else "38,27"),
            (
                "calls",
                "Callback-Aufrufe",
                stats["callbacks"] / 1e9,
                "Mrd.",
                "8,60" if ms == 25 else "7,65",
            ),
        ):
            book.metric(
                f"window_{key}_{ms}",
                v,
                label=f"K · {label} bei {ms} ms",
                page=64,
                source=SOURCE
                + ", short.costs und package.costs sowie matrix.records[].search_calls",
                rule="Je Länge einschließlich Ausfällen summiert. Sekunden durch 3.600, CPU als User plus System, Aufrufe in Milliarden. Kurze Pakete bereits verbucht.",
                expected=expected,
                digits=2,
                unit=unit,
                evidence="digital/uses.csv",
            )
    book.metric(
        "window_wall_change",
        100 * (totals[50] / totals[25] - 1),
        label="K · relative Änderung der Workerzeit",
        page=64,
        source=SOURCE,
        rule="Summierte Workerzeit 50 ms durch summierte Workerzeit 25 ms, minus eins, mal 100.",
        expected="44,1",
        digits=1,
        unit="%",
        evidence="digital/uses.csv",
    )


def _figure(book, blocks):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FixedLocator, NullLocator

    offsets = {
        "200.AR1": {19: (-9, 6), 25: (4, 0)},
        "250.AR1": {15: (-4, -3), 23: (-4, 5), 16: (-4, 0), 25: (4, -1)},
        "200.weiß": {8: (0, -10), 10: (-5, 5)},
        "250.weiß": {4: (4, 6)},
    }
    fig, axes = plt.subplots(2, 2, layout="constrained", figsize=(WIDTH, 5.25))
    points = []
    for i, noise in enumerate(IDS):
        style = ("25", "50")[i]
        for j, hz in enumerate(WAVE):
            ax = axes[i, j]
            group = _group(WAVE[hz], noise)
            planned = [r for r in blocks if r["group"] == group and r["grid"] == "main"]
            complete = [r for r in planned if r["delta"] is not None]
            limits = (3.5, (250, 2500)[i])
            ticks = ([5, 10, 20, 50, 100, 200], [5, 10, 50, 200, 500, 2000])[i]
            ax.set(xscale="log", yscale="log", xlim=limits, ylim=limits)
            for axis in (ax.xaxis, ax.yaxis):
                axis.set_major_locator(FixedLocator(ticks))
                axis.set_minor_locator(NullLocator())
                axis.set_major_formatter("{x:g}")
            ax.grid(True, color="0.84", lw=0.55)
            model = ("AR(1)", "weiß")[i]
            ax.set_title(
                f"{hz} Hz · {model} · {len(complete)}/{len(planned)} Paare", fontsize=9
            )
            ax.plot(limits, limits, color="0.4", ls="--", lw=1, zorder=1)
            for r in planned:
                xy = [
                    100 * r[k] if r[k] is not None else None for k in ("short", "long")
                ]
                if any(v is not None and not limits[0] < v < limits[1] for v in xy):
                    raise ValueError(f"Window figure would clip {r['case_id']}")
                draw = r["delta"] is not None
                offset = offsets[group].get(r["block"])
                points.append(
                    {
                        **r,
                        "x_pct": xy[0],
                        "y_pct": xy[1],
                        "plotted": draw,
                        "annotated": bool(offset and draw),
                    }
                )
                if not draw:
                    continue
                ax.plot(
                    *xy,
                    marker=MARKERS[style],
                    markersize=4.8,
                    markeredgecolor="white",
                    markeredgewidth=0.5,
                    color=COLORS[style],
                    ls="none",
                    zorder=2,
                )
                if offset:
                    ax.annotate(
                        f"Block {r['block']}",
                        xy,
                        xytext=offset,
                        textcoords="offset points",
                        ha="right"
                        if offset[0] < 0
                        else ("left" if offset[0] > 0 else "center"),
                        va="center",
                        fontsize=8,
                        color=COLORS[style],
                    )
    fig.supxlabel("L₂₅ bei 25 ms Suche (%)", fontsize=9)
    fig.supylabel("L₂₅ bei 50 ms Suche (%)", fontsize=9)
    book.figure(
        "window_pairs",
        fig,
        points,
        number=10,
        page=61,
        title="Gepaarte Fehler im gemeinsamen 25-ms-Prüfbereich bei bekannter Kovarianz",
        source=SOURCE + ", short/long.errors.main.relative_l2",
        rule="Beide Achsen logarithmisch. Alle vollständigen Paare der vier Gruppen, darunter je Gruppe die im Entwurf bezeichneten Einzelbeispiele. Unterhalb der gestrichelten Gleichheitslinie ist die längere Suche genauer. Fehlende Partner bleiben im Datensatz.",
    )


def _recheck(book, report, files):
    """Run the Manjaro independent control on already authenticated CSV members."""
    import csv
    import io
    from collections import defaultdict
    from contextlib import redirect_stdout

    import verify_window_metrics as check

    def rows(name):
        return csv.DictReader(
            io.StringIO(files["final/" + name].decode("utf-8"), newline="")
        )

    groups, all_data = defaultdict(dict), {}
    compares, counts, failures = check.Comparisons(), Counter(), {}
    with redirect_stdout(io.StringIO()):
        for r, plotted in zip(report["records"], rows("plots/deltas.csv"), strict=True):
            cid = r["case_id"]
            data = check.block(r, plotted, rows, counts, failures, compares)
            groups[r["signal"], r["noise"]][cid] = data
            all_data[cid] = data
        check.costs(report, all_data, compares)
        for (signal, noise), data in groups.items():
            saved = report["summary"]["signals"][signal]["models"][noise]
            check.check_group(signal, noise, data, saved, compares)
    book.data(
        "window_checks",
        [
            {
                "comparison": k,
                "count": n,
                "max_absolute": compares.absolute[k],
                "max_scaled": compares.scaled[k],
            }
            for k, n in sorted(compares.counts.items())
        ],
        "Unabhängige Gegenrechnung aus Plotdaten mit verify_window_metrics.py. Grenze für unabhängige Reduktionen, Elementarfunktionen und t-Quantile wie dort 256 × ulp(1) × max(1, |a|, |b|). Fall- und Rasteridentitäten exakt.",
    )


def _summary(report):
    if report["technical"] is not False or report["status"] != "completed":
        raise ValueError("Expected complete scientific window comparison")
    summary = window_assessment.summarize(report["records"])
    sources._same(
        summary, report["summary"], "Window summaries disagree with registered pairs"
    )
    return summary


def _manuscript_cells(book):
    """Match printed labels first, preserving independent values for both parts of Table 20."""
    import re

    if not book.pdf_pages:
        return
    tables = ("window_delta", "window_grids", "window_late", "window_domain")
    expected = {(key, r["id"]): list(r)[1:] for key in tables for r in book.tables[key]}
    matched = set()

    def register(key, group, printed, page):
        row = key, group
        columns = expected.get(row, ())
        if row in matched or len(columns) != len(printed):
            book.issue(
                "window_cells_" + key + "_" + group,
                "Doppelte oder unvollständige Tabellenzeile im PDF. Bitte manuell prüfen.",
                page=page,
            )
            return
        matched.add(row)
        for column, token in zip(columns, printed, strict=True):
            book.cell(f"{key}.{group}.{column}", token, page)

    for page in (59, 61, 62, 64):
        for line in book.pdf_pages.get(page, "").splitlines():
            if page == 64:
                hit = re.fullmatch(r"\s*(25|50)\s*ms\s+0[–−-](25|50)\s*ms\s+(.+)", line)
                if hit:
                    register(
                        "window_domain", f"{hit[1]} / 0–{hit[2]}", hit[3].split(), page
                    )
                continue
            hit = re.fullmatch(r"\s*(200|250)\s*Hz\s+(AR\(1\)|weiß)\s+(.+)", line)
            if hit:
                group = f"{hit[1]}." + ("AR1" if hit[2] == "AR(1)" else "weiß")
                fields = hit[3].split()
                if page == 59:
                    register("window_delta", group, fields, page)
                elif "/" in hit[3]:
                    register(
                        "window_grids", group, hit[3].replace("/", " ").split(), page
                    )
                else:
                    register("window_late", group, fields, page)
    for key, group in sorted(expected.keys() - matched):
        book.issue(
            "window_missing_" + key + "_" + group,
            "PDF-Zeile nicht eindeutig erfasst. Bitte manuell prüfen.",
            page=book.metadata[key]["page"],
        )


def build(book, reports):
    """Export the independent K comparison without pooling in any H1 data."""
    report = reports["window"]
    records = report["records"]
    summary = _summary(report)
    _recheck(book, report, reports["window_files"])
    blocks = list(_block_rows(records))
    extended = [_long_row(r) for r in records]
    book.data(
        "window_blocks",
        blocks,
        "K. Pro Block vier Raster. short und long sind ungewichtete relative Fehler auf den ersten 25 ms. delta = long − short, sign_change bei striktem Vorzeichenwechsel zum Hauptraster, fehlende Partner bleiben leer.",
    )
    book.data(
        "window_extended",
        extended,
        "K. Lange Formel über 2.048 Prüfzeiten sowie nur zweite Hälfte. Spätfehler und absolute Fehler bei 0, 25, 50 ms relativ zu A = 1.",
    )
    _tables(book, summary, extended)
    _text(book, summary, {r["case_id"]: r for r in records}, blocks, extended)
    _times(book, records)
    _proofs(book, records)
    _manuscript_cells(book)
    _figure(book, blocks)
