"""Reconstruct paired denominators, window endpoints and syntax from archived cases."""

import json
from collections import defaultdict
from statistics import mean, median

from .hanford import SOURCE


def _pilot(book):
    block_key = "pilot_confirmation_blocks"
    rows = []
    for group in book.tables["pilot_confirmation"]:
        signal = group["id"]
        row = {"id": signal}
        for column, arm in (("restart", "R"), ("long", "L")):
            row[column] = None
            if block_key not in book.datasets:
                if group[column] is not None:
                    raise ValueError("Missing pilot operands")
                continue
            blocks = [
                r
                for r in book.datasets[block_key]
                if r["signal"] == signal and r["arm"] == arm
            ]
            if sorted(r["block"] for r in blocks) != list(
                range(1, group["planned"] + 1)
            ):
                raise ValueError("Incomplete pilot block set")
            count = sum(r["joint"] for r in blocks)
            if count != group[column]:
                raise ValueError("Joint pilot count differs")
            row[column] = f"{count}/{len(blocks)}"
        rows.append(row)
    book.table(
        "pilot_counts",
        "Gemeinsame Erfolge je Signal und Budget",
        rows,
        main=False,
        labels={"id": "Signal", "restart": "4 × 1.000", "long": "2 × 2.000"},
        rule="Je Signal die Blöcke mit joint = wahr je Budget zählen und der geplanten Blockzahl gegenüberstellen. R bezeichnet vier Starts, L zwei längere Starts.",
        source=book.metadata["pilot_confirmation"]["source"],
        evidence=f"digital/{block_key}.csv" if block_key in book.datasets else "",
    )


def _span(values):
    return max(values) - min(values) if values else None


def _complete_pairs(group):
    """Use the same block subset on both sides, including the classical baseline."""
    if sorted(r["block"] for r in group) != list(range(1, 8)):
        raise ValueError("Incomplete H1 block set")
    result = []
    for r in group:
        if r["left"] is None or r["right"] is None:
            if r["value"] is not None or not r["reason"]:
                raise ValueError("Unaccounted H1 endpoint")
            continue
        if r["left"] - r["right"] != r["value"] or r["reason"]:
            raise ValueError("Inconsistent H1 contrast")
        result.append(r)
    return result


def _paired(book):
    groups = defaultdict(list)
    for r in book.datasets["h1_blocks"]:
        groups[r["hz"], r["contrast"]].append(r)
    paired, primary = [], []
    for (hz, contrast), blocks in groups.items():
        name = contrast.replace("_minus_", " − ").replace("_", " ")
        complete = _complete_pairs(blocks)
        left = [r["left"] for r in complete]
        right = [r["right"] for r in complete]
        values = [r["value"] for r in complete]
        paired.append(
            {
                "id": f"{hz} · {name}",
                "pairs": f"{len(complete)}/{len(blocks)}",
                "left_median": median(left) if left else None,
                "right_median": median(right) if right else None,
                "range": _span(values),
            }
        )
        if contrast == "E64_minus_O_25":
            for arm, v in (("O", right), ("E64", left), ("delta", values)):
                primary.append(
                    {
                        "id": f"{hz}.{arm}",
                        "median": median(v) if v else None,
                        "mean": mean(v) if v else None,
                        "range": _span(v),
                    }
                )
    for key, title, rows, labels in [
        (
            "h1_pairs",
            "Hanford · Werte beider Partner auf vollständigen Paaren",
            paired,
            {
                "id": "Hz · links − rechts",
                "pairs": "Paare / Plan",
                "left_median": "Median links",
                "right_median": "Median rechts",
                "range": "Spannweite Δ",
            },
        ),
        (
            "h1_location",
            "Hanford · primärer Vergleich auf den ersten 25 ms",
            primary,
            {
                "id": "Hz · Arm oder Δ",
                "median": "Median",
                "mean": "Mittelwert",
                "range": "Spannweite",
            },
        ),
    ]:
        book.table(
            key,
            title,
            rows,
            source=SOURCE,
            main=False,
            labels=labels,
            unit="L₂₅",
            units={"pairs": "Paare"},
            rule="Je Block Δ = links − rechts, primär E64 − O bei 25 ms. Nur vollständige Paare für beide Seiten verwenden. Spannweite = größter minus kleinster Wert. Den Median der Differenzen aus den einzelnen Δ bilden, getrennt von den beiden Medianen.",
            evidence="digital/h1_blocks.csv",
        )


def _design(book):
    signals = defaultdict(dict)
    for r in book.datasets["h1_metrics"]:
        g = signals[r["frequency_hz"], r["n"]]
        slot = (r["arm"], r["block"])
        if slot in g:
            raise ValueError("Duplicate H1 slot")
        g[slot] = r
    rows = []
    for (hz, n), slots in signals.items():
        if set(slots) != {(arm, i) for arm in ("O", "E64") for i in range(1, 8)}:
            raise ValueError("Incomplete H1 design")
        amplitudes = {r["amplitude"] for r in slots.values()}
        if len(amplitudes) != 1:
            raise ValueError("Inconsistent H1 amplitude")
        available = {
            arm: {
                block
                for (a, block), r in slots.items()
                if a == arm and r["L25"] is not None
            }
            for arm in ("O", "E64")
        }
        ms = {103: 25, 205: 50}[n]
        rows.append(
            {
                "id": f"{hz}.{ms}",
                "n": n,
                "amplitude": amplitudes.pop(),
                "O": len(available["O"]),
                "E64": len(available["E64"]),
                "pairs": f"{len(available['O'] & available['E64'])}/7",
            }
        )
    book.table(
        "h1_design",
        "Hanford · Messpunkte, Amplitude und Verfügbarkeit",
        rows,
        labels={
            "id": "Hz · ms",
            "n": "Messpunkte",
            "amplitude": "A",
            "pairs": "Paare / Plan",
        },
        units={
            "amplitude": "10⁻²⁰ Strain",
            "n": "Messpunkte",
            "O": "Formeln",
            "E64": "Formeln",
            "pairs": "Paare",
        },
        digits={"amplitude": 8},
        main=False,
        source=SOURCE + " Felder n, amplitude, arm und block.",
        rule="Je Signal und Suchlänge ist A über beide Verfahren und sieben Platzierungen konstant. Armweise verfügbare L₂₅ zählen. Als Paare zählen nur gemeinsame Blockkennungen.",
        evidence="digital/h1_metrics.csv",
    )


def _late(book):
    groups = defaultdict(list)
    detail = []
    for r in book.datasets["h1_metrics"]:
        if r["n"] != 205:
            continue
        row = {
            "case_id": r["case_id"],
            "hz": r["frequency_hz"],
            "arm": r["arm"],
            "block": r["block"],
            "reason": r["reason"],
        }
        detail.append(row)
        if r["L25"] is None:
            continue
        d = r["errors"]
        row.update(
            full=d["full"]["relative_l2"],
            rms_late=d["extra"]["rms_over_amplitude"],
            max_late=d["extra"]["max_over_amplitude"],
            rms_measured=d["extra_training"]["rms_over_amplitude"],
            max_measured=d["extra_training"]["max_over_amplitude"],
            end=r["edges_ms"]["50"]["max_over_amplitude"],
        )
        groups[r["frequency_hz"], r["arm"]].append(row)
    book.data(
        "h1_late_detail",
        detail,
        "205 Messpunkte · Fälle und unveränderte Endpunkte, auch bei fehlender Formel.",
    )
    rows = []
    for (hz, arm), group in groups.items():
        row = {"id": f"{hz}.{arm}", "n": len(group)}
        for key in (
            "full",
            "rms_late",
            "max_late",
            "rms_measured",
            "max_measured",
            "end",
        ):
            row[key] = median(r[key] for r in group)
        rows.append(row)
    book.table(
        "h1_late",
        "Hanford · 50 ms und Fehler in der zweiten Hälfte",
        rows,
        source=SOURCE + " Felder errors.full, extra, extra_training und edges_ms[50].",
        labels={
            "id": "Hz · Arm",
            "n": "Formeln",
            "full": "L₅₀",
            "rms_late": "RMSE/A Prüfung",
            "max_late": "Max./A Prüfung",
            "rms_measured": "RMSE/A Messung",
            "max_measured": "Max./A Messung",
            "end": "Betrag/A bei 50 ms",
        },
        main=False,
        digits=3,
        rule="Je verfügbare Formel L₅₀ auf allen 2.048 Prüfzeiten, RMSE und Maximum geteilt durch A auf 1.024 Prüfzeiten oder 102 Messpunkten der zweiten Hälfte und Betrag der Randabweichung geteilt durch A. Je Spalte Median über Formeln.",
        evidence="digital/h1_late_detail.csv",
    )


def _preorder(node):
    """Prefix tokens with arity distinguish ordered syntax even with nested operators."""
    kind = node["kind"]
    if kind == "operator":
        if len(node["children"]) != node["arity"]:
            raise ValueError("Inconsistent operator arity")
        yield (kind, node["operator"], node["operator_index"], node["arity"])
        for child in node["children"]:
            yield from _preorder(child)
    elif kind == "constant":
        yield (kind, "*")
    elif kind == "variable":
        yield (kind, node["index"])
    else:
        raise ValueError("Unknown node")


def _shapes(book, records):
    structure = {
        r["use_id"]: r for r in book.datasets["structure"] if r["series"] == "h1"
    }
    details = []
    groups = defaultdict(list)
    for r in records:
        uid = "h1." + r["case_id"]
        source = structure.pop(uid)
        hz, ms, arm, block = (
            source["hz"],
            source["search_ms"],
            source["method"],
            source["block"],
        )
        if (hz, ms, arm, block) != (
            int(r["frequency_hz"]),
            {103: 25, 205: 50}[r["n"]],
            r["arm"],
            r["block"],
        ):
            raise ValueError("H1 topology key differs")
        row = {
            "use_id": uid,
            "case_id": r["case_id"],
            "hz": hz,
            "ms": ms,
            "arm": arm,
            "block": block,
            "reason": r["reason"],
            "pattern": source["descriptor"],
            "nodes": None,
            "exp": None,
            "trig": None,
            "domain25": source["h1_domain_25"],
            "domain50": source["h1_domain_50"],
        }
        details.append(row)
        if not r["candidate"]:
            if row["pattern"] is not None:
                raise ValueError("H1 pattern without selection")
            continue
        tokens = list(_preorder(r["candidate"]["tree"]))
        if (
            tokens != list(_preorder(json.loads(row["pattern"])))
            or len(tokens) != r["candidate"]["complexity"]
        ):
            raise ValueError("Ordered H1 topology or complexity differs")
        ops = {token[1] for token in tokens if token[0] == "operator"}
        row.update(nodes=len(tokens), exp="exp" in ops, trig=bool({"sin", "cos"} & ops))
        for period in (25, 50):
            value = row[f"domain{period}"]
            if value not in (
                ("defined_everywhere", "gap_proven") if period <= ms else (None,)
            ):
                raise ValueError("Unresolved H1 domain")
        groups[hz, ms, arm].append(row)
    if structure:
        raise ValueError("Missing H1 records")
    book.data(
        "h1_shapes_detail",
        details,
        "Originalbäume in Präfixreihenfolge gegen den gespeicherten Mustervergleich geprüft. Je Formel und Bereich höchstens ein Lückenbefund.",
    )
    rows = []
    for (hz, ms, arm), group in groups.items():
        rows.append(
            {
                "id": f"{hz}.{ms}.{arm}",
                "n": len(group),
                "patterns": len({x["pattern"] for x in group}),
                "twenty": sum(x["nodes"] == 20 for x in group),
                "exp": sum(x["exp"] for x in group),
                "gap25": sum(x["domain25"] == "gap_proven" for x in group),
                "gap50": sum(x["domain50"] == "gap_proven" for x in group)
                if ms == 50
                else None,
            }
        )
    book.table(
        "h1_shapes",
        "Hanford · Aufbau und Definitionsbereich der Originalformeln",
        rows,
        main=False,
        digits=0,
        labels={
            "id": "Hz · ms · Arm",
            "n": "Formeln",
            "patterns": "Muster",
            "twenty": "20 Knoten",
            "exp": "Mit exp",
            "gap25": "Lücke bis 25 ms",
            "gap50": "Lücke bis 50 ms",
        },
        source="H1 Manjaro 001 · final/results.json · records[].candidate.tree, proofs und rank. Nachprüfung in digital/structure.csv.",
        rule="Alle Knoten zählen. Im geordneten Baum nur Zahlenkonstanten durch denselben Platzhalter ersetzen. Je Arm, Signal und Fenster unterschiedliche Muster sowie Formeln mit 20 Knoten, exp oder einer belegten Lücke zählen. Für 25 ms ist der längere Bereich ungeprüft.",
        evidence="digital/h1_shapes_detail.csv",
    )


def build(book, reports):
    _pilot(book)
    _design(book)
    _paired(book)
    _late(book)
    _shapes(book, reports["h1"]["records"])
    _exact_values(book)
    _context(book)
    _domain_constants(book)
    _plan(book)


def _exact_values(book):
    """Distinguish exact analytical references from rounded numerical checks."""
    from fractions import Fraction

    from .methods import _loss_cases

    by_name = {label: matrix for label, _, matrix in _loss_cases()}
    a = Fraction(float(by_name["same_sign"][0, 0]))
    b = Fraction(float(by_name["orientation"][0, 0]))
    y1, y2 = 1, 3
    w1, w2 = Fraction(1, 4), Fraction(1, 10)
    for name, value, label, rule in (
        (
            "diagonal",
            1 / a,
            "Gleichgerichtete Residuen bei diagonaler Gewichtung",
            "Beide Residuen sind eins, beide Varianzen zwei. Das Mittel der quadrierten Residuen geteilt durch ihre Varianz ist 1/2.",
        ),
        (
            "transposed",
            1 / (2 * b),
            "Vertauschtes Dreieckssystem",
            "Bei Lᵀz=(1, 0) ist z₂=0 und z₁=1/√C₁₁. Die Hälfte des Quadrats ist 1/(2 × 2,5).",
        ),
        (
            "intercept",
            (w1 * y1 + w2 * y2) / (w1 + w2),
            "Konstantenschätzung bei diagonaler Gewichtung",
            "(1/4 + 3/10)/(1/4 + 1/10) als exakter Bruch. Die Lösung in Float64 kann in der letzten Stelle abweichen.",
        ),
    ):
        book.metric(
            "crosscheck." + name,
            str(value),
            label=label,
            rule=rule,
            source="scripts/check_julia_loss.py und julia/test/constant_optimization.jl",
            kind="abgeleitet",
        )


def _zoom(rows):
    if sorted(r["block"] for r in rows) != list(range(1, 31)):
        raise ValueError("Missing or repeated AR(1) interaction block")
    values = []
    for r in rows:
        a, b, c, d = (r[f"term{i}"] for i in range(1, 5))
        v = None if None in (a, b, c, d) else (a - b) - (c - d)
        if v != r["value"] or (v is None) != bool(r["reason"]):
            raise ValueError("Inconsistent interaction contrast")
        if v is not None:
            values.append(v)
    return f"{sum(-0.25 <= v <= 0.25 for v in values)}/{len(values)}"


def _context(book):
    import window_rank

    def add(key, value, label, rule, dataset, unit="", kind="abgeleitet"):
        book.metric(
            "crosscheck." + key,
            value,
            label=label,
            rule=rule,
            source=book.catalog.get(dataset, dataset),
            evidence=f"digital/{dataset}.csv",
            kind=kind,
            unit=unit,
        )

    for hz in (200, 250):
        rows = [
            r
            for r in book.datasets["synthetic_pairs"]
            if r["series"] == "matrix"
            and r["model"] == "ar1"
            and r["level"] == "both"
            and r["hz"] == hz
            and r["contrast"] == "I"
        ]
        add(
            f"zoom_{hz}",
            _zoom(rows),
            f"{hz} Hz, AR(1) · Ausschnitt / vollständig",
            "(E4096 − E64) bei stärkerem Rauschen minus (E4096 − E64) am Referenzpegel. Beträge ≤ 0,25 unter allen vollständigen Vierergruppen zählen.",
            "synthetic_pairs",
        )
    for r in book.datasets["uses"]:
        if r["status"] != "success" and r["series"] in ("matrix", "main"):
            add(
                "missing." + r["use_id"],
                r["block"],
                f"Fehlende Ausgabe · {r['use_id']}",
                f"Blockkennung des nicht ausgewählten Pakets. Grund {r['reason']}. Wiederverwendung ändert die Paketherkunft nicht.",
                "uses",
                kind="empirisch",
            )
    white = [
        r
        for r in book.datasets["synthetic_pairs"]
        if r["series"] == "main"
        and r["hz"] == 250
        and r["model"] == "white"
        and r["level"] == "sigma"
        and r["contrast"] == "E4096-E64"
    ]
    add(
        "duration_white",
        f"{sum(r['value'] is not None for r in white)}/{len(white)}",
        "250 Hz · σ = 0,05 · Weiß · Verfügbarkeit",
        "E4096 und E64 desselben Blocks. Nur Paare mit zwei verfügbaren Formeln zählen.",
        "synthetic_pairs",
    )
    for k in ("main", "support"):
        offset = book.metrics[f"example.{k}_offset"]
        add(
            "distance_" + k,
            abs(offset["value"]),
            offset["label"] + " · Betrag",
            "Betrag der vorzeichenbehafteten Zeitdifferenz. Ein negatives Vorzeichen bedeutet einen früheren Prüfpunkt.",
            "point_index",
            "s",
        )
    for r in book.datasets["alpha_values"]:
        if r["series"] == "Synthetisch":
            add(
                f"alpha.{r['position']}",
                r["alpha"],
                f"Synthetisches α-Raster · Position {r['position']}",
                "Eintrag aus dem synthetischen Auswahlraster in aufsteigender Reihenfolge.",
                "alpha_values",
                kind="Parameter",
            )
    u, v = window_rank.GRIDS["hankel"]
    ticks = sorted({x + y for x in u for y in v})
    step = ticks[1] - ticks[0]
    if ticks != [ticks[0] + j * step for j in range(5)]:
        raise ValueError("Unexpected Hankel spacing")
    book.metric(
        "crosscheck.spacing",
        1000 * step / window_rank.DENOMINATOR,
        label="Schrittweite der Hankel-Prüfung",
        unit="ms",
        source="scripts/window_rank.py · GRIDS[hankel], DENOMINATOR",
        rule="Alle verschiedenen Summen aus Zeilen- und Spaltenversatz aufsteigend ordnen, konstanten Abstand prüfen und in Millisekunden umrechnen.",
        kind="abgeleitet",
    )
    (aborted,) = [
        r
        for r in book.datasets["timings"]
        if r["run"] == "main" and r["event"] == "original_aborted_case_call"
    ]
    minutes, seconds = divmod(round(aborted["wall_seconds"]), 60)
    for k, value in [("min", minutes), ("s", seconds)]:
        add(
            "abort_" + k,
            value,
            "Abgebrochener Fallversuch 002 · " + k,
            "wall_seconds des original_aborted_case_call auf ganze Sekunden runden. Ganzzahlige Division durch 60 liefert Minuten, Rest sind Sekunden. In Abschnittsdauer enthalten.",
            "timings",
            k,
        )
    for unit in ["h", "min"]:
        book.metric(
            "crosscheck.aborted001_" + unit,
            None,
            label="Abbruch 001 · " + unit,
            unit=unit,
            rule="Kein Schätzwert. Umschließenden ursprünglichen Aufruf prüfen.",
            source="main-study-manjaro-001-partial.tar.gz und ursprünglicher Aufruf mit Zeitnachweis erforderlich.",
        )


def _domain_constants(book):
    """Report constants from the original trees in the two domain examples."""
    hole = "matrix.signal_250_6ms-ar1-01.reference.ordinary"
    pole = "matrix.signal_250_6ms-white-08.reference.estimated_64s"
    source = {
        r["package_id"]: r["tree"]
        for r in book.datasets["formulas"]
        if r["package_id"] in (hole, pole)
    }
    cases = (
        (hole, "hole", "10", 1, "Zähler des inneren Bruchs"),
        (pole, "slope", "0110", -1, "Linearer Nenner, Koeffizient von t"),
        (pole, "offset", "010", 1, "Linearer Nenner, Konstante"),
        (pole, "omega", "1000", 1, "Koeffizient des Kosinusarguments"),
        (pole, "rate", "1100", 1, "Koeffizient des Exponentialarguments"),
    )
    for uid, key, path, sign, label in cases:
        node = source[uid]
        for j in path:
            node = node["children"][int(j)]
        if node["kind"] != "constant":
            raise ValueError(f"{uid} is missing the constant at {path}")
        rule = f"Originalbaum, Kindindizes {path} ab Wurzel, nullbasiert. value_hex als Float64 lesen."
        if sign == -1:
            rule += (
                " Die Umformung a − b·t in (−b)·t + a erfordert den Vorzeichenwechsel."
            )
        book.metric(
            f"crosscheck.domain.{key}",
            sign * float.fromhex(node["value_hex"]),
            label=label,
            source=uid,
            rule=rule,
            evidence="digital/formulas.json",
            digits=6,
        )


def _plan(book):
    """Expose atomic plan fields separately from empirical counts."""
    import hanford_case_calibration as calibration
    import hanford_case_plan
    from matrix_supplement_plan import DURATIONS

    from ringdown_sr import local_optimizer, main_study_inputs, prediction_reference
    from ringdown_sr import restart_budget_confirmation_profile as second
    from ringdown_sr import restart_confirmation_profile as first

    def par(
        key,
        value,
        label,
        source,
        unit="",
        rule="Wert aus der angegebenen Protokollversion.",
    ):
        book.metric(
            "plan." + key,
            value,
            label=label,
            unit=unit,
            kind="Parameter",
            rule=rule,
            source=source,
        )

    schedule = hanford_case_plan.checked_schedule()
    source = "data/hanford_case_001.json und scripts/hanford_case_calibration.py · ROLES, reserve_seconds"
    for role, bounds in {
        **calibration.ROLES,
        "reserve": schedule["reserve_seconds"],
    }.items():
        start, stop = bounds
        par(
            role + ".start",
            start,
            "H1 · " + role + " · Beginn ab GPS-Ursprung",
            source,
            "s",
        )
        par(
            role + ".stop",
            stop,
            "H1 · " + role + " · Exklusives Ende ab GPS-Ursprung",
            source,
            "s",
        )
        if role in {"validation", "control"}:
            par(
                role + ".windows",
                (stop - start) * 4,
                "H1 · " + role + " · Fenster",
                source,
                rule="Abschnittslänge in Sekunden multipliziert mit vier, da die Fenster im Abstand einer Viertelsekunde beginnen.",
            )
        elif role == "train":
            par(
                role + ".length",
                stop - start,
                "H1 · Kovarianzschätzung · Dauer",
                source,
                "s",
                "Exklusives Ende abzüglich Beginn.",
            )
    for index, seconds in enumerate(DURATIONS, 1):
        par(
            f"background.{index}",
            seconds,
            f"Synthetischer Hintergrund · Stufe {index}",
            "scripts/matrix_supplement_plan.py · DURATIONS",
            "s",
        )
    for index, bits in enumerate(prediction_reference.PRECISIONS, 1):
        par(
            f"precision.{index}",
            bits,
            f"Referenzintervall · Stufe {index}",
            "src/ringdown_sr/prediction_reference.py · PRECISIONS",
            "Bit",
        )
    par(
        "evaluation",
        2 * main_study_inputs.EVALUATION_POINTS,
        "Synthetische Prüfzeiten über das lange Fenster",
        "scripts/window_comparison_grid.py · evaluation_times",
        rule="Die frühe und die gleich große späte Hälfte der Prüfzeiten addieren.",
    )
    for profile, (iterations, restarts) in local_optimizer.PROFILES.items():
        source = "src/ringdown_sr/local_optimizer.py · PROFILES"
        par(
            f"{profile}.iterations",
            iterations,
            f"{profile} · Lokale Iterationen",
            source,
        )
        par(
            f"{profile}.restarts",
            restarts,
            f"{profile} · Zusätzliche Neustarts",
            source,
        )
    old = first.configuration()
    new = second.configuration()
    source = "data/restart_confirmation_protocol.json"
    par("first.signals", len(old["signals"]), "Erste Bestätigung · Signale", source)
    par("first.members", old["members"], "Erste Bestätigung · Suchstarts", source)
    par(
        "first.iterations",
        old["restart_iterations"],
        "Erste Bestätigung · Iterationen im Neustartarm",
        source,
    )
    source = "data/restart_budget_confirmation_protocol.json"
    par("second.signals", len(new["signals"]), "Zweite Bestätigung · Signale", source)
    par(
        "second.blocks",
        new["blocks_per_signal"],
        "Zweite Bestätigung · Blöcke je Signal",
        source,
    )
    for arm in new["arms"]:
        for key, label in (
            ("members", "Suchstarts"),
            ("iterations", "Iterationen je Start"),
        ):
            par(
                f"second.{arm['name']}.{key}",
                arm[key],
                f"Zweite Bestätigung · {arm['name']} · {label}",
                source,
            )
