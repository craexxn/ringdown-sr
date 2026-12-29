"""Cross-check design entries with archived grids, schedule and case-level evidence."""

import csv
import hashlib
import math
import re
import struct
from collections import Counter, defaultdict

from .ledger import stamp


def _unique(values):
    (value,) = set(values)
    return value


def _power(rows, field):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["signal"]].append(row)
    rms = {}
    for key, group in grouped.items():
        if [r["index"] for r in group] != list(range(group[0]["n"])):
            raise ValueError("Incomplete training grid")
        for column in ("time_s", "truth"):
            data = struct.pack(f"<{len(group)}d", *(r[column] for r in group))
            if hashlib.sha256(data).hexdigest() != group[0][column + "_sha256"]:
                raise ValueError("Training fingerprint mismatch")
        rms[key] = math.sqrt(math.fsum(r["truth"] ** 2 for r in group) / len(group))
    first = rows[0]
    value = rms[first["signal"]]
    if field in ("ratio", "low"):
        return (value / first["sigma"]) ** 2 / (4 if field == "low" else 1)
    if field in ("reference", "higher_noise"):
        anchor = first["anchor"]
        return (
            value
            / rms[anchor]
            * grouped[anchor][0]["sigma"]
            * (2 if field == "higher_noise" else 1)
        )
    raise ValueError(field)


def replay(recipe):
    rows = recipe["rows"]
    if (
        not rows
        or len(rows) != recipe["planned"]
        or stamp(rows) != recipe["rows_sha256"]
    ):
        raise ValueError("Missing or altered design evidence")
    op = recipe["operation"]
    if op.startswith("power."):
        return _power(rows, op.split(".")[1])
    if op in ("ar1", "white", "blocks", "workers"):
        if len({r["case_id"] for r in rows}) != len(rows):
            raise ValueError("Duplicate case")
        if op == "workers":
            return _unique(len(set(r["seeds"])) for r in rows)
        if op == "blocks":
            return len(rows)
        counts = Counter(r["signal"] for r in rows if r["model"] == op)
        if set(counts) != {r["signal"] for r in rows}:
            raise ValueError("Incomplete block coverage")
        return _unique(counts.values())
    if op == "h1_times":
        return len({(r["gps"], r["sample"]) for r in rows})
    if op.startswith("window."):
        _, field = op.split(".")
        return _unique(r[field] for r in rows)
    if op.startswith("background."):
        (r,) = rows
        n = r["duration_s"] * r["rate_hz"]
        return {"samples": n, "count": n // r["n"], "unused": n % r["n"]}[
            op.split(".")[1]
        ]
    if op == "count":
        return len(rows)
    if op == "duration":
        (row,) = rows
        return (row["stop"] - row["start"]) * row["samples_per_second"] // row["step"]
    if op == "members":
        return _unique(len(set(r["members"])) for r in rows)
    if op == "signals":
        return len({r["signal"] for r in rows})
    if op == "value":
        return _unique(r["value"] for r in rows)
    raise ValueError(op)


def _windows(book, reports, add):
    plan = reports["plan"]
    uses = {r["use_id"]: r for r in book.datasets["uses"]}
    grids = {}
    params = []
    for sid, spec in plan["signals"].items():
        # One archived representative per deterministic clean curve, never an
        # empirical sample for an aggregate over noise realizations.
        case = next(
            c["case_id"] for c in reports["window"]["records"] if c["signal"] == sid
        )
        u = uses[f"window.{case}.short"]
        v = uses[f"window.{case}.long"]
        norm = reports["main"]["sections"][sid]["signal_normalization"]
        if spec["original_normalization"] != norm:
            raise ValueError("Inconsistent original normalization")
        with (book.root / u["points"]).open() as stream:
            short = list(csv.DictReader(stream))
        with (book.root / v["points"]).open() as stream:
            long = list(csv.DictReader(stream))

        def train(rows):
            return [
                (int(x["index_zero_based"]), float(x["time_s"]), float(x["truth"]))
                for x in rows
                if x["grid"] == "training"
            ]

        a, b = train(short), train(long)
        if b[: len(a)] != a:
            raise ValueError("Different training prefixes")
        rate = round(1 / a[1][1])
        if any(t != i / rate for i, t, _ in b):
            raise ValueError("Irregular training times")
        hz, tau = _unique(
            (r["frequency_hz"], r["decay_time_s"])
            for r in reports["h1"]["records"]
            if r["frequency_hz"] == u["hz"]
        )
        amplitude = a[0][2]
        for _, t, y in a:
            clean = amplitude * math.exp(-t / tau) * math.cos(2 * math.pi * hz * t)
            if abs(y - clean) > 256 * math.ulp(1.0) * max(1, abs(y), abs(clean)):
                raise ValueError("Signal shape mismatch")
        uid = {"use_id": u["use_id"], "package_id": u["package_id"]}
        grids[sid] = [
            dict(
                **uid,
                signal=sid,
                index=i,
                time_s=t,
                truth=y,
                truth_squared=y * y,
                anchor=plan["anchor_signal"],
                sigma=norm["noise_standard_deviation"],
                n=norm["n_samples"],
                time_s_sha256=norm["training_time_s_fingerprint"]["sha256"],
                truth_sha256=norm["training_signal_fingerprint"]["sha256"],
            )
            for i, t, y in a
        ]
        params.append(
            dict(
                **uid,
                use_id_long=v["use_id"],
                hz=rate,
                short_n=len(a),
                long_n=len(b),
                added=len(b) - len(a),
                short_ms=1000
                * max(float(x["time_s"]) for x in short if x["grid"] == "endpoints"),
                long_ms=1000
                * _unique(float(x["time_s"]) for x in long if x["grid"] == "end_50"),
                total_grid=sum(x["grid"] in ("main", "extra") for x in long),
                grid=sum(x["grid"] == "main" for x in short),
                end=1000 * a[-1][1],
                amplitude=amplitude,
                sigma=norm["noise_standard_deviation"],
            )
        )
        for key, value in [("frequency", hz), ("tau", 1000 * tau)]:
            add(
                f"signal_levels.{sid}.{key}",
                "value",
                [dict(**uid, value=value, frequency_hz=hz, decay_s=tau)],
                "H1 records.frequency_hz und decay_time_s mit synthetischer Reinkurve kontrollieren. τ in ms. A aus truth[0], Phase null. Jeder Messwert gegen A exp(−t/τ) cos(2πft), Grenze 256 ulp(1) × max(1, |a|, |b|) wie bei der Rasterkontrolle.",
                "h1",
            )
    for field in (
        "hz",
        "short_n",
        "long_n",
        "added",
        "short_ms",
        "long_ms",
        "grid",
        "end",
        "amplitude",
        "sigma",
    ):
        add(
            "setup." + field,
            "window." + field,
            params,
            "Je Signal die erste archivierte Kurve je Fenster auswerten. Anzahl und Ende aus training, Abtastrate als Kehrwert des Schritts. Nominale Enden aus endpoints und end_50, Prüfzeiten aus main. σ aus 002 signal_normalization.",
            "window",
        )
    add(
        "plan.evaluation",
        "window.total_grid",
        params,
        "Im langen Fenster die CSV-Zeilen von main und extra zählen. Mess- und Randpunkte nicht einbeziehen.",
        "window",
    )
    anchor = plan["anchor_signal"]
    for sid, rows in grids.items():
        for key in ["ratio", "reference", "higher_noise"] + (
            ["low"] if sid == anchor else []
        ):
            evidence = (
                rows + grids[anchor]
                if sid != anchor and key in ("reference", "higher_noise")
                else rows
            )
            add(
                "levels.low" if key == "low" else f"signal_levels.{sid}.{key}",
                "power." + key,
                evidence,
                "Fensterarchiv, erste K-Kurve je Signal, 25ms.csv, training. Zeiten und Reinsignal bitgenau gegen 002 sections.signal_normalization prüfen. Je Signal RMS = √(Σ truth²/N) mit math.fsum. R = (RMS/σ)². Rref/4 aus dem Ankersignal. σref = RMS/RMS_Anker × σ_Anker. Für stärkeres Rauschen σref verdoppeln.",
                "window",
            )
    for seconds in plan["training_durations_seconds"]:
        for name in ("samples", "count", "unused"):
            add(
                f"background_windows.{seconds}.{name}",
                "background." + name,
                [{"duration_s": seconds, "rate_hz": rate, "n": len(a)}],
                "Matrixplan training_durations_seconds × Abtastrate. Ganzzahliger Quotient und Rest bei Division durch die Anzahl der Messwerte.",
                "matrix",
            )


def _hanford(book, reports, add):
    slots = defaultdict(list)
    for r in reports["h1"]["records"]:
        cid = r["case_id"]
        with (
            book.root / "digital" / "original" / "h1" / cid / "curve.csv"
        ).open() as stream:
            rows = [x for x in csv.DictReader(stream) if x["grid"] == "training"]
        if (
            len(rows) != r["n"]
            or float(rows[0]["truth"]) != r["amplitude"]
            or float(rows[0]["time_s"]) != 0
        ):
            raise ValueError("Hanford amplitude or sample count mismatch")
        ms = round(1000 * float(rows[-1]["time_s"]))
        slots[r["frequency_hz"], ms].append(
            {
                "use_id": "h1." + cid,
                "package_id": "h1." + cid,
                "gps": r["gps_second"],
                "sample": r["sample_in_second"],
                "block": r["block"],
                "arm": r["arm"],
                "n": len(rows),
                "amplitude": float(rows[0]["truth"]),
                "unit": _unique(x["unit"] for x in rows),
            }
        )
    allrows = []
    for (hz, ms), group in slots.items():
        allrows.extend(group)
        for k in ("amplitude", "n"):
            add(
                f"h1_design.{hz}.{ms}.{k}",
                "window." + k,
                group,
                "Je Originalkurve in curve.csv training zählen und truth bei t = 0 auslesen. Beides gegen records.n und amplitude kontrollieren, auch ohne ausgewählte Formel.",
                "h1",
            )
    add(
        "setup.h1_times",
        "h1_times",
        allrows,
        "Verschiedene Paare aus GPS-Sekunde und Sampleposition über alle H1-Pakete zählen.",
        "h1",
    )
    unit = _unique(r["unit"] for r in allrows)
    add(
        "setup.scale",
        "value",
        [{"unit": unit, "value": 1 / float(unit.split()[0])}],
        "Kehrwert des gemeinsamen Strain-Faktors aus der Einheit aller H1-Kurven.",
        "h1",
    )


def add(book, reports, recipes):
    def register(key, op, rows, rule, series):
        record = {
            "engine": "plan",
            "operation": op,
            "series": series,
            "planned": len(rows),
            "rows": rows,
            "rows_sha256": stamp(rows),
            "function": "thesis_export.plan_checks.replay",
            "level": "Kontrollrechnung aus Reinsignal"
            if op.startswith("power.")
            else "Plan- und Archivkontrolle",
            "rule": rule,
            "check": "Gegenprüfung am registrierten Plan oder an den Kurvendaten. Keine erneute Suche.",
        }
        value = replay(record)
        if key in recipes or book.metrics[key]["value"] != value:
            raise ValueError("Design check failed " + key)
        recipes[key] = dict(record, result=value)

    _windows(book, reports, register)
    _hanford(book, reports, register)
    _protocols(book, reports, register)
    _pilots(book, register)
    plan = reports["plan"]
    cases = [
        {
            "case_id": k,
            "signal": r["signal_id"],
            "model": r["model"],
            "block": r["block"],
            "seeds": r["search_seeds"],
        }
        for k, r in plan["cases"].items()
    ]
    for name in ("workers", "ar1", "white", "blocks"):
        register(
            "setup." + name,
            name,
            cases,
            "Im Matrixplan je Fall die unterschiedlichen Suchseeds zählen. Fälle je Signal und Rauschmodell sowie insgesamt zählen.",
            "matrix",
        )
    profile = plan["search_profile"]
    match = re.fullmatch(r"r(\d+)x(\d+)-local(\d+)x(\d+)-v\d+", profile)
    if not match or int(match[1]) != recipes["setup.workers"]["result"]:
        raise ValueError("Unrecognized search profile")
    for i, name in enumerate(
        ("niterations", "optimizer_iterations", "optimizer_nrestarts"), 2
    ):
        register(
            "setup." + name,
            "value",
            [{"profile": profile, "value": int(match[i])}],
            "Registriertes Suchprofil des Matrixplans rStarts×Iterationen-localIterationen×Neustarts. Keine Aussage über die Laufzeit.",
            "matrix",
        )
    for name, fn in [
        ("pysr", lambda env: env["environment"]["packages"]["pysr"]),
        ("julia", lambda env: env["julia_version"]),
        ("sr", lambda env: env["symbolic_regression_version"]),
    ]:
        register(
            "setup." + name,
            "value",
            [
                {"series": s, "value": fn(reports[s]["numerical_environment"])}
                for s in ("window", "h1")
            ],
            "numerical_environment der beiden Lokalserien unabhängig vom jetzigen Prüfcode vergleichen.",
            "h1",
        )


def _protocols(book, reports, register):
    from pathlib import Path

    from hanford_case_plan import PROTOCOL, PROTOCOL_SHA256

    plan = reports["plan"]
    for i, duration in enumerate(plan["training_durations_seconds"], 1):
        register(
            f"plan.background.{i}",
            "value",
            [{"position": i, "value": duration}],
            "Registrierter Matrixplan, training_durations_seconds in ursprünglicher Reihenfolge.",
            "matrix",
        )

    def read(path, sha):
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != sha:
            raise ValueError("Unbound protocol " + path.name)
        return data.decode()

    path = "docs/main_study_plan.md"
    main_sha = plan["original_protocol"]["file_sha256"][path]
    main = read(Path(__file__).resolve().parents[2] / path, main_sha)
    h1 = read(PROTOCOL, PROTOCOL_SHA256)
    for key, pattern in [
        ("phase", r"phi = (\d+) rad"),
        ("rho", r"rho = ([\d,]+) pro"),
        ("validation", r"(\d+) unabhängige Validierungsfenster"),
        ("check", r"(\d+) unabhängige\s+Kontrollfenster"),
        ("kappa", r"Konditionsgrenze .([\de]+)."),
        ("maxsize", r"maxsize/maxdepth (\d+)"),
        ("depth", r"maxsize/maxdepth (\d+)"),
        ("confidence", r"([\d,]+)%-t-Intervalle\*\*"),
        ("epoch", r"GPS (\d+) bis ausschließlich"),
        ("norm", r"A = (\d+) / √"),
    ]:
        real = key in ("norm", "epoch")
        found = re.search(pattern, h1 if real else main)
        if not found:
            raise ValueError("Missing protocol parameter " + key)
        value = float(found[1].replace(",", "."))
        row = {
            "file": str(PROTOCOL.name) if real else path,
            "sha256": PROTOCOL_SHA256 if real else main_sha,
            "expression": found[0],
            "value": value,
        }
        register(
            "setup." + key,
            "value",
            [row],
            "Parameterstelle im gebundenen Protokoll mit dem Konfigurationswert vergleichen.",
            "h1" if real else "main",
        )
        if key == "confidence":
            register(
                "setup.alpha",
                "value",
                [{**row, "value": (100 - value) / 100}],
                "Fehlerniveau aus dem nominalen Konfidenzniveau des Plans. (100 − Prozentwert) / 100.",
                "main",
            )
    step = int(re.search(r"Schrittweite ([\d.]+)\.", h1)[1].replace(".", ""))
    rate = int(re.search(r"j/(\d+) s ab Injektionsbeginn", h1)[1])
    intervals = re.findall(r"\| \[(\d+), (\d+)\) \|", h1)
    for role, bounds in zip(
        ("train", "validation", "control", "reserve"), intervals, strict=True
    ):
        a, b = map(int, bounds)
        row = {"role": role, "start": a, "stop": b, "sha256": PROTOCOL_SHA256}
        for k in ("start", "stop"):
            register(
                f"plan.{role}.{k}",
                "value",
                [{**row, "value": row[k]}],
                "Gebundener H1-Plan, Tabelle Sekunden und Zweck, rechts offenes Intervall ab GPS-Ursprung.",
                "h1",
            )
        if role == "reserve":
            continue

        def duration(key, rate, stride, row=row):
            register(
                key,
                "duration",
                [{**row, "samples_per_second": rate, "step": stride}],
                "H1-Plan, Abschnittsdauer × Abtastrate ganzzahlig durch Schrittweite teilen. Für reine Zeitdauern beide Faktoren eins setzen.",
                "h1",
            )

        if role == "train":
            duration("plan.train.length", 1, 1)
        else:
            duration(f"plan.{role}.windows", rate, step)
        for group in book.datasets.get("h1_controls", []):
            duration(
                f"h1_controls.{group['id']}.{role}",
                rate,
                int(group["id"]) if role == "train" else step,
            )


def _pilots(book, register):
    from . import pilot

    for series, name, code in [
        ("pilot_restart_blocks", pilot.FIRST, "first"),
        ("pilot_confirmation_blocks", pilot.CONFIRM, "second"),
    ]:
        rows = book.datasets.get(series, [])
        if not rows:
            continue
        register(
            f"plan.{code}.signals",
            "signals",
            rows,
            "Verschiedene Signale im archivierten Vergleich zählen.",
            name,
        )
        for arm in ("R",) if code == "first" else ("R", "L"):
            group = [r for r in rows if r["arm"] == arm]
            field = "first" if code == "first" else "second." + arm
            register(
                "plan." + field + ".members",
                "members",
                group,
                "Zahl der verschiedenen Mitglieder in jedem Block des Arms prüfen.",
                name,
            )
        if code == "second":
            counts = Counter(r["signal"] for r in group)
            register(
                "plan.second.blocks",
                "value",
                [{"signal": k, "value": v} for k, v in counts.items()],
                "Blöcke je Signal in Arm L einzeln zählen.",
                name,
            )
    rows = book.datasets.get("pilot_n103", [])
    if rows:
        register(
            "setup.preflight_iterations",
            "value",
            [dict(r, value=r["iterations"]) for r in rows],
            "Alle Vorlaufberichte, Feld iterations.",
            pilot.PREFLIGHT,
        )
    rows = book.datasets.get("pilot_noise_blocks", [])
    if rows:
        ar1 = {r["case_id"]: r for r in rows if r["model"] == "ar1"}
        register(
            "setup.pilot_ar1",
            "count",
            list(ar1.values()),
            "Verschiedene AR(1)-Fallkennungen im Rauschpilot zählen.",
            pilot.NOISE,
        )
    rows = book.datasets.get("pilot_local", [])
    if rows:
        register(
            "setup.local_profiles",
            "count",
            rows,
            "Unterschiedliche Profile des archivierten Vergleichs.",
            pilot.LOCAL,
        )
        register(
            "setup.local_seeds",
            "value",
            [dict(r, value=r["planned"]) for r in rows],
            "Anzahl der Zellen je Profil über die verschiedenen Seeds vergleichen.",
            pilot.LOCAL,
        )
        for r in rows:
            _, iterations, restarts = r["id"].split("_")
            for key, value in (("iterations", iterations), ("restarts", restarts)):
                register(
                    f"plan.{r['id']}.{key}",
                    "value",
                    [{"profile": r["id"], "value": int(value)}],
                    "Felder aus dem ursprünglichen Profilnamen local_Iterationen_Neustarts gegen die Planparameter prüfen.",
                    pilot.LOCAL,
                )
