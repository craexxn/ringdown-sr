"""Direct checks of the physical quantities used in the H1 figure captions."""

import csv
import math
from fractions import Fraction

from .ledger import stamp


def constants(tree):
    if tree["kind"] == "constant":
        yield float.fromhex(tree["value_hex"])
    for child in tree.get("children", []):
        yield from constants(child)


def replay(recipe):
    rows, op = recipe["rows"], recipe["operation"]
    if len(rows) != recipe["planned"] or stamp(rows) != recipe["rows_sha256"]:
        raise ValueError("Plotoperanden geändert")
    r = rows[0]
    if op in ("min_E64", "max_E64"):
        return (min if op.startswith("min") else max)(x["prediction"] for x in rows)
    if op.startswith("rmse_"):
        column = "prediction" if op == "rmse_O" else "reference"
        return math.sqrt(
            math.fsum((x[column] - x["observed"]) ** 2 for x in rows) / len(rows)
        )
    if op == "L50":
        return math.sqrt(
            math.fsum((x["prediction"] - x["truth"]) ** 2 for x in rows)
            / math.fsum(x["truth"] ** 2 for x in rows)
        )
    if op in ("left_ms", "right_ms"):
        t = math.pi / (2 * r["omega"])
        times = [x["time_s"] for x in rows]
        return 1000 * (
            max(v for v in times if v < t)
            if op == "left_ms"
            else min(v for v in times if v > t)
        )
    if op in ("amplitude", "GLS", "amplitude_ratio"):
        if (
            r["t0"] != 0
            or r["initial_truth"] != r["A"]
            or r["initial_ref"] != r["estimate"]
        ):
            raise ValueError("Amplituden am Zeitursprung stimmen nicht überein")
        if op == "amplitude":
            return r["initial_truth"]
        if op == "GLS":
            return r["initial_ref"]
        return r["initial_ref"] / r["initial_truth"]
    if op == "delta":
        return r["L25"] - r["ref"]
    c = r["constants"]
    if r["block"] == 6:
        if op.startswith("c"):
            return c[int(op[1:])]
        pole = math.pi / (2 * c[3])
        gap = float(Fraction(c[5]) / Fraction(c[4]))
        return {
            "pole_ms": pole * 1000,
            "removable_ms": gap * 1000,
            "distance_us": 1e6 * (gap - pole),
            "distance_s": gap - pole,
        }[op]
    a, k, b, w, rate = c
    if op.startswith(("B", "envelope")):
        t = r["time_s"]
        if op.startswith("B"):
            return (a + math.exp(b * math.cos(k * t))) * math.exp(rate * t)
        return r["A"] * math.exp(-t / r["decay_time_s"])
    return {
        "omega": abs(w),
        "frequency": abs(w) / (math.pi * 2),
        "tau_ms": -1000 / rate,
        "c0": a,
        "c1": b,
        "c2": abs(k),
        "c3": rate,
    }[op]


def add(book, reports, recipes):
    slots = {r["case_id"]: r for r in reports["h1"]["records"]}
    for key, m in book.metrics.items():
        name, _, op = key.partition(".")
        if name not in ("h1_gap", "h1_example_200", "h1_example_250"):
            continue
        hz = 250 if name.endswith("250") else 200
        block = 6 if name == "h1_gap" else 2
        arm = (
            "O"
            if block == 6 or op in ("amplitude_ratio", "rmse_O", "rmse_OLS")
            else "E64"
        )
        cid = f"h1-{block:02d}-f{hz}-n205-{arm}"
        r = slots[cid]
        src = f"digital/original/h1/{cid}/curve.csv"
        identity = {
            "use_id": "h1." + cid,
            "package_id": "h1." + cid,
            "block": block,
            "source": src,
        }
        c = list(constants(r["candidate"]["tree"]))
        if op in (
            "L50",
            "left_ms",
            "right_ms",
            "rmse_O",
            "rmse_OLS",
            "min_E64",
            "max_E64",
        ):
            grids = (
                {"main", "extra"}
                if block == 6
                else {"training"}
                if op.startswith("rmse")
                else {"main"}
            )
            with (book.root / src).open() as f:
                rows = [
                    dict(
                        **identity,
                        grid=x["grid"],
                        index=int(x["index_zero_based"]),
                        omega=c[3] if block == 6 else None,
                        **{
                            k: float(x[k]) if x[k] else None
                            for k in (
                                "time_s",
                                "prediction",
                                "observed",
                                "truth",
                                "reference",
                            )
                        },
                    )
                    for x in csv.DictReader(f)
                    if x["grid"] in grids
                ]
            if len(rows) != (
                2048 if block == 6 else 205 if "training" in grids else 1024
            ):
                raise ValueError("Prüfraster fehlt")
        else:
            rows = [
                dict(
                    **identity,
                    constants=c,
                    A=r["amplitude"],
                    estimate=r["reference_amplitude"],
                    decay_time_s=r["decay_time_s"],
                    L25=r["errors"]["main"]["relative_l2"],
                    ref=r["reference_relative_l2"],
                    time_s=float(op.removeprefix("B").removeprefix("envelope")) / 1000
                    if op.startswith(("B", "envelope"))
                    else None,
                )
            ]
        at_origin = op in ("amplitude", "GLS", "amplitude_ratio")
        if at_origin:
            with (book.root / src).open() as stream:
                (origin,) = (
                    x
                    for x in csv.DictReader(stream)
                    if x["grid"] == "training" and int(x["index_zero_based"]) == 0
                )
            rows[0].update(
                t0=float(origin["time_s"]),
                initial_truth=float(origin["truth"]),
                initial_ref=float(origin["reference"]),
            )
        recipe = {
            "engine": "figure",
            "series": "h1",
            "operation": op,
            "planned": len(rows),
            "rows_sha256": stamp(rows),
            "rows": rows,
            "result": m["value"],
            "rule": m["rule"],
            "level": "Amplituden mit dem ersten archivierten Rasterwert abgeglichen"
            if at_origin
            else "Aus Originalkonstanten, Einzelwerten oder Rasterpunkten nachgerechnet",
            "check": "Bei Phase null ist der Modellwert bei t=0 gleich der Amplitude. Gegenprobe an truth und reference der ersten Messzeit. Keine erneute Parameterschätzung."
            if at_origin
            else "Alle Gitterpunkte der angegebenen Teilmenge bzw. Konstanten in Baumreihenfolge aus dem einzelnen ausgewählten Fall.",
            "function": "thesis_export.figure_checks.replay",
        }
        if replay(recipe) != m["value"]:
            raise ValueError("Abweichende Abbildungsdaten " + key)
        recipes[key] = recipe
