"""Run or replay the preregistered synthetic 25/50 ms window comparison."""

import argparse
import json
import os
import tempfile
from contextlib import ExitStack
from functools import partial
from pathlib import Path

import window_archive
import window_assessment
import window_execution as work
import window_plots
import window_sources
from main_study_resume_budget import measured
from main_study_resume_cases import _digest, _fsync, sync_tree
from matrix_supplement_attempts import process_slot
from run_main_study_resume import _atomic, _locked, _mkdir_durable, _paths
from run_matrix_supplement import _bind

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources
from ringdown_sr import iteration_time as costs
from ringdown_sr import main_study as study

FORMAT = "ringdown-sr-window-comparison-1"
ACTIONS = ("technical", "verify-technical", "run", "verify")
HISTORY = (
    "source",
    "continuation",
    "original_controller",
    "matrix_controller",
    "matrix",
)


def _layout(root, *, technical, write):
    """Never start a new search under an orphaned publication or retry a probe."""
    names = set()
    for path in root.iterdir():
        if path.is_symlink():
            raise ValueError("Redirected window run artifact.")
        if path.name.startswith(".writing-") and path.is_file():
            continue
        if (
            path.name in ("registration.json", "status.json")
            and path.is_file()
            or path.name in ("slots", "final")
            and path.is_dir()
        ):
            names.add(path.name)
        else:
            raise ValueError("Unknown window run artifact: " + path.name)
    if names and "registration.json" not in names:
        raise ValueError("Unregistered window comparison.")
    if "final" in names:
        if len(names) != 4:
            raise ValueError("Incomplete published window run.")
        return False
    if not write:
        raise ValueError("Window run has no final publication.")
    if names and technical:
        raise ValueError(
            "Preserve incomplete technical evidence and use a new technical directory."
        )
    for suffix in (".zip", "-auswertung.tar.gz"):
        for extra in ("", ".sha256"):
            if os.path.lexists(root.with_name(root.name + suffix + extra)):
                raise ValueError(
                    "An existing window archive has no matching final publication."
                )
    return True


def _prefix(root, order, *, write):
    if write:
        _mkdir_durable(root)
    entries = list(root.iterdir())
    if (
        any(p.is_symlink() or not p.is_dir() for p in entries)
        or {p.name for p in entries} != set(order[: len(entries)])
        or (not write and len(entries) != len(order))
    ):
        raise ValueError("Window slots do not match the registered case prefix.")
    return len(entries)


def _check_case(case, manifest):
    expected = manifest["cases"][case["case_id"]]
    arrays = {k: sources.fingerprint(a) for k, a in case["arrays"].items()}
    sources._same(arrays, expected["arrays"], "Changed window arrays.")
    sources._same(case["seeds"], expected["seeds"], "Changed window seeds.")
    if (_digest(case["short"]) if case["short"] is not None else None) != expected[
        "short_sha256"
    ]:
        raise ValueError("Wrong historical window record.")


def _checkpoint(root, order, prefix, initial, *, write):
    """A later interruption must never roll back an already confirmed prefix."""
    path = root / "status.json"
    if not path.exists() and not prefix and write:
        return 0, initial
    status = sources.read_json(path.read_bytes())
    count = status.get("slots_checked")
    if (
        status.get("technical") is not False
        or status.get("planned") != len(order)
        or type(count) is not int
        or not 0 <= count <= prefix <= count + 1
        or (not write and count != len(order))
        or status.get("current") != (order[count] if count < len(order) else None)
    ):
        raise ValueError("Window slots contradict the last confirmed prefix.")
    return count, status["chain_sha256"]


def _collect(root, registration, cases, guard, operation, *, write):
    manifest = registration["inputs"]
    technical = manifest["technical"]
    order = manifest["case_order"]
    if (
        len(order) != (2 if technical else 80)
        or len(set(order)) != len(order)
        or order != [case["case_id"] for case in cases]
    ):
        raise ValueError("Incomplete or reordered window protocol.")
    software = registration["runtime"]["software"]
    environment = None if technical else registration["gate"]["numerical_environment"]
    slots = root / "slots"
    prefix = _prefix(slots, order, write=write)
    records, ledger, snapshots = [], {}, {}
    previous = _digest(registration)
    floor, chain = (
        (0, previous)
        if technical
        else _checkpoint(root, order, prefix, previous, write=write)
    )

    def progress(phase, current=None):
        # Do not replace a higher checkpoint while replaying earlier slots.
        if not technical and len(records) == floor and previous != chain:
            raise ValueError("Window attempt chain differs from the last checkpoint.")
        if write and len(records) >= floor:
            _atomic(
                root,
                "status.json",
                {
                    "phase": phase,
                    "current": current,
                    "slots_checked": len(records),
                    "planned": len(order),
                    "technical": technical,
                    **({} if technical else {"chain_sha256": previous}),
                    "completed": sum(
                        r["package"]["status"] == "success" for r in records
                    ),
                    "failed": sum(r["package"]["status"] == "failed" for r in records),
                    "elapsed_seconds": operation.elapsed,
                },
            )

    for index, case in enumerate(cases):
        cid = case["case_id"]
        directory = slots / cid
        guard.check()
        _check_case(case, manifest)
        progress("Technik" if technical else "Paketprüfung und Suche", cid)
        if technical:
            result = work.probe(directory, case, software, run=write, clock=guard.clock)
            if environment is None:
                environment = result["numerical_environment"]
            sources._same(
                result["numerical_environment"],
                environment,
                "Technical probes differ in environment.",
            )
        else:
            if write and index >= floor and directory.exists():
                # The attempt verifier checks the rest of the interrupted evidence.
                for log in directory.glob(
                    "attempts/attempt-*/symbolic/known_covariance/member-*/worker.log"
                ):
                    if log.resolve() != log or not log.is_file():
                        raise ValueError("Redirected or invalid worker log.")
                    work._check_extension(log.parent)
            evaluate = partial(
                work.package,
                case=case,
                software=software,
                environment=environment,
                clock=guard.clock,
            )
            binding = _digest([previous, cid, manifest["cases"][cid]])
            result, attempts = process_slot(
                directory,
                binding,
                "known_covariance",
                evaluate,
                write=write and index >= floor,
                clock=guard.clock,
            )
            previous = _digest([binding, attempts])
            ledger[cid] = attempts
        snapshots[cid] = _digest(study._tree_hashes(directory))
        candidate = result.pop("candidate")
        record = window_assessment.assess(case, candidate, reason=result["reason"])
        records.append({**record, "package": result})
        print(
            f"Geprüft {index + 1}/{len(order)}  {cid}  {result['status']}", flush=True
        )

    def unchanged():
        _prefix(slots, order, write=False)
        for cid in order:
            if _digest(study._tree_hashes(slots / cid)) != snapshots[cid]:
                raise ValueError("Worker evidence changed after replay: " + cid)

    guard.callbacks.append(unchanged)
    guard.check()
    packages = [record["package"] for record in records]
    totals = costs.cost_totals(packages)
    if write:
        operation.cpu_complete = all(
            totals[k] is not None for k in ("cpu_user_seconds", "cpu_system_seconds")
        )
    progress("Pakete geprüft")
    return {
        "format": FORMAT + "-results",
        "status": "completed",
        "technical": technical,
        "registration_sha256": _digest(registration),
        "numerical_environment": environment,
        "search_calls": sum(p["search_calls"] for p in packages),
        "successful_packages": sum(p["status"] == "success" for p in packages),
        "records": records,
        "attempts": ledger,
        "slot_sha256": snapshots,
        "new_package_costs": totals,
        "historical_package_costs": None
        if technical
        else costs.cost_totals([r["short"] for r in records]),
        "summary": None if technical else window_assessment.summarize(records),
    }


def _publish(root, cases, report, guard, *, write):
    """Commit a complete result tree atomically or regenerate every byte in memory."""
    final = root / "final"
    with ExitStack() as stack:
        target = final
        if write:
            stage = stack.enter_context(
                tempfile.TemporaryDirectory(dir=root.parent, prefix=".window-final-")
            )
            target = Path(stage)
        expected = {}

        def emit(name, raw):
            path = target / name
            if (
                not path.is_relative_to(target)
                or path.resolve() != path
                or name in expected
            ):
                raise ValueError("Unsafe or duplicate plot path.")
            expected[name] = sources.sha256(raw)
            if write:
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as stream:
                    stream.write(raw)

        emit("results.json", sources.json_bytes(report))
        for case, record in zip(cases, report["records"], strict=True):
            guard.clock.check()
            files = window_plots.plot_files(case, record)
            if not files:
                raise ValueError("Missing window plots.")
            for name, raw in files.items():
                emit(f"plots/{case['case_id']}/{name}", raw)
        if not report["technical"]:
            for name, raw in window_plots.summary_files(report["records"]).items():
                emit("plots/" + name, raw)
        emit("checksums.json", sources.json_bytes(expected))
        if study._tree_hashes(target) != expected:
            raise ValueError("Final report, plots or plot data differ from replay.")
        guard.check()
        if write:
            sync_tree(target)
            target.rename(final)
            _fsync(root)
    return expected


def _session(output, guard, runtime, operation, *, write, gate=None, history=None):
    technical = gate is None
    create = _layout(output, technical=technical, write=write)
    with measured("window_inputs_and_original_replay"):
        manifest, cases = window_sources.prepare(technical=technical, **(history or {}))
    if manifest["technical"] is not technical:
        raise ValueError("Window run type differs from its inputs.")
    registration = {
        "format": FORMAT,
        "runtime": runtime,
        "gate": gate,
        "inputs": manifest,
    }
    path = output / "registration.json"
    _bind(path, registration, write=create)
    guard.callbacks.append(lambda: _bind(path, registration, write=False))
    report = _collect(output, registration, cases, guard, operation, write=create)
    final = _publish(output, cases, report, guard, write=create)
    if create:
        # Worker evidence must be durable before its archives are published.
        sync_tree(output)
    archives = window_archive.archive(output, write=write)
    guard.check()
    if study._tree_hashes(output / "final") != final:
        raise ValueError("Final window report changed during archiving.")
    result = {
        "technical": technical,
        "search_calls": report["search_calls"],
        "numerical_environment": report["numerical_environment"],
        "successful_packages": report["successful_packages"],
        "results_sha256": final["results.json"],
        "archives": archives,
        "new_package_costs": report["new_package_costs"],
    }
    print(json.dumps(result, sort_keys=True, allow_nan=False), flush=True)
    return result


def execute(action, output, *, technical_output=None, **history):
    if action not in ACTIONS:
        raise ValueError("Unknown window operation.")
    output = Path(output).absolute()
    technical = action in ("technical", "verify-technical")
    write = action in ("technical", "run")
    history = {
        key: Path(value).absolute()
        for key, value in history.items()
        if value is not None
    }
    if (
        set(history) != (set() if technical else set(HISTORY))
        or (technical_output is None) != technical
    ):
        raise ValueError(
            "Only scientific runs require technical evidence and all historical paths."
        )
    if (
        output.resolve() != output
        or work.ROOT.is_relative_to(output)
        or (
            output.is_relative_to(work.ROOT)
            and not output.is_relative_to(work.ROOT / "results")
        )
    ):
        raise ValueError("Use a separate results directory without redirected paths.")
    with ExitStack() as stack:
        if not technical:
            technical_output, _ = _paths(technical_output, output)
            stack.enter_context(_locked(technical_output, exclusive=False))
            for key, directory in history.items():
                _paths(directory, output)
                _paths(directory, technical_output)
                if key in ("source", "continuation", "matrix"):
                    stack.enter_context(_locked(directory, exclusive=False))
        if write:
            _mkdir_durable(output)
        stack.enter_context(_locked(output, exclusive=write))
        study._install_handlers(stack)
        with measured("window_" + action) as operation:
            seconds = 4 * study.VERIFY_SECONDS + (
                80 * study.search.PACKAGE_SECONDS if action == "run" else 0
            )
            guard = publication.Consumption(work.WindowClock(seconds))
            runtime = work.freeze(guard)
            gate = None
            if not technical:
                gate = _session(
                    technical_output, guard, runtime, operation, write=False
                )
                if gate["search_calls"] != 2 or gate["successful_packages"] != 2:
                    raise ValueError("Both technical K probes are required.")
            return _session(
                output,
                guard,
                runtime,
                operation,
                write=write,
                gate=gate,
                history=history,
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=ACTIONS)
    parser.add_argument("--output", type=Path, required=True)
    for name in (*HISTORY, "technical_output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path)
    execute(**vars(parser.parse_args()))


if __name__ == "__main__":
    main()
