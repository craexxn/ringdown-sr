"""Key every scientific use to the original package. A repeated expression is not an ID."""

import json
import math
from collections import Counter

import check_hanford_transfer
import check_window_pairing

from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study_inputs

from .inputs import export_plots

METHODS = {
    "ordinary": "O",
    "known_covariance": "K",
    "estimated_64s": "E64",
    "estimated_512s": "E512",
    "estimated_4096s": "E4096",
}
SOURCE = "final/results.json · 002 sections[].assessments, Ergänzung records, Fenster short/long, H1 records. Identitäten und Kosten in digital/uses.csv."


def only(rows):
    if len(set(rows)) != len(rows):
        raise ValueError("Duplicate scientific use")


def check_short(item, origin):
    for key in ("costs", "errors", "source_identity"):
        sources._same(item[key], origin[key], "Wrong historical K package: " + key)
    sources._same(
        item["candidate"], origin["original_candidate"], "Changed historical K formula"
    )
    if item["origin"] != origin["matrix_origin"]:
        raise ValueError("Wrong provenance of short K package")


def row(
    uid,
    pid,
    series,
    cid,
    hz,
    noise,
    block,
    level,
    arm,
    ms,
    package,
    item,
    candidate,
    where,
    sigma=None,
    ratio=None,
    plot="",
):
    ident = package.get("source_identity", {})
    reason = item["errors"]["main"]["relative_l2_reason"]
    status = package["status"]
    if (
        package["search_calls"] != 4
        or (status == "success") != (candidate is not None)
        or (status == "success") == bool(reason)
    ):
        raise ValueError("Invalid package status: " + uid)
    formula = None if candidate is None else candidate["display_equation"]
    tree = (
        None
        if candidate is None
        else sources.sha256(sources.json_bytes(candidate["tree"]))
    )
    return dict(
        use_id=uid,
        package_id=pid,
        series=series,
        reused=uid != pid,
        case_id=cid,
        hz=hz,
        noise=noise,
        block=block,
        level=level,
        method=arm,
        ms=ms,
        sigma=sigma,
        R103=ratio,
        status=status,
        reason=reason,
        search_calls=package["search_calls"],
        L25=item["errors"]["main"]["relative_l2"],
        L_train=item["errors"]["training"]["relative_l2"],
        L_support=item["errors"]["support"]["relative_l2"],
        loss=candidate["loss"] if candidate else None,
        complexity=candidate["complexity"] if candidate else None,
        formula=formula,
        tree_sha256=tree,
        package_sha256=ident.get("package_sha256", package.get("report_sha256")),
        member=ident.get(
            "selected_member_path", package.get("selected_candidate_path")
        ),
        source_path=where,
        graphic=plot + ".pdf" if plot else "",
        points=plot + ".csv"
        if plot
        else "digital/punkte/"
        + "__".join((cid, level, ident["condition"]))
        + ".csv.gz",
        **package["costs"],
    )


def build(book, reports):
    specs = {r["id"]: r for r in main_study_inputs.case_specs()}
    common, _ = main_study_inputs.derive_common_inputs()
    check_window_pairing.index_reports(
        reports["main"],
        reports["matrix"],
        reports["plan"],
        reports["bindings"],
        specs,
        common,
    )
    uses = []
    refs = {}
    trees = []

    def add(use, candidate):
        uses.append(use)
        if not use["reused"]:
            trees.append(
                {
                    "package_id": use["package_id"],
                    "formula": use["formula"],
                    "reason": use["reason"],
                    "tree": candidate["tree"] if candidate else None,
                    "tree_sha256": use["tree_sha256"],
                }
            )

    for s, section in reports["main"]["sections"].items():
        for i, a in enumerate(section["assessments"]):
            idn = a["source_identity"]
            cid, condition = idn["case_id"], idn["condition"]
            uid = f"main.{cid}.{condition}"
            hz = int(s.split("_")[1])
            sig = reports["plan"]["signals"][s]
            add(
                row(
                    uid,
                    uid,
                    "main",
                    cid,
                    hz,
                    idn["model"],
                    idn["block"],
                    "original" if hz == 250 else "reference",
                    METHODS[condition],
                    25,
                    a,
                    a,
                    a["original_candidate"],
                    f"sections.{s}.assessments[{i}]",
                    section["signal_normalization"]["noise_standard_deviation"],
                    sig["original_power_ratio"],
                ),
                a["original_candidate"],
            )
    for i, a in enumerate(reports["matrix"]["records"]):
        idn = a["source_identity"]
        cid, condition, level = idn["case_id"], idn["condition"], a["matrix_level"]
        uid = f"matrix.{cid}.{level}.{condition}"
        pid = f"main.{cid}.{condition}" if a["matrix_origin"] == "main_002" else uid
        sig = reports["plan"]["signals"][idn["signal_id"]]
        hz = int(idn["signal_id"].split("_")[1])
        sigma = sig["levels"][level]["sigma"]
        u = row(
            uid,
            pid,
            "matrix",
            cid,
            hz,
            idn["model"],
            idn["block"],
            level,
            METHODS[condition],
            25,
            a,
            a,
            a["original_candidate"],
            f"records[{i}]",
            sigma,
            reports["plan"]["power_ratios"][level],
        )
        add(u, a["original_candidate"])
        if condition == "known_covariance" and level == "reference":
            refs[cid] = (a, u)
    for i, r in enumerate(reports["window"]["records"]):
        cid = r["case_id"]
        old, u = refs[cid]
        check_short(r["short"], old)
        for side, ms in (("short", 25), ("long", 50)):
            item = r[side]
            uid = f"window.{cid}.{side}"
            pid = u["package_id"] if ms == 25 else uid
            plot = export_plots(book, reports, "window", cid, f"{ms}ms", item)
            add(
                row(
                    uid,
                    pid,
                    "window",
                    cid,
                    u["hz"],
                    u["noise"],
                    u["block"],
                    "reference",
                    "K",
                    ms,
                    old if ms == 25 else r["package"],
                    item,
                    item["candidate"],
                    f"records[{i}].{side}",
                    u["sigma"],
                    u["R103"],
                    plot,
                ),
                item["candidate"],
            )
    for i, r in enumerate(reports["h1"]["records"]):
        cid = r["case_id"]
        uid = "h1." + cid
        check_hanford_transfer.check_selection(r, reports["h1"]["attempts"][cid])
        plot = export_plots(book, reports, "h1", cid, "curve", r)
        add(
            row(
                uid,
                uid,
                "h1",
                cid,
                r["frequency_hz"],
                "H1",
                r["block"],
                "H1",
                r["arm"],
                25 if r["n"] == 103 else 50,
                r["package"],
                r,
                r["candidate"],
                f"records[{i}]",
                plot=plot,
            ),
            r["candidate"],
        )
    only([u["use_id"] for u in uses])
    unique = [u for u in uses if not u["reused"]]
    if {r["package_id"] for r in uses} != {r["use_id"] for r in unique}:
        raise ValueError("Orphan import")
    book.data(
        "uses",
        uses,
        SOURCE
        + " · Verwendungen mit Verweis auf die einmalige Auswahl. R103 bezeichnet das synthetische Leistungsverhältnis des kurzen Fensters.",
    )
    book.data(
        "packages",
        unique,
        "Originalpakete einschließlich Ausfällen, ohne Übernahmen. Worker- und Fitzeit in Sekunden. L25 ungewichtet, loss nativer Trainingsverlust.",
    )
    book.data(
        "formulas",
        trees,
        "Unveränderte Darstellung und geordneter Originalbaum je Paket. t in s, H1 in 10⁻²⁰ Strain, sonst dimensionslos.",
    )
    availability(book, uses)
    costs(book, uses, reports)
    failures = [
        {
            "id": u["package_id"],
            "reason": u["reason"],
            "used": ", ".join(
                v["series"] for v in uses if v["package_id"] == u["package_id"]
            ),
        }
        for u in unique
        if u["reason"]
    ]
    book.table(
        "failures",
        "Pakete ohne Auswahl",
        failures,
        main=False,
        source=SOURCE,
        rule="Alle Verwendungen der betroffenen Originalpakete. Kein Ersatz, keine Imputation.",
        labels={"id": "Paket", "reason": "Ausfallgrund", "used": "Serien"},
    )


def availability(book, uses):
    selected = [u for u in uses if u["series"] == "matrix"]

    def summary(key, group):
        planned = Counter(u["method"] for u in group)
        if set(planned) != set(METHODS.values()) or len(set(planned.values())) != 1:
            raise ValueError("Incomplete matrix group")
        counts = Counter(u["method"] for u in group if u["status"] == "success")
        return {
            "id": key,
            "planned": planned["O"],
            **{m: counts[m] for m in METHODS.values()},
            "total": f"{counts.total()}/{len(group)}",
        }

    rows = []
    for noise, name in (("ar1", "AR(1)"), ("white", "weiß")):
        for hz in (200, 250):
            for level, label in (("reference", "Rref"), ("higher_noise", "Rref/4")):
                rows.append(
                    summary(
                        f"{hz} Hz · {name} · {label}",
                        [
                            u
                            for u in selected
                            if (u["noise"], u["hz"], u["level"]) == (noise, hz, level)
                        ],
                    )
                )
    rows.append(summary("Gesamt", selected))
    book.table(
        "availability",
        "Auswertbare Methodenpakete an den beiden gemeinsamen Pegeln",
        rows,
        page=(33, 34),
        number=5,
        source=SOURCE,
        rule="Je Signal, Rauschmodell und Pegel zählt status = success. Gesamt enthält alle fünf Varianten einschließlich der Übernahmen aus 002.",
        labels={
            "id": "Signal · Rauschen · Pegel",
            "planned": "Plan je Arm",
            "total": "Gesamt",
        },
        digits=0,
        evidence="digital/uses.csv",
    )
    for scope, group in [
        ("matrix", selected),
        ("separate", [u for u in uses if u["series"] == "main" and u["hz"] == 250]),
    ]:
        for model in ("ar1", "white"):
            g = [u for u in group if u["noise"] == model]
            book.metric(
                f"{scope}.{model}.selected",
                f"{sum(u['status'] == 'success' for u in g)}/{len(g)}",
                label=f"{scope} · {model} · Auswahlen",
                source=SOURCE,
                page=34,
                rule="Erfolgreiche Pakete / geplante Pakete innerhalb des Rauschmodells.",
                evidence="digital/uses.csv",
            )


def costrow(name, group):
    def total(*keys):
        return math.fsum(r[k] for r in group for k in keys) / 3600

    return {
        "id": name,
        "planned": len(group),
        "selected": sum(r["status"] == "success" for r in group),
        "failed": sum(r["status"] != "success" for r in group),
        "starts": sum(r["search_calls"] for r in group),
        "worker_h": total("worker_wall_seconds"),
        "fit_h": total("fit_wall_seconds"),
        "cpu_h": total("cpu_user_seconds", "cpu_system_seconds"),
        "callbacks": sum(r["callback_calls_during_fit"] for r in group),
    }


def costs(book, uses, reports):
    labels = {
        "id": "Umfang",
        "planned": "Pakete",
        "selected": "Auswahl",
        "failed": "Ausfall",
        "starts": "Starts",
        "worker_h": "Worker h",
        "fit_h": "Fit h",
        "cpu_h": "CPU h",
        "callbacks": "Aufrufe",
    }
    unique = [u for u in uses if not u["reused"]]
    new = [
        costrow(s, [r for r in unique if r["series"] == s])
        for s in ("main", "matrix", "window", "h1")
    ]
    new.append(costrow("Gesamt", unique))
    rule = "Summe der Workerzeiten einschließlich Ausfällen in Stunden. Fitzeit ist enthalten. CPU = User + System. Keine Addition mit übergeordneten Aufrufzeiten."
    book.table(
        "balance",
        "Eindeutige Pakete und summierte Kosten",
        new,
        source=SOURCE,
        rule=rule + " Übernahmen nur in der Ursprungsserie.",
        labels=labels,
        digits=2,
        evidence="digital/packages.csv",
    )
    by_use = []
    for s in ("main", "matrix", "window", "h1", "250 Hz · σ = 0,05"):
        g = [
            r
            for r in uses
            if r["series"] == s
            or (s.startswith("250") and r["series"] == "main" and r["hz"] == 250)
        ]
        by_use.append(costrow(s, g))
        by_use.append(costrow(s + " · Ausfälle", [r for r in g if r["reason"]]))
        for m, ms in sorted({(r["method"], r["ms"]) for r in g}):
            by_use.append(
                costrow(
                    f"{s} · {m} · {ms} ms",
                    [r for r in g if r["method"] == m and r["ms"] == ms],
                )
            )
    book.table(
        "effort",
        "Kosten nach Verwendung und Methode",
        by_use,
        source=SOURCE,
        main=False,
        rule=rule + " Teilmengen und Übernahmen überlappen.",
        labels=labels,
        digits=2,
        evidence="digital/uses.csv",
        units={
            "worker_h": "h",
            "cpu_h": "h",
            "fit_h": "h",
            "planned": "Pakete",
            "failed": "Pakete",
            "selected": "Pakete",
            "starts": "Starts",
            "callbacks": "Aufrufe",
        },
    )
    events = []

    def event(run, key, record):
        if "wall_seconds" in record:
            events.append(
                {
                    "run": run,
                    "event": key,
                    **{
                        k: record.get(k)
                        for k in (
                            "scope",
                            "case_id",
                            "status",
                            "wall_seconds",
                            "cpu_measurement_complete",
                            "cpu_user_seconds",
                            "cpu_system_seconds",
                        )
                    },
                }
            )

    ledger = reports["main"]["cost_ledger"]
    for key in ("original_section_call", "original_aborted_case_call"):
        event("main", key, ledger[key])
    for key in ("main_verify", "matrix_run", "matrix_verify", "window_run", "h1_run"):
        for i, line in enumerate(reports.get(key, b"").splitlines(), 1):
            if line.startswith(b'{"cpu_'):
                event(key, i, json.loads(line))
    book.data(
        "timings",
        events,
        "Einzelne umschließende Aufrufe, getrennt von Workerzeiten. Auch unvollständige CPU-Messungen und verschachtelte Prüfungen. Nicht summieren.",
    )
    book.metric(
        "main.abort_seconds",
        ledger["original_aborted_case_call"]["wall_seconds"],
        label="Abgebrochener Fallversuch 002",
        page=35,
        source="002 cost_ledger.original_aborted_case_call.wall_seconds",
        rule="Verstrichene Zeit im Aufruf. Teil der Abschnittsdauer.",
        unit="s",
        digits=0,
        evidence="digital/timings.csv",
    )
    book.issue(
        "aborted_001",
        "Die Dauer des verworfenen Laufs 001 ist nicht im 002-Transfer nachgewiesen. CPU unvollständig.",
        page=35,
        need="main-study-manjaro-001-partial.tar.gz und ursprünglicher Aufruf mit Zeitnachweis, SHA-256 im Ergebnisindex offen.",
    )
