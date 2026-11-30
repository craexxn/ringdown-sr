"""Measure continuation operations and enforce independent cumulative section limits."""

import json
import math
import time
from contextlib import contextmanager

from ringdown_sr import main_study as study

FORMAT = "ringdown-sr-main-study-continuation-cost-1"
CPU_SCOPE = "self_plus_reaped_children"


class Measurement:
    def __init__(self, scope):
        self.scope = scope
        self.started = time.monotonic()
        self.usage = study._usage()
        self.cpu_complete = True

    @property
    def elapsed(self):
        return time.monotonic() - self.started

    def record(self, complete=True, *, cpu_complete=None):
        after = study._usage()
        return {
            "format": FORMAT,
            "scope": self.scope,
            "status": "completed" if complete else "aborted",
            "wall_seconds": self.elapsed,
            "cpu_user_seconds": sum(
                a.ru_utime - b.ru_utime for a, b in zip(after, self.usage, strict=True)
            ),
            "cpu_system_seconds": sum(
                a.ru_stime - b.ru_stime for a, b in zip(after, self.usage, strict=True)
            ),
            "cpu_scope": CPU_SCOPE,
            "cpu_measurement_complete": (complete and self.cpu_complete)
            if cpu_complete is None
            else cpu_complete,
        }


@contextmanager
def measured(scope):
    """Emit costs to stdout even after cancellation; read-only replay needs no files."""
    operation = Measurement(scope)
    completed = False
    try:
        yield operation
        completed = True
    finally:
        print(
            json.dumps(operation.record(complete=completed), sort_keys=True), flush=True
        )


def _seconds(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def check_timing(record):
    if (
        not isinstance(record, dict)
        or set(record)
        != {
            "format",
            "scope",
            "status",
            "wall_seconds",
            "cpu_user_seconds",
            "cpu_system_seconds",
            "cpu_scope",
            "cpu_measurement_complete",
        }
        or record["format"] != FORMAT
        or record["scope"] != "case_attempt"
        or record["status"] not in ("aborted", "completed")
        or record["cpu_scope"] != CPU_SCOPE
        or type(record["cpu_measurement_complete"]) is not bool
        or (record["status"] == "aborted" and record["cpu_measurement_complete"])
        or any(
            not _seconds(record[key])
            for key in (
                "wall_seconds",
                "cpu_user_seconds",
                "cpu_system_seconds",
            )
        )
    ):
        raise ValueError("Invalid continuation attempt resource measurement.")


def check_reservation(value):
    if not _seconds(value) or not (
        study.CASE_SECONDS <= value <= study.CASE_SECONDS + study.VERIFY_SECONDS
    ):
        raise ValueError("Invalid continuation attempt budget reservation.")


class SectionBudgets:
    """Rebuild the expense of each signal in registered attempt order from disk."""

    def __init__(self, original_section):
        original = original_section["wall_seconds"]
        if not _seconds(original):
            raise ValueError("Invalid original section wall duration.")
        self.sections = {
            signal: {
                "original_section_wall_seconds": original
                if signal == study.SIGNALS[0]
                else 0,
                "measured_attempt_wall_seconds": 0.0,
                "unmeasured_attempt_reserved_seconds": 0.0,
            }
            for signal in study.SIGNALS
        }

    def _available(self, signal):
        # Keep the whole original closeout allowance available through the last case.
        return (
            study.SECTION_SECONDS
            - study.VERIFY_SECONDS
            - sum(self.sections[signal].values())
        )

    def reserve(self, signal):
        available = self._available(signal)
        if available < study.CASE_SECONDS:
            raise TimeoutError(
                f"Insufficient section budget for a complete case in {signal}."
            )
        return min(available, study.CASE_SECONDS + study.VERIFY_SECONDS)

    def debit(self, signal, entry):
        reserved = entry["reserved_wall_seconds"]
        check_reservation(reserved)
        if self.reserve(signal) != reserved:
            raise ValueError(
                "Saved reservation differs from the cumulative section budget."
            )
        timing = entry["controller_timing"]
        native = entry["case_call"]
        if timing is None:
            # An abandoned reservation has no trusted ending instant. Charge the
            # full bound, even when a native case call survived the missing seal.
            field = "unmeasured_attempt_reserved_seconds"
            debit = reserved
        else:
            check_timing(timing)
            field = "measured_attempt_wall_seconds"
            debit = timing["wall_seconds"]
        if native is not None and native["wall_seconds"] > debit + 1e-6:
            raise ValueError(
                "Continuation attempt duration is below its enclosed case call."
            )
        if debit > reserved:
            raise TimeoutError(
                f"Attempt exceeded its reserved section budget in {signal}."
            )
        self.sections[signal][field] += debit

    def report(self):
        return {
            signal: {
                **amounts,
                "section_limit_seconds": study.SECTION_SECONDS,
                "section_closeout_reserved_seconds": study.VERIFY_SECONDS,
                "remaining_attempt_budget_seconds": self._available(signal),
            }
            for signal, amounts in self.sections.items()
        }
