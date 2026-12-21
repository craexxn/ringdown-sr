"""Recheck the two paired H1 development diagnostics without running any search."""

import csv
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
from hanford_blocked_prediction import DIRECTIONS, warnings
from hanford_preprocessing import FS, LONG, PRE, ROLES, SHORT, rms
from verify_hanford_preprocessing import audit

from ringdown_sr import assessment_sources as sources

from .pilot import MEASUREMENTS

FIRST = "hanford-preprocessing-001.zip"
SECOND = "hanford-preprocessing-002.zip"
ARCHIVES = {
    FIRST: "0f3a5aaffcbe7e9801520a972818b698860b78a0a47de97de9fcb8812aa5037d",
    SECOND: "bfa407ae766aa95c4d56d4b13fdfbef61afa7f107bb9eb0f010b33488b1d1842",
}
LABELS = {
    "raw": "Rohdaten",
    "mean": "Vorwertmittel",
    "linear": "Linear",
    "blocked": "Linear, blockweise",
}


def _read(paths, name):
    raw = Path(paths[name]).read_bytes()
    if sources.sha256(raw) != ARCHIVES[name]:
        raise ValueError(f"Changed H1 preprocessing archive {name}.")
    blocked = name == SECOND
    with ZipFile(BytesIO(raw)) as z, TemporaryDirectory() as tmp:
        base = Path(tmp)
        files = [
            "controls.csv",
            "diagnostic.pdf",
            "matrices.npz",
            "run.json",
            "summary.json",
            "SHA256SUMS",
        ]
        if not blocked:
            files.append("tones.csv")
        for file in files:
            (base / file).write_bytes(z.read(Path(name).stem + "/results/" + file))
        result = audit(
            paths[MEASUREMENTS],
            base,
            blocked=blocked,
            reference=paths.get(FIRST) if blocked else None,
        )
        run = sources.read_json((base / "run.json").read_bytes())
        result.update(
            archive=name,
            commit=run["provenance"]["git"]["commit"],
            wall_s=run["wall_s"],
            cpu_s=run["cpu_s"],
        )
        controls = []
        with (base / "controls.csv").open("r", encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                controls.append(
                    {
                        k: v
                        if k == "arm"
                        else int(v)
                        if k in {"index", "n", "start_sample"}
                        else float(v)
                        for k, v in row.items()
                    }
                )
        summary = sources.read_json((base / "summary.json").read_bytes())
    return result, summary["cases"], controls


def _summarize(group):
    # The 128 starts are paired across both diagnostics, both lengths and all methods.
    start, stop, stride = ROLES["control"]
    expected = range(start * FS + PRE, stop * FS - LONG + 1, stride)
    if [(int(r["index"]), int(r["start_sample"])) for r in group] != list(
        enumerate(expected)
    ):
        raise ValueError("Incomplete or reordered H1 control series.")

    def vector(key):
        return np.array([float(r[key]) for r in group])

    result = {
        "total_rms": rms(vector("rms")),
        "q_per_sample": float(vector("q_per_sample").mean()),
    }
    for direction in DIRECTIONS:
        z = vector("z_" + direction)
        result[direction] = {
            "z_mean": float(z.mean()),
            "z2_mean": float((z * z).mean()),
        }
    return result, warnings(result)


def build(book, reports):
    paths = book.pilot_archives
    missing = [name for name in (*ARCHIVES, MEASUREMENTS) if name not in paths]
    if missing:
        book.issue(
            "h1_preprocessing",
            "Optionale, signalfreie H1-Vorverarbeitung nur mit beiden Prüfarchiven und Messdaten vollständig nachvollziehbar.",
            need=", ".join(missing),
            blocking=False,
        )
    if MEASUREMENTS not in paths:
        return
    records = []
    audits = []
    table = []
    for name in ARCHIVES:
        if name not in paths:
            continue
        result, cases, controls = _read(paths, name)
        result["diagnostics"] = {}
        audits.append(result)
        for key, case in cases.items():
            arm, width = key.split("_")
            if name == SECOND and arm == "linear" and FIRST in paths:
                # The independent audit above required exact equality to all 256 rows in 001.
                continue
            group = [r for r in controls if r["arm"] == arm and r["n"] == int(width)]
            values, flags = _summarize(group)
            if flags != warnings(case):
                raise ValueError(f"Different H1 calibration decision in {key}.")
            result["diagnostics"][key] = {**values, "warnings": flags}
            records.extend(dict(archive=name, **r) for r in group)
            table.append(
                dict(
                    id=f"{LABELS[arm]} · {25 if int(width) == SHORT else 50} ms",
                    rms=values["total_rms"],
                    q=values["q_per_sample"],
                    **{d: values[d]["z2_mean"] for d in DIRECTIONS},
                    alerts=len(flags),
                )
            )
    if not table:
        return
    book.data(
        "h1_preprocessing_controls",
        records,
        "Signalfreie Kontrollwerte, 64 Vorwerte pro Fenster. Index und start_sample sind nullbasiert. Mittelwerte und RMS in 10⁻²⁰ Strain. Q/N und z sind dimensionslos. Lineare Referenz einmal erfasst.",
    )
    book.data(
        "h1_preprocessing_audit",
        audits,
        "Unabhängige Nachrechnung am H1-Rohsignal mit verify_hanford_preprocessing.audit. Laufzeiten in Sekunden betreffen nur die ursprüngliche Diagnose je Archiv.",
    )
    book.table(
        "h1_preprocessing",
        "H1-Entwicklung ohne Injektion auf 128 gemeinsamen Kontrollzeiten",
        table,
        source=", ".join(a["archive"] for a in audits)
        + " · results/controls.csv, nachgerechnet aus Messdaten. Keine Ergebnisse der Fallstudie.",
        rule="Gesamt-RMS in 10⁻²⁰ Strain aus dem quadratischen Mittel der Fenster-RMS. Mittelwerte von Q/N und z² je Richtung. Sieben Grenzen je Zeile für Q/N (0,75–1,25), |Mittelwert z| (≤ 0,30) und Mittelwert z² (0,60–1,40). Mittelabzug und lineare Vorhersage nutzen 64 Vorwerte. Blockweise ändert sich nur die Schätzung der Restkovarianz.",
        labels={
            "id": "Verfahren",
            "rms": "RMS (10⁻²⁰)",
            "q": "Q/N",
            "constant": "z² konstant",
            "f200": "z² 200 Hz",
            "f250": "z² 250 Hz",
            "alerts": "Warnungen",
        },
        digits=3,
        main=False,
        evidence="digital/h1_preprocessing_controls.csv",
    )
