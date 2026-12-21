"""Read the pinned pilot evidence without extracting archives or rerunning a search."""

import hashlib
import math
import re
import tarfile
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from ringdown_sr import (
    assessment_publication,
    local_optimizer,
    main_study_inputs,
    main_study_technical,
    noise_followup,
    noise_pilot,
    restart_budget_confirmation,
    restart_confirmation,
)
from ringdown_sr import assessment_sources as sources

LOCAL = "local-optimizer-manjaro-001.tar.gz"
FIRST = "restart-confirmation-manjaro-001.tar.gz"
CONFIRM = "restart-budget-confirmation-manjaro-001.tar.gz"
NOISE = "noise-pilot-manjaro-001.tar.gz"
FOLLOW = "noise-followup-manjaro-001-duration.tar.gz"
JULIA = "julia-loss-154080771461.log"
MEASUREMENTS = "hanford-messdaten-20261212-075225Z.zip"

SHARED = "main-study-manjaro-002-shared.tar.gz"
PREFLIGHT = assessment_publication.REPORT
PREFLIGHT_MEMBER = f"main-study-manjaro-002/technical/completion/{PREFLIGHT}"
PILOT_ARCHIVES = {
    # final/results.json, source_receipt.technical_report_sha256 (002).
    PREFLIGHT: "78151ca29a0a3392bcbd1f1709304550aea65bbdebe01c2b559489f0e63fb050",
    SHARED: "c314e22dabe0258c6885eb497465d50cf0aa120844742244252c19af6dd633fc",
    LOCAL: "1ab8c0aa91436c4b169c6c6efa8053e04c47ef57d07915f36ac476483276866d",
    FIRST: "cc5eec6e2fd0a0407f2371c7d6b7591e84e9c2e2cc850b509ed201ba59003468",
    CONFIRM: "4217baf42ceece7c451f01d388c0f1b9d76bfb58a2e205d0ac6d67aea2a574b2",
    NOISE: "86a099ebe193669c945abbb918e8b18dd15b21b6341da44622bc1f6efdc69688",
    FOLLOW: "bc32f591f5d92418e53a68e6d6f120547f0661e3ab1ec0fb0014cbedcb09ed9a",
    JULIA: "6ae1d2700d41d5c7f7a9dae780e9ae078f04a4965948c888cbab4f8355d7e70d",
    MEASUREMENTS: "886a6ebe7f7b57df31145c43d8775ab7e03c8288733e20ab8b0433967e91b373",
}


def inventory(book):
    """Expose the historical series and audit entry points, not rounded results."""
    lines = (
        (sources.ROOT / "docs/results_index.md")
        .read_text(encoding="utf-8")
        .splitlines()
    )
    archives = {}
    for line in lines:
        record = re.match(
            r"\| `([^`]+)`[^|]*\| `([^`]+\.(?:tar\.gz|zip))` \| `([0-9a-f]{64})`", line
        )
        if record:
            key, name, digest = record.groups()
            archives[key] = (name, digest)

    rows = []
    section = ""
    for lineno, line in enumerate(lines, 1):
        if line.startswith("## "):
            section = line[3:]
        if line.startswith("### "):
            key = line[4:]
            # Keep each subsection distinct, including independent replays and aborted runs.
            block = []
            for text in lines[lineno:]:
                if text.startswith(("### ", "## ")):
                    break
                block.append(text)
            details = " ".join(block)
            execution = None
        elif line.startswith("| `") and section in {
            "Entwicklungsversuche und numerische Kontrollserien",
            "Frühere Portabilitätsläufe mit offenen Archivangaben",
            "Nachträgliche Bewertungen",
            "Zusatzdiagnosen und offene Sicherung",
        }:
            key = line.split("`")[1]
            if key not in archives and not key.startswith(("manjaro:", "wsl2:")):
                continue
            details = line
            execution = next(iter(re.findall(r"/commit/([0-9a-f]{40})", line)), None)
        else:
            continue
        reports = list(
            dict.fromkeys(re.findall(r"\]\(([^()]+\.md(?:#[^()]*)?)\)", details))
        )
        archive, digest = archives.get(key, (None, None))
        rows.append(
            {
                "series": key,
                "section": section,
                "index_line": lineno,
                "report": reports or None,
                "commit": execution,
                "archive": archive,
                "archive_sha256": digest,
            }
        )
    book.data(
        "series_inventory",
        rows,
        "Quellenverzeichnis der Serien und Nachprüfungen in docs/results_index.md. Zeile und Berichte relativ zu docs/. Archiv und Commit soweit eindeutig tabelliert. Ein Eintrag belegt keine erneute Berechnung.",
    )


def read_reports(path, name):
    """Read authenticated originals and check the separate noise verification copies."""
    expected = PILOT_ARCHIVES[name]
    documents = []
    replay = {}
    if name in (NOISE, FOLLOW):
        # The pilot publishes the verification inside completion/, the follow-up
        # publishes directly to verification-duration/. Neither is a second run.
        root = name.removesuffix(".tar.gz").removesuffix("-duration")
        series = "series" if name == NOISE else "duration"
        verified = (
            "verification/completion" if name == NOISE else "verification-duration"
        )
        filename = assessment_publication.REPORT
        original = f"{root}/{series}/completion/{filename}"
        verification = f"{root}/{verified}/{filename}"
        adapter = noise_pilot if name == NOISE else noise_followup
        case_paths = {
            f"{root}/{series}/cases/{s['id']}/completion/{filename}": s["id"]
            for s in adapter.inputs.case_specs()
        }
    with Path(path).open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Changed pilot archive {name}")
        f.seek(0)
        with tarfile.open(fileobj=f, mode="r|gz") as tar:
            for member in tar:
                if not member.isfile():
                    continue
                if name in (NOISE, FOLLOW):
                    key = Path(member.name).as_posix()
                    if key not in (original, verification) and key not in case_paths:
                        continue
                    if key in replay or member.size > 128 * 1024 * 1024:
                        raise ValueError(f"Duplicate or oversized noise report {key}.")
                    raw = tar.extractfile(member).read()
                    replay[key] = sources.sha256(raw)
                    if key != verification:
                        record = sources.read_json(raw)
                        if (
                            key in case_paths
                            and record["case"]["id"] != case_paths[key]
                        ):
                            raise ValueError(f"Wrong noise case identity in {key}.")
                        documents.append((replay[key], record))
                    continue
                parts = Path(member.name).parts
                if (name == LOCAL and parts[-1] == "report.json") or (
                    name != LOCAL
                    and parts[-2:] == ("completion", assessment_publication.REPORT)
                ):
                    if member.size > 128 * 1024 * 1024:
                        raise ValueError("Oversized pilot report.")
                    raw = tar.extractfile(member).read()
                    record = sources.read_json(raw)
                    if record.get("format") in (
                        local_optimizer.FORMAT,
                        restart_budget_confirmation.FORMAT,
                        restart_confirmation.FORMAT,
                    ):
                        documents.append((sources.sha256(raw), record))
    if name in (NOISE, FOLLOW):
        if set(replay) != {original, verification, *case_paths}:
            raise ValueError(f"Incomplete noise reports in {name}.")
        if replay[original] != replay[verification]:
            raise ValueError(f"Noise verification differs from original in {name}.")
    return documents


def confirmations(book, documents, *, second):
    adapter = restart_budget_confirmation if second else restart_confirmation
    name = CONFIRM if second else FIRST
    key = "pilot_confirmation" if second else "pilot_restart"
    sections = {}
    for _, report in documents:
        if (
            report["format"] != adapter.FORMAT
            or report.get("scope") != "scientific"
            or "cells" not in report
        ):
            continue
        signal = report["signal"]
        if signal in sections:
            raise ValueError(f"Duplicate confirmation {signal}")
        result = adapter.comparison(report["cells"], signal)
        if result != report["comparison"]:
            raise ValueError("Pilot cell comparison differs from original.")
        sections[signal] = result
    signals = adapter.profile.configuration()["signals"]
    if documents and set(sections) != {s["name"] for s in signals}:
        raise ValueError("Incomplete pilot confirmation.")
    outcomes = []
    rows = []
    other = "L" if second else "I"
    for signal in signals:
        signal_id = signal["name"]
        totals = {}
        if sections:
            comparison = sections[signal_id]
            totals = comparison["totals"]
            for pair in comparison["pairs"]:
                for arm, result in pair["outputs"].items():
                    outcomes.append(
                        {
                            "signal": signal_id,
                            "block": pair["block"],
                            "arm": arm,
                            "selected_cell": result["selected_cell"],
                            "curve": result["A"],
                            "joint": result["A_and_original_family"],
                            "status": result["status"],
                            "members": result["members"],
                        }
                    )
        row = {
            "id": signal_id,
            "hz": signal["truth"]["frequency_hz"],
            "planned": len(signal["seeds"]),
            "restart": totals["R"]["A_and_original_family"] if totals else None,
            "long": totals[other]["A_and_original_family"] if totals else None,
        }
        rows.append(row)
        if totals:
            book.metric(
                key + "." + signal_id + ".curve",
                totals["R"]["A"],
                label=f"{signal_id} · Kurvenkriterium im Viererpaket",
                page=31,
                source=name,
                rule="Anzahl der ausgewählten Pakete mit Note A, unabhängig vom Familiennachweis.",
                evidence=f"digital/{key}_blocks.csv",
            )
    if outcomes:
        book.data(
            key + "_blocks",
            outcomes,
            "Originalauswahl und gemeinsame Kurven- und Familienerfolge je Pilotblock. Zellnummern und Mitglieder gelten je Signal.",
        )
    book.table(
        key,
        "Kurven- und Familienerfolge im rauschfreien Bestätigungsversuch"
        + ("" if second else " mit 500 Iterationen"),
        rows,
        labels={
            "id": "Signal",
            "hz": "Hz",
            "planned": "Je Arm geplant",
            "restart": "4 × 1.000" if second else "4 × 500",
            "long": "2 × 2.000" if second else "1 × 2.000",
        },
        source=f"{name} · completion/{assessment_publication.REPORT} · cells und comparison.pairs",
        rule="Je Signal und Arm die Anzahl gewählter Pakete mit A und nachgewiesener Originalfamilie. Bei fehlendem Archiv sind nur die Planwerte belegt.",
        page=31,
        number=4 if second else None,
        main=second,
        digits={"hz": 1},
        evidence=f"digital/{key}_blocks.csv" if outcomes else "",
    )


def _local(book, documents):
    (report,) = [r for _, r in documents if r["format"] == local_optimizer.FORMAT]
    if report["status"] != "completed" or report["final_verification"] != "passed":
        raise ValueError("Incomplete optimizer series.")
    summary = local_optimizer.comparison(report["cells"], final_verified=True)[
        "summaries"
    ]
    if not summary or summary != report["summaries"]:
        raise ValueError("Changed optimizer comparison.")
    book.table(
        "pilot_local",
        "Lokale Optimierung im Pilotversuch",
        [
            {
                "id": arm,
                "planned": r["count"],
                "curve": r["curve_successes"],
                "supported": r["supported_reconstructions"],
            }
            for arm, r in summary.items()
        ],
        labels={
            "id": "Profil",
            "planned": "Geplant",
            "curve": "Kurve",
            "supported": "Auch Struktur und Parameter",
        },
        page=31,
        main=False,
        source=LOCAL + " · report.json · cells",
        rule="Pro Profil die ursprüngliche Auswahl über alle gemeinsamen Startwerte zählen. Die historischen Prüfmarker bleiben erhalten.",
    )


def _noise(book, documents, *, duration):
    adapter = noise_followup if duration else noise_pilot
    name = FOLLOW if duration else NOISE
    series = [
        r
        for _, r in documents
        if r["format"] == adapter.FORMAT
        and r.get("technical") is False
        and (not duration or r["block"] == "duration")
    ]
    if len(series) != 1 or series[0]["status"] != "completed":
        raise ValueError("Expected exactly one completed noise series.")
    report = series[0]
    records = report["assessments"]
    summary = adapter.assessment.summary(
        records, **({"block": "duration"} if duration else {})
    )
    if summary != report["summary"]:
        raise ValueError("Changed pilot summary.")
    cases = {}
    for sha, case in documents:
        if case["format"] != adapter.CASE_FORMAT:
            continue
        cid = case["case"]["id"]
        if (
            cid in cases
            or report["case_reports_sha256"].get(cid) != sha
            or case["preparation_sha256"] != report["preparation_sha256"]
            or case["status"] != "completed"
            or (duration and case["block"] != "duration")
        ):
            raise ValueError(f"Wrong noise case binding for {cid}.")
        cases[cid] = case
    expected = {s["id"] for s in adapter.inputs.case_specs()}
    if set(cases) != expected or set(report["case_reports_sha256"]) != expected:
        raise ValueError("Incomplete noise case bindings.")
    rows = []
    for r in records:
        meta = r["source_identity"]
        model, block = meta["model"], meta["block"]
        arm = meta["condition" if duration else "arm"]
        cid = f"{model}-{block:02d}"
        case = cases[cid]
        if r not in case["assessments"]:
            raise ValueError("Case report differs from pilot series.")
        covariance = case["preparation_record"]["covariance_diagnostics"]
        if duration:
            frobenius = (
                covariance.get(arm, {}).get("relative_frobenius_error", {}).get("value")
            )
        else:
            frobenius = (
                covariance["relative_frobenius_error"]["value"]
                if arm == "estimated_covariance"
                else None
            )
        rows.append(
            dict(
                case_id=cid,
                case_report_sha256=report["case_reports_sha256"][cid],
                model=model,
                block=block,
                method=arm,
                status=r["status"],
                reason=r["primary"]["reason"],
                reference_status=None
                if duration
                else case["reference"]["arms"][arm]["status"],
                package_sha256=meta["package_sha256"],
                frobenius=frobenius,
                **{
                    grid: r["amplitude_errors"][grid]["rms_over_amplitude"]
                    for grid in adapter.assessment.ROLES
                },
            )
        )
    key = "pilot_duration" if duration else "pilot_noise"
    book.data(
        key + "_blocks",
        rows,
        "Ursprünglicher RMS-Fehler relativ zum Betrag der Amplitude je Raster. Matrixfehler nur für Schätzer, klassische Fitstatus nur im Rauschpilot.",
    )

    def emit(field, value, label, rule, **kwargs):
        book.metric(
            f"{key}.{field}",
            value,
            page=32,
            label=label,
            rule=rule,
            source=name
            + " · "
            + ("duration" if duration else "series")
            + "/completion/assessment_report.json",
            evidence=f"digital/{key}_blocks.csv",
            **kwargs,
        )

    if not duration:
        (example,) = [
            r
            for r in rows
            if r["case_id"] == "ar1-05" and r["method"] == "known_covariance"
        ]
        for grid, label in (
            ("training", "Messpunkte"),
            ("irregular", "Unregelmäßiges Raster"),
        ):
            emit(
                grid,
                example[grid] * 100,
                f"Pilot AR(1) Block 5, K · {label}",
                "100 × RMS-Fehler / |A|",
                unit="%",
                digits=2,
            )
        emit(
            "fits",
            sum(r["reference_status"] == "success" for r in rows),
            "Erfolgreiche klassische Fits",
            "Fälle mit Status success in reference.arms zählen.",
        )
    else:
        contrast = summary["models"]["ar1"]["contrasts"][
            adapter.assessment.PRIMARY_CONTRASTS["duration"]
        ]
        emit(
            "curve",
            sum(d["value"] is not None and d["value"] < 0 for d in contrast["values"]),
            "Folgestudie · kleinere Kurvenfehler",
            "Paare mit negativem Unterschied des unregelmäßigen RMS-Fehlers / |A|, 4096 s minus 64 s.",
        )
        for bound in ("lower", "upper"):
            emit(
                bound,
                contrast["interval_95"][bound],
                "Folgestudie · "
                + ("Untergrenze" if bound == "lower" else "Obergrenze"),
                "Marginales 95-%-t-Intervall für den mittleren gepaarten Unterschied des RMS-Fehlers / |A| unter AR(1).",
            )
        matrix = {
            (r["block"], r["method"]): r["frobenius"]
            for r in rows
            if r["model"] == "ar1"
        }
        emit(
            "matrix",
            sum(
                matrix[d["block"], "estimated_4096s"]
                < matrix[d["block"], "estimated_64s"]
                for d in contrast["values"]
            ),
            "Folgestudie · genauere Matrixschätzungen",
            "Paare unter AR(1) mit kleinerem relativen Frobeniusfehler bei 4096 gegenüber 64 s.",
        )


def _technical(book):
    """Bind the unmodified preflight report, with or without the large input archive."""
    path = book.pilot_archives.get(SHARED)
    single = book.pilot_archives.get(PREFLIGHT)
    if path is None and single is None:
        book.issue(
            "technical_n103",
            "Technischer N103-Vorlauf 002 auf Manjaro laut Ergebnisindex bestätigt. Die Originaldaten des Vorlaufs wurden hier nicht erneut geprüft.",
            page=32,
            need=f"{PREFLIGHT} aus {PREFLIGHT_MEMBER} oder {SHARED}",
        )
        return
    expected_hash = PILOT_ARCHIVES[PREFLIGHT]
    if single is not None:
        raw = single.read_bytes()
        if sources.sha256(raw) != expected_hash:
            raise ValueError("Wrong N103 preflight report digest.")
        source = PREFLIGHT + " · Einzelbericht aus " + PREFLIGHT_MEMBER
    if path is not None:
        # inputs.load has independently authenticated the entire archive.
        with tarfile.open(path, mode="r|gz") as tar:
            records = [
                tar.extractfile(m).read()
                for m in tar
                if m.isfile() and m.name == PREFLIGHT_MEMBER
            ]
        if len(records) != 1 or sources.sha256(records[0]) != expected_hash:
            raise ValueError(
                "Missing, duplicate or wrong N103 preflight in shared archive."
            )
        raw = records[0]
        source = SHARED + " · " + PREFLIGHT_MEMBER
    report = sources.read_json(raw)
    expected = {
        f"{s['id']}/{arm}": s
        for s in main_study_inputs.case_specs(technical=True)
        for arm in main_study_inputs.ARMS
    }
    if (
        report.get("format") != main_study_technical.FORMAT
        or report.get("technical") is not True
        or report["status"] != "completed"
        or report.get("scientific_success_assessed") is not False
        or report.get("arms") != list(main_study_inputs.ARMS)
        or set(report["members"]) != set(expected)
        or report["n_samples"] != main_study_inputs.N_SAMPLES
        or report["search_calls"] != len(expected)
    ):
        raise ValueError("Invalid N103 preflight.")
    rows = []
    for key, spec in expected.items():
        worker = report["members"][key]
        if (
            worker["seed"] != spec["search_seeds"][0]
            or worker["status"] != "completed"
            or worker["technical"] is not True
            or worker["requested_iterations"] != spec["niterations"]
        ):
            raise ValueError("Unexpected N103 preflight worker.")
        rows.append(
            {
                "id": key,
                "status": worker["status"],
                "seed": worker["seed"],
                "iterations": worker["requested_iterations"],
            }
        )
    book.table(
        "pilot_n103",
        "Technischer Vorlauf auf Manjaro 002",
        rows,
        source=source + " · 002 source_receipt.technical_report_sha256",
        labels={
            "id": "Technischer Fall und Arm",
            "iterations": "Iterationen",
            "seed": "Seed",
            "status": "Status",
        },
        page=32,
        main=False,
        units={"iterations": "Iterationen"},
        rule="Archivierte Workerstatus mit dem separaten technischen Fallplan abgeglichen. Keine Bewertung der wissenschaftlichen Qualität.",
    )


def _residual(prediction, truth, recorded):
    """Use only the shared sampled prefix, never a truth-based correction of the model."""
    truth = np.asarray(truth, dtype=float)
    pred = np.asarray(prediction, dtype=float)[:103]
    if truth.shape != (103,) or pred.shape != (103,):
        raise ValueError("Incomplete H1 development samples.")
    error = pred - truth
    norm = math.hypot(*truth)
    value = math.hypot(*error) / norm
    # Same tolerance as hanford_e64_001/audit.py:near.
    if not math.isclose(value, recorded, rel_tol=2e-10):
        raise ValueError("Mismatch in H1 development curve error.")
    mean = math.fsum(error) / len(error)
    share = 100 * len(error) * mean**2 / math.hypot(*error) ** 2 if value else None
    return {
        "relative": value,
        "constant_percent": share,
        "rest": math.hypot(*(error - mean)) / norm,
    }


def _budget(book):
    """Earlier H1 development epoch, deliberately separate from the case series."""
    from check_hanford_case import DEVELOPMENT

    from ringdown_sr.noise_background_plots import _replay

    name = "hanford-e64-001.zip"
    path = book.pilot_archives.get(name)
    if path is None:
        book.issue(
            "pilot_h1_budget",
            "Entwicklungsvergleich der Suchbudgets ohne Originaldaten offen.",
            need=name,
        )
        return
    raw = Path(path).read_bytes()
    if sources.sha256(raw) != DEVELOPMENT:
        raise ValueError("Changed development evidence.")
    workers = []
    rows = []
    with ZipFile(BytesIO(raw)) as z:

        def read(key):
            return sources.read_json(z.read("hanford-e64-001/" + key))

        with np.load(
            BytesIO(z.read("hanford-e64-001/inputs/hanford-pysr-eingaben-001.npz")),
            allow_pickle=False,
        ) as data:
            short = {}
            for r in read("inputs/tasks.json"):
                cid = r["id"]
                if r["iterations"] != 10 or cid in short:
                    raise ValueError("Invalid H1 short test.")
                prediction, _ = _replay(r["tree"], data["time_s"][:103])
                truth = data[f"truth_{r['frequency_hz']}"][:103]
                metrics = _residual(prediction, truth, r["nrmse25"])
                short[cid] = {**r, **metrics}
                workers.append(
                    dict(
                        id=cid,
                        iterations=10,
                        member=1,
                        selected=True,
                        **{
                            k: r[k]
                            for k in (
                                "seed",
                                "costs",
                                "tree",
                                "display_equation",
                                "loss",
                                "front_size",
                            )
                        },
                        **metrics,
                    )
                )
            for r in read("ergebnisse/tasks.json"):
                cid = r["id"]
                package = read(f"originals/{cid}/completion/assessment_report.json")
                index = package["selected_member"]
                if (
                    package["format"] != "ringdown-sr-confirmed-search-package-1"
                    or package["package_status"] != "success"
                    or r["iterations"] != 1000
                    or r["arm"] != "E64"
                    or len(package["members"]) != 4
                    or package["selected_candidate"]
                    != package["members"][index]["selected"]
                    or index + 1 != r["selected_member"]
                    or short[cid]["nrmse25"] != r["previous_nrmse25"]
                ):
                    raise ValueError("Invalid H1 budget package.")
                truth = data[f"truth_{r['frequency_hz']}"][:103]
                for i, (worker, checked) in enumerate(
                    zip(package["members"], r["members"], strict=True)
                ):
                    selected = worker["selected"]
                    if (
                        worker["status"] != "completed"
                        or worker["seed"] != checked["seed"]
                    ):
                        raise ValueError("Invalid H1 budget worker.")
                    metrics = _residual(
                        selected["prediction"], truth, checked["nrmse25"]
                    )
                    workers.append(
                        dict(
                            id=cid,
                            iterations=r["iterations"],
                            member=i + 1,
                            selected=index == i,
                            seed=worker["seed"],
                            costs=worker["costs"],
                            tree=selected["tree"],
                            display_equation=selected["display_equation"],
                            loss=selected["loss"],
                            front_size=len(worker["candidates"]),
                            **metrics,
                        )
                    )
                    if index == i:
                        if (
                            selected["tree"] != r["tree"]
                            or checked["nrmse25"] != r["nrmse25"]
                        ):
                            raise ValueError("Changed H1 development selection.")
                        rows.append(
                            dict(
                                id=cid,
                                ordinary=short[cid.removesuffix("E64") + "O"][
                                    "relative"
                                ],
                                short=short[cid]["relative"],
                                **metrics,
                            )
                        )
    if (len(short), len(rows), len(workers)) != (8, 4, 24):
        raise ValueError("Incomplete H1 development evidence.")
    book.data(
        "pilot_h1_workers",
        workers,
        "Technische H1-Ausgaben je Start, Originalgleichungen und aufgezeichnete Kosten. Nur die ersten 103 Messpunkte. Anteil und verbleibender Fehler bei Zerlegung des Fehlers in Mittelwert und Schwankungen.",
    )
    book.table(
        "pilot_h1_budget",
        "Technische H1-Suchen auf einem gemeinsamen Rauschabschnitt",
        rows,
        source=name
        + " · inputs/tasks.json, ergebnisse/tasks.json und originals/*/completion/assessment_report.json",
        rule="Relative euklidische Fehler auf den ersten 103 Messpunkten. Kurztest je ein Start mit zehn Iterationen, vollständiges E64-Paket vier Starts mit je 1.000. Anteil der konstanten Komponente am Fehlerquadrat und relativer Restfehler im vollständigen Paket sind nachträgliche Diagnosen. Keine Modellkorrektur.",
        labels={
            "id": "Signal und Fenster",
            "ordinary": "O kurz",
            "short": "E64 kurz",
            "relative": "E64 voll",
            "constant_percent": "Konstant (%)",
            "rest": "Rest",
        },
        digits={"constant_percent": 2},
        main=False,
        evidence="digital/pilot_h1_workers.csv",
    )
    book.issue(
        "pilot_h1_shell",
        "Die äußere Shell des E64-Entwicklungslaufs meldete Code 1, alle Worker Code 0. Die Ursache bleibt offen. Separater Replay in docs/hanford_e64_budget_001_befund.md.",
        blocking=False,
    )


def build(book):
    _budget(book)
    _technical(book)
    inventory(book)
    for name, purpose, page in [
        (LOCAL, "Erfolge je lokalem Optimierungsprofil", 31),
        (FIRST, "Erste Bestätigung mit 500 Iterationen", 31),
        (CONFIRM, "Tabelle 4 und Einzelwahlen der zweiten Bestätigung", 31),
        (NOISE, "Klassische Fits und Rasterfehler im Pilotblock 5", 32),
        (FOLLOW, "Dauerkontrast und geschätzte Matrizen der Folgestudie", 32),
    ]:
        path = book.pilot_archives.get(name)
        documents = read_reports(path, name) if path else []
        if path and not documents:
            raise ValueError(f"No original reports for {name}")
        if not path:
            book.issue(
                "archive_" + re.sub("[^a-z0-9]", "_", name),
                purpose + " ohne Originalarchiv offen.",
                page=page,
                need=name,
            )
        if name in (FIRST, CONFIRM):
            confirmations(book, documents, second=name == CONFIRM)
        elif path:
            if name == LOCAL:
                _local(book, documents)
            else:
                _noise(book, documents, duration=name == FOLLOW)
