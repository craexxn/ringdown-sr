"""Read-only, ordered syntax and interval evidence for selected expressions."""

import json
from fractions import Fraction

import verify_hanford_rank
import window_rank

from ringdown_sr import aliasing
from ringdown_sr import assessment_sources as sources
from ringdown_sr.main_study_assessment import topology_descriptor
from ringdown_sr.structure import _validated_tree
from ringdown_sr.structure_algebra import Algebra, Unresolved

from .packages import METHODS

LEVELS = {"reference": "ref", "higher_noise": "ref/4"}


def compact(row):
    return json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _slope(node):
    """Literal c*t, t*c or t/c only, with the original binary constants."""
    if node.operator not in ("*", "/"):
        return None
    a, b = node.children
    if a.kind == "constant" and b.kind == "variable" and node.operator == "*":
        return a.value
    if b.kind == "constant" and a.kind == "variable" and b.value:
        return b.value if node.operator == "*" else 1 / b.value
    return None


def _terms(node, path="root"):
    """Match only direct products at the top additive level."""
    if node.operator in ("+", "-"):
        for i, child in enumerate(node.children):
            yield from _terms(child, f"{path}/{i}")
    if node.operator != "*":
        return
    a, b = node.children
    if a.operator == "cos":
        a, b = b, a
    if a.operator == "exp" and b.operator == "cos":
        rate = _slope(a.children[0])
        omega = _slope(b.children[0])
        if rate and rate < 0 and omega:
            yield {
                "path": path,
                "coefficient_per_s": float(rate),
                "angular_per_s": float(omega),
                "tau_ms": float(-1000 / rate),
                "frequency_hz": aliasing.angular_frequency_fields(omega)["absolute"][
                    "value"
                ],
            }


def _hankel(tree, *, tail=False):
    """Re-evaluate the thesis five-point test at 256 bits, retaining exact bounds."""
    expr = window_rank._expression(_validated_tree(tree), Algebra(), [])
    u, v = window_rank.GRIDS["hankel"]
    ticks = [[x + y for y in v] for x in u]
    algebra = verify_hanford_rank.TailBounds() if tail else Algebra()
    values = {}
    for k in sorted({k for row in ticks for k in row}):
        t = Fraction(k, window_rank.DENOMINATOR)
        values[k] = algebra.interval(expr, 256, time=(t, t))
    return window_rank._determinant(*[[values[t] for t in row] for row in ticks])


def _h1_audit(row):
    """Apply the existing outer tail bound and the certified 128-box check."""
    tree = row["candidate"]["tree"]
    denominators = []
    expr = window_rank._expression(_validated_tree(tree), Algebra(), denominators)
    rank = row["rank"]
    if sources.sha256(sources.json_bytes(tree)) != rank["tree_sha256"]:
        raise ValueError(f"H1 rank binding failed for {row['case_id']}")
    out = {}
    for name, grid in verify_hanford_rank.independent.GRIDS.items():
        cert = rank["certificates"][name]
        if cert["status"] == "unresolved":
            if cert["reason"] != "interval_arithmetic_limit":
                raise ValueError("Unexpected H1 determinant limit")
            cert = verify_hanford_rank.supplement(expr, grid)
        if cert["status"] != "excluded":
            raise ValueError("Unresolved H1 rank")
        out[name] = compact(cert["determinant"])
    for period, proof in row["proofs"].items():
        status = proof["domain"]["status"]
        witness = rank["denominators"][period]
        if (
            witness["status"] == "proven_zero"
            or proof["original_family"].get("reason") == "original_domain_gap"
        ):
            status = "gap_proven"
        elif status == "unresolved":
            verify_hanford_rank.check_nonzero(
                denominators, Fraction(1, 40 if period == "common" else 20)
            )
            status = "defined_everywhere"
        out[period] = status
    return out


def _uses(reports):
    for series, records in (
        (
            "main",
            (
                row
                for section in reports["main"]["sections"].values()
                for row in section["assessments"]
            ),
        ),
        ("matrix", reports["matrix"]["records"]),
    ):
        for row in records:
            source = row["source_identity"]
            level = row.get("matrix_level")
            uid = ".".join(
                x for x in (series, source["case_id"], level, source["condition"]) if x
            )
            yield (
                uid,
                int(source["signal_id"].split("_")[1]),
                source["model"],
                source["block"],
                LEVELS.get(level, "sigma05"),
                METHODS[source["condition"]],
                25,
                row["original_candidate"],
                row["topology_descriptor"],
                {"common": row["supplemental"]},
                row["errors"],
                None,
            )
    for record in reports["window"]["records"]:
        for side in ("short", "long"):
            row = record[side]
            yield (
                f"window.{record['case_id']}.{side}",
                int(record["case_id"].split("_")[1]),
                record["noise"],
                int(record["case_id"].rsplit("-", 1)[1]),
                "ref",
                "K",
                25 if side == "short" else 50,
                row["candidate"],
                row["topology_descriptor"],
                row["proofs"],
                row["errors"],
                None,
            )
    for row in reports["h1"]["records"]:
        yield (
            f"h1.{row['case_id']}",
            int(row["frequency_hz"]),
            "H1",
            row["block"],
            "H1",
            row["arm"],
            25 if row["n"] == 103 else 50,
            row["candidate"],
            None,
            row["proofs"],
            row["errors"],
            row,
        )


def census(reports):
    """One row per use. Never infer reuse from equal trees or equal fingerprints."""
    rows, trees, terms = [], {}, []
    for (
        uid,
        hz,
        noise,
        block,
        level,
        arm,
        ms,
        candidate,
        stored,
        proofs,
        errors,
        h1,
    ) in _uses(reports):
        if uid in trees:
            raise ValueError(f"Duplicate structure key {uid}")
        tree = candidate["tree"] if candidate else None
        trees[uid] = tree
        descriptor = topology_descriptor(tree) if tree else None
        if h1 is None and descriptor != stored:
            raise ValueError(f"Ordered topology mismatch for {uid}")
        proof = proofs["common"]
        family = proof["original_family"]
        if (family["status"] == "not_assessed") != (tree is None):
            raise ValueError(f"Structure status inconsistent with selection for {uid}")
        direct = list(_terms(_validated_tree(tree))) if tree else []
        terms.extend({"use_id": uid, **term} for term in direct)
        rank = "not_assessed"
        determinant = None
        h1_evidence = {}
        tail = False
        if tree and h1 is not None:
            h1_evidence = _h1_audit(h1)
            rank = "excluded"
        elif tree and not uid.startswith("window."):
            try:
                try:
                    lo, hi = _hankel(tree)
                except Unresolved as exc:
                    if str(exc) != "interval_arithmetic_limit":
                        raise
                    tail = True
                    lo, hi = _hankel(tree, tail=True)
                rank = "excluded" if lo > 0 or hi < 0 else "unresolved"
                determinant = compact(window_rank._bounds(lo, hi))
            except Unresolved as exc:
                rank = f"unresolved: {exc}"
        elif tree:
            rank = "see_window_proofs"
        full = proofs.get("full", {})
        rows.append(
            {
                "use_id": uid,
                "series": uid.split(".")[0],
                "hz": hz,
                "noise": noise,
                "level": level,
                "method": arm,
                "search_ms": ms,
                "block": block,
                "tree_sha256": sources.sha256(sources.json_bytes(tree))
                if tree
                else None,
                "descriptor": compact(descriptor) if tree else None,
                "original_family": family["status"],
                "original_reason": family.get("reason"),
                "original_domain": proof["domain"]["status"],
                "original_family_full": full.get("original_family", {}).get("status"),
                "original_domain_full": full.get("domain", {}).get("status"),
                "posthoc_rank": rank,
                "determinant_256": determinant,
                "tail_outer_bound_256": tail if determinant else None,
                "h1_hankel_128": h1_evidence.get("hankel"),
                "h1_sum_grid_128": h1_evidence.get("sum_grid"),
                "h1_domain_25": h1_evidence.get("common"),
                "h1_domain_50": h1_evidence.get("full"),
                "direct_terms": len(direct) if tree else None,
                "physical": proof["physical_identification"]["status"],
                "training_error": errors["training"]["relative_l2"] if tree else None,
                "main_error": errors["main"]["relative_l2"] if tree else None,
            }
        )
    return rows, trees, terms
