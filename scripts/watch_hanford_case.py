"""Read H1 progress receipts without loading detector data, taking locks or fitting."""

import argparse
import json
import math
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from watch_main_study import STATE_LABELS, clean_text, read_json, seconds, worker_state
from watch_window_comparison import _attempts, _counts


def _cases(technical):
    # Derive paths from the fixed design. Never follow a path supplied in a receipt.
    return {
        f"h1-{b:02d}-f{f}-n{n}-{arm}": (arm.lower(), f"{b} · {f} Hz · {ms} ms · {arm}")
        for b in ([0] if technical else range(1, 8))
        for f in (200, 250)
        for n, ms in ((103, 25), (205, 50))
        for arm in ("O", "E64")
    }


def _worker(directory, state, now, warnings):
    try:
        return worker_state(directory, state, now, warnings)
    except (TypeError, OverflowError, RecursionError):
        warnings.append("Ungültige Workerangaben in " + clean_text(directory))
        return {
            "state": "?",
            "phase": None,
            "seconds": None,
            "timing_kind": "—",
            "error": None,
            "process_finished": False,
            "recorded_failure": False,
        }


def _status(output, technical, cases, warnings):
    data = read_json(output / "status.json", warnings)
    if not data:
        return {}
    checked, completed, failed = (
        data.get(k) for k in ("slots_checked", "completed", "failed")
    )
    if (
        data.get("technical") is not technical
        or data.get("planned") != len(cases)
        or not all(
            type(v) is int and 0 <= v <= len(cases)
            for v in (checked, completed, failed)
        )
        or checked != completed + failed
        or data.get("current") not in (*cases, None)
    ):
        warnings.append("Unplausible Paketzahlen, Kennung oder Datenrolle im Status.")
        return {}
    return data


def snapshot(output, *, technical=False, now=None):
    """Count only the latest non-interrupted attempt toward the planned starts."""
    now = now or datetime.now(UTC)
    cases = _cases(technical)
    warnings, workers, discarded, details = [], [], [], []
    status = _status(output, technical, cases, warnings)
    for cid, (arm, label) in cases.items():
        slot = output / "slots" / cid
        if technical:
            worker = _worker(
                slot,
                "gestartet" if (slot / "metadata.json").is_file() else "vorbereitet",
                now,
                warnings,
            )
            workers.append(worker)
            if slot.exists() and worker["state"] != "completed":
                details.append((label, [worker]))
            continue
        attempts = _attempts(slot, warnings)
        for attempt in attempts:
            receipt = read_json(attempt / "end.json", warnings)
            outcome = receipt.get("outcome")
            package = attempt / "symbolic" / arm
            state = read_json(package / "run_state.json", warnings)
            saved = state.get("members", ["planned"] * 4)
            if not isinstance(saved, list) or len(saved) != 4:
                warnings.append(f"{cid} mit unvollständiger Mitgliedsliste")
                saved = ["?"] * 4
            entries = [
                _worker(package / f"member-{i:02d}", name, now, warnings)
                for i, name in enumerate(saved, 1)
            ]
            if attempt != attempts[-1] or outcome in (
                "interrupted",
                "unclean_shutdown",
            ):
                discarded.extend(entries)
                warnings.append(f"{cid} {attempt.name}  {clean_text(outcome)}")
                continue
            workers.extend(entries)
            if outcome == "blocked" or state.get("error"):
                reason = receipt.get("reason") or state.get("error")
                warnings.append(f"{cid} abgebrochen  {clean_text(reason)}")
            if outcome != "completed" or _counts(entries)["errors"]:
                details.append((label, entries))
    return {
        "phase": clean_text(status.get("phase", "noch kein gespeicherter Stand")),
        "current": status.get("current"),
        "cases": len(cases),
        "checked": status.get("slots_checked"),
        "completed": status.get("completed"),
        "failed": status.get("failed"),
        "elapsed": seconds(status.get("elapsed_seconds")),
        "planned": len(cases) * (1 if technical else 4),
        "workers": _counts(workers),
        "discarded": _counts(discarded),
        "details": details,
        "warnings": warnings,
    }


def _worker_label(worker):
    label = STATE_LABELS.get(worker["state"], worker["state"])
    if worker["phase"]:
        label += f" ({worker['phase']})"
    if worker["seconds"] is not None:
        label += f" {worker['seconds']:.1f} s {worker['timing_kind']}"
    if worker["error"]:
        label += " " + worker["error"]
    return label


def render(data):
    lines = [data["time"] + "   Hanford O3b   25 und 50 ms   O und E64"]
    for key, title in (("technical", "Technik"), ("science", "Fallstudie")):
        record = data[key]
        counts = record["workers"]
        phase = record["phase"] if record["phase"] != title else "Entwicklungsdaten"
        lines += [
            "",
            f"{title}   {phase}   {record['current'] or '–'}",
            (
                f"Worker beendet {counts['finished']}/{record['planned']}   "
                f"Fehler/Breitenfälle {counts['errors']}   "
                f"gemessene Workerzeit {counts['worker_seconds'] / 3600:.3f} h "
                f"({counts['measured']} Messungen)"
            ),
        ]
        if record["checked"] is not None:
            lines.append(
                f"Pakete geprüft {record['checked']}/{record['cases']}   "
                f"erfolgreich {record['completed']}   Ausfälle {record['failed']}"
            )
            if key == "science":
                lines.append(
                    f"Zeitpunkte vollständig geprüft {record['checked'] // 8}/7"
                )
        if record["elapsed"] is not None:
            lines.append(
                f"Aufruf bis zum letzten Status {record['elapsed'] / 3600:.3f} h"
            )
        old = record["discarded"]
        if old["finished"] or old["errors"]:
            lines.append(
                f"Frühere Versuche separat   {old['finished']} beendet   "
                f"{old['errors']} Fehler   {old['worker_seconds'] / 3600:.3f} h gemessen"
            )
        for label, entries in record["details"]:
            lines.append(
                f"  Block {label}   " + " | ".join(map(_worker_label, entries))
            )
        lines.extend("Hinweis   " + message for message in record["warnings"])
    lines += [
        "",
        "Nur gespeicherte Stände. Nach Abbruch können sie veraltet sein.",
        "* Seit UTC-Start geschätzt. Aufruf- und Workerzeit nicht addieren.",
        "Abschluss laut Verifikationsprotokoll. Strg+C beendet die Anzeige.",
    ]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, default=Path("results/hanford-case-manjaro-001")
    )
    parser.add_argument(
        "--technical-output",
        type=Path,
        default=Path("results/hanford-case-technical-manjaro-001"),
    )
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--interval", type=float, default=10.0)
    args = parser.parse_args(argv)
    if not math.isfinite(args.interval) or not 0 < args.interval <= 60:
        parser.error("--interval must be greater than zero and at most 60 seconds")
    try:
        while True:
            now = datetime.now(UTC)
            data = {
                "time": now.astimezone().isoformat(timespec="seconds"),
                "technical": snapshot(args.technical_output, technical=True, now=now),
                "science": snapshot(args.output, now=now),
            }
            if sys.stdout.isatty() and not args.once and not args.json:
                print("\033[2J\033[H", end="")
            print(
                json.dumps(data, ensure_ascii=False) if args.json else render(data),
                flush=True,
            )
            if args.once:
                return 0
            time.sleep(args.interval)
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
