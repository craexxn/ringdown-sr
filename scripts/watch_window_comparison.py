"""Display window-comparison receipts without importing the runner or taking its lock."""

import argparse
import json
import math
import re
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from watch_main_study import (
    CASE_IDS,
    SIGNALS,
    STATE_LABELS,
    clean_text,
    read_json,
    seconds,
    worker_state,
)


def _attempts(slot, warnings):
    root = slot / "attempts"
    try:
        if not root.exists():
            return []
        if root.resolve() != root.absolute():
            raise ValueError("umgeleiteter Pfad")
        return sorted(
            item
            for item in root.iterdir()
            if re.fullmatch(r"attempt-[0-9]{6}", item.name)
            and not item.is_symlink()
            and item.is_dir()
        )
    except (OSError, RuntimeError, ValueError) as error:
        warnings.append(f"{clean_text(root)} ({clean_text(error)})")
        return []


def _counts(workers):
    measured = [w["seconds"] for w in workers if w["timing_kind"] == "gemessen"]
    return {
        "finished": sum(w["process_finished"] for w in workers),
        "errors": sum(w["recorded_failure"] for w in workers),
        "measured": len(measured),
        "worker_seconds": sum(measured),
    }


def snapshot(output, *, technical=False, now=None):
    """Keep earlier and interrupted attempts out of the planned-worker counter."""
    now = now or datetime.now(UTC)
    warnings, workers, discarded, details = [], [], [], []
    status = read_json(output / "status.json", warnings)
    cases = (
        [f"{signal}-technical-ar1" for signal in SIGNALS]
        if technical
        else [case for signal in SIGNALS for case in CASE_IDS[signal]]
    )
    if status and status.get("technical") is not technical:
        warnings.append("Falsche Datenrolle im Status.")
        status = {}
    for case in cases:
        slot = output / "slots" / case
        if technical:
            worker = worker_state(slot, "planned", now, warnings)
            workers.append(worker)
            if slot.exists():
                details.append((case, [worker]))
            continue
        attempts = _attempts(slot, warnings)
        for attempt in attempts:
            receipt = read_json(attempt / "end.json", warnings)
            outcome = receipt.get("outcome")
            package = attempt / "symbolic" / "known_covariance"
            state = read_json(package / "run_state.json", warnings)
            saved = state.get("members", ["planned"] * 4)
            if not isinstance(saved, list) or len(saved) != 4:
                warnings.append(f"{case} mit unvollständiger Mitgliedsliste")
                saved = ["?"] * 4
            entries = [
                worker_state(package / f"member-{i:02d}", name, now, warnings)
                for i, name in enumerate(saved, 1)
            ]
            if attempt != attempts[-1] or outcome in (
                "interrupted",
                "unclean_shutdown",
            ):
                discarded.extend(entries)
                warnings.append(f"{case} {attempt.name}  {clean_text(outcome)}")
                continue
            workers.extend(entries)
            if outcome == "blocked" or state.get("error"):
                reason = receipt.get("reason") or state.get("error")
                warnings.append(f"{case} abgebrochen  {clean_text(reason)}")
            if outcome != "completed" or _counts(entries)["errors"]:
                details.append((case, entries))
    return {
        "phase": clean_text(status.get("phase", "noch kein gespeicherter Stand")),
        "current": clean_text(status.get("current") or "–"),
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


def render(data):
    lines = [data["time"] + "   Synthetischer Fenstervergleich 25 und 50 ms"]
    for key, title in (("technical", "Technik"), ("science", "50 ms mit K")):
        record = data[key]
        counts = record["workers"]
        lines += [
            "",
            f"{title}   {record['phase']}   {record['current']}",
            (
                f"Worker beendet {counts['finished']}/{record['planned']}   "
                f"Fehler/Breitenfälle {counts['errors']}   "
                f"gemessene Workerzeit {counts['worker_seconds'] / 3600:.3f} h "
                f"({counts['measured']} Messungen)"
            ),
        ]
        if record["checked"] is not None:
            lines.append(
                f"Fälle geprüft {clean_text(record['checked'])}/{record['cases']}   "
                f"abgeschlossen {clean_text(record['completed'])}   "
                f"Ausfälle {clean_text(record['failed'])}"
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
        for case, entries in record["details"]:
            states = []
            for entry in entries:
                state = STATE_LABELS.get(entry["state"], entry["state"])
                if entry["phase"]:
                    state += f" ({entry['phase']})"
                if entry["seconds"] is not None:
                    state += f" {entry['seconds']:.1f} s {entry['timing_kind']}"
                if entry["error"]:
                    state += " " + entry["error"]
                states.append(state)
            lines.append("  " + case + "   " + " | ".join(states))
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
        "--output", type=Path, default=Path("results/window-manjaro-001")
    )
    parser.add_argument(
        "--technical-output",
        type=Path,
        default=Path("results/window-technical-manjaro-001"),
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
