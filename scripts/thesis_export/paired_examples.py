"""Post-selection diagnostics for the additional examples in sections 5.1.3–4."""

import math

import numpy as np
from matrix_supplement_plan import LEVELS

from ringdown_sr import main_study_inputs as inputs
from ringdown_sr.symbolic import evaluate_tree

REF, HIGH = LEVELS


def _node(tree, *path):
    for operator, child in path:
        if tree.get("operator") != operator:
            raise ValueError(f"Unexpected operator for example {operator}")
        tree = tree["children"][child]
    return tree


def _cosine_frequency(tree):
    """First cosine in preorder with phase (t × c) or (t × c) − c'."""

    def cosines(node):
        if node.get("operator") == "cos":
            yield node["children"][0]
        for child in node.get("children", ()):
            yield from cosines(child)

    for phase in cosines(tree):
        if phase.get("operator") == "-" and phase["children"][1]["kind"] == "constant":
            phase = phase["children"][0]
        if phase.get("operator") == "*":
            t, k = phase["children"]
            if t["kind"] == "variable" and k["kind"] == "constant":
                return abs(float.fromhex(k["value_hex"])) / math.tau
    raise ValueError("No matching cosine term in the example.")


def examples(book, records, blocks):
    def metric(r, field, value, label, page, rule, unit="", digits=5):
        cid = r["matrix_case_id"]
        arm = r["matrix_condition"]
        level = r["matrix_level"]
        name = f"{cid}.{level}.{arm}"
        book.metric(
            f"synthetic.detail.{name}.{field}",
            value,
            label=f"{label} · {name}",
            page=page,
            source=f"Ergänzung, records[] · {name} · {r['source_identity']['package_sha256']}",
            rule=rule,
            unit=unit,
            digits=digits,
            evidence="digital/point_index.csv",
        )

    def measurement(r, page, roles=("main", "training"), percent=False):
        for role in roles:
            v = r["errors"][role]["relative_l2"]
            scale = 100 if percent else 1
            metric(
                r,
                role,
                v * scale,
                "Relativer Fehler · "
                + {
                    "main": "Prüfraster",
                    "training": "Messpunkte",
                    "support": "Stützraster",
                }[role],
                page,
                f"errors.{role}.relative_l2 × {scale}, Originalformel gegen Reinsignal.",
                "%" if percent else "",
                2 if percent else 4 if abs(v) > 1e6 else 5,
            )

    for arm in ("E64", "E512", "E4096"):
        measurement(
            records[250, "ar1", REF, arm, 14],
            (45, 46) if arm == "E512" else 45,
            roles=("main", "training") if arm == "E512" else ("main",),
        )
    measurement(records[250, "ar1", HIGH, "E512", 14], 46, roles=("main",))
    for block in blocks:
        r = records[250, "ar1", REF, "E4096", block]
        measurement(r, 47, percent=True)
        frequency = _cosine_frequency(r["original_candidate"]["tree"])
        alias = abs(math.remainder(frequency, inputs.SAMPLE_RATE))
        metric(
            r,
            "frequency",
            frequency,
            "Frequenz",
            47,
            "E4096 − O > 1,24. Erster Kosinus mit Argument t × c oder t × c − c′ in Baumreihenfolge, |c|/(2π).",
            "Hz",
            2,
        )
        metric(
            r,
            "alias",
            alias,
            "Aliasfrequenz",
            47,
            "Betrag des Rests der Frequenz modulo 4096 Hz zum nächstgelegenen Vielfachen. Bei Vorzeichenwechsel auch Phase spiegeln.",
            "Hz",
            2,
        )

    common, _ = inputs.derive_common_inputs()
    times = common["main_time_s"]
    r = records[250, "ar1", HIGH, "K", 22]
    measurement(r, 48)
    tree = r["original_candidate"]["tree"]
    predicted = evaluate_tree(tree, times)
    errors = predicted - common[r["source_identity"]["signal_id"] + "__main_truth"]
    location = int(np.argmax(np.abs(errors)))
    rule = (
        "Größte absolute Abweichung auf dem Hauptraster, Index "
        + str(location + 1)
        + " ab eins. Auswertung der beiden Kinder der ursprünglichen Division an dieser Zeit."
    )
    metric(r, "time", float(times[location]) * 1000, "Prüfzeit", 48, rule, "ms", 3)
    for i, (name, label) in enumerate(
        (("numerator", "Zähler"), ("denominator", "Nenner"))
    ):
        values = evaluate_tree(_node(tree, ("/", i)), times)
        metric(r, name, float(values[location]), label, 48, rule)
    metric(
        r,
        "share",
        100 * (float(errors[location]) / math.hypot(*errors)) ** 2,
        "Anteil der Fehlerquadratsumme",
        48,
        rule + " Anteil = 100 × (Fehler / Norm aller Fehler)².",
        "%",
        2,
    )
    r = records[200, "white", HIGH, "O", 10]
    measurement(r, 49, roles=("main", "training", "support"))
    tree = r["original_candidate"]["tree"]
    coeff = _node(tree, ("*", 0), ("exp", 0), ("-", 1), ("/", 1))
    multiplier = _node(coeff, ("*", 0))
    left = _node(coeff, ("*", 1), ("-", 0))
    right = _node(coeff, ("*", 1), ("-", 1))
    if right["kind"] != "variable" or not float.fromhex(multiplier["value_hex"]):
        raise ValueError("Expected c × (t₀ − t), c ≠ 0, in the chosen denominator.")
    root = float.fromhex(left["value_hex"])
    metric(
        r,
        "root",
        1000 * root,
        "Nennernullstelle",
        49,
        "Nenner im Exponenten der Originalformel c × (t₀ − t) mit c ≠ 0. Ausgegeben ist t₀.",
        "ms",
    )
    distance = float(times[np.searchsorted(times, root, side="right")]) - root
    metric(
        r,
        "delay",
        distance,
        "Abstand zum nächsten späteren Prüfzeitpunkt",
        49,
        "Erster Prüfzeitpunkt größer als t₀ abzüglich t₀.",
        "s",
        2,
    )
