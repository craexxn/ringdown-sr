# Manjaro-Lauf der ergänzten synthetischen Hauptserie

Stand 02.12.2026, [Leitfadenphase 7](ringdown_recovery_roadmap.md).
Der [Ergänzungsplan](main_study_matrix_supplement.md) legt 64, 512 und
4096 s Trainingshintergrund sowie zwei gemeinsame Verhältnisse von
Signalleistung zu Rauschvarianz fest. Der stärkere Rauschpegel hat die
vierfache marginale Varianz. Beide Signale erhalten jeweils 30 AR(1)-
und zehn Weißrauschblöcke.

Für den wissenschaftlichen Start wird die vollständige, prüfbare
[Fortsetzung von Lauf 002](main_study.md#fortsetzung-von-lauf-002)
benötigt. Sie liefert die Daten für 160 der 800 geplanten Paketausgaben.
Diese 160 gehören zum 200-Hz-Signal am Referenzpegel. Die Ergänzung
umfasst 640 neue Viererpakete mit 2.560 geplanten Suchstarts. Bei
250 Hz lag das ursprüngliche Leistungsverhältnis außerhalb der beiden
neuen Stufen. Die dortigen 002-Ergebnisse gehören zur ursprünglichen
Studie. Die Rechnungen auf Manjaro zeitlich nacheinander durchführen,
damit beide Serien dieselbe verfügbare CPU exklusiv nutzen können.

## Einmalige Einrichtung nach dem Merge

Die folgenden Pfade entsprechen den [Startbefehlen von PR110](main_study.md#fortsetzung-von-lauf-002).
Der wissenschaftliche Checkout von Lauf 002 benötigt seine bestehende
Python-/Julia-Umgebung. Der PR110-Checkout verifiziert dessen
Fortsetzungsarchiv. Der Ergänzungscontroller erhält einen eigenen Worktree.
Nach erfolgreicher vollständiger CI und Merge von
[PR111](https://github.com/craexxn/ringdown-sr/pull/111) im Terminal ausführen:

```bash
bash -c '
set -euo pipefail
science="$HOME/Projects/ringdown-main-study-run-002"
pr110="$HOME/Projects/ringdown-main-study-fortsetzung"
matrix="$HOME/Projects/ringdown-main-study-matrix"
test "$(git -C "$science" rev-parse HEAD)" = b13a8eef308959bffcca4cf4ffa5cc11feebf781
test "$(git -C "$pr110" rev-parse HEAD)" = a1c67fc2806e2401aabf0b9a39a5eeb2a120bc0a
git -C "$science" fetch --no-tags origin refs/pull/111/head
git -C "$science" worktree add --detach "$matrix" FETCH_HEAD
cd "$matrix"
git rev-parse HEAD
printf "%s  %s\n" 02d5b2ebf8bcf754cb639ea752ac12d5c0a489c7a25d9c74b1e3b208bee0a19f \
  docs/main_study_matrix_supplement.md | sha256sum -c -
'
```

Für alle späteren Schritte mit demselben Ergebnisziel diese drei
Programmstände verwenden. Der neue Zielordner heißt in den Befehlen
`main-study-matrix-manjaro-001`. Er liegt neben dem Original und dessen
Fortsetzung in `results/`. Beim ersten Aufruf muss er neu oder leer sein.
Alle weiteren Aufrufe verwenden dieselbe Registrierung in diesem Zielordner.

## Durchführung und anschließende lesende Verifikation

Sobald Lauf 002 vollständig vorliegt, startet der folgende Block die
Ergänzung und bei erfolgreichem Abschluss die separate Verifikation.
Jeder der beiden Schritte schreibt ein eigenes, datiertes Protokoll
neben die Ergebnisordner. Es enthält Standardausgabe, Fehlerausgabe und
Kostenmessungen. Die Bash-Pipeline leitet einen Fehlerstatus an das Terminal weiter.

```bash
bash -c '
set -euo pipefail
cd "$HOME/Projects/ringdown-main-study-matrix"
ablage="$HOME/Projects/ringdown-main-study-run-002/results"
for schritt in run verify; do
  protokoll=$(mktemp "$ablage/main-study-matrix-manjaro-001-$schritt-$(date +%Y%m%d-%H%M%S)-XXXXXX.log")
  printf "%s\n" "Protokoll für $schritt: $protokoll"
  bash scripts/run_matrix_supplement_manjaro.sh "$schritt" \
    --source "$ablage/main-study-manjaro-002" \
    --continuation "$ablage/main-study-manjaro-002-fortsetzung" \
    --original-controller "$HOME/Projects/ringdown-main-study-fortsetzung" \
    --output "$ablage/main-study-matrix-manjaro-001" 2>&1 | tee -- "$protokoll"
done
'
```

`run` prüft die Originaldaten mit dem registrierten PR110-Controller,
bindet die Eingaben, führt den technischen Vorlauf durch bzw. prüft
dessen vorhandene Belege und bearbeitet die Methodenpakete in fester
Reihenfolge. Für eine spätere eigenständige lesende Verifikation genügt
im Block `for schritt in verify; do`.

Bei einer Unterbrechung den zuletzt protokollierten Fehler lesen.
Derselbe `run`-Aufruf prüft belegte Versuche wieder. Er übernimmt
abgeschlossene, erneut nachweisbare Pakete. Nach belegtem SIGINT, SIGTERM
oder Rechnerneustart kann er das unterbrochene wissenschaftliche Paket
in einem neuen Versuchsverzeichnis wiederholen. Die bekannten Teilkosten
des früheren Versuchs bleiben im Bericht. Bei einem ungeklärten Workerfehler,
einem abgebrochenen technischen Vorlauf oder abweichenden Quellen stoppt
der Controller. Den letzten Fehler und die genannten Pfade für die Diagnose
aufbewahren.

### Vorbereitung bei Bedarf einzeln ausführen

`plan` liest die 002-Eingaben, registriert alle 80 Blöcke im Ergänzungsziel
und berechnet die Prüfsummen der Bedingungen. `preflight` prüft vier
E512-Worker mit je zehn Iterationen, einen je Signal und Pegel, an
separaten technischen Daten. Beide Aktionen sind im obigen Aufruf von
`run` enthalten. Für die getrennte Ausführung stehen sie auch mit
der bereits vorbereiteten 002-Eingabe und ihrem technischen Vorlauf zur Verfügung.

```bash
bash -c '
set -euo pipefail
cd "$HOME/Projects/ringdown-main-study-matrix"
ablage="$HOME/Projects/ringdown-main-study-run-002/results"
for schritt in plan preflight; do
  protokoll=$(mktemp "$ablage/main-study-matrix-manjaro-001-$schritt-$(date +%Y%m%d-%H%M%S)-XXXXXX.log")
  printf "%s\n" "Protokoll für $schritt: $protokoll"
  bash scripts/run_matrix_supplement_manjaro.sh "$schritt" \
    --source "$ablage/main-study-manjaro-002" \
    --output "$ablage/main-study-matrix-manjaro-001" 2>&1 | tee -- "$protokoll"
done
'
```

## Fortschritt und Ergebnisse

Im zweiten Terminal zeigt folgender Befehl alle zehn Sekunden den zuletzt
gespeicherten Stand. Strg+C beendet die Anzeige.

```bash
cd "$HOME/Projects/ringdown-main-study-matrix" &&
watch -n 10 -x bash scripts/run_matrix_supplement_manjaro.sh status \
  --source "$HOME/Projects/ringdown-main-study-run-002/results/main-study-manjaro-002" \
  --output "$HOME/Projects/ringdown-main-study-run-002/results/main-study-matrix-manjaro-001"
```

Im Ergänzungsziel liegen der wissenschaftliche Bericht in `final/results.json`
und die Galerie mit Originalformeln und Punktdaten unter `final/plots/`.
Die ZIP-Datei enthält die ergänzenden Rohbelege, Versuche, Eingabebindungen
und Ergebnisse. Nach der Übertragung im Verzeichnis der Kopie prüfen:

```bash
sha256sum -c matrix-supplement.zip.sha256
```

Für eine vollständige spätere Verifikation gehören die getrennten Originale
von Lauf 002, seine Fortsetzung, die Ergänzung und alle zugehörigen
Prüfsummen und Aufrufprotokolle zusammen. Die [Archivregel](results_archiving.md)
beschreibt die Sicherung und den Eintrag im Ergebnisindex.

Die beiden synthetischen Pegel beziehen sich auf das feste 25-ms-Fenster.
Eine Untersuchung des Informationsverlusts durch diese Fensterlänge
erfordert einen eigenen Vergleich mit einer weiteren Fensterwahl.
Die Anwendung mit Injektionen in gemessenen H1-Hintergrund aus O3b ist
ein gesonderter Versuch. [Abgrenzung im Methodenplan](main_study_matrix_supplement.md#anschluss-an-die-hanford-anwendung)
