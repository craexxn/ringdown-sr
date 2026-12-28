"""Read the four attested transfers; never extract user-controlled filenames."""

import io
import tarfile
from hashlib import sha256

import check_hanford_transfer as h1
import check_window_pairing as pairing
import check_window_transfer as win

from ringdown_sr import assessment_sources as sources

from .book import digest

MANUSCRIPT = "a3aaa79d46b4ee9d8b89038d7bdec0fc53196dba6d24686edd88b50349f374ac"
# Source: docs/results_index.md. These bindings are independent of any local sidecars.
INPUTS = {
    "main": (
        "lauf-002-auswertung.tar.gz",
        pairing.MAIN,
        "187e059574367afb55de206c8c2ffdccd82537943710ec465cf334bcc6032c2e",
        "b13a8eef308959bffcca4cf4ffa5cc11feebf781",
        "a1c67fc2806e2401aabf0b9a39a5eeb2a120bc0a",
    ),
    "matrix": (
        "matrix-auswertung.tar.gz",
        pairing.MATRIX,
        "a4693ae14ef9ebb92d7867c2d66a570b3955e765d7b89785678cab53331920b1",
        "b13a8eef308959bffcca4cf4ffa5cc11feebf781",
        "1ef9622f0ba245ec1618233785b2c0d3929365ea",
    ),
    "window": (
        win.RUN + "-auswertung.tar.gz",
        "d325b20139914e64c5815f18dd149f8dc7a4854dcdd69f66fe017ce370142896",
        "009c98c8984105e5810544b38ed8d26b8c85ef5d8228071b1f9d4ec151456f41",
        win.COMMIT,
        win.COMMIT,
    ),
    "h1": (
        h1.RUN + "-auswertung.tar.gz",
        "211856b46c3b11d5b6218e7a9fdb1ba806361ddae6298495b8e125710f66f222",
        "4bbdf69f04e121df9f5013e043725579b7f3a79da7d7be87241e55362a351238",
        h1.COMMIT,
        h1.COMMIT,
    ),
}
FORMATS = {
    "main": "ringdown-sr-main-study-continuation-results-1",
    "matrix": "ringdown-sr-matrix-supplement-1-results",
    "window": "ringdown-sr-window-comparison-1-results",
    "h1": "ringdown-sr-hanford-case-001-run-results",
}
FULL = {
    "continuation.zip": "a56234cc474862fdb3a4373696eb9e6712fb6375f3e789145c2648ae31b6272a",
    "main-study-manjaro-002-shared.tar.gz": "c314e22dabe0258c6885eb497465d50cf0aa120844742244252c19af6dd633fc",
    "matrix-supplement.zip": "a9c6ded71e0375912bccf3d8d2497ff5f37b6410b5937f03a2bbf2f0a0c0994e",
    "window-manjaro-001.zip": "ee4a93d4569fbf809287c34a1050bd12606500cdede27c82591b75219145bced",
    "hanford-case-manjaro-001.zip": "6000145eadc3a78537d9250ff9611f12ec6a2e9f68f20782df84dca4d7435f19",
}


def check(path, expected):
    if not path.is_file():
        raise ValueError(f"Datei fehlt · {path.name} · SHA-256 erwartet {expected}")
    if digest(path) != expected:
        raise ValueError(
            f"Beschädigt oder falsch zugeordnet · {path.name} · SHA-256 erwartet {expected}"
        )
    return path


def checked_paths(root):
    return {k: check(root / name, sha) for k, (name, sha, *_) in INPUTS.items()}


def load(root, book, pilots):
    paths = checked_paths(root)
    proof = []
    original, matrix, plan, bindings = pairing.read_transfers(
        paths["main"], paths["matrix"]
    )
    reports = {"main": original, "matrix": matrix, "plan": plan, "bindings": bindings}
    for k, path in paths.items():
        name, checksum, result_hash, commit, controller = INPUTS[k]
        with tarfile.open(path, "r:gz") as t:
            [item] = [
                i for i in t if i.name.endswith("final/results.json") and i.isfile()
            ]
            raw = t.extractfile(item).read()
            if sha256(raw).hexdigest() != result_hash:
                raise ValueError("Wrong result digest " + k)
        if k in ("window", "h1"):
            module = win if k == "window" else h1
            header = sources.read_json(raw)
            receipt = {
                field: header[field]
                for field in (
                    "numerical_environment",
                    "new_package_costs",
                    "successful_packages",
                    "search_calls",
                    "technical",
                )
            }
            receipt.update(
                results_sha256=result_hash,
                archives={
                    "transfer": {
                        "name": name,
                        "sha256": checksum,
                        "bytes": path.stat().st_size,
                    }
                },
            )
            registration, report, files = win.read_transfer(
                root, module.RUN, receipt, technical_name=module.TECH
            )
            if commit.encode() not in sources.json_bytes(registration):
                raise ValueError("Missing execution commit " + k)
            reports[k] = report
            reports[k + "_files"] = files
        elif k == "matrix":
            with tarfile.open(path, "r:gz") as t:
                for i in t:
                    if i.name.endswith(".log"):
                        reports[
                            "matrix_" + ("verify" if "-verify-" in i.name else "run")
                        ] = t.extractfile(i).read()
        else:
            with tarfile.open(path, "r:gz") as t:
                reports["main_verify"] = t.extractfile("verify.log").read()
        if reports[k]["format"] != FORMATS[k] or reports[k]["status"] != "completed":
            raise ValueError("Unexpected report format " + k)
        proof.append(
            {
                "series": k,
                "filename": name,
                "sha256": checksum,
                "bytes": path.stat().st_size,
                "member": item.name,
                "results_sha256": result_hash,
                "format": FORMATS[k],
                "execution": commit,
                "controller": controller,
            }
        )
    for name, checksum in {**FULL, **pilots}.items():
        p = root / name
        if p.exists():
            check(p, checksum)
            if name in pilots:
                book.pilot_archives[name] = p
            if name in FULL:
                book.full_archives[name] = p
            if name.endswith(".log") and "-run-" in name:
                reports["window_run" if name.startswith("window-") else "h1_run"] = (
                    p.read_bytes()
                )
        proof.append(
            {
                "series": "optional",
                "filename": name,
                "sha256": checksum,
                "bytes": p.stat().st_size if p.exists() else None,
                "member": "",
                "results_sha256": "",
                "format": "SHA-256 geprüft" if p.exists() else "nicht vorgelegt",
                "execution": "",
                "controller": "",
            }
        )
    book.data(
        "inputs",
        proof,
        "Quellen, SHA-256-Sollwerte, Versionen und Prüfstatus. Optionale Archive ohne Bytezahl liegen nicht vor.",
    )
    return reports


def export_plots(book, reports, series, cid, stem, item):
    base = f"final/plots/{cid}/{stem}"
    files = reports[series + "_files"]
    folder = book.root / "digital" / "original" / series / cid
    folder.mkdir(parents=True, exist_ok=True)
    name = folder / stem
    candidate = item["candidate"]
    expected = (
        candidate["display_equation"]
        if candidate
        else f"Keine Originalformel verfügbar ({item['reason']})."
    ).encode()
    if files[base + ".formula.txt"] != expected:
        raise ValueError("Wrong formula for " + base)
    check_plot(files[base + ".csv"], candidate, cid)
    for ext in (".pdf", ".formula.txt", ".csv"):
        (folder / (stem + ext)).write_bytes(files[base + ext])
    return name.relative_to(book.root).as_posix()


def check_plot(data, candidate, cid):
    import csv

    rows = list(csv.DictReader(io.StringIO(data.decode())))
    if not rows or any(row.get("case_id", cid) != cid for row in rows):
        raise ValueError("Wrong plot case ID")
    training = [r for r in rows if r["grid"] == "training"]
    if candidate is not None:
        if [float(r["prediction"]) for r in training] != candidate["prediction"]:
            raise ValueError("Native plot predictions differ")
    elif any(r["prediction"] for r in rows):
        raise ValueError("Spurious predictions for unavailable selection")
    if (
        len(training) not in (103, 205)
        or sum(r["grid"] == "main" for r in rows) != 1024
    ):
        raise ValueError("Incomplete plot grid")


def preflight(root, optional):
    """Report all expected paths, including missing and misfiled inputs together."""
    from .pilot import PREFLIGHT, SHARED

    required = {name: (sha, key) for key, (name, sha, *_) in INPUTS.items()}
    files = {**required, **{name: (sha, "optional") for name, sha in optional.items()}}
    passed = True
    for name, (expected, series) in files.items():
        path = root / name
        try:
            actual = digest(path) if path.is_file() else None
        except OSError as exc:
            print("Nicht lesbar", name, exc)
            passed = False
            continue
        if actual and actual != expected:
            state = "Beschädigt oder falsch zugeordnet"
            passed = False
        elif actual:
            state = "geprüft"
        elif series != "optional":
            state = "Pflichtdatei fehlt"
            passed = False
        elif name in (PREFLIGHT, SHARED):
            state = "optional für Vorlauf 002, eine der beiden Dateien genügt"
        else:
            state = "fehlt für Zusatznachweis"
        print(state, series, name, expected)
        if actual != expected:
            if actual:
                print("Ist", actual)
            print(
                "Manjaro · lokale Forschungsablage gemäß docs/results_index.md ·",
                {
                    "main": "Hauptserie, Übernahmen, Kosten und Referenzen",
                    "matrix": "gemeinsame Pegel, Kovarianz, Paarvergleiche und Muster",
                    "window": "Fenster, Raster und mathematische Nachweise",
                    "h1": "Fallstudie, Originalkurven, Referenzen und Rangnachweise",
                }.get(series, name.split(".")[0]),
            )
            print(f'cd "$eingaben" && echo "{expected}  {name}" | sha256sum --check -')
    return passed
