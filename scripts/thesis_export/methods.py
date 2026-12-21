"""Generate the manuscript's methods tables, diagram and numerical controls."""

import hashlib
import re
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import hanford_case_calibration as calibration
import hanford_case_plan
import numpy as np
from matrix_supplement_plan import ANCHOR_SIGNAL, DURATIONS

from ringdown_sr import (
    confirmed_profile,
    main_study,
    noise_pilot_inputs,
    supplemental_assessment,
)
from ringdown_sr import main_study_inputs as inputs
from ringdown_sr import (
    restart_budget_confirmation_profile as confirmation,
)
from ringdown_sr.losses import CovarianceLoss, mean_squared_error
from ringdown_sr.symbolic import SearchBudget

from . import pilot
from .pilot import PILOT_ARCHIVES
from .style import COLORS, fmt


def _literature(book):
    book.table(
        "noise_properties",
        "Zeitliche Eigenschaften der Rauschmodelle",
        [
            {
                "id": "Weiß",
                "variance": "konstant",
                "covariance": "null für i ≠ j",
                "role": "Unkorrelierter Vergleich",
            },
            {
                "id": "Stationär korreliert",
                "variance": "konstant",
                "covariance": "Funktion des Zeitabstands",
                "role": "Volle Matrix kann sinnvoll sein",
            },
            {
                "id": "Unkorreliert, heteroskedastisch",
                "variance": "zeitabhängig",
                "covariance": "null für i ≠ j",
                "role": "Diagonale Gewichte",
            },
            {
                "id": "H1",
                "variance": "zu prüfen",
                "covariance": "zu schätzen",
                "role": "Lokale Modellannahmen überprüfen",
            },
        ],
        labels={
            "id": "Rauschen",
            "variance": "Varianz",
            "covariance": "Kovarianz",
            "role": "Folgerung",
        },
        kind="Literatur",
        source="Abbott et al. (2020), S. 15, 19–20",
        rule="Eigene Einordnung. Literaturstellen manuell abgleichen.",
        page=14,
        number=1,
    )
    book.table(
        "method_relations",
        "Methodische Bezugspunkte der Untersuchung",
        [
            {"id": source, "topic": topic, "link": link, "scope": scope}
            for source, topic, link, scope in [
                (
                    "Kommenda et al. (2020), S. 472–474",
                    "Symbolische Regression",
                    "Konstanten lokal anpassen",
                    "Hier zusätzlich Hintergrunddauer",
                ),
                (
                    "Isi und Farr (2021), S. 11–12",
                    "Ringdown im Zeitbereich",
                    "Residuen weißen",
                    "Parametrisches Signalmodell",
                ),
                (
                    "Ledoit und Wolf (2004), S. 366–369",
                    "Kovarianzregularisierung",
                    "Lineare Schrumpfung",
                    "Hier Auswahl mit Validierungsfenstern",
                ),
                (
                    "Bartlett et al. (2023), Abschnitt 4, Gl. 19",
                    "Gauß-Likelihood",
                    "Volle Kovarianz in der Formelsuche",
                    "Kovarianz vorgegeben",
                ),
                (
                    "Wang und Shao (2024), S. 3–6",
                    "Hintergrunddauer",
                    "Rauschmodell für Detektordaten",
                    "Hier freie Formelsuche",
                ),
            ]
        ],
        labels={
            "id": "Quelle",
            "topic": "Thema",
            "link": "Bezug",
            "scope": "Abgrenzung",
        },
        source="Fundstellen je Zeile gemäß Literaturverzeichnis der Arbeitsfassung",
        kind="Literatur",
        page=(18, 19),
        number=2,
        rule="Eigene Zusammenstellung. Keine automatische Quellen- oder Rechteprüfung.",
    )
    book.issue(
        "methods_sources",
        "Bezugsstellen und Paraphrasen der Literaturtabellen und des Schemas sind manuell zu prüfen.",
        page=(11, 14, 18, 19),
        need="Originalpublikationen an den ausgewiesenen Stellen. Keine fremden Abbildungen eingebettet.",
    )


def _workflow(book):
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch

    labels = (
        "Suchraum und\nRegeln festlegen",
        "Formeln erzeugen\noder verändern",
        "Konstanten\noptimieren",
        "Verlust und\nKomplexität bewerten",
        "Kandidaten für die\nSuche wählen",
        "Ausgabe gemäß\nAuswahlregel",
    )
    fig, ax = plt.subplots(figsize=(2.65, 5.6))
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set(xlim=(0, 1), ylim=(-0.5, 5.5))
    ax.set_axis_off()
    rows = []
    for i, label in enumerate(labels):
        y = 5 - i
        ax.add_patch(
            FancyBboxPatch(
                (0.03, y - 0.30),
                0.81,
                0.60,
                boxstyle="round,pad=0.01,rounding_size=0.03",
                facecolor=COLORS["K"] if i in (0, 5) else "white",
                edgecolor=COLORS["O"],
                linewidth=1,
            )
        )
        ax.text(
            0.435,
            y,
            label,
            color="white" if i in (0, 5) else COLORS["O"],
            ha="center",
            va="center",
        )
        if i < 5:
            ax.annotate(
                "",
                xy=(0.435, y - 0.68),
                xytext=(0.435, y - 0.31),
                arrowprops={"arrowstyle": "-|>", "color": COLORS["O"]},
            )
        rows.append(
            {
                "step": i + 1,
                "label": label.replace("\n", " "),
                "next": i + 2 if i < 5 else None,
                "restart_at": 2 if i == 4 else None,
            }
        )
    ax.plot([0.85, 0.94, 0.94], [1, 1, 4], color=COLORS["O"], lw=1)
    ax.annotate(
        "",
        xy=(0.84, 4),
        xytext=(0.96, 4),
        arrowprops={
            "arrowstyle": "-|>",
            "color": COLORS["O"],
            "shrinkA": 0,
            "shrinkB": 0,
        },
    )
    ax.text(
        0.94,
        2.50,
        "Budget übrig",
        rotation=90,
        ha="center",
        va="center",
        backgroundcolor="white",
        fontsize=8,
    )
    ax.text(0.63, 0.5, "Stopp", ha="left", va="center", fontsize=8)
    book.figure(
        "search_workflow",
        fig,
        rows,
        title="Schematischer Ablauf der symbolischen Regression",
        page=11,
        number=1,
        source="Eigene Darstellung nach Cranmer (2023), S. 3–8 und Kommenda et al. (2020), S. 472–474",
        rule="Vereinfachte Schleife mit lokaler Konstantenoptimierung. Kein Zeit- oder Häufigkeitsmaß.",
    )


def _levels(book, report):
    common, _ = inputs.derive_common_inputs()
    settings = inputs.case_specs()
    prepared = SimpleNamespace(common=common, cases={s["id"]: s for s in settings})
    norms = {}
    for signal in inputs.SIGNALS:
        calculated = main_study._signal_normalization(prepared, signal)
        if report["sections"][signal]["signal_normalization"] != calculated:
            raise ValueError(f"Signal or noise normalization differs for {signal}.")
        norms[signal] = calculated
    anchor = norms[ANCHOR_SIGNAL]
    rows = []
    for signal, params in inputs.SIGNALS.items():
        n = norms[signal]
        rms = n["training_signal_rms"]
        sigma = (rms / anchor["training_signal_rms"]) * anchor[
            "noise_standard_deviation"
        ]
        rows.append(
            {
                "id": signal,
                "frequency": int(params["frequency_hz"]),
                "tau": 1000 * params["decay_time_s"],
                "ratio": (rms / n["noise_standard_deviation"]) ** 2,
                "reference": sigma,
                "higher_noise": sigma * 2,
            }
        )
    source = "002 · sections[signal].signal_normalization mit den unveränderten Reinsignal- und Zeitrastern der Hauptserie abgeglichen"
    book.table(
        "signal_levels",
        "Synthetische Signale und Leistungspegel",
        rows,
        page=20,
        number=3,
        labels={
            "id": "Signal",
            "frequency": "Hz",
            "tau": "τ (ms)",
            "ratio": "R bei σ = 0,05",
            "reference": "σ bei Rref",
            "higher_noise": "σ bei Rref/4",
        },
        source=source,
        kind="abgeleitet",
        digits={"tau": 0, "ratio": 3},
        rule="R = (RMS(h)/σ)² an den 103 Messzeiten. σ bei Rref = 0,05 × RMS(h)/RMS(h₂₀₀). Für Rref/4 wird σ verdoppelt.",
    )
    book.metric(
        "levels.low",
        rows[0]["ratio"] / 4,
        label="Leistungsverhältnis bei stärkerem Rauschen",
        page=20,
        source=source,
        kind="abgeleitet",
        rule="Rref/4",
        digits=4,
    )
    book.table(
        "background_windows",
        "Nicht überlappende Trainingsfenster",
        [
            {
                "id": str(seconds),
                "samples": seconds * inputs.SAMPLE_RATE,
                "count": seconds * inputs.SAMPLE_RATE // inputs.N_SAMPLES,
                "unused": seconds * inputs.SAMPLE_RATE % inputs.N_SAMPLES,
            }
            for seconds in DURATIONS
        ],
        source="matrix_supplement_plan.DURATIONS und main_study_inputs",
        kind="abgeleitet",
        page=(21, 22, 28),
        main=False,
        rule="Dauer in Sekunden × Abtastrate, ganzzahlig durch die Anzahl der Messwerte pro Fenster geteilt.",
        labels={
            "id": "Dauer (s)",
            "samples": "Messwerte",
            "count": "Volle Fenster",
            "unused": "Restwerte",
        },
    )


def _settings(book, h1):
    cases = inputs.case_specs()
    spec = cases[0]
    profile = confirmed_profile.parameters(
        SearchBudget(seed=spec["search_seeds"][0], niterations=spec["niterations"])
    )
    counts = Counter((s["signal_id"], s["noise_model"]) for s in cases)
    schedule = hanford_case_plan.checked_schedule()
    technical = inputs.case_specs(technical=True)
    env = h1["numerical_environment"]
    settings = []

    def add(key, label, value, page, unit="", digits=0):
        settings.append(
            {"id": key, "label": label, "value": value, "unit": unit, "page": page}
        )
        book.metric(
            "setup." + key,
            value,
            label=label,
            page=page,
            unit=unit,
            digits=digits,
            source=source,
            kind="Parameter",
            rule="Festgelegter Plan oder daraus abgeleitete Größe gemäß Bezeichnung.",
            evidence="digital/parameter_values.csv",
        )

    source = "main_study_inputs.case_specs und data/main_study_seeds.json"
    add("hz", "Abtastrate", inputs.SAMPLE_RATE, (19, 28), "Hz")
    add(
        "short_n",
        "Messwerte über 25 ms",
        inputs.N_SAMPLES,
        (19, 20, 21, 22, 25, 28, 32, 33, 59),
    )
    add("long_n", "Messwerte über 50 ms", calibration.LONG, (21, 28, 59, 62))
    add(
        "added",
        "Weitere Messwerte bei Verlängerung",
        calibration.LONG - inputs.N_SAMPLES,
        (21, 59, 62),
    )
    add(
        "end",
        "Letzter Messzeitpunkt bei 25 ms",
        1000 * (inputs.N_SAMPLES - 1) / inputs.SAMPLE_RATE,
        (19, 25, 62),
        "ms",
        2,
    )
    add(
        "short_ms",
        "Kurzes Suchfenster",
        1000 * inputs.MAIN_END_SECONDS,
        (19, 21, 23, 24, 25, 27, 59),
        "ms",
    )
    add(
        "long_ms",
        "Langes Suchfenster",
        2000 * inputs.MAIN_END_SECONDS,
        (21, 24, 27, 59),
        "ms",
    )
    add(
        "sigma",
        "Standardabweichung der Hauptserie 002",
        inputs.SIGMA,
        (20, 25, 33, 34, 49),
        "",
        2,
    )
    add("rho", "AR(1)-Korrelation je Schritt", inputs.RHO, 20, "", 2)
    add("amplitude", "Synthetische Amplitude", spec["signal"]["amplitude"], 19)
    add("phase", "Phase", spec["signal"]["phase_rad"], 19, "rad")
    add("blocks", "Synthetische Blöcke", len(cases), (21, 33, 59))
    for model in ("ar1", "white"):
        (count,) = {counts[s, model] for s in inputs.SIGNALS}
        add(model, "Blöcke je Signal · " + model, count, (21, 24, 26, 33, 59))
    add(
        "validation",
        "Separate Validierungsfenster",
        spec["background_validation_windows"],
        (21, 22, 23),
    )
    add("check", "Separate Kontrollfenster", spec["background_check_windows"], (21, 23))
    add("grid", "Prüfzeiten je 25 ms", inputs.EVALUATION_POINTS, (25, 27, 32, 59))
    add(
        "kappa",
        "Zulässige Konditionszahl",
        spec["covariance_estimation"]["kappa_max"],
        23,
    )
    add(
        "workers",
        "Suchstarts je Methodenpaket",
        len(spec["search_seeds"]),
        (24, 25, 27, 29, 33, 59),
    )
    add("preflight_cases", "Technische Fälle vor dem Hauptlauf", len(technical), 32)
    add(
        "preflight_iterations",
        "Äußere Iterationen im technischen Vorlauf",
        technical[0]["niterations"],
        32,
    )
    source = "confirmed_profile.parameters und docs/main_study_plan.md"
    for code, label, page in [
        ("niterations", "Äußere Iterationen", 24),
        ("maxsize", "Maximale Komplexität", 24),
        ("optimizer_iterations", "Lokale Iterationen", 25),
        ("optimizer_nrestarts", "Zusätzliche lokale Neustarts", 25),
    ]:
        add(code, label, profile[code], page)
    add(
        "depth",
        "Effektive maximale Baumtiefe",
        profile["maxdepth"] or profile["maxsize"],
        24,
    )
    add(
        "operators",
        "Operatoren",
        ", ".join(profile["binary_operators"] + profile["unary_operators"]),
        24,
    )
    add(
        "operators_count",
        "Knoten von A·exp(bt)·cos(ct+d)",
        sum(
            profile["complexity_of_operators"][op]
            for op in ("*", "*", "*", "*", "+", "exp", "cos")
        )
        + 4 * profile["complexity_of_constants"]
        + 2 * profile["complexity_of_variables"],
        24,
    )
    source = "docs/main_study_plan.md · Unsicherheit je primärer Vergleichsfamilie"
    add("alpha", "Fehlerniveau pro Signal", 0.05 / len(inputs.SIGNALS), 26, "", 3)
    add(
        "confidence",
        "Nominales Konfidenzniveau",
        100 * (1 - 0.05 / len(inputs.SIGNALS)),
        26,
        "%",
        1,
    )
    source = "H1 · final/results.json · numerical_environment"
    add("pysr", "PySR", env["environment"]["packages"]["pysr"], 28)
    add("julia", "Julia", env["julia_version"], 28)
    add("sr", "SymbolicRegression.jl", env["symbolic_regression_version"], 28)
    source = "data/hanford_case_001.json und scripts/hanford_case_calibration.py"
    add("epoch", "Beginn des Dezemberabschnitts", schedule["epoch_gps"], 21, "GPS s")
    add(
        "h1_times",
        "Platzierungen in einem einzigen Zeitabschnitt",
        len(schedule["blocks"]),
        (21, 24, 27),
    )
    add("scale", "Faktor für H1-Strain", 1e20, 23)
    add("norm", "Zielwert der geschätzten Norm bei 25 ms", 10, 24)
    for k, v in {**calibration.ROLES, "reserve": schedule["reserve_seconds"]}.items():
        add("h1_" + k, "H1-Zeitfenster · " + k, f"[{v[0]}, {v[1]})", 21, "s")
    source = "data/restart_budget_confirmation_protocol.json und supplemental_assessment.THRESHOLDS"
    config = confirmation.configuration()
    old, _ = confirmation.inputs(config["signals"][0]["name"])
    add(
        "confirm_min",
        "Mindestzahl gemeinsamer Erfolge",
        config["minimum_joint_successes"],
        31,
    )
    add(
        "confirm_iters",
        "Gesamtzahl äußerer Iterationen pro Paket",
        config["outer_iterations_per_package"],
        31,
    )
    add("confirm_grid", "Messpunkte der Bestätigung", len(old["time_s"]), 31)
    add("confirm_diag", "Reguläre Zwischenpunkte", len(old["diagnostic_time_s"]), 31)
    _, rms, max_rel = supplemental_assessment.THRESHOLDS[0]
    add("confirm_rms", "Relativer RMS-Grenzwert", rms, 31, "", 3)
    add("confirm_max", "Relativer Maximalfehler als Grenze", max_rel, 31, "", 2)
    source = "local_optimizer.planned_cells und local_optimizer.PROFILES"
    local = pilot.local_optimizer
    local_cases = local.planned_cells()
    add(
        "local_profiles", "Lokale Optimierungsprofile im Pilot", len(local.PROFILES), 31
    )
    add(
        "local_seeds",
        "Gemeinsame Startwerte im lokalen Pilot",
        len({c["budget"]["seed"] for c in local_cases}),
        31,
    )
    add(
        "local_iterations",
        "Äußere Iterationen im lokalen Pilot",
        local_cases[0]["budget"]["niterations"],
        31,
    )
    add(
        "local_combinations",
        "Lokale Iterationen und Neustarts",
        ", ".join(f"{n}/{r}" for n, r in local.PROFILES.values()),
        31,
    )
    source = "noise_pilot_inputs.case_specs"
    pilots = noise_pilot_inputs.case_specs()
    add(
        "pilot_train",
        "Unabhängige Trainingsfenster im Pilot",
        pilots[0]["background"]["n_train"],
        32,
    )
    add("pilot_n", "Messpunkte im Pilot", pilots[0]["sampling"]["n_samples"], 32)
    add(
        "pilot_ar1",
        "AR(1)-Blöcke im Pilot",
        sum(p["noise_model"] == "ar1" for p in pilots),
        32,
    )
    book.data(
        "parameter_values",
        settings,
        "Parameter der Messung, des Suchprofils und der technischen Referenzen. PDF-Seite einschließlich Vorspann.",
    )
    book.data(
        "alpha_values",
        [
            {"series": series, "position": i, "alpha": a}
            for series, grid in (
                ("Synthetisch", inputs.ALPHAS),
                ("H1", calibration.ALPHAS),
            )
            for i, a in enumerate(grid, 1)
        ],
        "Schrumpfungsparameter vor der Rundung in registrierter Reihenfolge.",
    )
    book.table(
        "alpha_grid",
        "Raster der Schrumpfungsparameter",
        [
            {
                "id": "Synthetisch",
                "values": ",  ".join(fmt(a, 3) for a in inputs.ALPHAS),
            },
            {"id": "H1", "values": ",  ".join(fmt(a, 3) for a in calibration.ALPHAS)},
        ],
        source="main_study_inputs.ALPHAS und hanford_preprocessing.ALPHAS",
        evidence="digital/alpha_values.csv",
        rule="Je Modell in der registrierten Reihenfolge.",
        labels={"id": "Modell", "values": "α"},
        main=False,
        kind="Parameter",
        page=(23, 24),
    )


def _h1(book):
    path = book.pilot_archives.get(pilot.MEASUREMENTS)
    if not path:
        book.issue(
            "h1_calibration",
            "Erneute Prüfung der H1-Kalibrierung offen.",
            need=pilot.MEASUREMENTS,
            page=(21, 23, 24),
        )
        return
    summary, _ = calibration.calibrate(Path(path))
    # Read the duration from the authenticated header without reading the reserved series.
    from zipfile import ZipFile

    with ZipFile(path) as z, z.open(f"{calibration.START}/strain.npy") as f:
        np.lib.format.read_magic(f)
        (n,), _, _ = np.lib.format.read_array_header_1_0(f)
    book.metric(
        "h1.seconds",
        n // calibration.FS,
        page=21,
        label="H1-Messdauer des Dezemberabschnitts",
        unit="s",
        source=pilot.MEASUREMENTS,
        rule="Anzahl Strain-Werte / Abtastrate",
    )
    book.table(
        "h1_controls",
        "Getrennte H1-Kalibrierung je Länge",
        [
            {
                "id": n,
                "train": c["train_count"],
                "validation": c["validation_count"],
                "control": c["control_count"],
                "alpha": c["alpha"],
                "q": c["q_per_sample"],
            }
            for n, c in summary["cases"].items()
        ],
        page=(21, 23, 24),
        main=False,
        source=pilot.MEASUREMENTS,
        labels={
            "id": "N",
            "train": "Training",
            "validation": "Validierung",
            "control": "Kontrolle",
            "alpha": "α",
            "q": "Q/N",
        },
        digits={"alpha": 6},
        rule="hanford_case_calibration.calibrate auf den drei getrennten Zeitabschnitten. Keine wissenschaftlichen Injektionen.",
    )


def _loss_cases():
    # Fixed inputs of scripts/check_julia_loss.py, not empirical response values.
    orientation = np.array([[2.5, 1.5], [1.5, 4.5]])
    coupled = np.array([[2.0, 1.0], [1.0, 2.0]])
    return [
        ("orientation", [1.0, 0.0], orientation),
        ("same_sign", [1.0, 1.0], coupled),
        ("opposite_sign", [1.0, -1.0], coupled),
        ("ordinary", [2.0, 4.0], None),
        ("zero", [0.0, 0.0], orientation),
        ("large_finite_mean", [1e154, 1e154], None),
        ("strong_correlation", [1.0, -1.0], np.array([[1.0, 0.999], [0.999, 1.0]])),
        (
            "three_samples",
            [0.3, -0.7, 1.2],
            np.array([[4.0, 2.0, 0.0], [2.0, 5.0, 1.0], [0.0, 1.0, 3.0]]),
        ),
        ("small_amplitude", [1e-21, 0.0], orientation * 1e-42),
        ("large_amplitude", [1e21, 0.0], orientation * 1e42),
    ]


def _optimizer_targets():
    for model, obs, cov in [
        ("constant", [1.0, 3.0], [[4.0, 2.0], [2.0, 10.0]]),
        (
            "linear",
            [0.0, 1.0, 0.0],
            [[2.0, 1.0, 0.0], [1.0, 2.0, 0.0], [0.0, 0.0, 1.0]],
        ),
    ]:
        x = np.vander(
            np.arange(len(obs)), 1 if model == "constant" else 2, increasing=True
        )
        for label, C in [
            ("full", cov),
            ("diagonal", np.diag(np.diag(cov))),
            ("ordinary", np.eye(len(obs))),
        ]:
            parameters = np.linalg.solve(
                x.T @ np.linalg.solve(C, x), x.T @ np.linalg.solve(C, obs)
            )
            e = obs - x @ parameters
            yield model, label, parameters, float(e @ np.linalg.solve(C, e)) / len(e)


def _controls(book):
    source = (
        "scripts/check_julia_loss.py und julia/test/{runtests,constant_optimization}.jl"
    )
    path = book.pilot_archives.get(pilot.JULIA)
    losses = {}
    fits = []
    if path:
        raw = Path(path).read_bytes()
        if hashlib.sha256(raw).hexdigest() != PILOT_ARCHIVES[pilot.JULIA]:
            raise ValueError("Invalid Julia evidence.")
        log = raw.decode()
        losses = {k: float(v) for k, v in re.findall(r"Z Replay (\w+): (\S+)", log)}
        fits = re.findall(
            r"Z Optimizer replay (\w+)/(\w+), start=(\[.*?\]): parameters=\[.*?\], loss=(\S+)",
            log,
        )
        source += (
            " · Auszug "
            + pilot.JULIA
            + " aus https://github.com/craexxn/ringdown-sr/actions/runs/49984788630/job/154080771461"
        )
        if (
            len(losses) != len(_loss_cases())
            or len(fits) != 2 * len(list(_optimizer_targets()))
            or "Julia loss kernel check passed." not in log
        ):
            raise ValueError("Incomplete Julia replay evidence.")
    else:
        book.issue(
            "julia_log",
            "Analytische Referenzwerte verfügbar. Die historischen Julia-Prüfergebnisse benötigen das unveränderte Protokoll.",
            need=pilot.JULIA,
            page=30,
        )
    checks = []
    for name, e, C in _loss_cases():
        expected = (
            mean_squared_error(e) if C is None else CovarianceLoss(C).mean_squared(e)
        )
        bound = (
            16
            * len(e)
            * np.finfo(float).eps
            * (np.linalg.cond(C) if C is not None else 1.0)
        )
        if path and not np.isclose(losses[name], expected, atol=0, rtol=bound):
            raise ValueError(f"{name} outside historical tolerance.")
        checks.append(
            {"id": name, "python": expected, "julia": losses.get(name), "rtol": bound}
        )
    opt = []
    raw_fits = []
    for model, label, parameters, objective in _optimizer_targets():
        observed = [
            (start, float(value))
            for m, l, start, value in fits
            if (m, l) == (model, label)
        ]
        if path and (
            len({s for s, _ in observed}) != 2
            or any(abs(v - objective) > 1e-11 for _, v in observed)
        ):
            raise ValueError(f"Different fitted loss in {model}/{label}.")
        for start, value in observed:
            raw_fits.append(
                {"model": model, "weighting": label, "start": start, "objective": value}
            )
        opt.append(
            {
                "id": f"{model}.{label}",
                "intercept": float(parameters[0]),
                "slope": float(parameters[1]) if len(parameters) > 1 else None,
                "loss": objective,
                "starts": len(observed) if path else None,
            }
        )
    book.table(
        "pilot_kernel",
        "Python-Referenz und gespeicherter Julia-Verlust",
        checks,
        page=30,
        main=False,
        source=source,
        labels={
            "id": "Testfall",
            "python": "Python",
            "julia": "Julia",
            "rtol": "Rel. Toleranz",
        },
        rule="Je Fall 16 × N × ε × κ₂(C) wie im Originalvergleich. Für O gilt κ₂ = 1. Bei Null ist absolute Abweichung null erforderlich.",
    )
    book.table(
        "pilot_optimizer",
        "Analytische Ziele der lokalen Optimierung",
        opt,
        page=30,
        main=False,
        labels={
            "id": "Modell und Gewichtung",
            "intercept": "Konstante",
            "slope": "Steigung",
            "loss": "Minimum",
            "starts": "Starts im Log",
        },
        rule="GLS-Normalgleichung gelöst. Je Start den gespeicherten Verlust auf 10⁻¹¹ absolut geprüft, soweit vorhanden. Der Parameterabgleich mit 10⁻⁶ ist nur im ursprünglichen Backendtest in voller Präzision möglich.",
        source=source,
    )
    if path:
        book.data(
            "pilot_optimizer_log",
            raw_fits,
            "Verluste des abgeschlossenen Backendtests je Startwert. Keine neue Optimierung.",
        )
    _, e, C = _loss_cases()[0]
    wrong = np.linalg.solve(np.linalg.cholesky(C).T, e)
    for key, label, value, rule in [
        (
            "rtol",
            "Relative Toleranz beider Vorzeichentests",
            32 * np.finfo(float).eps,
            "32 × ε von Float64",
        ),
        (
            "wrong_transpose",
            "Verlust bei vertauschtem Dreieckssystem",
            mean_squared_error(wrong),
            "MSE der Lösung zu Lᵀz = r",
        ),
        (
            "diagonal",
            "Diagonaler Verlust bei gleichem Vorzeichen",
            CovarianceLoss(np.diag(np.diag(_loss_cases()[1][2]))).mean_squared(
                [1.0, 1.0]
            ),
            "MSE nach Weißung mit diag(C)",
        ),
        (
            "loss_tests",
            "Protokollierte Vergleiche des Verlustkerns",
            len(losses) if path else None,
            "Zahl der gespeicherten Residuenvergleiche",
        ),
        (
            "fit_tests",
            "Protokollierte Optimierungsvergleiche",
            len(raw_fits) if path else None,
            "Zahl der gespeicherten Modell-, Gewichtungs- und Startkombinationen",
        ),
    ]:
        book.metric(
            "pilot_control." + key,
            value,
            label=label,
            page=30,
            source=source,
            rule=rule,
            kind="empirisch" if key.endswith("tests") else "abgeleitet",
        )


def _table_cells(book):
    """Match numeric cells only in the supported, hash-pinned Word PDF."""
    if not book.pdf_pages:
        return
    tables = [
        (
            "signal_levels",
            20,
            r"(?m)^[ \t]*(\d+)\s*Hz\s+(\d+)\s*ms\s+(\d+,\d+)\s+(\d+,\d+)\s+(\d+,\d+)[ \t]*$",
            ("frequency", "tau", "ratio", "reference", "higher_noise"),
        ),
        (
            "pilot_confirmation",
            31,
            r"(?m)^[ \t]*(\d+,\d+)\s*Hz\s+(\d+)\s+von\s+(\d+)\s+(\d+)\s+von\s+(\d+)[ \t]*$",
            ("hz", "restart", "planned", "long", "planned"),
        ),
    ]
    for key, page, pattern, columns in tables:
        printed = re.findall(pattern, book.pdf_pages[page])
        rows = book.tables[key]
        if len(printed) != len(rows):
            book.issue(
                "layout_" + key,
                "Anzahl lesbarer Tabellenzeilen weicht von der geplanten Zahl ab.",
                page=page,
                need="PDF-Sichtprüfung",
            )
            continue
        for row, fields in zip(rows, printed, strict=True):
            for column, token in zip(columns, fields, strict=True):
                book.cell(
                    f"{key}.{row['id']}.{column}",
                    token,
                    page,
                    note="Originalwerte zur Prüfung fehlen."
                    if row[column] is None
                    else "",
                )


def build(book, reports):
    _literature(book)
    _workflow(book)
    _levels(book, reports["main"])
    _settings(book, reports["h1"])
    _h1(book)
    _controls(book)
    if (
        reports["main"]["source_receipt"]["technical_report_sha256"]
        != PILOT_ARCHIVES[pilot.PREFLIGHT]
    ):
        raise ValueError("Unexpected N103 preflight digest in the 002 receipt.")
    pilot.build(book)
    _table_cells(book)
