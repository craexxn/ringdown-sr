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
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check-inputs", action="store_true")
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
    from thesis_export import inputs, verify

    if args.compare:
        print(
            "Bytegleiche Dateien in beiden geprüften Teilausgaben",
            verify.compare(*args.compare),
        )
    elif args.verify or args.require_complete:
        n = len(verify.check(args.verify or args.require_complete))
        print(
            f"Technische Prüfung bestanden · {n} Dateien · Teilausgabe, Manuskriptabgleich offen"
        )
        if args.require_complete:
            return 2
    else:
        if not args.input:
            parser.error("--input fehlt")
        from thesis_export import pipeline

        if args.check_inputs:
            from thesis_export.pilot import PREFLIGHT, SHARED

            for k, (name, sha, *_) in inputs.INPUTS.items():
                print(k, inputs.check(args.input / name, sha), sha)
            for name, sha in {
                **inputs.FULL,
                **pipeline.methods.PILOT_ARCHIVES,
                **pipeline.hanford.OPTIONAL,
                **pipeline.preparation.ARCHIVES,
            }.items():
                p = args.input / name
                if p.exists():
                    inputs.check(p, sha)
                    label = "geprüft"
                elif name in (PREFLIGHT, SHARED):
                    label = "optional für Vorlauf 002, eine der beiden Dateien genügt"
                else:
                    label = "fehlt für Zusatznachweis"
                print(label, name, sha)
            return 0
        if not args.output:
            parser.error("--output fehlt")
        if args.repeat and (
            args.repeat.exists()
            or args.output.resolve().is_relative_to(args.repeat.resolve())
            or args.repeat.resolve().is_relative_to(args.output.resolve())
        ):
            parser.error("Zwei getrennte neue Verzeichnisse erforderlich")
        pipeline.run(args.input, args.manuscript, args.output)
        if args.repeat:
            pipeline.run(args.input, args.manuscript, args.repeat)
            print("Bytegleiche Dateien", verify.compare(args.output, args.repeat))
    return 0


if __name__ == "__main__":
    sys.exit(main())
