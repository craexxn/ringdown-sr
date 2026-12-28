"""Build the thesis evidence outside the original studies, without scientific searches."""

import argparse
import os
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(
        description="Wissenschaftliche Ergebnisse lesend zusammenführen."
    )
    parser.add_argument(
        "--input",
        type=Path,
        help="Verzeichnis mit den Auswertungstransfers und ergänzenden Belegen",
    )
    parser.add_argument("--manuscript", type=Path, help="PDF-Export aus Word")
    parser.add_argument("--output", type=Path, help="Neuer Ausgabeordner")
    parser.add_argument(
        "--repeat",
        type=Path,
        help="Zweiter neuer Ausgabeordner mit anschließendem Vergleich",
    )
    parser.add_argument(
        "--docx",
        type=Path,
        help="Aktuelle Word-Datei, optional mit --manuscript für die Seitenansicht",
    )
    parser.add_argument(
        "--bindings", type=Path, help="Lokale fassungsgebundene Zuordnungen"
    )
    parser.add_argument("--reviews", type=Path, help="Lokale Prüfvermerke")
    parser.add_argument("--previous", type=Path, help="Frühere verifizierte Ausgabe")
    parser.add_argument("--key", help="Fachliche Kennung oder Fundstelle zu --inspect")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check-inputs", action="store_true")
    mode.add_argument(
        "--inventory", type=Path, help="Nur Manuskriptinventar in neuem Verzeichnis"
    )
    mode.add_argument(
        "--inspect",
        type=Path,
        help="Einzelnachrechnung aus einer verifizierten Ausgabe",
    )
    mode.add_argument("--verify", type=Path)
    mode.add_argument("--compare", type=Path, nargs=2)
    mode.add_argument("--require-complete", type=Path)
    args = parser.parse_args()
    # Must precede even transitive NumPy imports. See docs/window_pairing_001.md.
    os.environ.update(
        OPENBLAS_CORETYPE="Haswell",
        OPENBLAS_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        NUMEXPR_NUM_THREADS="1",
        MPLBACKEND="Agg",
    )
    os.environ.pop("NPY_DISABLE_CPU_FEATURES", None)
    from thesis_export import inputs, reading, verify

    if bool(args.inspect) != bool(args.key):
        parser.error("--inspect und --key gemeinsam angeben")
    if args.inventory:
        reading.inventory_only(
            args.inventory, args.docx, args.manuscript, args.previous
        )
        return 0
    if args.inspect:
        return reading.inspect(args.inspect, args.key)
    if args.compare:
        print(
            "Bytegleiche Dateien in beiden geprüften Ausgaben",
            verify.compare(*args.compare),
        )
    elif args.verify or args.require_complete:
        root = args.verify or args.require_complete
        n = len(verify.check(root))
        status = reading.load(root / "pruefung/status.json")
        print(f"Technische Prüfung bestanden · {n} Dateien · {status['state']}")
        if "coverage" in status:
            print(
                status["revision"],
                "· Zuordnung",
                status["match"],
                "· Archivkopie",
                status["archive_copies"],
            )
            print(
                "Belege",
                status["sources_available"],
                "/",
                status["sources_total"],
                "· Abschnitte mit offener Sichtprüfung",
                status["visual_open"],
                "/",
                status["sections"],
            )
            for name, count in status["coverage"].items():
                print(
                    name,
                    count["closed"],
                    "/",
                    count["total"],
                    "abgeschlossen ·",
                    count["assigned"],
                    "verknüpft ·",
                    count["different"],
                    "abweichend",
                )
            print(
                status["checks"],
                "Einzelvergleiche",
                status["comparisons"],
                status["depth"],
            )
        if args.require_complete and not status["complete"]:
            return 2
    else:
        if not args.input:
            parser.error("--input fehlt")
        from thesis_export import pipeline

        if args.check_inputs:
            ok = inputs.preflight(
                args.input,
                {
                    **inputs.FULL,
                    **pipeline.methods.PILOT_ARCHIVES,
                    **pipeline.hanford.OPTIONAL,
                    **pipeline.preparation.ARCHIVES,
                },
            )
            return 0 if ok else 1
        if not args.output:
            parser.error("--output fehlt")
        if args.repeat and (
            args.repeat.exists()
            or args.output.resolve().is_relative_to(args.repeat.resolve())
            or args.repeat.resolve().is_relative_to(args.output.resolve())
        ):
            parser.error("Zwei getrennte neue Verzeichnisse erforderlich")
        options = {
            "docx": args.docx,
            "bindings": args.bindings,
            "reviews": args.reviews,
            "previous": args.previous,
        }
        for path in (args.output, args.repeat):
            if (
                path
                and args.previous
                and path.resolve().is_relative_to(args.previous.resolve())
            ):
                parser.error("Frühere Ausgabe unverändert lassen")
        pipeline.run(args.input, args.manuscript, args.output, **options)
        if args.repeat:
            pipeline.run(args.input, args.manuscript, args.repeat, **options)
            print("Bytegleiche Dateien", verify.compare(args.output, args.repeat))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError) as error:
        print("Technischer Fehler ·", error, file=sys.stderr)
        sys.exit(1)
