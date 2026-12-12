"""Read the GWOSC product-specific H1 DATA and NO_CW masks for all of O3b.

Downloads two unpaginated GWOSC timelines and saves an auditable ZIP.
Optionally fetch further hardware and data quality flags if the intersection is positive.
Requires only Python 3.11+. No strain downloads, fitting, or catalog vetoes.
"""

import argparse
import json
import tempfile
import zipfile
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen

START, STOP = 1256655618, 1269363618
PRODUCT = "O3b_4KHZ_R1"
DATA, NO_CW = "H1_DATA", "H1_NO_CW_HW_INJ"
EXTRA = (
    "H1_NO_CBC_HW_INJ",
    "H1_NO_BURST_HW_INJ",
    "H1_NO_DETCHAR_HW_INJ",
    "H1_NO_STOCH_HW_INJ",
    "H1_CBC_CAT1",
    "H1_CBC_CAT2",
)


def source_url(flag):
    return f"https://gwosc.org/timeline/segments/json/{PRODUCT}/{flag}/{START}/{STOP - START}/"


def read_online(flag):
    url = source_url(flag)
    request = Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "ringdown-sr-hanford-availability/1",
        },
    )
    with urlopen(request, timeout=60) as response:
        if response.status != 200 or response.url.rstrip("/") != url.rstrip("/"):
            raise ValueError(f"{flag}: Unerwarteter HTTP-Status oder Endpunkt.")
        return response.read()


def unique_keys(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"Doppeltes JSON-Feld: {key}")
        result[key] = value
    return result


def read_mask(raw, flag):
    doc = json.loads(raw, object_pairs_hook=unique_keys)
    if not isinstance(doc, dict):
        raise TypeError(f"{flag}: Erwartet wurde ein Segmentdokument.")
    if doc.get("dataset") != PRODUCT or doc.get("id") != flag:
        raise ValueError(
            f"{flag}: Produkt oder Flag stimmt nicht mit der Anfrage überein."
        )
    if any(
        type(doc.get(key)) is not int or doc[key] != value
        for key, value in (("start", START), ("end", STOP))
    ):
        raise ValueError(
            f"{flag}: Die Antwort deckt den angeforderten Zeitraum nicht ab."
        )
    if any(key in doc for key in ("next", "previous", "num_pages", "results")):
        raise ValueError(
            f"{flag}: Unerwartete paginierte Antwort am produktspezifischen Endpunkt."
        )
    rows = doc.get("segments")
    if not isinstance(rows, list):
        raise TypeError(f"{flag}: Segmentliste fehlt.")
    for row in rows:
        if not (
            isinstance(row, list) and len(row) == 2 and all(type(x) is int for x in row)
        ):
            raise ValueError(f"{flag}: Ungültiges GPS-Intervall.")
        if not START <= row[0] < row[1] <= STOP:
            raise ValueError(
                f"{flag}: Leeres oder außerhalb des Zeitraums liegendes Intervall."
            )
    merged = []
    for left, right in sorted(rows):
        if merged and left <= merged[-1][1]:
            merged[-1][1] = max(right, merged[-1][1])
        else:
            merged.append([left, right])
    if flag == DATA and not merged:
        raise ValueError(
            "Leere DATA-Liste über die gesamte veröffentlichte H1-O3b-Messperiode. Quelle prüfen."
        )
    return merged


def intersect(a, b):
    common = []
    i = j = 0
    while i < len(a) and j < len(b):
        left = max(a[i][0], b[j][0])
        right = min(a[i][1], b[j][1])
        if left < right:
            common.append([left, right])
        if a[i][1] < b[j][1]:
            i += 1
        else:
            j += 1
    return common


def describe(intervals):
    lengths = [right - left for left, right in intervals]
    return {
        "segments": len(intervals),
        "total_seconds": sum(lengths),
        "longest_seconds": max(lengths, default=0),
    }


def analyze(raw, origin):
    masks = {flag: read_mask(raw[flag], flag) for flag in (DATA, NO_CW)}
    common = intersect(masks[DATA], masks[NO_CW])
    lengths = [right - left for left, right in common]
    return {
        "format": "ringdown-sr-hanford-h1-data-no-cw-1",
        "scope": "upper_bound_before_other_dq_injections_events_buffers_and_stationarity",
        "product": PRODUCT,
        "gps_half_open": [START, STOP],
        "inputs": {
            flag: {
                "requested_source": source_url(flag),
                "read_via": origin,
                "sha256": sha256(raw[flag]).hexdigest(),
                **describe(mask),
            }
            for flag, mask in masks.items()
        },
        "intersection": {**describe(common), "gps_half_open": common},
        "window_seconds_to_count_of_contiguous_segments_at_least_this_long": {
            str(length): sum(duration >= length for duration in lengths)
            for length in (0.025, 64, 512, 4096)
        },
        "no_cw_intervals_at_least_4096s": [
            {
                "gps_half_open": [a, b],
                "overlapping_data": intersect([[a, b]], masks[DATA]),
            }
            for a, b in masks[NO_CW]
            if b - a >= 4096
        ],
    }


def refine(raw, report, read_flag):
    common = report["intersection"]["gps_half_open"]
    if not common:
        return {"status": "skipped_empty_upper_bound"}
    verified = {}
    failures = {}
    remaining = common
    for flag in EXTRA:
        print(f"Prüfe {flag} ...", flush=True)
        try:
            content = read_flag(flag)
            segments = read_mask(content, flag)
        except (ValueError, TypeError, OSError) as exc:
            failures[flag] = str(exc)
            continue
        raw[flag] = content
        verified[flag] = {
            "requested_source": source_url(flag),
            "sha256": sha256(content).hexdigest(),
            **describe(segments),
        }
        remaining = intersect(remaining, segments)
    result = {
        "scope": "exploratory_all_hardware_masks_and_cbc_cat1_cat2_before_events_buffers_and_stationarity",
        "requested_flags": list(EXTRA),
        "verified": verified,
        "failed": failures,
    }
    if failures:
        result["status"] = "incomplete_no_refined_result"
    else:
        result["status"] = "complete"
        result["intersection"] = {**describe(remaining), "gps_half_open": remaining}
    return result


def save(output, raw, report):
    encoded = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode()
    # Hard-link the fully closed archive to a new filename; preserve all existing results.
    with tempfile.NamedTemporaryFile(dir=output.parent) as temp:
        with zipfile.ZipFile(
            temp.name, "w", compression=zipfile.ZIP_DEFLATED
        ) as archive:
            for flag, data in raw.items():
                archive.writestr(flag + ".json", data)
            archive.writestr("pruefbericht.json", encoded)
        with zipfile.ZipFile(temp.name) as archive:
            if (
                archive.testzip() is not None
                or archive.read("pruefbericht.json") != encoded
            ):
                raise ValueError("ZIP-Prüfung fehlgeschlagen.")
        output.hardlink_to(temp.name)


def main():
    parser = argparse.ArgumentParser(
        description="H1 O3b: gemeinsame Messzeit mit ausgeschalteten kontinuierlichen Hardware-Injektionen"
    )
    parser.add_argument(
        "--dateien",
        type=Path,
        nargs=2,
        metavar=("DATA_JSON", "NO_CW_JSON"),
        help="Die beiden heruntergeladenen Originaldokumente offline auswerten.",
    )
    parser.add_argument(
        "--alle-masken",
        action="store_true",
        help="Bei positiver erster Schnittmenge weitere Hardware-Masken und CBC_CAT1/2 prüfen; bei --dateien aus demselben Ordner.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Neuer ZIP-Dateiname, standardmäßig im aktuellen Ordner mit UTC-Zeitstempel.",
    )
    args = parser.parse_args()
    now = datetime.now(UTC)
    output = args.output or Path(f"hanford-segmentpruefung-{now:%Y%m%d-%H%M%SZ}.zip")
    try:
        if args.dateien:
            raw = {
                flag: path.read_bytes()
                for flag, path in zip((DATA, NO_CW), args.dateien)
            }
            origin = "supplied_local_file"
        else:
            raw = {}
            for flag in (DATA, NO_CW):
                print(f"Lade {flag} von GWOSC ...", flush=True)
                raw[flag] = read_online(flag)
            origin = "direct_https"
        report = analyze(raw, origin)
        if args.alle_masken:

            def read_extra(flag):
                if args.dateien:
                    return (args.dateien[0].parent / (flag + ".json")).read_bytes()
                return read_online(flag)

            report["further_flags"] = refine(raw, report, read_extra)
        report["processed_at_utc"] = now.isoformat()
        save(output, raw, report)
    except (OSError, ValueError, TypeError, zipfile.BadZipFile) as exc:
        parser.exit(1, f"Kein gültiger neuer Befund. {exc}\n")
    stats = report["intersection"]
    print(
        f"Gemeinsame Intervalle: {stats['segments']}, zusammen {stats['total_seconds']} s, längstes {stats['longest_seconds']} s."
    )
    print("Obergrenze vor weiteren wissenschaftlichen Auswahlkriterien.")
    extra = report.get("further_flags", {})
    if extra.get("status") == "complete":
        print(
            f"Nach sechs weiteren Masken: {extra['intersection']['segments']} Intervalle, längstes {extra['intersection']['longest_seconds']} s."
        )
    if extra.get("status") == "incomplete_no_refined_result":
        print(
            "Weitere Masken unvollständig; nur der erste Schnitt ist ausgewertet. Details im Paket."
        )
    print(f"Geprüftes Paket zum Hochladen: {output.resolve()}")


if __name__ == "__main__":
    main()
