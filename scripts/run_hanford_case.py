"""Run or replay the paired Hanford case study after checking the technical evidence."""

import argparse
import json
import tempfile
from contextlib import ExitStack
from functools import partial
from pathlib import Path

import hanford_assessment
import hanford_execution as work
import hanford_inputs
import hanford_plots
import window_archive
from main_study_resume_budget import measured
from main_study_resume_cases import _digest, _fsync, sync_tree
from matrix_supplement_attempts import process_slot
from run_main_study_resume import _atomic, _locked, _mkdir_durable, _paths
from run_matrix_supplement import _bind
from run_window_comparison import _checkpoint, _layout, _prefix
from window_execution import WindowClock, _check_extension

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources
from ringdown_sr import iteration_time as costs
from ringdown_sr import main_study as study

FORMAT = "ringdown-sr-hanford-case-001-run"
ACTIONS = ("technical", "verify-technical", "run", "verify")


def _check_case(case, manifest):
    expected = manifest["cases"][case["case_id"]]
    sources._same(
        hanford_inputs.fingerprint(case), expected, "H1 data or registration changed."
    )


def _collect(root, registration, cases, guard, operation, *, write):
    manifest = registration["inputs"]
    technical = manifest["technical"]
    order = manifest["case_order"]
    if (
        len(order) != (8 if technical else 56)
        or len(set(order)) != len(order)
        or order != [case["case_id"] for case in cases]
    ):
        raise ValueError("Incomplete or reordered H1 protocol.")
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
            raise ValueError("H1 attempt chain differs from the last checkpoint.")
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
                    "attempts/attempt-*/symbolic/*/member-*/worker.log"
                ):
                    if log.resolve() != log or not log.is_file():
                        raise ValueError("Redirected or invalid worker log.")
                    _check_extension(log.parent)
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
                case["arm"].lower(),
                evaluate,
                write=write and index >= floor,
                clock=guard.clock,
            )
            previous = _digest([binding, attempts])
            ledger[cid] = attempts
        _check_case(case, manifest)
        snapshots[cid] = _digest(study._tree_hashes(directory))
        candidate = result.pop("candidate")
        record = hanford_assessment.assess(case, candidate, reason=result["reason"])
        if record["case_id"] != cid:
            raise ValueError("H1 assessment does not match package.")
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
    if sum(p["search_calls"] for p in packages) != (8 if technical else 224):
        raise ValueError("Missing or additional H1 search calls.")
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
        "summary": None if technical else hanford_assessment.summarize(records),
    }


def _publish(root, cases, report, guard, *, write):
    """Commit a complete result tree atomically or regenerate every byte in memory."""
    final = root / "final"
    with ExitStack() as stack:
        target = final
        if write:
            stage = stack.enter_context(
                tempfile.TemporaryDirectory(dir=root.parent, prefix=".hanford-final-")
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
            files = hanford_plots.plot_files(case, record)
            if not files:
                raise ValueError("Missing H1 plots.")
            for name, raw in files.items():
                emit(f"plots/{case['case_id']}/{name}", raw)
        if not report["technical"]:
            for name, raw in hanford_plots.summary_files(report["records"]).items():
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


def _session(output, guard, runtime, operation, *, write, archives_in, gate=None):
    technical = gate is None
    create = _layout(output, technical=technical, write=write)
    with measured("hanford_inputs_and_original_replay"):
        manifest, cases = hanford_inputs.prepare(technical=technical, **archives_in)
    guard.check()
    if manifest["technical"] is not technical:
        raise ValueError("H1 run type differs from its inputs.")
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
    with measured("hanford_report_and_plots"):
        final = _publish(output, cases, report, guard, write=create)
    if create:
        # Worker evidence must be durable before its archives are published.
        sync_tree(output)
    with measured("hanford_archives"):
        archives = window_archive.archive(output, write=write)
    guard.check()
    if study._tree_hashes(output / "final") != final:
        raise ValueError("Final H1 report changed during archiving.")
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


def _science_gate(output, guard, runtime, operation, archives_in):
    """Rebuild the development report and both archives before accessing trial data."""
    gate = _session(
        output, guard, runtime, operation, write=False, archives_in=archives_in
    )
    if (
        gate["technical"] is not True
        or gate["search_calls"] != 8
        or gate["successful_packages"] != 8
        or not gate["numerical_environment"]
    ):
        raise ValueError("All eight H1 technical probes are required.")
    return gate


def execute(
    action,
    output,
    *,
    measurements,
    development,
    technical_output=None,
    execution_commit=None,
):
    """The scientific path requires an explicit revision and a distinct local gate."""
    if action not in ACTIONS:
        raise ValueError("Unknown H1 operation.")
    output = Path(output).absolute()
    technical = action in ("technical", "verify-technical")
    write = action in ("technical", "run")
    if (technical_output is None) != technical or (
        execution_commit is None
    ) != technical:
        raise ValueError(
            "Only scientific operations require a gate and an execution commit."
        )
    if (
        output.resolve() != output
        or work.ROOT.is_relative_to(output)
        or (
            output.is_relative_to(work.ROOT)
            and not output.is_relative_to(work.ROOT / "results")
        )
    ):
        raise ValueError(
            "Use a separate H1 results directory without redirected paths."
        )
    if not technical:
        technical_output, _ = _paths(technical_output, output)
    archives_in = {
        "measurements": Path(measurements).absolute(),
        "development": Path(development).absolute(),
    }
    with ExitStack() as stack:
        study._install_handlers(stack)
        with measured("hanford_" + action) as operation:
            seconds = 4 * study.VERIFY_SECONDS + (
                56 * study.search.PACKAGE_SECONDS if action == "run" else 0
            )
            guard = publication.Consumption(WindowClock(seconds))
            runtime = work.freeze(guard, execution_commit)
            for path in archives_in.values():
                if (
                    path.resolve() != path
                    or path.is_relative_to(output)
                    or (not technical and path.is_relative_to(technical_output))
                ):
                    raise ValueError(
                        "Original H1 archives must be separate, regular files."
                    )
                guard.add_archive(path, sources.bounded_read(path))
            gate = None
            if not technical:
                stack.enter_context(_locked(technical_output, exclusive=False))
                gate = _science_gate(
                    technical_output, guard, runtime, operation, archives_in
                )
            if write:
                _mkdir_durable(output)
            stack.enter_context(_locked(output, exclusive=write))
            return _session(
                output,
                guard,
                runtime,
                operation,
                write=write,
                archives_in=archives_in,
                gate=gate,
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=ACTIONS)
    for name in ("output", "measurements", "development"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--technical-output", type=Path)
    parser.add_argument("--execution-commit")
    execute(**vars(parser.parse_args()))


if __name__ == "__main__":
    main()
