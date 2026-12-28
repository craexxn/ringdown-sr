"""Fail closed on incomplete inputs, broken links or differences in the export."""

import json
from collections import Counter

from .book import digest
from .inputs import INPUTS


def require(test, context):
    if not test:
        raise ValueError(f"Abgleich fehlgeschlagen · {context}")


def census(uses, structures):
    # External acceptance values only. These constants never enter a table.
    expected = {
        "main": (320, 316, 0),
        "matrix": (800, 791, 160),
        "window": (160, 157, 80),
        "h1": (56, 55, 0),
    }
    index = {r["use_id"]: r for r in uses}
    require(
        len(index) == len(uses) and {r["series"] for r in uses} == expected.keys(),
        "Verwendungskennungen",
    )
    for s, target in expected.items():
        g = [r for r in uses if r["series"] == s]
        require(
            (
                len(g),
                sum(r["status"] == "success" for r in g),
                sum(r["reused"] for r in g),
            )
            == target,
            s,
        )
    for r in uses:
        origin = index[r["package_id"]]
        require(
            not origin["reused"]
            and r["reused"] == (r != origin)
            and all(
                origin[k] == r[k]
                for k in (
                    "formula",
                    "L25",
                    "case_id",
                    "level",
                    "method",
                    "ms",
                    "sigma",
                    "status",
                    "package_sha256",
                    "tree_sha256",
                    "reason",
                    "worker_wall_seconds",
                )
            ),
            "Übernahme " + r["use_id"],
        )
    unique = [r for r in uses if not r["reused"]]
    require(
        (
            len(unique),
            sum(r["reason"] is not None for r in unique),
            sum(r["search_calls"] for r in unique),
        )
        == (1096, 13, 4384),
        "Bilanz",
    )
    matrix = [r for r in structures if r["series"] == "matrix" and r["descriptor"]]
    counts = Counter(r["descriptor"] for r in matrix)
    require(
        len(matrix) == 791
        and len(counts) == 789
        and Counter(counts.values()) == {1: 787, 2: 2},
        "Strukturvergleich",
    )
    special = [
        r
        for r in structures
        if r["series"] == "matrix"
        and r["hz"] == 200
        and r["noise"] == "ar1"
        and r["method"] == "E64"
        and r["level"] == "ref"
    ]
    require(
        len(special) == 30
        and len({r["descriptor"] for r in special if r["descriptor"]}) == 28,
        "28 Muster in 30 Blöcken",
    )
    require(
        {r["block"] for r in special if r["descriptor"] is None} == {16, 21},
        "E64 200 Hz",
    )
    return len(unique)


def manifest(root):
    result = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError("Keine externen Verweise im Ausgabeordner")
        name = path.relative_to(root).as_posix()
        if path.is_file() and name != "SHA256SUMS":
            result[name] = digest(path)
    return result


def seal(root):
    sums = manifest(root)
    (root / "SHA256SUMS").write_text(
        "".join(f"{h}  {k}\n" for k, h in sums.items()), encoding="utf-8"
    )


def linked_record(u, c, points, sums):
    """Check links against the original slot, even if a manifest is regenerated."""
    cid, ms = u["case_id"], u["ms"]
    if u["series"] in ("main", "matrix"):
        entry = points[u["points"]]
        stem = "__".join((cid, u["level"], entry["condition"]))
        expected = "digital/punkte/" + stem + ".csv.gz"
        graphic = "digital/fallgrafiken/" + stem + ".html"
        require(
            all(
                entry[k] == u[k]
                for k in (
                    "case_id",
                    "level",
                    "package_sha256",
                    "tree_sha256",
                    "formula",
                    "status",
                    "sigma",
                )
            ),
            "Paketbindung " + cid,
        )
    else:
        stem = f"digital/original/{u['series']}/{cid}/" + (
            f"{ms}ms" if u["series"] == "window" else "curve"
        )
        expected = stem + ".csv"
        graphic = stem + ".pdf"
        require(
            u["graphic"] == graphic and stem + ".formula.txt" in sums,
            "Originalgrafik " + cid,
        )
    require(
        c["graphic"] == graphic
        and graphic in sums
        and c["points"] == u["points"] == expected
        and expected in sums
        and all(
            c[k] == u[k]
            for k in ("use_id", "package_id", "formula", "tree_sha256", "reason")
        ),
        "Grafikbindung " + u["use_id"],
    )


def check(root):
    def read(name):
        return json.loads((root / name).read_text(encoding="utf-8"))

    require(not (root / "UNFERTIG").exists(), "Unfertiger Export")
    require(not (root / "SHA256SUMS").is_symlink(), "Prüfsummenliste")
    sums = manifest(root)
    require(
        (root / "SHA256SUMS").read_text(encoding="utf-8")
        == "".join(f"{h}  {k}\n" for k, h in sums.items()),
        "Dateibestand oder SHA-256",
    )
    status = read("pruefung/status.json")
    from . import ledger, reading

    if status.get("format") == ledger.FORMAT:
        reading.validate(root, status, sums)
    else:
        require(
            status.get("format") == "ringdown-sr-thesis-1"
            and reading.BUNDLE not in sums
            and status["state"] == "partial"
            and status["complete"] is False
            and status["issues"],
            "Prüfstatus",
        )
    inputs = read("digital/inputs.json")
    require(
        {
            r["series"]: (r["sha256"], r["results_sha256"])
            for r in inputs
            if r["series"] in INPUTS
        }
        == {k: v[1:3] for k, v in INPUTS.items()},
        "Inputbindungen",
    )
    uses = read("digital/uses.json")
    census(uses, read("digital/structure.json"))
    cases = read("digital/case_index.json")
    require([u["use_id"] for u in uses] == [c["use_id"] for c in cases], "Fallindex")
    points = {r["points"]: r for r in read("digital/point_index.json")}
    require(len(points) == 960, "Punktindex")
    for u, c in zip(uses, cases, strict=True):
        linked_record(u, c, points, sums)
    for r in read("digital/point_index.json"):
        require(r["csv_sha256"] == sums[r["points"]], "Punktdaten")
    for k in (
        "synthetic_pairs",
        "window_blocks",
        "h1_blocks",
        "metrics",
        "comparisons",
        "inputs",
    ):
        require(f"digital/{k}.csv" in sums and f"digital/{k}.json" in sums, k)
    return sums


def compare(left, right):
    require(
        left.resolve() != right.resolve(), "zwei getrennte Verzeichnisse erforderlich"
    )
    a, b = check(left), check(right)
    different = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
    require(not different, "abweichende Dateien " + str(different[:10]))
    return len(a)
