"""Independent arithmetic and topology audits of the recorded selections."""

import csv
import math
from collections import Counter, defaultdict
from fractions import Fraction

import verify_hanford_rank as h1
import verify_window_rank as independent
import window_rank
from verify_window_metrics import Comparisons

from ringdown_sr.structure import _validated_tree
from ringdown_sr.structure_algebra import Algebra

from .family import DOMAIN, NOISE
from .ledger import stamp

RANK = (
    "Für einen einzelnen gedämpften Kosinus hat (g(uᵢ+vⱼ)) nach dem Additionstheorem "
    "höchstens Rang zwei. Eine einzige auf dem Gitter definierte 3×3-Determinante mit "
    "0 außerhalb des Intervalls widerlegt die Identität. Ein Einschluss beweist keine Zugehörigkeit. "
    "Historisch und mit Ergänzung getrennt zählen, je Formel höchstens ein Ausschluss. "
    "MPFR 128 Bit, für x ≤ −256 zusätzlich 0 < exp(x) < 2⁻²⁵⁶. Exakte Grenzen in h1_certificates.json."
)
DEPTH = "Neu aggregiert aus Einzelwerten"
PROOF = "Mathematischer Nachweis mit unabhängiger Intervallkontrolle"
STRUCT = "Geordnete Originalbäume · ersetze nur Zahlen durch denselben Platzhalter. Fehlende Ausgaben bleiben im Plan."


def separated(bound):
    if bound is None:
        return False
    a, b = independent.ref_bounds(bound)
    if a > b:
        raise ValueError("Invalid interval")
    return a > 0 or b < 0


def rank_cases(data, trees, *, check=True):
    """Literal interval re-evaluation includes every point, not just determinant signs."""
    iv = independent.MPIntervalContext()
    iv.dps = 80
    counts = Counter()
    for r in data:
        tree = trees[r["use_id"]]
        certs = r["certificates"]
        if set(certs) != set(independent.GRIDS):
            raise ValueError("Gitter fehlen")
        if check:
            independent.rank(
                iv,
                tree,
                {"precision_bits": 128, "status": "excluded", "certificates": certs},
                r["side"],
                r["use_id"],
                counts,
            )
        for name, c in certs.items():
            if not separated(c["determinant"]):
                raise ValueError("Determinantenintervall enthält null")
            yield {
                "use_id": r["use_id"],
                "package_id": r["use_id"],
                "grid": name,
                "tree_sha256": r["tree_sha256"],
                "before": name not in r["supplements"],
                "after": True,
                "precision": 128,
                "time_s": str(c["time_numerators"]) + "/8192",
                "bounds": c["determinant"],
                "formula": r["formula"],
            }


def rank_inputs(book, reports):
    data = []
    for r in reports["h1"]["records"]:
        if not r["candidate"]:
            continue
        tree = r["candidate"]["tree"]
        certs = dict(r["rank"]["certificates"])
        extra = []
        for name, c in list(certs.items()):
            if c["status"] == "unresolved":
                expr = window_rank._expression(_validated_tree(tree), Algebra(), [])
                certs[name] = h1.supplement(expr, independent.GRIDS[name])
                extra.append(name)
        data.append(
            {
                "use_id": "h1." + r["case_id"],
                "tree_sha256": r["rank"]["tree_sha256"],
                "formula": r["candidate"]["display_equation"],
                "side": "short" if r["n"] == 103 else "long",
                "certificates": certs,
                "original": r["rank"]["certificates"],
                "supplements": extra,
            }
        )
    book.data("h1_certificates", data, RANK)
    trees = {r["package_id"]: r["tree"] for r in book.datasets["formulas"]}
    return list(rank_cases(data, trees))


def replay(recipe):
    op, rows = recipe["operation"], recipe["rows"]
    if (
        not rows
        or len(rows) != recipe["planned"]
        or stamp(rows) != recipe["rows_sha256"]
    ):
        raise ValueError("Fehlende oder geänderte Operanden")
    if op.startswith("rank."):
        if len({(x["use_id"], x["grid"]) for x in rows}) != len(rows):
            raise ValueError("Doppelter Nachweis")
        if any(not separated(x["bounds"]) for x in rows):
            raise ValueError("Ungültiger Rangnachweis")
        formulas = {r["use_id"] for r in rows}
        before = {r["use_id"] for r in rows if r["before"]}
        return {
            "rank.before": len(before),
            "rank.after": len(formulas),
            "rank.total": len(rows),
            "rank.initial": sum(r["before"] for r in rows),
            "rank.extra": sum(not r["before"] for r in rows),
        }[op]
    values = [r["value"] for r in rows if r.get("value") is not None]
    if op == "sum":
        return sum(values)
    if op == "hours":
        return float(sum(Fraction(x) for r in rows for x in r["seconds"])) / 3600
    if op == "percent_change":
        a, b = values
        return 100 * (b - a) / a
    if op == "distinct":
        return len(set(values))
    if op == "fraction":
        return f"{sum(values)}/{len(values)}"
    if op.startswith("point."):
        col = op.split(".")[1]
        r = rows[0]
        if col == "ref":
            Comparisons()(r["use_id"], abs(r["estimate"] / r["A"] - 1), r["ref"])
        elif col in ("L25", "percent"):
            direct = r["scale"] * math.sqrt(
                r["sum_scaled_error_squared"] / r["sum_truth_squared"]
            )
            Comparisons()(r["use_id"], direct, r["L25"])
            if col == "percent":
                return 100 * r["L25"]
        elif col in ("peak", "L50"):
            if len(rows) != (1024 if col == "peak" else 2048):
                raise ValueError("Unvollständiges Zusatzraster")
            residuals = [v["prediction"] - v["truth"] for v in rows]
            direct = (
                max(map(abs, residuals)) / r["A"]
                if col == "peak"
                else math.hypot(*residuals) / math.hypot(*(v["truth"] for v in rows))
            )
            Comparisons()(r["use_id"], direct, r["archive"])
            return r["archive"] * (100 if col == "peak" else 1)
        return r[col]
    if op == "max":
        return max(values)
    if op == "min":
        return min(values)
    raise ValueError(op)


def build(book, reports, recipes):
    uses = {r["use_id"]: r for r in book.datasets["uses"]}

    def add(
        key,
        op,
        rows,
        *,
        title="",
        rule="",
        source="H1 · final/results.json · records",
        data="",
        level=DEPTH,
        unit="",
        series="h1",
    ):
        if key in recipes:
            return
        if not rows:
            raise ValueError("Leere Gruppe " + key)
        rec = {
            "operation": op,
            "series": series,
            "engine": "proof",
            "rows": rows,
            "planned": len(rows),
            "rows_sha256": stamp(rows),
            "function": "thesis_export.proof_ledger.replay",
            "level": level,
            "check": "Einzelzeilen erneut auswerten. Kein Rückgriff auf das Druckergebnis.",
        }
        if op in ("point.estimate", "point.A"):
            rec.update(
                verified=False,
                level="Archivwert ausgelesen",
                check="Keine unabhängige Neuschätzung der Amplitude.",
            )
        elif op.startswith("point."):
            rec["check"] = (
                "Gegenrechnung gegen Archivwert mit 256 × ulp(1) × max(1, |a|, |b|). Unveränderter Archivwert für die Darstellung. Punktsummen aus digital/l25_check.csv."
            )
        value = replay(rec)
        if key not in book.metrics:
            book.metric(
                key,
                value,
                label=title,
                source=source,
                rule=rule,
                evidence="digital/" + data + ".csv",
                unit=unit,
            )
        metric = book.metrics[key]
        if metric["value"] != value:
            raise ValueError(f"{key} · Gegenrechnung {value} statt {metric['value']}")
        rec.update(rule=rule or metric["rule"], result=value)
        recipes[key] = rec

    rank = rank_inputs(book, reports)
    for k, title in (
        ("before", "Ursprüngliche Rangausschlüsse · Formeln"),
        ("after", "Nach Ergänzung ausgeschlossene Formeln"),
        ("total", "Geprüfte Determinanten"),
        ("initial", "Ursprünglich von null getrennte Determinanten"),
        ("extra", "Ergänzte Determinanten"),
    ):
        add(
            "h1.rank." + k,
            "rank." + k,
            rank,
            title=title,
            rule=RANK,
            data="h1_certificates",
            level=PROOF,
        )
    # The counts cover executed packages once, irrespective of how often they occur.
    for group in book.tables["balance"]:
        series = group["id"]
        selected = [
            u
            for u in uses.values()
            if u["package_id"] == u["use_id"] and series in (u["series"], "Gesamt")
        ]
        if len({u["package_id"] for u in selected}) != len(selected):
            raise ValueError("Paket doppelt")
        for col, field in {
            "planned": None,
            "selected": "status",
            "failed": "status",
            "starts": "search_calls",
            "worker_h": "worker_wall_seconds",
            "fit_h": "fit_wall_seconds",
            "cpu_h": "cpu_user_seconds",
            "callbacks": "callback_calls_during_fit",
        }.items():
            rows = []
            for u in selected:
                v = u[field] if field else 1
                row = {
                    k: u[k]
                    for k in ("use_id", "package_id", "reason", "series", "source_path")
                }
                if field == "status":
                    row["status"] = v
                    v = int((v == "success") == (col == "selected"))
                if col.endswith("_h"):
                    row["seconds"] = (
                        [v, u["cpu_system_seconds"]] if col == "cpu_h" else [v]
                    )
                row["value"] = v
                rows.append(row)
            add(
                f"balance.{series}.{col}",
                "hours" if col.endswith("_h") else "sum",
                rows,
                series=series,
            )
    times = []
    for ms in (25, 50):
        key = f"h1.hours.{ms}"
        rows = [
            {
                "use_id": u["use_id"],
                "package_id": u["package_id"],
                "reason": u["reason"],
                "seconds": [u["worker_wall_seconds"]],
            }
            for u in uses.values()
            if u["series"] == "h1" and u["ms"] == ms
        ]
        add(
            key,
            "hours",
            rows,
            title=f"H1 · Worker bei {ms} ms",
            rule="Alle Worker-Sekunden einschließlich fehlender Auswahl summieren und durch 3600 teilen.",
            data="uses",
            unit="h",
        )
        times.append({"ms": ms, "value": book.metrics[key]["value"]})
    add(
        "h1.hours.change",
        "percent_change",
        times,
        title="Änderung der H1-Workerzeit",
        rule="100 × (h₅₀ − h₂₅)/h₂₅",
        data="uses",
        unit="%",
    )
    for group in book.tables["pilot_counts"]:
        for arm, col in (("R", "restart"), ("L", "long")):
            key = f"pilot_counts.{group['id']}.{col}"
            if book.metrics[key]["value"] is not None:
                rows = [
                    dict(**r, value=int(r["joint"]))
                    for r in book.datasets["pilot_confirmation_blocks"]
                    if r["signal"] == group["id"] and r["arm"] == arm
                ]
                add(key, "fraction", rows, series="pilot")

    _shapes(book, add)
    _structure(book, add, uses)
    _references(book, add)
    _h1_groups(book, reports, add)


def _shapes(book, add):
    raw = book.datasets["h1_shapes_detail"]

    def rows(group, fn):
        return [
            {
                "use_id": r["use_id"],
                "package_id": r["use_id"],
                "block": r["block"],
                "reason": r["reason"],
                "nodes": r["nodes"],
                "exp": r["exp"],
                "trig": r["trig"],
                "pattern_id": stamp(r["pattern"]) if r["pattern"] else None,
                "domain25": r["domain25"],
                "domain50": r["domain50"],
                "value": fn(r) if r["nodes"] else None,
            }
            for r in group
        ]

    counts = {
        "n": lambda r: 1,
        "patterns": lambda r: stamp(r["pattern"]),
        "twenty": lambda r: int(r["nodes"] == 20),
        "exp": lambda r: int(r["exp"]),
        "gap25": lambda r: int(r["domain25"] == "gap_proven"),
        "gap50": lambda r: int(r["domain50"] == "gap_proven"),
    }
    groups = defaultdict(list)
    for r in raw:
        groups[f"{r['hz']}.{r['ms']}.{r['arm']}"].append(r)
    for g, group in groups.items():
        for col, fn in counts.items():
            if col == "gap50" and group[0]["ms"] == 25:
                continue
            add(
                f"h1_shapes.{g}.{col}",
                "distinct" if col == "patterns" else "sum",
                rows(group, fn),
            )
    for k, op, fn, label in [
        ("patterns", "distinct", counts["patterns"], "Muster über alle Gruppen"),
        ("twenty", "sum", counts["twenty"], "Formeln an der Komplexitätsgrenze"),
        ("min", "min", lambda r: r["nodes"], "Kleinste Knotenzahl"),
        ("max", "max", lambda r: r["nodes"], "Größte Knotenzahl"),
        ("trig", "sum", lambda r: int(r["trig"]), "Mit Sinus oder Kosinus"),
        (
            "gap",
            "sum",
            lambda r: int("gap_proven" in (r["domain25"], r["domain50"])),
            "Lücke in mindestens einem Prüfbereich",
        ),
    ]:
        add(
            "h1.structure." + k,
            op,
            rows(raw, fn),
            title="H1 · " + label,
            rule=STRUCT,
            data="h1_shapes_detail",
        )
    for arm in ("O", "E64"):
        add(
            "h1.exp." + arm,
            "fraction",
            rows([r for r in raw if r["arm"] == arm], counts["exp"]),
            title=f"H1 · {arm} mit exp",
            rule="Mindestens ein exp-Knoten je verfügbarer Formel.",
            data="h1_shapes_detail",
        )


def _structure(book, add, uses):
    groups = defaultdict(list)
    for r in book.datasets["structure"]:
        if r["series"] == "matrix":
            group = "Gemeinsame Pegel"
        elif r["series"] == "main" and r["hz"] == 250:
            group = "Gesonderter Pegel"
        else:
            continue
        state = r["original_domain"]
        row = {
            "use_id": r["use_id"],
            "package_id": uses[r["use_id"]]["package_id"],
            "family": r["original_family"],
            "reason": r["original_reason"],
            "domain": state,
            "tree_sha256": r["tree_sha256"],
        }
        groups[group].append(row)
        groups[f"{r['hz']}.{NOISE[r['noise']]}.{r['level']}"].append(row)
    for name, group in groups.items():
        series = (
            "main" if "sigma05" in name or name == "Gesonderter Pegel" else "matrix"
        )
        for col, stage in {
            "planned": None,
            "yes": "proven_member",
            "no": "proven_nonmember",
            "open": "unresolved",
            "missing": "not_assessed",
        }.items():
            add(
                f"family_origin.{name}.{col}",
                "sum",
                [dict(r, value=int(not stage or r["family"] == stage)) for r in group],
                series=series,
            )
    for col, name, series in (
        ("common", "Gemeinsame Pegel", "matrix"),
        ("special", "Gesonderter Pegel", "main"),
    ):
        for category, label in [*DOMAIN.items(), (None, "Geplante Methodenpakete")]:
            rows = []
            for r in groups[name]:
                state = (
                    "gap_type_unknown"
                    if r["domain"] == "unresolved"
                    and r["reason"] == "original_domain_gap"
                    else r["domain"]
                )
                rows.append(dict(r, value=int(not category or category == state)))
            add(f"domain_origin.{label}.{col}", "sum", rows, series=series)


def _references(book, add):
    pairs = []
    for r in book.datasets["h1_metrics"]:
        uid = "h1." + r["case_id"]
        relative = abs(r["reference_amplitude"] / r["amplitude"] - 1)
        if not math.isclose(
            relative,
            r["reference_relative_l2"],
            abs_tol=256 * math.ulp(1.0),
            rel_tol=256 * math.ulp(1.0),
        ):
            raise ValueError("Fehler der Amplitudenschätzung " + uid)
        value = None if r["L25"] is None else int(r["L25"] > r["reference_relative_l2"])
        pairs.append(
            {
                "use_id": uid,
                "package_id": uid,
                "method": r["reference_method"],
                "A": r["amplitude"],
                "estimate": r["reference_amplitude"],
                "ref": r["reference_relative_l2"],
                "direct": relative,
                "L25": r["L25"],
                "value": value,
                "reason": r["reason"],
            }
        )
    add(
        "h1.classic.better",
        "sum",
        pairs,
        title="H1 · Referenz genauer als freie Kurve",
        rule="Je vollständigem Paar L₂₅ > |Â/A − 1| prüfen. Ein Gleichstand wäre kein Vorteil. Die vorgegebene Form verwendet bekannte Signalparameter.",
        data="h1_metrics",
    )
    for arm, method in [("O", "OLS"), ("E64", "GLS")]:
        group = [r for r in pairs if r["method"] == method]
        add(
            f"h1.complete.{arm}",
            "fraction",
            [dict(r, value=int(r["L25"] is not None)) for r in group],
            title="Vollständige H1-Paare · " + method,
            rule="Bei vorhandener Amplitudenreferenz alle zugehörigen freien Formeln mit definiertem L₂₅ zählen. Die Nenner schließen Ausfälle ein.",
            data="h1_metrics",
        )
        add(
            f"h1.below.{arm}.reference_relative_l2",
            "fraction",
            [dict(r, value=int(r["ref"] < 1)) for r in group],
        )
        add(
            "h1.max." + method,
            "max",
            [dict(r, value=100 * r["ref"]) for r in group],
            title="Größte relative Abweichung · " + method,
            rule="Maximum von 100 × |Â/A − 1| über alle verfügbaren Amplituden.",
            data="h1_metrics",
            unit="%",
        )
    controls = {x["use_id"]: x for x in book.datasets["l25_check"]}
    for r in pairs:
        for col in ["ref", "L25", "estimate", "A"]:
            if r[col] is not None:
                add(
                    r["use_id"] + "." + col,
                    "point." + col,
                    [{**r, **controls[r["use_id"]]}],
                    title=r["use_id"] + " · " + col,
                    rule="Einzelwert am gemeinsamen Prüfraster bzw. Amplitude. Referenzfehler mit |Â/A − 1| kontrolliert.",
                    data="h1_metrics",
                    level="Fehler aus skalierten Quadratsummen kontrolliert"
                    if col == "L25"
                    else "Amplitudenfehler direkt kontrolliert",
                )


def _h1_groups(book, reports, add):
    raw = book.datasets["h1_metrics"]
    original = {r["case_id"]: r for r in reports["h1"]["records"]}
    for n, scope, ms in [(103, "common", 25), (205, "full", 50)]:
        domains = []
        for r in book.datasets["h1_shapes_detail"]:
            if not r["nodes"] or r["ms"] < ms:
                continue
            initial = original[r["case_id"]]["proofs"][scope]["domain"]["status"]
            domains.append(
                {
                    "use_id": r["use_id"],
                    "package_id": r["use_id"],
                    "initial": initial,
                    "final": r[f"domain{ms}"],
                }
            )
        for k, fn in [
            ("initial", lambda r: r["initial"] == "defined_everywhere"),
            ("defined", lambda r: r["final"] == "defined_everywhere"),
            (
                "extra",
                lambda r: (
                    r["final"] == "defined_everywhere"
                    and r["initial"] != "defined_everywhere"
                ),
            ),
            ("gap", lambda r: r["final"] == "gap_proven"),
        ]:
            add(
                f"h1.domain.{ms}.{k}",
                "sum",
                [dict(r, value=int(fn(r))) for r in domains],
                title=f"Definitionsbereich {ms} ms · {k}",
                rule="Ursprüngliche Klassifikation und späteren Nachweis pro Formel getrennt auszählen. Bei 50 ms nur die lange Suche.",
                data="h1_shapes_detail",
            )
        values = []
        for r in raw:
            if r["n"] != n:
                continue
            uid = "h1." + r["case_id"]
            v = r["L25"]
            row = {
                "use_id": uid,
                "package_id": uid,
                "reason": r["reason"],
                "block": r["block"],
                "arm": r["arm"],
                "hz": r["frequency_hz"],
                "L25": v,
                "measurement": r["measurement"],
                "support": r["support"],
                "weighted": r["weighted_relative_l2"],
            }
            if v is not None:
                if n == 205:
                    row.update(
                        max_grid=r["errors"]["extra"]["max_over_amplitude"],
                        max_measured=r["errors"]["extra_training"][
                            "max_over_amplitude"
                        ],
                    )
                    if row["block"] == 2 and row["hz"] == 250 and row["arm"] == "E64":
                        for k, y, unit, rule in [
                            (
                                "peak",
                                100 * row["max_grid"],
                                "%",
                                "100 × größter Betrag des Fehlers der zusätzlichen Prüfwerte geteilt durch A.",
                            ),
                            (
                                "L50",
                                r["errors"]["full"]["relative_l2"],
                                "",
                                "Relativer Fehler über beide Fensterhälften, errors.full.relative_l2.",
                            ),
                        ]:
                            with (
                                book.root
                                / "digital"
                                / "original"
                                / "h1"
                                / r["case_id"]
                                / "curve.csv"
                            ).open() as stream:
                                points = [
                                    {
                                        "use_id": uid,
                                        "package_id": uid,
                                        "grid": x["grid"],
                                        "A": r["amplitude"],
                                        "archive": row["max_grid"]
                                        if k == "peak"
                                        else y,
                                        **{
                                            field: float(x[field])
                                            for field in (
                                                "time_s",
                                                "prediction",
                                                "truth",
                                            )
                                        },
                                    }
                                    for x in csv.DictReader(stream)
                                    if x["grid"] == "extra"
                                    or (x["grid"] == "main" and k == "L50")
                                ]
                            add(
                                "h1.extra." + k,
                                "point." + k,
                                points,
                                title="E64 · 250 Hz · Block 2 · " + k,
                                rule=rule,
                                data="h1_metrics",
                                unit=unit,
                                level="Direkt aus den Vorhersagen des Zusatzrasters kontrolliert",
                            )
                elif (
                    row["arm"] == "E64" and row["hz"] == 250 and row["block"] in (2, 5)
                ):
                    add(
                        f"h1.percent.{row['block']}",
                        "point.percent",
                        [
                            next(
                                x
                                for x in book.datasets["l25_check"]
                                if x["use_id"] == uid
                            )
                        ],
                        title="250 Hz · E64 · Block " + str(row["block"]),
                        rule="100 × L₂₅",
                        data="h1_metrics",
                        unit="%",
                    )
            values.append(row)
        for k, fn, rule in [
            ("total", lambda r: True, "Vollständige Formeln"),
            ("below", lambda r: r["L25"] < 1, "L₂₅ unter eins"),
        ]:
            add(
                f"h1.count.{ms}.{k}",
                "sum",
                [
                    dict(r, value=int(fn(r)) if r["L25"] is not None else None)
                    for r in values
                ],
                title=f"H1 · {ms} ms · {rule}",
                rule=rule
                + " je Verfahrensausgabe über beide Signale. Ausfälle eigens vermerken.",
                data="h1_metrics",
            )
        if n == 205:
            add(
                "h1.extra.large",
                "sum",
                [
                    dict(
                        r,
                        value=int(r["max_grid"] > 1 and r["max_measured"] > 1)
                        if r["L25"] is not None
                        else None,
                    )
                    for r in values
                ],
                title="Überschreitung der Amplitude auf beiden Zusatzrastern",
                rule="Je langer Formel Maximum der Abweichung auf beiden Zusatzrastern mit A vergleichen und die Schnittmenge zählen.",
                data="h1_metrics",
            )
        else:
            index = {(r["hz"], r["block"], r["arm"]): r for r in values}
            cases = []
            for (f, b, arm), r in index.items():
                if arm != "O":
                    continue
                q = index[f, b, "E64"]
                deltas = {
                    field: q[field] - r[field]
                    for field in ("L25", "measurement", "support", "weighted")
                }
                cases.append(
                    dict(
                        use_id_left=q["use_id"],
                        use_id_right=r["use_id"],
                        hz=f,
                        block=b,
                        **deltas,
                        value=int(
                            all(
                                (v > 0) - (v < 0)
                                == (deltas["L25"] > 0) - (deltas["L25"] < 0)
                                for v in (deltas["measurement"], deltas["support"])
                            )
                        ),
                    )
                )
            add(
                "h1.rasters",
                "sum",
                cases,
                title="Unveränderte Reihenfolge auf drei Rastern",
                rule="Vorzeichen von E64 − O auf dem Prüfraster, dem Messraster und bis zum letzten Messzeitpunkt vergleichen. Gewichtete Fehler separat betrachten.",
                data="h1_metrics",
            )
