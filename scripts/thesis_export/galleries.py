"""Link the immutable gallery members in optional full archives, without extraction."""

import hashlib
from zipfile import ZipFile

import matrix_supplement_report as matrix
from main_study_resume_output import ARCHIVE as MAIN_ARCHIVE
from matrix_supplement_archive import ARCHIVE as MATRIX_ARCHIVE

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study_plots as main

from .inputs import FULL, INPUTS


def _records(reports, series):
    if series == "main":
        for section in reports["main"]["sections"].values():
            yield from section["assessments"]
    else:
        yield from reports["matrix"]["records"]


def _checked_member(archive, name, expected):
    with archive.open(name) as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Gallery member checksum mismatch: {name}")


def _mapping(archive, series, root, record, manifest, uses):
    source = record["source_identity"]
    cid, condition = source["case_id"], source["condition"]
    candidate = record["original_candidate"]
    if series == "main":
        uid = f"main.{cid}.{condition}"
        stem = f"{cid}-{condition}"
        sources.safe_name(stem)
        formula = (
            candidate["display_equation"]
            if candidate
            else "Keine Originalformel verfügbar: "
            + str(record.get("reason") or record["primary"]["reason"])
        )
    else:
        level = record["matrix_level"]
        uid = f"matrix.{cid}.{level}.{condition}"
        stem = matrix._stem(cid, level, condition)
        formula = matrix._equation(record)
    use = uses.pop(uid)
    base = root + stem
    metadata = sources.read_json(archive.read(base + ".json"))
    if series == "main":
        if metadata["format"] != main.FORMAT or metadata["technical"]:
            raise ValueError(f"Unexpected main gallery type for {uid}")
        identity = {k: metadata["identity"][k] for k in source}
        points = metadata["points_csv_sha256"]
        images = manifest
    else:
        if (
            metadata["format"] != matrix.FORMAT + "-slot"
            or metadata["level"] != level
            or metadata["origin"] != record["matrix_origin"]
            or metadata["original_assessment_sha256"]
            != sources.sha256(sources.json_bytes(record))
        ):
            raise ValueError(f"Changed matrix assessment for {uid}")
        identity = metadata["source_identity"]
        points = metadata["points_sha256"]
        images = metadata["images_sha256"]
    sources._same(source, identity, "Gallery identity mismatch: " + uid)
    sources._same(
        candidate, metadata["candidate"], "Gallery candidate mismatch: " + uid
    )
    if (
        use["package_sha256"] != source["package_sha256"]
        or archive.read(base + ".formula.txt") != formula.encode()
        or metadata["status"] != use["status"]
    ):
        raise ValueError(f"Unexpected gallery selection for {uid}")
    _checked_member(archive, base + ".csv", points)
    for ext in (".svg", ".png"):
        _checked_member(archive, base + ext, images[stem + ext])
    return {
        "package_id": use["package_id"],
        "use_id": uid,
        "status": use["status"],
        "index": root + "index.html",
        "svg": base + ".svg",
        "png": base + ".png",
        "points": base + ".csv",
        "metadata": base + ".json",
        "formula": base + ".formula.txt",
        "points_sha256": points,
        "svg_sha256": images[stem + ".svg"],
        "png_sha256": images[stem + ".png"],
    }


def build(book, reports):
    """Prefer the original gallery for a reused package, keep both per-use bindings."""
    rows = []
    lookup = {}
    for series, name, base in (
        ("main", MAIN_ARCHIVE, "continuation/final/"),
        ("matrix", MATRIX_ARCHIVE, "final/"),
    ):
        path = book.full_archives.get(name)
        if path is None:
            book.issue(
                "gallery_" + series,
                "Optionale Originalgalerie fehlt. Die Nachrechnung der Kennzahlen bleibt möglich.",
                need=name,
                blocking=False,
            )
            continue
        uses = {u["use_id"]: u for u in book.datasets["uses"] if u["series"] == series}
        with path.open("rb") as stream:
            # Hash this very handle before reading the ZIP directory or any member.
            if hashlib.file_digest(stream, "sha256").hexdigest() != FULL[name]:
                raise ValueError("Gallery SHA-256 mismatch: " + name)
            stream.seek(0)
            with ZipFile(stream) as archive:
                if len(archive.namelist()) != len(set(archive.namelist())):
                    raise ValueError("Duplicate members in " + name)
                _checked_member(archive, base + "results.json", INPUTS[series][2])
                root = base + "plots/"
                if archive.getinfo(root + "index.html").file_size == 0:
                    raise ValueError("Missing gallery index: " + name)
                manifest = (
                    sources.read_json(archive.read(root + publication.MANIFEST))
                    if series == "main"
                    else None
                )
                for record in _records(reports, series):
                    row = _mapping(archive, series, root, record, manifest, uses)
                    rows.append({"archive": name, **row})
                    lookup.setdefault(row["package_id"], name + "!" + row["svg"])
                if uses:
                    raise ValueError("Incomplete gallery: " + name)
    if rows:
        book.data(
            "galleries",
            rows,
            "Unveränderte Originalgalerien. Alle Pfade sind relativ zum jeweiligen ZIP-Inhalt. "
            "Übernahmen erscheinen mit derselben package_id in beiden Galerien. Zeit in s, Signale dimensionslos. "
            "SHA-256 von Archiv, Abschlussbericht, Punktdaten und Bildern geprüft. Kein erneutes Rendering.",
        )
    return lookup
