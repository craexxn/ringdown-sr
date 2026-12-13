# Synthetischer Fenstervergleich auf Manjaro

Phase 7. Der [festgelegte Vergleich](synthetic_window_comparison.md)
verwendet 80 bestehende 25-ms-Blöcke und je vier neue K-Suchen über
50 ms. Die beiden technischen Worker mit je zehn Iterationen zählen separat. Die zwei
fehlenden 25-ms-Ausgaben bei 250 Hz unter AR(1) bleiben in der Bilanz.
Auch für diese Blöcke sind alle neuen Suchen vorgesehen.
[Paarungsprüfung](window_pairing_001.md) · [Ergebnisindex](results_index.md)

## Einmalige Einrichtung nach der vollständigen CI und dem Merge

Den zur Ausführung freigegebenen **vollständigen Commit** als
`WINDOW_COMMIT` exportieren. Die folgenden Blöcke setzen die lokalen
Pfade aus der [Ergänzung](main_study_matrix_run.md) voraus. Für einen
anderen gemeinsamen Basisordner vor allen Befehlen `RINGDOWN_PROJECTS`
als absoluten Pfad setzen. Benötigt werden die drei unveränderten
Checkouts, die bisherige Umgebung von Lauf 002 und die vollständigen
Lauforiginale einschließlich der Archive. Der neue Checkout erhält
seine eigene Python- und Julia-Projektumgebung.

| Checkout im Basisordner | Unveränderter Commit |
| --- | --- |
| `ringdown-main-study-run-002` | `b13a8eef308959bffcca4cf4ffa5cc11feebf781` |
| `ringdown-main-study-fortsetzung` | `a1c67fc2806e2401aabf0b9a39a5eeb2a120bc0a` |
| `ringdown-main-study-matrix` | `1ef9622f0ba245ec1618233785b2c0d3929365ea` |

Im Verzeichnis `ringdown-main-study-run-002/results/` liegen
`main-study-manjaro-002`, `main-study-manjaro-002-fortsetzung` und
`main-study-matrix-manjaro-001`. Die neuen Ausgaben bleiben getrennt.
Den folgenden Block einmal ausführen. Er endet nach der Umgebungsprüfung.

```bash
bash <<'SETUP'
set -euo pipefail
: "${WINDOW_COMMIT:?Bitte zuvor den freigegebenen Commit exportieren}"
[[ $WINDOW_COMMIT =~ ^[0-9a-f]{40}$ ]]
basis=${RINGDOWN_PROJECTS:-"$HOME/Projects"}
quelle="$basis/ringdown-main-study-run-002"
ziel="$basis/ringdown-window-comparison"
git -C "$quelle" fetch --no-tags origin refs/heads/main
git -C "$quelle" merge-base --is-ancestor "$WINDOW_COMMIT" FETCH_HEAD
git -C "$quelle" worktree add --detach "$ziel" "$WINDOW_COMMIT"
cd "$ziel"
test "$(git rev-parse HEAD)" = "$WINDOW_COMMIT"
printf '%s  %s\n' 60239cf64e3e35e670fcfc9b6c33159758e4daf24cc81c39390b06d336ddd341 \
  docs/synthetic_window_comparison.md | sha256sum --check -
unset VIRTUAL_ENV PYTHONHOME PYTHONPATH UV_PROJECT UV_PROJECT_ENVIRONMENT
unset NPY_DISABLE_CPU_FEATURES NPY_ENABLE_CPU_FEATURES
export OPENBLAS_CORETYPE=Haswell MPLBACKEND=Agg
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export JULIA_NUM_THREADS=1,0 PYTHON_JULIACALL_THREADS=1,0 JULIA_NUM_GC_THREADS=1
uv sync --locked --dev --python 3.12.14
uv run --locked --no-sync --python 3.12.14 python scripts/run_python.py scripts/check_environment.py
git status --short --branch
mkdir -p results
printf '%s\n' "$WINDOW_COMMIT" > results/window.commit
df -h .
timedatectl status
SETUP
```

Die Umgebung bleibt für Start, Fortsetzung und Verifikation unverändert.
Auf synchronisierte Systemzeit, genügend freien Platz, Netzstrom und
einen offenen Deckel achten. Das erste Terminal offen halten. Fehler der
Umgebungsprüfung vor dem Start klären.

## Durchgehender Aufruf im ersten Terminal

```bash
cd "${RINGDOWN_PROJECTS:-$HOME/Projects}/ringdown-window-comparison" &&
bash scripts/run_window_comparison_manjaro.sh run "$(cat results/window.commit)"
```

Der [Starter](../scripts/run_window_comparison_manjaro.sh) prüft alle
vier Git-Stände, bindet eine erlaubte CPU und verwendet eine
Suspend-Sperre für Schlafmodus, Leerlauf und Deckelschalter. Bei einem
Fehler der Sperre stoppt er. Die Sperre verhindert keinen Stromverlust
oder erzwungenen Suspend. Der [Zeitwächter](../scripts/window_execution.py)
prüft Systemzeit und Bootzeit gegen die monotone Uhr. Die native
[Prüfung der Suchzeit](../julia/src/SearchBudgetClock.jl) bleibt aktiv.
Der Starter schreibt für jeden Aufruf ein eigenes datiertes Protokoll
`results/window-manjaro-001-{run,verify}-*.log`. Die automatische
Abschlussprüfung steht im selben Protokoll wie der zugehörige Start.

1. Der [Controller](../scripts/run_window_comparison.py) führt im neuen
   Technikziel `results/window-technical-manjaro-001` die zwei kurzen
   AR(1)-Kontrollen aus. Vor jeder wissenschaftlichen Ausführung prüft
   er die technischen Worker, Plots und Archive erneut lesend.
2. Der [Quellenabgleich](../scripts/window_sources.py) startet die
   historischen Prüfer in der alten Umgebung und bindet alle 80
   Eingaben vor der ersten wissenschaftlichen Suche. Die Kontrolle
   der alten Archive kann längere Zeit beanspruchen.
3. Der Controller führt die 80 Viererpakete im neuen Ziel
   `results/window-manjaro-001` aus, prüft die Originale, schreibt
   Auswertung und Grafiken und erzeugt die Archive. Danach startet
   der Starter einen eigenen lesenden `verify`-Aufruf. Bei Erfolg
   endet das Protokoll mit „Lesende Abschlussprüfung beendet“ und den
   letzten Uhrständen. Auch der Rückgabecode des Starters muss null sein.

## Lesende Fortschrittsanzeige im zweiten Terminal

```bash
cd "${RINGDOWN_PROJECTS:-$HOME/Projects}/ringdown-window-comparison" &&
uv run --locked --no-sync --python 3.12.14 python -B scripts/watch_window_comparison.py
```

Die [Anzeige](../scripts/watch_window_comparison.py) aktualisiert sich
alle zehn Sekunden. `--once` zeigt einen Stand, `--json` liefert
maschinenlesbare Ausgaben. Strg+C beendet nur die Anzeige. Ausgewiesen
werden die gespeicherte Phase, geprüfte Fälle, beendete Worker, Fehler,
Breitenfälle und bekannte Zeiten. Unterbrochene frühere Versuche werden
getrennt gezählt. Während des Quellenabgleichs kann noch jeder
Fallstatus fehlen. Während der Verifikation und nach einem Abbruch
kann die vorige Phase stehen bleiben. Für den Abschluss zählt das
Verifikationsprotokoll. Die Aufrufzeit enthält die Workerzeiten.
Historische Kosten, frühere Teilversuche und neue Suchen getrennt führen.

## Verhalten nach einem Abbruch

Protokoll und sämtliche Belege aufbewahren. Vor einem manuellen Neustart
den Fehler und das Ende des vorherigen Prozesses prüfen.

- Nach belegtem SIGINT, SIGTERM oder einem durch den Systemstart
  belegten ungeordneten Abbruch denselben `run`-Befehl verwenden.
  Der [Versuchsprüfer](../scripts/matrix_supplement_attempts.py)
  rechnet abgeschlossene Pakete nach. Ein nachweislich unterbrochenes
  Paket kann mit seinen ursprünglichen Seeds in einem neuen Versuch
  beginnen. Vor jeder Fortsetzung müssen der zuletzt
  bestätigte Fallbestand und die Prüfsumme der bisherigen Versuche
  übereinstimmen. Fehlen bereits bestätigte Pakete, wird die Suche
  gesperrt. Das gilt auch bei widersprüchlichen Belegen, einem Ladefehler
  der Julia-Erweiterung für PythonCall oder einer ungeklärten Störung.
  Ein zu breites Referenzintervall ist ein wissenschaftlicher Ausfall.
- Bei einem unvollständigen technischen Vorlauf ohne `final/` zuerst
  die Ursache prüfen. Nur vor dem Anlegen des wissenschaftlichen Ziels
  kann der Startbefehl eine neue dreistellige Techniknummer als letztes
  Argument erhalten, etwa `002`. Die Anzeige benötigt dann
  `--technical-output results/window-technical-manjaro-002`. Für weitere
  Aufrufe einschließlich Verifikation dieselbe Nummer angeben.
- Bei vollständigem `final/` und unterbrochener Archivierung ergänzt
  derselbe `run`-Aufruf nach Prüfung die fehlenden Archivdateien.
  Vorhandene abweichende Dateien bleiben erhalten und sperren den Lauf.

Falls ausschließlich die lesende Abschlussverifikation benötigt wird,
schreibt der folgende Befehl ein neues Protokoll neben den Laufordnern.

```bash
cd "${RINGDOWN_PROJECTS:-$HOME/Projects}/ringdown-window-comparison" &&
bash scripts/run_window_comparison_manjaro.sh verify "$(cat results/window.commit)"
```

## Separate Kontrolle der technischen Verluste

Die [Gegenrechnung](../scripts/check_window_innovations.py) liest die
beiden geprüften technischen Fronten. Für jedes Residuum
`r = Beobachtung − native Vorhersage` verwendet sie den stationären
Anfangswert `z[0] = r[0] / σ` und danach
`z[j] = (r[j] − ρ r[j−1]) / (σ √(1 − ρ²))` mit ρ = 0,65.
Damit bleibt auch der Übergang vom 103. zum 104. Messpunkt erhalten.
Sie vergleicht die 205 Größen mit dem nativen Cholesky-Ergebnis und
das Mittel ihrer Quadrate mit dem Trainingsverlust. Die ausgegebenen
Abweichungen sind eine zusätzliche Diagnose ohne neue Auswahlregel oder
Toleranz. Der Aufruf gehört zur technischen Nachprüfung bei Bedarf.

```bash
cd "${RINGDOWN_PROJECTS:-$HOME/Projects}/ringdown-window-comparison" &&
uv run --locked --no-sync --python 3.12.14 python -B scripts/check_window_innovations.py results/window-technical-manjaro-001
```

## Sicherung und Übergabe

Unter `final/results.json` stehen die Berichte, unter `final/plots/`
die Darstellungen und Punktdaten. Die [Archivierung](../scripts/window_archive.py)
legt je ein vollständiges ZIP und ein kleineres Auswertungspaket mit
Registrierung und `final/` an. Jeweils die Prüfsummendatei beibehalten.
Bei abweichender Techniknummer den Namen im folgenden Block anpassen.

```bash
cd "${RINGDOWN_PROJECTS:-$HOME/Projects}/ringdown-window-comparison/results" &&
sha256sum --check window-{technical-manjaro-001,manjaro-001}{.zip,-auswertung.tar.gz}.sha256 &&
ls -lh window-*-auswertung.tar.gz window-*.log
```

Zur Auswertung beide `*-auswertung.tar.gz`, die vier `.sha256`-Dateien,
die zugehörigen Aufrufprotokolle einschließlich Abbrüchen und
`window.commit` übermitteln. Für Dateien über der Übertragungsgrenze
im selben Verzeichnis neue Teile zu je 24 MiB bilden und alle Teile
der betreffenden Datei übertragen.

```bash
datei=window-manjaro-001-auswertung.tar.gz
teile=$(mktemp -d) &&
split -b 24M -d -a 4 -- "$datei" "$teile/$datei.part-" &&
printf 'Teile in %s\n' "$teile"
```

Die vollständigen ZIPs, Originalverzeichnisse, die historischen Quellen,
Protokolle und Umgebungen für die spätere Nachprüfung erhalten. Die
Verifikation reproduziert auch die komprimierten Bytes und benötigt
die passende Python- und zlib-Umgebung. Die zusätzliche Datei
`SHA256SUMS` dient der Inhaltsprüfung nach dem Entpacken. Sie gehört
außerhalb des Arbeitsverzeichnisses aufbewahrt, wenn dieses dem
Controller als wiederhergestelltes Original dienen soll.
Beide dauerhaften Kopien nach der [Archivregel](results_archiving.md)
anhand der Prüfsummen prüfen.
