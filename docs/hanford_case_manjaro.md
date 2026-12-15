# Hanford O3b – Fallstudie 001 auf Manjaro

[Phase 7](ringdown_recovery_roadmap.md) · [Versuchsplan](hanford_case_study_001.md) ·
[Vorprüfung](hanford_case_preflight_001.md) · [Ergebnisindex](results_index.md)

Der [Treiber](../scripts/run_hanford_case.py) trennt die technische
Abnahme am bekannten Entwicklungszeitpunkt von der wissenschaftlichen
Serie. Für die Abnahme sind acht einzelne Worker mit je zehn Iterationen
vorgesehen. Die Fallstudie umfasst sieben Zeitpunkte, zwei Signale, je
zwei Fenster und Gewichtungen sowie vier Starts pro Paket. Das ergibt
56 Pakete, 224 reguläre Starts und 56 analytische Referenzen.

Die [technische Erprobung in der Cloud](results_index.md#hanford-o3b-fallstudie-technik-cloud-001)
verwendete dieselben Entwicklungsdaten. Die Technikprüfung auf dem Laptop
bindet die dortige Umgebung und den endgültigen Softwarestand.

## Voraussetzungen und Einrichtung

Nach vollständiger CI und Merge den freigegebenen **40-stelligen
Ausführungscommit** als `HANFORD_COMMIT` exportieren. Der [Planstand](https://github.com/craexxn/ringdown-sr/commit/f1ccddf4a1839df52c617fe2879395b6fd45e3e6)
bindet die [Tabelle](../data/hanford_case_001.json) und das Protokoll.
Die Ausführung benötigt zusätzlich die [Steuerung aus PR #126](https://github.com/craexxn/ringdown-sr/pull/126).

Im selben Verzeichnis liegen die unveränderten Originale
`hanford-messdaten-20261212-075225Z.zip` und `hanford-e64-001.zip`.
Die folgenden Blöcke nehmen dafür `$HOME/Downloads` an. Bei anderer
Ablage vor der Einrichtung den Verzeichnispfad als `HANFORD_ARCHIVE` exportieren.
Für den bisherigen Basisordner gilt `$HOME/Projects` oder der vorab
exportierte Wert von `RINGDOWN_PROJECTS`. Die für den synthetischen
Fenstervergleich eingerichtete Git-Arbeitskopie liefert das Repository.
Die bisherigen synthetischen Laufergebnisse werden dafür nicht benötigt.

```bash
bash <<'SETUP'
set -euo pipefail
: "${HANFORD_COMMIT:?Bitte zuvor den freigegebenen Ausführungscommit exportieren}"
[[ $HANFORD_COMMIT =~ ^[0-9a-f]{40}$ ]]
basis=${RINGDOWN_PROJECTS:-"$HOME/Projects"}
quelle="$basis/ringdown-window-comparison"
ziel="$basis/ringdown-hanford-case"
archive=$(cd -P -- "${HANFORD_ARCHIVE:-$HOME/Downloads}" && pwd -P)
for tool in uv git taskset systemd-inhibit sha256sum; do command -v "$tool"; done
(
  cd "$archive"
  sha256sum --check <<'HASHES'
886a6ebe7f7b57df31145c43d8775ab7e03c8288733e20ab8b0433967e91b373  hanford-messdaten-20261212-075225Z.zip
0d07cb156c68affe43ca6329f8abff21b3aacb5f3753dd492a0c3b94d8e8d8ef  hanford-e64-001.zip
HASHES
)
git -C "$quelle" fetch --no-tags origin refs/heads/main
git -C "$quelle" merge-base --is-ancestor "$HANFORD_COMMIT" FETCH_HEAD
git -C "$quelle" worktree add --detach "$ziel" "$HANFORD_COMMIT"
cd "$ziel"
test "$(git rev-parse HEAD)" = "$HANFORD_COMMIT"
git merge-base --is-ancestor f1ccddf4a1839df52c617fe2879395b6fd45e3e6 HEAD
sha256sum --check <<'HASHES'
c5259974d632add7c41b31c7734d1b0ccf66eed49d9853069507bfbff7c067b6  docs/hanford_case_study_001.md
e4595afc09e26e316e60922e2cc75e83b44a4189448ddbf1e24ea1e743fb9546  data/hanford_case_001.json
HASHES
unset VIRTUAL_ENV PYTHONHOME PYTHONPATH UV_PROJECT UV_PROJECT_ENVIRONMENT
unset NPY_DISABLE_CPU_FEATURES NPY_ENABLE_CPU_FEATURES
export OPENBLAS_CORETYPE=Haswell MPLBACKEND=Agg
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export JULIA_NUM_THREADS=1,0 PYTHON_JULIACALL_THREADS=1,0 JULIA_NUM_GC_THREADS=1
uv sync --locked --dev --python 3.12.14
mkdir -p results
uv run --locked --no-sync --python 3.12.14 python scripts/run_python.py scripts/check_environment.py 2>&1 | tee results/hanford-environment.log
git status --short --branch
df -h .
timedatectl status
printf '%s\n' "$HANFORD_COMMIT" > results/hanford.commit
printf '%s\n' "$archive" > results/hanford.archive-path
SETUP
```

Der [Python-Launcher](../scripts/run_python.py) prüft die gebundenen
Versionen und den Interpreter von PythonCall. Für den Lauf Netzstrom,
genügend freien Speicher, synchronisierte Systemzeit und offenen Deckel
sicherstellen. Den Rechner und die Umgebung während der Studie unverändert
lassen. Alle Aktionen benötigen beide Originalarchive. Die lokale Datei
`hanford.archive-path` enthält nur den Pfad und bleibt auf dem Rechner.

## Technische Abnahme im ersten Terminal

```bash
bash <<'TECHNIK'
set -euo pipefail
cd "${RINGDOWN_PROJECTS:-$HOME/Projects}/ringdown-hanford-case"
bash scripts/run_hanford_case_manjaro.sh technical "$(cat results/hanford.commit)" "$(cat results/hanford.archive-path)"
tech=results/hanford-case-technical-manjaro-001
check=$(mktemp "$tech-check-XXXXXX.json")
printf 'Protokoll der Gegenrechnung in %s.log\n' "$check"
{ time uv run --locked --no-sync --python 3.12.14 python -B scripts/check_hanford_technical.py "$tech" > "$check"; } 2> "$check.log"
cat "$check.log"
head -n 15 "$check"
printf 'Gegenrechnung gespeichert in %s\n' "$check"
TECHNIK
```

Der [Starter](../scripts/run_hanford_case_manjaro.sh) bindet den Commit,
eine CPU und je einen Rechenthread. Er sperrt über `systemd-inhibit`
Schlaf, Leerlaufschlaf und die Verarbeitung des Deckelschalters für
die Laufzeit der Aktion. Die Steuerung vergleicht Bootzeit, Echtzeit und
monotone Uhr. Die bestehenden Suchuhren und Zeitgrenzen bleiben aktiv.

Das NumPy-Profil für die [E64-Nachrechnung](hanford_e64_budget_replay.md)
deaktiviert auf der gewählten CPU die verfügbaren Erweiterungen aus
`AVX512_SPR,AVX512_ICL,X86_V4`. Der Starter ermittelt diese Schnittmenge
für jeden Aufruf in einem frischen Prozess. Der Treiber bindet die
effektive SIMD-Konfiguration und verlangt die bitgenaue Reproduktion
beider archivierten Injektionen, Messreihen und Kovarianzmatrizen.

Die [Datenvorbereitung](../scripts/hanford_inputs.py) verwendet in dieser
Phase den bisherigen GPS-Start 1260703630 aus dem Entwicklungsarchiv.
Die acht Seeds sind durch W aus dem Plan mit den Schlüsseln
`technical/{f}/{n}/{arm}` bestimmt, analog zu den wissenschaftlichen Seeds.
Es gibt keine Überschneidung der Seedpaare. Für O und E64 werden die
103 und 205 Messpunkte beider Signale technisch geprüft. Jeder Worker
muss vor 600 s mit vollständigen Kosten, verifizierter Auswahl und
übereinstimmender numerischer Umgebung abschließen.

Die Aktion `technical` schließt mit einer getrennten lesenden
`verify-technical`-Prüfung. Die [Gegenrechnung](../scripts/check_hanford_technical.py)
prüft zusätzlich die Präfixe, Auswahl und Kosten. Sie berechnet alle
Trainingsverluste und Amplituden direkt nach. Abweichungen zwischen
den numerischen Rechenwegen werden ausgewiesen. Die Auswahl bleibt
diejenige des nativen Suchprogramms. Offene Widersprüche vor der
wissenschaftlichen Ausführung klären. Der Kurvenfehler dieser sehr
kurzen Suchen beeinflusst weder die Zulassung noch das Verfahren.

## Wissenschaftlicher Lauf nach technischer Abnahme

```bash
cd "${RINGDOWN_PROJECTS:-$HOME/Projects}/ringdown-hanford-case" &&
bash scripts/run_hanford_case_manjaro.sh run "$(cat results/hanford.commit)" "$(cat results/hanford.archive-path)"
```

Die Steuerung liest zunächst die technische Serie samt Archiven erneut
und prüft die acht Ergebnisse. Erst danach liest sie die sieben festgelegten
Rauschfenster aus dem Messdaten-ZIP. Die Registrierung bindet alle
Eingaben, die Seedfolge, die technischen Nachweise und die Software.
Der [Suchpfad](../scripts/hanford_execution.py) übergibt je Paket nur die
Zeiten, die Beobachtungen, die Suchparameter und bei E64 die Matrix.
Die Bewertung folgt erst nach Nachprüfung der ursprünglichen Paketauswahl.

Die [Auswertung](../scripts/hanford_assessment.py) prüft die gemeinsame
frühe Kurve, die späten Werte, die Rang- und Definitionsbereichsnachweise
und die Paarung. Die [Grafiken](../scripts/hanford_plots.py) enthalten
die Messpunkte, die freie Formel und den passenden klassischen Vergleich.
Die langen Formeln bekommen eine eigene späte Bewertung. Ausfälle bleiben
in der Übersicht. Für RMS/A und Max/A im späten Abschnitt und an den
Rändern erfolgt die Subtraktion mit derselben Zweierpotenzskalierung
wie beim primären Fehler. Das vermeidet einen zusätzlichen Rundungsschritt
durch Division beider Kurven durch die Amplitude vor der Differenzbildung.
Der Lauf erzeugt Originalarchiv und Auswertung und
endet mit einem getrennten, lesenden `verify`-Aufruf.

## Rein lesende Anzeige im zweiten Terminal

```bash
cd "${RINGDOWN_PROJECTS:-$HOME/Projects}/ringdown-hanford-case" &&
uv run --locked --no-sync --python 3.12.14 python -B scripts/watch_hanford_case.py
```

Die [Anzeige](../scripts/watch_hanford_case.py) aktualisiert sich alle
zehn Sekunden. `--once` zeigt einen Stand, `--json` liefert maschinenlesbare
Daten. Strg+C im zweiten Terminal beendet nur die Anzeige. Paketprüfung,
Workerende, Fehler und frühere Versuche werden getrennt gezählt. Der
letzte Status kann nach einem Abbruch veraltet sein. Maßgeblich sind
die Abschlussprüfung im ersten Terminal und die Archivprüfsummen.

## Technischer Abbruch und Wiederaufnahme

- Sämtliche Dateien, auch unvollständige Versuche und Protokolle, erhalten.
  Bei einer abgebrochenen technischen Probe vor dem wissenschaftlichen
  Start erst die Ursache prüfen. Für einen begründeten neuen Techniklauf
  als viertes Argument des Starters z. B. `002` verwenden. Diese Nummer
  anschließend in jedem Starteraufruf sowie in Ordnernamen und bei der
  Anzeige über `--technical-output` beibehalten.
- Für eine unterbrochene wissenschaftliche Serie den unveränderten
  `run`-Befehl erneut verwenden. Die [Versuchsverwaltung](../scripts/matrix_supplement_attempts.py)
  prüft die bestätigte Folge und die Verkettung der Versuche. Eine
  vollständig veröffentlichte Auswahl wird erneut geprüft. Bei belegter
  Betriebsunterbrechung durch ein behandeltes Signal oder einen Neustart
  ohne abgeschlossenen Versuch wird nur das betroffene Paket mit denselben
  Eingaben und Seeds neu begonnen. Frühere Kosten und Teilbelege bleiben
  erhalten. Ein klassifizierter Paketausfall bleibt ein Ausfall.
- Ein Zeitwiderspruch, ungeklärter Workerfehler, geänderte Software oder
  fehlende Nachweise erlauben keine automatische Wiederholung. Bei
  abgeschlossener Serie und unvollständigem Export kann dieselbe schreibende
  Aktion die fehlenden Archive ergänzen. Vorhandene Dateien werden geprüft.
- Die Protokolle enthalten getrennte Messungen für die Aufrufe, Vorbereitung,
  Referenzfits, Grafik und Archivierung. Die Gesamtzeit eines Aufrufs
  enthält diese Phasen. Fitzeiten und Workerzeiten überlappen ebenfalls.
  `search_calls` und `new_package_costs` im Abschlussbericht zählen
  die regulären Pakete. Zusätzliche Teilversuche sind unter `attempts`
  einzeln belegt. Bei Abbrüchen auch die Workerdateien im Vollarchiv
  für die bereits gemessenen Verlustaufrufe der Teilversuche aufbewahren.
  Fehlende Messungen nach einem harten Abbruch bleiben unbekannt.

## Separate Verifikation und Übergabe

Für eine zusätzliche lesende Prüfung des vollständigen Laufs kann der
folgende Befehl genutzt werden. Der Starter legt ein neues Protokoll
neben den Lauforiginalen ab.

```bash
cd "${RINGDOWN_PROJECTS:-$HOME/Projects}/ringdown-hanford-case" &&
bash scripts/run_hanford_case_manjaro.sh verify "$(cat results/hanford.commit)" "$(cat results/hanford.archive-path)"
```

Nach der automatischen Abschlussprüfung im ersten Terminal die beiden
ZIPs und die beiden Auswertungspakete prüfen.

```bash
cd "${RINGDOWN_PROJECTS:-$HOME/Projects}/ringdown-hanford-case/results" &&
sha256sum --check hanford-case-{technical-manjaro-001,manjaro-001}{.zip,-auswertung.tar.gz}.sha256
```

Beide vollständigen ZIPs und die Laufverzeichnisse lokal erhalten und
getrennt sichern. Für die Auswertung werden folgende Dateien benötigt.

- `hanford.commit`, `hanford-environment.log` und alle Aufrufprotokolle
  `hanford-case-*.log`, einschließlich abgebrochener Aufrufe
- `hanford-case-technical-manjaro-001-check-*.json`
- beide Dateien `hanford-case-*-auswertung.tar.gz` und die zugehörigen
  `.sha256` sowie beide `.zip.sha256`

Falls nötig die betreffende Transferdatei im Ergebnisordner in 24-MiB-Teile
aufteilen und alle Teile mit der Prüfsumme der ungeteilten Datei übermitteln.

```bash
datei=hanford-case-manjaro-001-auswertung.tar.gz
teile=$(mktemp -d ./hanford-teile-XXXXXX) &&
split --bytes=24M --numeric-suffixes=0 --suffix-length=4 -- "$datei" "$teile/$datei.part-"
```
