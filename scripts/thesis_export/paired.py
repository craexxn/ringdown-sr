"""Recompute the original paired synthetic contrasts and expose their operands."""

import math
from itertools import product
from statistics import mean

from matrix_supplement_plan import CONDITIONS, LEVELS, slot_origin
from matrix_supplement_report import INTERACTION

from ringdown_sr import main_study_assessment as assessment
from ringdown_sr import main_study_inputs as inputs

REF, HIGH = LEVELS
SIGMA = "sigma"
FREQUENCIES = {int(p["frequency_hz"]): sid for sid, p in inputs.SIGNALS.items()}
LEVEL_LABELS = {REF: "Ref", HIGH: "Ref/4", SIGMA: "σ0,05", "both": "beide"}
METHOD = dict(zip(CONDITIONS, ("O", "K", "E64", "E512", "E4096"), strict=True))
ARMS = {name: key for key, name in METHOD.items()}
ESTIMATES = ("E64", "E512", "E4096")
DURATION = "E4096-E64"
MAIN = "002, sections[Signal].assessments[].primary.value"
MATRIX = "Ergänzung, records[].primary.value"
SOURCE = f"{MAIN} und {MATRIX}"
EVIDENCE = "digital/synthetic_pairs.csv"
GROUPS = "digital/synthetic_groups.csv"


def _index(reports):
    """Match the original slots before grouping. The same number alone is not a block."""
    records = {}
    sections = reports["main"]["sections"]
    for level, items in (
        (SIGMA, [r for s in sections.values() for r in s["assessments"]]),
        (None, reports["matrix"]["records"]),
    ):
        for r in items:
            identity = r["source_identity"]
            signal, model, block, arm, case = (
                identity[k]
                for k in ("signal_id", "model", "block", "condition", "case_id")
            )
            level_id = level or r["matrix_level"]
            if level is None and (
                case != r["matrix_case_id"]
                or arm != r["matrix_condition"]
                or r["matrix_origin"] != slot_origin(signal, level_id, arm)
            ):
                raise ValueError("Matrix slot or origin does not match package.")
            key = (
                int(inputs.SIGNALS[signal]["frequency_hz"]),
                model,
                level_id,
                METHOD[arm],
                block,
            )
            if key in records or case != f"{signal}-{model}-{block:02d}":
                raise ValueError(f"Duplicate or mismatched block {key}")
            endpoint = r["primary"]["value"]
            if (
                endpoint != r["errors"]["main"]["relative_l2"]
                or (r["primary"]["reason"] is None) != (endpoint is not None)
                or (endpoint is not None and not math.isfinite(endpoint))
            ):
                raise ValueError(f"Inconsistent primary endpoint {key}")
            records[key] = r
    planned = {
        (hz, model, lev, METHOD[arm], block)
        for hz in FREQUENCIES
        for model, count in assessment.PLANNED_BLOCKS.items()
        for lev in (SIGMA, *LEVELS)
        for arm in (assessment.ARMS if lev == SIGMA else CONDITIONS)
        for block in range(1, count + 1)
    }
    if records.keys() != planned:
        raise ValueError("Incomplete or unexpected synthetic block inventory.")
    return records


def _specs():
    """Name every frozen contrast, plus manuscript comparisons without new intervals."""
    for name, a, b in assessment.CONTRASTS:
        yield (
            SIGMA,
            f"{METHOD[a]}-{METHOD[b]}",
            [(SIGMA, METHOD[a]), (SIGMA, METHOD[b])],
            name,
        )
    yield "both", "I", list(product((HIGH, REF), ("E4096", "E64"))), INTERACTION
    for a in ESTIMATES:
        yield (
            "both",
            a,
            [(HIGH, a), (REF, a)],
            f"{ARMS[a]}/higher_noise_minus_reference",
        )
    for level in LEVELS:
        for a, b in (("E4096", "E64"), ("E512", "E64"), ("E4096", "E512")):
            yield (
                level,
                f"{a}-{b}",
                [(level, a), (level, b)],
                f"{level}/{ARMS[a]}_minus_{ARMS[b]}",
            )
        for b in ("O", "K"):
            for a in ("K", *ESTIMATES) if b == "O" else ESTIMATES:
                yield level, f"{a}-{b}", [(level, a), (level, b)], None


def _difference(left, right):
    return None if left is None or right is None else left - right


def _pair(packages, terms):
    """For I retain either available D even when its counterpart failed."""
    ends = [r["primary"] for r in packages]
    values = [p["value"] for p in ends]
    names = [f"{lev}.{method}" for lev, method in terms]
    if len(terms) == 4:
        left, right = _difference(*values[:2]), _difference(*values[2:])
    else:
        left, right = values
    return {
        "left": left,
        "right": right,
        "value": _difference(left, right),
        "reason": " | ".join(
            f"{n} {p['reason']}"
            for n, p in zip(names, ends, strict=True)
            if p["value"] is None
        )
        or None,
        "operands": " | ".join(names),
        **{
            f"term{i + 1}": v for i, v in enumerate(values + [None] * (4 - len(values)))
        },
    }


def _summarize(rows, archived):
    """Repeat the registered calculation and check individual differences before rounding."""
    values = [r["value"] for r in rows if r["value"] is not None]
    result = {
        "negative": sum(x < 0 for x in values),
        "equal": sum(x == 0 for x in values),
        "positive": sum(x > 0 for x in values),
    }
    if archived is None:
        stats = assessment.pilot._stats(rows, len(rows))
        result.update(
            role="ergänzend", confidence=None, lower=None, upper=None, mcse=None
        )
    else:
        primary = archived["is_primary"]
        stats = assessment._paired_stats(rows, len(rows), primary=primary)
        if [(e["block"], e["value"]) for e in archived["values"]] != [
            (r["block"], r["value"]) for r in rows
        ]:
            raise ValueError("Contrasts disagree with the original block differences.")
        for field in (
            "available",
            "planned",
            "mean",
            "median",
            "minimum",
            "maximum",
            "sample_sd",
            "mcse",
            "interval",
        ):
            if stats[field] != archived[field]:
                raise ValueError(
                    f"Recalculated paired {field} differs from the frozen report."
                )
        ci = stats["interval"]
        result.update(
            role="primär" if primary else "sekundär/Kontrolle",
            confidence=ci["confidence"] if ci["lower"] is not None else None,
            lower=ci["lower"],
            upper=ci["upper"],
            mcse=stats["mcse"],
        )
    result.update(
        {
            k: stats[k]
            for k in (
                "available",
                "planned",
                "mean",
                "median",
                "minimum",
                "maximum",
                "sample_sd",
            )
        }
    )
    result["missing"] = len(rows) - len(values)
    result["scope"] = "bedingt" if len(values) < len(rows) else "vollständig"
    return result


def _use_id(item):
    identity = item["source_identity"]
    case = identity["case_id"]
    arm = identity["condition"]
    if "matrix_level" in item:
        return f"matrix.{case}.{item['matrix_level']}.{arm}"
    return f"main.{case}.{arm}"


def _calculate(book, reports, records):
    pairs, summaries, groups = {}, {}, {}
    summary_rows, group_rows = [], []
    for model, hz in product(assessment.PLANNED_BLOCKS, FREQUENCIES):
        signal = FREQUENCIES[hz]
        main = reports["main"]["sections"][signal]["summary"]
        matrix = reports["matrix"]["scientific_summary"]
        count = assessment.PLANNED_BLOCKS[model]

        def endpoints(level, arm, hz=hz, model=model, count=count):
            return [
                records[hz, model, level, arm, block] for block in range(1, count + 1)
            ]

        for level in (SIGMA, *LEVELS):
            for arm in assessment.ARMS if level == SIGMA else CONDITIONS:
                name = METHOD[arm]
                entries = [r["primary"] for r in endpoints(level, name)]
                simple = assessment.pilot._stats(entries, count)
                s = {k: v for k, v in simple.items() if k != "values"}
                groups[hz, model, level, name] = s
                group_rows.append(
                    dict(
                        series="main" if level == SIGMA else "matrix",
                        hz=hz,
                        model=model,
                        level=level,
                        method=name,
                        **s,
                    )
                )
        for level, contrast, terms, archived_name in _specs():
            original = main if level == SIGMA else matrix
            rows = []
            key = hz, model, level, contrast
            info = {
                "series": "main" if level == SIGMA else "matrix",
                "hz": hz,
                "model": model,
                "level": level,
                "contrast": contrast,
            }
            for items in zip(*(endpoints(*t) for t in terms), strict=True):
                identity = items[0]["source_identity"]
                rows.append(
                    dict(
                        **info,
                        block=identity["block"],
                        case_id=identity["case_id"],
                        **_pair(items, terms),
                        **{
                            f"use_id_{i}": _use_id(item)
                            for i, item in enumerate(items, start=1)
                        },
                    )
                )
            archived = (
                original["signals"][signal]["models"][model]["contrasts"][archived_name]
                if archived_name
                else None
            )
            summaries[key] = _summarize(rows, archived)
            pairs[key] = rows
            summary_rows.append(dict(**info, **summaries[key]))
    book.data(
        "synthetic_pairs",
        [r for rows in pairs.values() for r in rows],
        "L₂₅ je Block. value = left − right. I verwendet (term1 − term2) − (term3 − term4). Bei Pegelvergleichen bezeichnet die Methode allein den Kontrast stärker minus Referenz. Die Spalte operands nennt Pegel und Verfahren, use_id_1 bis use_id_4 die entsprechenden Einträge in digital/uses.csv in dieser Reihenfolge.",
    )
    book.data(
        "synthetic_contrasts",
        summary_rows,
        "Geplante und vollständige Paarungen, Ausfälle, Vorzeichen, Lage, Streuung und zulässige Intervalle nach Kontrast. confidence als Anteil.",
    )
    book.data(
        "synthetic_groups",
        group_rows,
        "L₂₅ je Gruppe aus allen verfügbaren Endpunkten. Hauptserie mit σ = 0,05 getrennt von den beiden Pegeln der Ergänzung.",
    )
    return groups, summaries, pairs


def _name(hz, model, level=None):
    text = f"{hz}.{'AR1' if model == 'ar1' else 'weiß'}"
    return text if level is None else f"{text}.{LEVEL_LABELS[level]}"


def _ratio(s, numerator="available", denominator="planned"):
    return f"{s[numerator]}/{s[denominator]}"


def _appendix(book, groups, summaries):
    cols = ("mean", "median", "minimum", "maximum", "sample_sd")
    labels = {
        "id": "Hz.Rauschen.Pegel",
        "pairs": "n/N",
        "mean": "Mittel",
        "median": "Median",
        "minimum": "Min.",
        "maximum": "Max.",
        "sample_sd": "SD",
        "signs": "− / 0 / +",
    }
    main_rows = []
    for key, s in groups.items():
        name = f"{_name(*key[:3])}.{key[3]}"
        main_rows.append(dict(id=name, pairs=_ratio(s), **{k: s[k] for k in cols}))
    book.table(
        "synthetic_levels",
        "Relative Kurvenfehler je Pegel und Methode",
        main_rows,
        labels={k: v for k, v in labels.items() if k != "signs"},
        main=False,
        source=SOURCE,
        evidence=GROUPS,
        rule="Je Methode alle verfügbaren L₂₅. σ0,05 kennzeichnet Hauptserie 002. Ref und Ref/4 gehören zur Ergänzung. Das 200-Hz-Signal teilt vier Referenzarme mit 002.",
    )
    results, intervals = [], []
    for (hz, model, level, c), s in summaries.items():
        name = f"{_name(hz, model, level)}.{c}"
        results.append(
            dict(
                id=name,
                pairs=_ratio(s),
                signs=f"{s['negative']} / {s['equal']} / {s['positive']}",
                **{k: s[k] for k in cols},
            )
        )
        intervals.append(
            {
                "id": name,
                "role": s["role"],
                "scope": s["scope"],
                "mcse": s["mcse"],
                "confidence": s["confidence"] * 100
                if s["confidence"] is not None
                else None,
                "lower": s["lower"],
                "upper": s["upper"],
            }
        )
    book.table(
        "synthetic_differences",
        "Gepaarte Differenzen und Vorzeichen",
        results,
        labels=labels,
        main=False,
        source=SOURCE,
        evidence=EVIDENCE,
        rule="Links minus rechts, alle vollständigen Paare. Bei beiden Pegeln bedeutet eine einzelne E-Methode den Unterschied stärker minus Referenz, I die entsprechende Änderung von E4096 − E64. Keine Ausreißerentfernung.",
    )
    book.table(
        "synthetic_intervals",
        "Unsicherheit der gepaarten Differenzen",
        intervals,
        labels={
            "id": "Gruppe",
            "role": "Rolle",
            "scope": "Umfang",
            "mcse": "MCSE",
            "confidence": "Niveau %",
            "lower": "Untergrenze",
            "upper": "Obergrenze",
        },
        digits={"confidence": 1},
        main=False,
        source=SOURCE,
        evidence=EVIDENCE,
        rule="Bei vollständigen geplanten Kontrasten MCSE = SD/√n und approximatives zweiseitiges t-Intervall für den Mittelwert. Je Serie Bonferroni für zwei primäre AR(1)-Vergleiche, sekundär marginal. Bedingte und zusätzlich dargestellte Vergleiche rein deskriptiv.",
    )


def _main_tables(book, groups, summaries, pairs):
    change, duration, interaction, adjacent = [], [], [], []
    for model, hz in product(assessment.PLANNED_BLOCKS, FREQUENCIES):
        for arm in ESTIMATES:
            stats = summaries[hz, model, "both", arm]
            change.append(
                {
                    "id": f"{_name(hz, model)}.{arm}",
                    "reference": 100 * groups[hz, model, REF, arm]["median"],
                    "higher": 100 * groups[hz, model, HIGH, arm]["median"],
                    "delta_pp": 100 * stats["median"],
                    "increase": _ratio(stats, "positive", "available"),
                }
            )
        interaction.append(_spread(_name(hz, model), summaries[hz, model, "both", "I"]))
        for level in LEVELS:
            name = _name(hz, model, level)
            duration.append(_spread(name, summaries[hz, model, level, DURATION]))
            short, long = [(hz, model, level, c) for c in ("E512-E64", "E4096-E512")]
            joint = _complete(pairs[short], pairs[long])
            adjacent.append(
                {
                    "id": name,
                    "median_first": summaries[short]["median"],
                    "decrease_first": _ratio(summaries[short], "negative", "available"),
                    "median_second": summaries[long]["median"],
                    "decrease_second": _ratio(summaries[long], "negative", "available"),
                    "decrease_both": f"{sum(a < 0 and b < 0 for a, b in joint)}/{len(joint)}",
                }
            )
    for model in assessment.PLANNED_BLOCKS:
        duration.append(
            _spread(_name(250, model, SIGMA), summaries[250, model, SIGMA, DURATION])
        )
    book.table(
        "noise_change",
        "Änderung des relativen Kurvenfehlers bei stärkerem Rauschen",
        change,
        page=38,
        number=8,
        source=MATRIX,
        evidence=EVIDENCE,
        digits=2,
        labels={
            "id": "Hz.Rauschen.Arm",
            "reference": "Ref (%)",
            "higher": "Ref/4 (%)",
            "delta_pp": "Δ (Prozentpunkte)",
            "increase": "Anstieg/Paare",
        },
        rule="Je Pegel Median aller verfügbaren Werte von L₂₅ in Prozent. Δ ist der Median der Differenzen innerhalb vollständiger Paare (Ref/4 minus Ref) in Prozentpunkten. Anstieg bei Δ je Block > 0.",
    )
    spread_labels = {
        "id": "Hz.Rauschen.Pegel",
        "pairs": "n/N",
        "negative": "< 0",
        "mean": "Mittel",
        "median": "Median",
        "minimum": "Min.",
        "maximum": "Max.",
    }
    book.table(
        "duration_delta",
        "Hintergrunddauer und Kurvenfehler",
        duration,
        page=41,
        number=9,
        source=SOURCE,
        evidence=EVIDENCE,
        labels=spread_labels,
        rule="D = L₂₅(E4096) − L₂₅(E64) je Block. n/N bezeichnet vollständige/geplante Paare. σ0,05 ist der gesonderte 250-Hz-Pegel aus 002. Der 200-Hz-Referenzvergleich entspricht 002.",
    )
    book.table(
        "interaction",
        "Änderung des Dauereffekts zwischen beiden Pegeln",
        interaction,
        page=42,
        number=10,
        source=MATRIX,
        evidence=EVIDENCE,
        labels={**spread_labels, "id": "Hz.Rauschen"},
        rule="I = D(Ref/4) − D(Ref), D = L₂₅(E4096) − L₂₅(E64). n/N bezeichnet Blöcke mit allen vier Fehlerwerten je geplante Blöcke.",
    )
    book.table(
        "adjacent",
        "Benachbarte Hintergrunddauern",
        adjacent,
        page=45,
        number=11,
        source=MATRIX,
        evidence=EVIDENCE,
        labels={
            "id": "Hz.Rauschen.Pegel",
            "median_first": "Δ₁ Median",
            "decrease_first": "Δ₁ < 0",
            "median_second": "Δ₂ Median",
            "decrease_second": "Δ₂ < 0",
            "decrease_both": "Beide < 0",
        },
        rule="Δ₁ = L₂₅(E512) − L₂₅(E64), Δ₂ = L₂₅(E4096) − L₂₅(E512). Negative Differenzen je auswertbare Paare, letzte Spalte nur für vollständige Dreiergruppen.",
    )

    ordinary = []
    for hz, level in (*product(FREQUENCIES, LEVELS), (250, SIGMA)):
        for arm in ("K", *ESTIMATES):
            s = summaries.get((hz, "ar1", level, f"{arm}-O"))
            if s is not None:
                ordinary.append(
                    {
                        "id": f"{hz}.{LEVEL_LABELS[level]}.{arm}",
                        "pairs": _ratio(s),
                        "negative": s["negative"],
                        "mean": s["mean"],
                        "median": s["median"],
                    }
                )
    book.table(
        "weighted_ordinary",
        "Gewichtete Varianten gegenüber O unter AR(1)",
        ordinary,
        page=46,
        number=12,
        source=SOURCE,
        evidence=EVIDENCE,
        labels={
            "id": "Hz.Pegel.Arm",
            "pairs": "n/N",
            "negative": "< 0",
            "mean": "Mittel",
            "median": "Median",
        },
        rule="Je Block L₂₅(Arm) − L₂₅(O). Bei negativem Wert ist der gewichtete Fehler kleiner. n/N bezeichnet verfügbare/geplante Paare. σ0,05 ist der gesonderte 250-Hz-Pegel.",
    )
    for model, ref, num, page, key in [
        ("ar1", "K", 13, 48, "estimated_known"),
        ("white", "O", 14, 49, "white_ordinary"),
    ]:
        # Only the historical attested PDF populates book.pdf_pages.
        arms = ESTIMATES
        if ref == "K":
            title = "Geschätzte Gewichtung gegenüber K unter AR(1)"
        elif book.pdf_pages:
            title = "Geschätzte Gewichtung gegenüber O bei weißem Rauschen"
        else:
            title = "Gewichtete Varianten gegenüber O bei weißem Rauschen"
            arms = ("K", *ESTIMATES)
        rows = []
        labels = {"id": "Hz.Pegel"}
        for hz, level in (*product(FREQUENCIES, LEVELS), (250, SIGMA)):
            row = {"id": f"{hz}.{LEVEL_LABELS[level]}"}
            for arm in arms:
                s = summaries.get((hz, model, level, f"{arm}-{ref}"))
                for column, caption in (("median", "Median"), ("decrease", "< 0")):
                    name = f"{column}_{arm.lower()}"
                    row[name] = (
                        None
                        if s is None
                        else s["median"]
                        if column == "median"
                        else _ratio(s, "negative", "available")
                    )
                    labels[name] = f"{arm} {caption}"
            rows.append(row)
        book.table(
            key,
            title,
            rows,
            page=page,
            number=num,
            source=SOURCE,
            evidence=EVIDENCE,
            labels=labels,
            rule=f"Je Block L₂₅(Arm) − L₂₅({ref}). Median und negative Differenzen je vollständige Paare. E512 entfällt am gesonderten 250-Hz-Pegel σ0,05.",
        )


def _complete(*columns):
    """Align before filtering. The order of block ids is part of the evidence."""
    result = []
    for items in zip(*columns, strict=True):
        if len({r["case_id"] for r in items}) != 1:
            raise ValueError("Mismatched blocks in intersection.")
        if all(r["value"] is not None for r in items):
            result.append(tuple(r["value"] for r in items))
    return result


def _spread(name, s):
    return dict(
        id=name,
        pairs=_ratio(s),
        **{k: s[k] for k in ("negative", "mean", "median", "minimum", "maximum")},
    )


def _text(book, groups, summaries, pairs):
    def metric(name, value, label, page, rule, *, unit="", digits=5, evidence=EVIDENCE):
        book.metric(
            f"synthetic.{name}",
            value,
            label=label,
            page=page,
            source=SOURCE,
            rule=rule,
            unit=unit,
            digits=digits,
            evidence=evidence,
        )

    for hz in FREQUENCIES:
        label = f"{hz} Hz, AR(1)"
        joint = [r for r in pairs[hz, "ar1", "both", "I"] if r["value"] is not None]
        for field, level in (("right", REF), ("left", HIGH)):
            data = [r[field] for r in joint]
            prefix = f"{label}, {LEVEL_LABELS[level]}"
            rule = "D nur für Blöcke mit allen vier Endpunkten von I."
            if hz == 200:
                metric(
                    f"intersection.{hz}.{level}.mean",
                    mean(data),
                    prefix + " · Mittel von D bei vollständigem I",
                    42,
                    rule,
                )
            metric(
                f"intersection.{hz}.{level}.negative",
                f"{sum(d < 0 for d in data)}/{len(data)}",
                prefix + " · D < 0 bei vollständigem I",
                42,
                rule,
            )
        negative = [r for r in joint if r["value"] < 0]
        for name, description, condition in (
            (
                "new",
                "E4096 erst bei stärkerem Rauschen genauer",
                lambda d, e: d >= 0 > e,
            ),
            ("never", "E64 bei beiden Pegeln genauer", lambda d, e: d > 0 and e > 0),
            ("both", "E4096 bei beiden Pegeln genauer", lambda d, e: d < 0 and e < 0),
        ):
            n = sum(condition(r["right"], r["left"]) for r in negative)
            metric(
                f"shift.{hz}.{name}",
                f"{n}/{len(negative)}",
                label + " · " + description,
                44,
                "Nur vollständige Blöcke mit I < 0, Vorzeichen beider D.",
            )
        for lev in LEVELS:
            data = _complete(*(pairs[hz, "ar1", lev, f"{arm}-O"] for arm in ESTIMATES))
            for name, category, condition in (
                ("all", "alle drei", lambda a: all(v < 0 for v in a)),
                ("some", "eine oder zwei", lambda a: 0 < sum(v < 0 for v in a) < 3),
                ("none", "O besser als alle drei", lambda a: all(v > 0 for v in a)),
            ):
                if name != "all" and (hz != 250 or lev != REF):
                    continue
                count = sum(condition(a) for a in data)
                metric(
                    f"joint.{hz}.{lev}.{name}",
                    f"{count}/{len(data)}",
                    f"{label}, {LEVEL_LABELS[lev]} · {category}",
                    47 if hz == 250 and lev == REF else 48,
                    "Zahl genauerer Schätzer gegenüber O. Verfügbar sein müssen O, E64, E512 und E4096.",
                )
    for hz, model, block, page in [
        (200, "ar1", 3, 44),
        (200, "ar1", 27, 44),
        (250, "white", 5, 43),
    ]:
        row = pairs[hz, model, "both", "I"][block - 1]
        for term, field in [(REF, "right"), (HIGH, "left"), ("I", "value")]:
            if term == "I" and model == "white":
                continue
            metric(
                f"shift.{hz}.{model}.{block}.{term}",
                row[field],
                f"{row['case_id']} · {LEVEL_LABELS.get(term, term)}",
                page,
                "Nachträgliches Beispiel für die Änderung von D. Vergleich beider D und I desselben Blocks.",
            )
    for hz, lev, contrast, prefix, page in (
        (250, SIGMA, DURATION, "main", 42),
        (250, "both", "I", "matrix", 43),
    ):
        row = summaries[hz, "ar1", lev, contrast]
        for field, title in (
            ("mcse", "Monte-Carlo-Standardfehler"),
            ("lower", "Untergrenze"),
            ("upper", "Obergrenze"),
        ):
            metric(
                f"interval.{prefix}.{field}",
                row[field],
                f"{contrast} bei 250 Hz unter AR(1) · {title}",
                page,
                "Vollständiger Primärvergleich, zweiseitiges approximatives 97,5-%-t-Intervall für den Mittelwert.",
                digits=4 if lev == SIGMA else 5,
            )
    for arm in ("O", "K"):
        metric(
            f"ref_median.{arm}",
            100 * groups[200, "ar1", REF, arm]["median"],
            f"200 Hz, AR(1), Referenz, {arm}",
            48,
            "Median aller verfügbaren Fehler von L₂₅ in Prozent.",
            unit="%",
            digits=2,
            evidence=GROUPS,
        )
    for field in ("positive", "equal"):
        metric(
            f"ref_known.{field}",
            summaries[200, "ar1", REF, "K-O"][field],
            "200 Hz, AR(1), Referenz, K gegenüber O · "
            + ("größer" if field == "positive" else "gleich"),
            48,
            "Vorzeichen von L₂₅(K) − L₂₅(O) in allen vollständigen Paaren.",
        )
    for model in ("white", "ar1"):
        for hz, level in product(FREQUENCIES, LEVELS):
            if (model == "white" and level != REF) or (
                model == "ar1" and (hz, level) != (250, HIGH)
            ):
                continue
            contrast = "K-O" if model == "white" else "E4096-K"
            stats = summaries[hz, model, level, contrast]
            metric(
                f"reference.{hz}.{level}.{contrast}",
                stats["median" if model == "white" else "mean"],
                f"{_name(hz, model, level)} · {contrast} · "
                + ("Median" if model == "white" else "Mittelwert"),
                49 if model == "white" else 48,
                "Vollständige Einzelpaare, Differenz der relativen Kurvenfehler.",
            )
    rows = pairs[250, "ar1", REF, "E4096-O"]
    highlighted = [r for r in rows if r["value"] is not None and r["value"] > 1.24]
    for key, subset in (
        ("above", highlighted),
        (
            "remaining",
            [r for r in rows if r["value"] is not None and r["value"] <= 1.24],
        ),
    ):
        ids = ", ".join(str(r["block"]) for r in subset)
        metric(
            f"sum.{key}",
            math.fsum(r["value"] for r in subset),
            "250 Hz, AR(1), Referenz · Summe E4096 − O "
            + ("> 1,24" if key == "above" else "≤ 1,24"),
            (46, 47),
            f"Nachträgliche Zerlegung der verfügbaren gepaarten Differenzen in zwei Summen. Blöcke {ids}.",
        )
    metric(
        "extreme_k",
        pairs[250, "ar1", HIGH, "E4096-K"][21]["value"],
        "250 Hz, AR(1), Ref/4, Block 22 · E4096 − K",
        48,
        "L₂₅(E4096) − L₂₅(K) im selben Block.",
    )
    return [r["block"] for r in highlighted]


def build(book, reports):
    from .paired_examples import examples
    from .paired_pdf import audit, text_references

    records = _index(reports)
    groups, summaries, pairs = _calculate(book, reports, records)
    _main_tables(book, groups, summaries, pairs)
    _appendix(book, groups, summaries)
    audit(book, summaries)
    blocks = _text(book, groups, summaries, pairs)
    examples(book, records, blocks)
    text_references(book)
