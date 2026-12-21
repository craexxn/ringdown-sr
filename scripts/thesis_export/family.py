"""Family, ordered-syntax and original-domain views for the thesis."""

import json
from collections import Counter, defaultdict
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal, localcontext
from fractions import Fraction
from itertools import product

import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from verify_window_rank import ref_bounds

from ringdown_sr import aliasing
from ringdown_sr.main_study_assessment import PLANNED_BLOCKS
from ringdown_sr.structure import _affine, _validated_tree

from .packages import METHODS
from .style import COLORS, DOMAIN_COLORS, WIDTH
from .tree_evidence import LEVELS, _slope, census

SYNTH = "Ergänzung und Hauptserie 002, original_candidate.tree, supplemental und errors"
PROOF = "digital/structure.csv"
DOMAIN = {
    "defined_everywhere": "Durchgehend definiert",
    "removable_holes": "Nur hebbare Lücken",
    "nonremovable_singularities": "Nicht hebbare Singularitäten",
    "gap_type_unknown": "Lücke belegt, Art offen",
    "unresolved": "Lücke ungeklärt",
    "not_assessed": "Ohne Auswahl",
}
NOISE = {"ar1": "AR(1)", "white": "weiß", "H1": "H1"}
GROUP_RULE = "Geordneter Originalbaum mit einheitlichem Konstantenplatzhalter. Höchste Häufigkeit relativ zur geplanten Blockzahl einschließlich Ausfällen."
RANK_RULE = (
    "Nachträglicher Ausschluss bei von null getrenntem Determinantenintervall. "
    "tⱼ = (1 + 32j)/8192 s für j von 0 bis 4. MPFR mit 256 Bit und rationalen Schranken. "
    "Bei Unterlauf der Exponentialfunktion für sehr negative Exponenten gilt für x ≤ −256 die äußere Schranke 0 ≤ exp(x) ≤ 2⁻²⁵⁶. "
    "Details in tail_outer_bound_256."
)
TERM_RULE = (
    "Nachträgliche Zählung je Originalbaum. Von der Wurzel nur Addition oder Subtraktion bis zum direkten Produkt "
    "exp(c·t) × cos(d·t) mit c < 0 und d ≠ 0, auch bei vertauschten Faktoren und t geteilt durch eine Konstante."
)
DOMAIN_RULE = "Ursprünglicher Befund über 0 bis 25 ms. Ein belegter Definitionsausfall mit offener Art zählt getrennt vom ungeklärten Vorliegen einer Lücke."


def _groups(rows):
    groups = defaultdict(list)
    for r in rows:
        key = (
            r["series"],
            r["hz"],
            r["noise"],
            r["level"],
            r["method"],
            r["search_ms"],
        )
        groups[key].append(r)
    return groups


def _domain(row):
    status = row["original_domain"]
    if status == "unresolved" and row["original_reason"] == "original_domain_gap":
        return "gap_type_unknown"
    return status


def _stats(group, planned):
    """Missing selections have no structural pattern and stay in the denominator."""
    if sorted(x["block"] for x in group) != list(range(1, planned + 1)):
        raise ValueError("Duplicate or incomplete structure block set")
    counts = Counter(x["descriptor"] for x in group if x["descriptor"] is not None)
    top = max(counts.values(), default=0)
    return {
        "planned": planned,
        "available": counts.total(),
        "distinct": len(counts),
        "max_count": top,
        "pct": 100 * top / planned if counts else None,
    }, counts


def _patterns(book, rows):
    frequency, summary = [], []
    bases = {"main": "002", "matrix": "Erg", "window": "K", "h1": "H1"}
    for (series, hz, noise, level, method, ms), group in _groups(rows).items():
        gid = f"{bases[series]}.{hz}.{NOISE[noise]}.{level}.{method}.{ms}"
        agg, counts = _stats(group, 7 if noise == "H1" else PLANNED_BLOCKS[noise])
        summary.append({"id": gid, **agg})
        for item, n in counts.items():
            frequency.append(
                {
                    "group": gid,
                    "descriptor": item,
                    "count": n,
                    "planned": agg["planned"],
                    "use_ids": "|".join(
                        x["use_id"] for x in group if x["descriptor"] == item
                    ),
                }
            )
    book.data(
        "pattern_counts",
        frequency,
        "Deskriptoren und alle zugehörigen Verwendungen je Gruppe",
    )
    book.table(
        "patterns",
        "Häufigster Strukturtyp je Gruppe",
        summary,
        main=False,
        source="Vier Serien, Bäume der gewählten Kandidaten",
        rule=GROUP_RULE
        + " Gruppenschlüssel aus Serie, Hz, Rauschen, Pegel, Verfahren und ms. Übernahmen erscheinen bei jeder Verwendung.",
        labels={
            "id": "Gruppe",
            "planned": "Plan",
            "available": "Formeln",
            "distinct": "Muster",
            "max_count": "Maximum",
            "pct": "Anteil %",
        },
        digits=2,
        page=50,
        evidence="digital/pattern_counts.csv",
    )
    samples = [r for r in summary if r["id"].startswith("Erg.")]
    special = [r for r in summary if r["id"].startswith("002.250.")]
    for key, subset, expected in [("matrix", samples, "40"), ("special", special, "8")]:
        book.metric(
            f"patterns_unique_{key}",
            sum(r["available"] == r["distinct"] for r in subset),
            label="Gruppen ohne Mehrfachmuster, "
            + ("gemeinsame Pegel" if key == "matrix" else "250 Hz gesondert"),
            page=50,
            source=SYNTH,
            rule=GROUP_RULE,
            expected=expected,
            evidence="digital/patterns.csv",
        )
    for n, expected in ((30, "14"), (29, "3"), (28, "3"), (10, "20")):
        book.metric(
            f"patterns_groups_{n}",
            sum(x["distinct"] == n for x in samples),
            label=f"Gruppen mit {n} Mustern an gemeinsamen Pegeln",
            page=50,
            source=SYNTH,
            rule=GROUP_RULE,
            expected=expected,
            evidence="digital/patterns.csv",
        )


def _syntax(node):
    if node["kind"] == "constant":
        return "□"
    if node["kind"] == "variable":
        return "t"
    op = node["operator"]
    children = [_syntax(c) for c in node["children"]]
    if len(children) == 1:
        return op + "(" + children[0] + ")"
    return f"({children[0]} {op} {children[1]})"


def _duplicates(book, matrix, special, trees):
    """Assign the letters by first case ID, independently of numerical loss."""
    groups = defaultdict(list)
    for r in sorted(matrix, key=lambda row: row["use_id"]):
        if r["descriptor"] is not None:
            groups[r["descriptor"]].append(r)
    separate = {x["descriptor"] for x in special if x["descriptor"]}
    rule = "Nachträglich über die 40 Gruppen der Ergänzung hinweg. Keine neue Paarung. Buchstaben nach erster Fallkennung."
    for key, count, label, expected in [
        (
            "distinct",
            len(groups),
            "Verschiedene Muster über beide gemeinsamen Pegel",
            "789",
        ),
        (
            "twice",
            sum(len(rows) == 2 for rows in groups.values()),
            "Genau zweimal vorkommende Muster",
            "2",
        ),
        (
            "additional",
            len(separate - groups.keys()),
            "Weitere Muster am gesonderten 250-Hz-Pegel",
            "158",
        ),
    ]:
        book.metric(
            f"patterns_{key}",
            count,
            label=label,
            page=50,
            expected=expected,
            source=SYNTH,
            rule=rule,
            evidence=PROOF,
        )
    matches = []
    formulas = []
    for i, group in enumerate(group for group in groups.values() if len(group) > 1):
        formulas.append(
            {
                "id": chr(65 + i),
                "expression": _syntax(json.loads(group[0]["descriptor"])),
            }
        )
        for j, r in enumerate(group, 1):
            matches.append(
                {
                    "id": f"{chr(65 + i)}.{j}",
                    "hz": r["hz"],
                    "noise": "Weiß" if r["noise"] == "white" else NOISE[r["noise"]],
                    "level": "R" + r["level"],
                    "arm": r["method"],
                    "block": r["block"],
                    "measurement_pct": 100 * r["training_error"],
                    "grid_pct": 100 * r["main_error"],
                }
            )
            root = _validated_tree(trees[r["use_id"]])
            if root.operator == "*" and root.children[1].operator == "cos":
                omega = _slope(root.children[1].children[0])
                hz = aliasing.angular_frequency_fields(omega)["absolute"]["value"]
                report = aliasing.reduce_alias(
                    sample_rate_hz=4096,
                    phase=aliasing.Phase("radian_rational", 0),
                    angular_frequency_per_s=omega,
                )
                book.metric(
                    f"pattern_cosine_{r['hz']}",
                    hz,
                    unit="Hz",
                    digits=2,
                    page=51,
                    label="Muster B, Kosinusfrequenz",
                    source=r["use_id"],
                    rule="Absoluter Winkelkoeffizient des rechten Kosinus geteilt durch 2π.",
                    evidence=PROOF,
                    expected={200: "7991,27", 250: "248,67"}[r["hz"]],
                )
                if hz > 2048:
                    book.metric(
                        f"pattern_alias_{r['hz']}",
                        report["frequency_alias_hz"]["value"],
                        unit="Hz",
                        digits=2,
                        page=51,
                        label="Muster B, Alias",
                        source=r["use_id"],
                        rule="Frequenz auf dem 4096-Hz-Messraster gemäß aliasing.reduce_alias.",
                        evidence=PROOF,
                        expected="200,73",
                    )
    book.table(
        "shared_patterns",
        "Übereinstimmende Strukturmuster in verschiedenen Versuchsgruppen",
        matches,
        number=15,
        page=(50, 51),
        source=SYNTH,
        rule=rule + " Relative L₂-Fehler in Prozent, t in Sekunden.",
        digits=2,
        labels={
            "id": "Muster",
            "hz": "Hz",
            "noise": "Rauschen",
            "level": "Pegel",
            "arm": "Verfahren",
            "block": "Block",
            "measurement_pct": "Messung %",
            "grid_pct": "Prüfung %",
        },
        evidence=PROOF,
    )

    book.table(
        "shared_syntax",
        "Strukturen der gruppenübergreifenden Doppelungen",
        formulas,
        labels={"id": "Muster", "expression": "Geordneter Ausdruck"},
        page=50,
        source=SYNTH,
        rule="□ markiert jede numerische Konstante. Die Buchstaben folgen Tabelle 15 und ihren Fallkennungen.",
        evidence=PROOF,
        main=False,
    )


def _members(group):
    counts = Counter(x["original_family"] for x in group)
    return {
        "planned": len(group),
        "yes": counts["proven_member"],
        "no": counts["proven_nonmember"],
        "open": counts["unresolved"],
        "missing": counts["not_assessed"],
    }


def _original_tables(book, matrix, special):
    families = []
    domains = []
    subset_keys = [("Gemeinsame Pegel", matrix), ("Gesonderter Pegel", special)]
    for label, subset in subset_keys:
        for noise in PLANNED_BLOCKS:
            for hz, level in sorted({(x["hz"], x["level"]) for x in subset}):
                group = [
                    x
                    for x in subset
                    if (x["noise"], x["hz"], x["level"]) == (noise, hz, level)
                ]
                families.append(
                    {"id": f"{hz}.{NOISE[noise]}.{level}", **_members(group)}
                )
        families.append({"id": label, **_members(subset)})
        counts = Counter(_domain(x) for x in subset)
        if counts.keys() - DOMAIN.keys():
            raise ValueError("Unclassified domain category")
        domains.append(counts)
    book.table(
        "family_origin",
        "Ursprüngliche Zugehörigkeit zur Ringdown-Familie",
        families,
        page=52,
        number=16,
        source=SYNTH,
        rule="Anzahl je Signal, Rauschmodell und Pegel vor der nachträglichen Rangprüfung.",
        labels={
            "id": "Hz · Rauschen · Pegel",
            "planned": "Geplant",
            "yes": "Zugehörig",
            "no": "Ausgeschlossen",
            "open": "Offen",
            "missing": "Ohne Formel",
        },
        evidence=PROOF,
    )
    book.table(
        "domain_origin",
        "Definitionsbereich der Originalformeln über 25 ms",
        [
            {"id": label, "common": domains[0][key], "special": domains[1][key]}
            for key, label in DOMAIN.items()
        ]
        + [
            {
                "id": "Geplante Methodenpakete",
                "common": domains[0].total(),
                "special": domains[1].total(),
            }
        ],
        page=54,
        number=17,
        source=SYNTH,
        rule=DOMAIN_RULE,
        labels={
            "id": "Befund",
            "common": "Gemeinsame Pegel",
            "special": "Gesonderter Pegel",
        },
        evidence=PROOF,
    )
    book.metric(
        "domain_unresolved",
        sum(x["original_domain"] == "unresolved" for x in matrix),
        label="Ursprünglich ungeklärter Definitionsbereich",
        page=54,
        source=SYNTH,
        rule=DOMAIN_RULE,
        evidence=PROOF,
        expected="151",
    )
    for code, label, expected in [
        ("nonaffine_argument", "Kein affines Argument nachweisbar", "412"),
        (
            "trigonometric_product_not_supported",
            "Trigonometrisches Produkt nicht aufgelöst",
            "75",
        ),
    ]:
        book.metric(
            "family_" + code,
            sum(
                x["original_reason"] == code and x["original_family"] == "unresolved"
                for x in matrix
            ),
            label=label,
            page=53,
            source=SYNTH,
            rule="Erster protokollierter Grund bei offener Familienzugehörigkeit, gemeinsame Pegel.",
            evidence=PROOF,
            expected=expected,
        )
    ranks = []
    for name, subset in subset_keys:
        count = sum(x["posthoc_rank"] == "excluded" for x in subset)
        ranks.append(
            {
                "id": name,
                "available": sum(bool(x["descriptor"]) for x in subset),
                "excluded": count,
                "initially_open": sum(
                    x["original_family"] == "unresolved"
                    and x["posthoc_rank"] == "excluded"
                    for x in subset
                ),
                "tail": sum(bool(x["tail_outer_bound_256"]) for x in subset),
            }
        )
        if count != ranks[-1]["available"]:
            book.issue("rank_incomplete", f"{name} mit offenen Rangprüfungen", page=53)
    book.table(
        "family_rank",
        "Nachträgliche Intervallprüfung",
        ranks,
        main=False,
        page=(52, 53),
        source=SYNTH,
        rule=RANK_RULE,
        labels={
            "id": "Teilstudie",
            "available": "Formeln",
            "excluded": "Ausschlüsse",
            "initially_open": "Davon zuvor offen",
            "tail": "Mit exp-Schranke",
        },
        evidence=PROOF,
    )


def _domains_plot(book, matrix):
    rows = []
    colors = DOMAIN_COLORS
    grouped = []
    labels = ["definiert", "Lücke belegt", "offen", "ohne Formel"]
    fig, axes = plt.subplots(4, 2, figsize=(WIDTH, 5.75), layout="constrained")
    for panels, (noise, hz) in zip(
        axes, product(PLANNED_BLOCKS, (200, 250)), strict=True
    ):
        n = PLANNED_BLOCKS[noise]
        for ax, level in zip(panels, LEVELS.values(), strict=True):
            for i, arm in enumerate(METHODS.values()):
                group = [
                    r
                    for r in matrix
                    if (r["noise"], r["hz"], r["level"], r["method"])
                    == (noise, hz, level, arm)
                ]
                counts = Counter(_domain(r) for r in group)
                values = [
                    counts["defined_everywhere"],
                    sum(
                        counts[k]
                        for k in (
                            "removable_holes",
                            "nonremovable_singularities",
                            "gap_type_unknown",
                        )
                    ),
                    counts["unresolved"],
                    counts["not_assessed"],
                ]
                if sum(values) != n:
                    raise ValueError(
                        f"Domain count mismatch at {noise} {hz} {level} {arm}"
                    )
                grouped.append(
                    {
                        "id": f"{hz}.{NOISE[noise]}.{level}.{arm}",
                        "planned": n,
                        "valid": values[0],
                        "gap": values[1],
                        "unknown": values[2],
                        "missing": values[3],
                    }
                )
                left = 0
                for j, (k, color) in enumerate(zip(values, colors, strict=True)):
                    rows.append(
                        {
                            "hz": hz,
                            "noise": noise,
                            "level": level,
                            "method": arm,
                            "status": labels[j],
                            "count": k,
                            "planned": n,
                        }
                    )
                    if k:
                        ax.barh(
                            i,
                            k,
                            left=left,
                            height=0.87,
                            color=color,
                            edgecolor="#222222" if j == 3 else "white",
                            linewidth=0.5,
                        )
                        ax.text(
                            left + k / 2,
                            i,
                            str(k),
                            color="white" if j == 0 else "black",
                            ha="center",
                            va="center",
                            size=8,
                        )
                        left += k
            ax.set(
                yticks=range(5),
                yticklabels=METHODS.values(),
                ylim=(4.5, -0.5),
                xlim=(0, n),
                xticks=[],
            )
            ax.tick_params(length=0, pad=3)
            for s in ax.spines.values():
                s.set_visible(False)
            ax.set_title(
                f"{hz} Hz · {NOISE[noise]} · R$_{{ref}}$"
                + (" / 4" if level == "ref/4" else "")
                + f" · n = {n}",
                fontsize=9,
            )
    book.table(
        "group_domains",
        "Ursprünglicher Definitionsbereich nach Verfahren",
        grouped,
        main=False,
        source=SYNTH,
        rule="Alle nachgewiesenen Lücken zusammen, auch bei unbekannter Art. Anzahl der Blöcke.",
        labels={
            "id": "Hz · Rauschen · Pegel · Arm",
            "planned": "Plan",
            "valid": "Definiert",
            "gap": "Lücke",
            "unknown": "Offen",
            "missing": "Ohne Formel",
        },
        page=55,
        evidence=PROOF,
    )
    fig.legend(
        handles=[
            Patch(facecolor=c, edgecolor="black", linewidth=0.5, label=l)
            for c, l in zip(colors, labels, strict=True)
        ],
        ncols=4,
        loc="outside lower center",
        frameon=False,
    )
    book.figure(
        "domains",
        fig,
        rows,
        title="Definitionsbereich nach Verfahren und Rauschpegel",
        source=SYNTH,
        page=55,
        number=7,
        rule=DOMAIN_RULE
        + " Gestapelte Blockzahlen stets in Legendenreihenfolge. Alle belegten Lücken sind zusammengefasst.",
    )


def _positions(node, path="root"):
    """Lay out the ordered leaves monotonically, centring each parent."""
    points = {}
    leaves = 0

    def visit(node, key, depth):
        nonlocal leaves
        if not node.children:
            x = leaves
            leaves += 1
        else:
            xs = [
                visit(child, f"{key}/{j}", depth + 1)
                for j, child in enumerate(node.children)
            ]
            x = sum(xs) / len(xs)
        label = {"*": "×", "/": "÷", "-": "−"}.get(
            node.operator, node.operator or ("□" if node.kind == "constant" else "t")
        )
        points[key] = (x, -depth, label)
        return x

    visit(node, path, 0)
    return points


def _outward(bound, exponent, lower):
    with localcontext() as ctx:
        ctx.prec = 45
        ctx.rounding = ROUND_FLOOR if lower else ROUND_CEILING
        return float(
            (
                Decimal(bound.numerator * 10 ** (-exponent))
                / Decimal(bound.denominator)
            ).quantize(Decimal("0.00001"))
        )


def _trees_plot(book, special, trees):
    examples = [
        next(
            r
            for r in special
            if (r["noise"], r["block"], r["method"]) == ("ar1", b, "E4096")
        )
        for b in (13, 27)
    ]
    roots = [_validated_tree(trees[r["use_id"]]) for r in examples]
    coordinates = [_positions(root) for root in roots]
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 2.95), layout="constrained")
    rows = []
    for i, (r, ax, root, coords) in enumerate(
        zip(examples, axes, roots, coordinates, strict=True)
    ):
        block = r["block"]
        uid = r["use_id"]
        for path, (x, y, label) in coords.items():
            if path != "root":
                px, py, _ = coords[path.rsplit("/", 1)[0]]
                ax.plot((px, x), (py, y), lw=0.8, color=COLORS["25"], zorder=1)
            diff = coords[path][-1] != coordinates[1 - i][path][-1]
            rows.append(
                {
                    "use_id": uid,
                    "block": block,
                    "path": path,
                    "x": x,
                    "y": y,
                    "node": label,
                    "different": diff,
                }
            )
            box = "round,pad=0.26" if len(label) > 1 else "circle,pad=0.29"
            ax.text(
                x,
                y,
                label,
                size=9,
                color="white" if diff else COLORS["25"],
                ha="center",
                va="center",
                bbox={
                    "boxstyle": box,
                    "facecolor": COLORS["E64"] if diff else "white",
                    "edgecolor": COLORS["25"],
                    "linewidth": 0.8,
                },
            )
        ax.set(
            xlim=(-0.6, max(p[0] for p in coords.values()) + 0.6),
            ylim=(min(p[1] for p in coords.values()) - 0.7, 0.7),
        )
        ax.axis("off")
        ax.set_title(f"Block {block}", weight="bold")
        left = root.children[0]
        if left.children[1].operator != "exp" or left.operator not in ("*", "/"):
            raise ValueError("Unexpected damping subtree")
        rate = _slope(left.children[1].children[0]) * (
            1 if left.operator == "/" else -1
        )
        book.metric(
            f"tree_decay_{block}",
            float(rate),
            label=f"Abklingrate des linken Terms, Block {block}",
            digits=2,
            unit="s⁻¹",
            page=51,
            source=uid,
            rule="Negativer Exponentialkoeffizient beim Produkt, positiver beim Quotienten.",
            evidence=PROOF,
            expected=("168,49", "161,73")[i],
        )
        book.metric(
            f"tree_error_{block}",
            100 * r["main_error"],
            label=f"Kurvenfehler der vollständigen Formel, Block {block}",
            digits=2,
            unit="%",
            page=51,
            source=uid,
            rule="L₂₅ auf dem Hauptprüfraster × 100.",
            evidence=PROOF,
            expected=("5,72", "6,06")[i],
        )
        exp = (-4, -5)[i]
        for side, bound, expected in zip(
            ("lower", "upper"),
            ref_bounds(json.loads(r["determinant_256"])),
            (("−3,07542", "−3,07541"), ("−4,96803", "−4,96802"))[i],
            strict=True,
        ):
            book.metric(
                f"tree_det_{block}_{side}",
                _outward(bound, exp, side == "lower"),
                label=f"Determinante Block {block}, "
                + ("unten" if side == "lower" else "oben"),
                unit="× 10⁻⁴" if exp == -4 else "× 10⁻⁵",
                page=53,
                source=uid,
                rule=RANK_RULE
                + " Mantisse nach außen auf fünf Dezimalstellen gerundet. Exakte Grenzen in determinant_256.",
                evidence=PROOF,
                expected=expected,
            )
    fig.supxlabel(
        "□  Konstante      t  Zeit in Sekunden      Dunkle Füllung  abweichender Knoten",
        fontsize=8,
    )
    book.figure(
        "pattern_examples",
        fig,
        rows,
        title="Strukturmuster von E4096 bei 250 Hz unter AR(1) mit σ = 0,05",
        source=SYNTH,
        number=6,
        page=51,
        rule="Nachträgliche Illustration ähnlicher Fehler bei unterschiedlichem Aufbau aus allen 30 E4096-Blöcken dieser Bedingung. Keine erneute Auswahl.",
    )


def _examples(book, matrix, trees, terms):
    """Verify the named additive and denominator examples directly on selected trees."""

    def example(noise, block, method):
        return next(
            r
            for r in matrix
            if (r["noise"], r["block"], r["hz"], r["level"], r["method"])
            == (noise, block, 250, "ref", method)
        )

    def report(key, r, value, label, unit, digits, expected, rule, page=56):
        book.metric(
            f"domain_{key}",
            value,
            label=label,
            page=page,
            unit=unit,
            digits=digits,
            source=r["use_id"],
            expected=expected,
            rule=rule,
            evidence=PROOF,
        )

    hole = example("ar1", 1, "O")
    pole = example("white", 8, "E64")
    term = example("ar1", 10, "E512")
    if (
        min((r for r in matrix if r["descriptor"]), key=lambda r: r["main_error"])
        != pole
    ):
        raise ValueError("Post hoc minimum example does not match the grid values")
    h, p, t = (_validated_tree(trees[r["use_id"]]) for r in (hole, pole, term))
    if (
        h.operator,
        h.children[1].operator,
        p.operator,
        p.children[0].operator,
        p.children[0].children[0].kind,
    ) != ("/", "/", "+", "/", "variable"):
        raise ValueError("Unexpected denominator in manuscript example")

    def zero(node):
        a, b = _affine(node)
        root = -b / a
        if not 0 < root < Fraction(1, 40):
            raise ValueError("Expected interior zero")
        return root

    hole_time = zero(h.children[1].children[1])
    pole_time = zero(p.children[0].children[1])
    if (
        hole["original_domain"] != "removable_holes"
        or p.children[1].operator != "/"
        or p.children[1].children[1].operator != "exp"
    ):
        raise ValueError("Domain example changed")
    rule = "Exakte rationale Nullstelle des linearen Nenners im unveränderten Baum. Lückenart gemäß Originalprüfung."
    report(
        "removable_s",
        hole,
        float(hole_time),
        "Hebbare Lücke im inneren Bruch",
        "s",
        8,
        "0,02098363",
        rule,
        55,
    )
    report(
        "removable_ms",
        hole,
        float(hole_time * 1000),
        "Hebbare Lücke im inneren Bruch",
        "ms",
        5,
        "20,98363",
        rule,
    )
    report(
        "pole_ms",
        pole,
        float(pole_time * 1000),
        "Nachträglich belegte einfache Polstelle",
        "ms",
        5,
        "12,69345",
        "Nullstelle des linearen Nenners, Zähler t dort positiv. Der Kosinus durch exp mit linearen Argumenten bleibt endlich.",
    )
    report(
        "pole_error",
        pole,
        100 * pole["main_error"],
        "Minimum des Kurvenfehlers",
        "%",
        2,
        "1,66",
        "Minimum von L₂₅ der verfügbaren Ausgaben an beiden Pegeln × 100.",
    )
    book.metric(
        "direct_term_count",
        sum(bool(r["direct_terms"]) for r in matrix),
        label="Formeln mit einem direkten gedämpften Kosinusterm",
        page=56,
        expected="28",
        source=SYNTH,
        rule=TERM_RULE,
        evidence="digital/direct_terms.csv",
    )
    direct = next(x for x in terms if x["use_id"] == term["use_id"])
    report(
        "term_hz",
        term,
        direct["frequency_hz"],
        "Frequenz des direkten Kosinusterms",
        "Hz",
        2,
        "249,30",
        TERM_RULE + " |d|/(2π).",
    )
    report(
        "term_ms",
        term,
        direct["tau_ms"],
        "Abklingzeit des direkten Kosinusterms",
        "ms",
        3,
        "5,882",
        TERM_RULE + " −1000/c.",
    )
    denominator = t.children[0].children[1].children[1].children[0].children[1]
    report(
        "term_hole",
        term,
        float(zero(denominator) * 1000),
        "Lücke im weiteren Summanden",
        "ms",
        5,
        "16,75295",
        rule,
    )
    report(
        "term_error",
        term,
        100 * term["main_error"],
        "Fehler der vollständigen Formel",
        "%",
        2,
        "8,32",
        "L₂₅ × 100.",
    )


def _pdf_rows(page, table):
    """Match headers and labels independently of the recomputed values."""
    rows = {}
    sequence = Counter()
    for line in page.splitlines():
        fields = line.split()
        if not fields or not fields[-1].rstrip("%").replace(",", "").isdigit():
            continue
        if table == "shared_patterns" and fields[0] in ("A", "B") and len(fields) == 8:
            letter, hz, noise, level, arm, block, left, right = fields
            sequence[letter] += 1
            label = f"{letter}.{sequence[letter]}"
            values = [
                hz.removesuffix("Hz"),
                noise,
                level,
                arm,
                block,
                left.rstrip("%"),
                right.rstrip("%"),
            ]
        elif (
            table == "family_origin"
            and len(fields) >= 7
            and all(v.isdigit() for v in fields[-5:])
        ):
            if fields[1] == "Hz":
                prefix, _, noise, level = fields[:-5]
                label = ".".join(
                    (
                        prefix,
                        noise,
                        {"Rref": "ref", "Rref/4": "ref/4", "26,089¹": "sigma05"}[level],
                    )
                )
            else:
                label = " ".join(fields[:-5])
            values = fields[-5:]
        elif table == "domain_origin" and len(fields) >= 4 and fields[-2].isdigit():
            labels = {
                "Durchgehend": DOMAIN["defined_everywhere"],
                "Ausschließlich": DOMAIN["removable_holes"],
                "Nicht": DOMAIN["nonremovable_singularities"],
                "Lücke": DOMAIN["gap_type_unknown"],
                "Offen,": DOMAIN["unresolved"],
                "Ohne": DOMAIN["not_assessed"],
                "Geplante": "Geplante Methodenpakete",
            }
            label = labels[fields[0]]
            values = fields[-2:]
        else:
            continue
        if label in rows:
            raise ValueError(f"Duplicate manuscript row {label}")
        rows[label] = values
    return rows


def _audit(book):
    if not book.pdf_pages:
        return
    for table, page in (
        ("shared_patterns", 50),
        ("family_origin", 52),
        ("domain_origin", 54),
    ):
        try:
            rows = _pdf_rows(book.pdf_pages[page], table)
            if set(rows) != {r["id"] for r in book.tables[table]}:
                raise ValueError("Unexpected manuscript row labels")
            for r in book.tables[table]:
                label = r["id"]
                for key, printed in zip(list(r)[1:], rows[label], strict=True):
                    book.cell(f"{table}.{label}.{key}", printed, page)
        except (KeyError, ValueError):
            book.issue(
                "cells_" + table,
                "PDF-Zeilen konnten nicht eindeutig gebunden werden.",
                page=page,
                need="Zellen und Zeilenbezeichnungen im PDF manuell prüfen.",
            )


def build(book, reports):
    rows, trees, terms = census(reports)
    book.data(
        "structure",
        rows,
        "Originalstatus über 25 ms und optional 50 ms, geordnete Syntax, nachträgliche Nachweise. "
        "MPFR-Schranken als rationale Zähler und Nenner in Hexadezimalschreibweise. H1 mit gespeicherten Rangbelegen und nachgerechneter Ergänzung, K-Fenster siehe window_proofs. "
        "training_error und main_error sind ungewichtete relative Fehler zum Reinsignal auf Mess- und Hauptprüfzeiten.",
    )
    book.data("direct_terms", terms, TERM_RULE)
    matrix = [x for x in rows if x["series"] == "matrix"]
    special = [x for x in rows if x["series"] == "main" and x["hz"] == 250]
    _patterns(book, rows)
    _duplicates(book, matrix, special, trees)
    _original_tables(book, matrix, special)
    _domains_plot(book, matrix)
    _trees_plot(book, special, trees)
    _examples(book, matrix, trees, terms)
    _audit(book)
