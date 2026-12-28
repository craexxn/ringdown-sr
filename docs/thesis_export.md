# Zahlen, Tabellen und Abbildungen für die Masterarbeit

[Phase 7](ringdown_recovery_roadmap.md) · [Gesamtauswertung](study_synthesis.md) · [Belege](results_index.md)

Der Export liest die abgeschlossenen Versuche. Er startet keine Suchen,
passt keine Formel an und ändert weder Originale noch Word-Datei.

## Nachträgliche Prüfung ab 28.12.2026

Der Prüfzeitpunkt liegt nach Durchführung, ursprünglicher Auswertung und
Niederschrift des jeweiligen Entwurfs. Die Verweise im Ergebnisindex führen
zu den früheren Befunden und zu den späteren mathematischen Nachweisen.
Für jede Fassung werden Fundstellen zuerst unabhängig von den Kennzahlen
erfasst. Lokale Zuordnungen brauchen einen fachlichen Schlüssel und den
Kontext der konkreten Fundstelle. Die Übereinstimmung zweier Druckwerte
begründet keine Zuordnung. Listen aus einer Tabellenkalkulation dienen
nur der Arbeitsorganisation. Manuskripte, Arbeitslisten, Zuordnungen und
Prüfausgaben bleiben außerhalb des Repositorys.

## Historischer PDF-Abgleich aus PR 129

Die Ergebnisdarstellung vom 21.12. bleibt eine **Teilausgabe**. Die erfasste Arbeitsfassung
vom 21.12.2026 liegt als PDF aus Word 365 mit 68 physischen Seiten vor.
Ihr SHA-256 ist `a3aaa79d46b4ee9d8b89038d7bdec0fc53196dba6d24686edd88b50349f374ac`.
Der Dateiname wird lokal im Prüfprotokoll gespeichert. Für eine andere
Fassung entfallen die alten Zellzuordnungen und Sollwerte. Der neue
Suchindex unterstützt den erneuten Abgleich. Der Inhalt eingebetteter
Bilder, Formelsatz, Zitate, Querverweise und redaktionelle Zahlen erfordern
eine Sichtprüfung. Die Kapitel ab 5.2 sowie der Anhang sind im Entwurf
noch weitgehend offen. Die H1-Ausgaben sind Vorschläge.

## Eingaben auf Manjaro

Im Projektverzeichnis mit Git, uv, CPython 3.12.14 und Poppler
(`pdftotext -layout`, Paket `poppler`) arbeiten. Die gesperrte Umgebung
reicht aus. Julia wird beim Export nicht gestartet. Für die gebundenen
numerischen Nachrechnungen setzt der Einstieg vor dem NumPy-Import
OpenBLAS auf Haswell und die Threadzahlen auf eins. Er entfernt
`NPY_DISABLE_CPU_FEATURES` für die [synthetische Eingabeprüfung](window_pairing_001.md).
Das Zielsystem ist der bisherige x86-64-Rechner mit AVX2. Bei einer
abweichenden Eingabebindung bricht der Export ab. Die gesonderte
[H1-Nachrechnung](hanford_case_results_manjaro_001.md) nutzt gespeicherte
Vorhersagen und die unabhängigen skalaren Kontrollen.

Einen eigenen Eingabeordner außerhalb des Git-Baums verwenden. Symlinks
auf erhaltene Originale mit den folgenden Namen genügen. Die vier
unveränderten Transfers sind für die gemeinsame Auswertung erforderlich.

| Datei | Nachweis |
| --- | --- |
| `lauf-002-auswertung.tar.gz` | [002](results_index.md#hauptserie-manjaro-002), beide Abschnitte, Kosten und Fortsetzung |
| `matrix-auswertung.tar.gz` | [Ergänzung](results_index.md#synthetische-ergänzungsserie-manjaro-001), Registrierung, Eingaben, Übernahmen und neue Pakete |
| `window-manjaro-001-auswertung.tar.gz` | [Fenstervergleich](results_index.md#synthetischer-fenstervergleich-manjaro-001), Berichte und beide Originalgalerien |
| `hanford-case-manjaro-001-auswertung.tar.gz` | [Fallstudie](results_index.md#hanford-o3b-fallstudie-manjaro-001), Berichte, feste Referenzen und Galerie |

Liegen die Fensterdaten nur in zwei Teilen vor, im Eingabeordner
`(set -C; cat window-manjaro-001-auswertung.tar.gz.part-000{0,1} > window-manjaro-001-auswertung.tar.gz)`
verwenden. Vorhandene Zieldateien bleiben geschützt. Den H1-Transfer und
sein Laufprotokoll aus der geprüften Übergabe gemäß dem
[H1-Bericht](hanford_case_results_manjaro_001.md) verwenden.

Zusätzliche Originale können unter ihren folgenden Namen im selben Ordner
liegen. Falsche Prüfsummen führen zum Abbruch. Fehlende Zusatzbelege
bleiben offen. Die Aufstellung bezieht sich auf den derzeit implementierten Umfang.

| Zusatzdatei | Verwendung |
| --- | --- |
| `local-optimizer-manjaro-001.tar.gz` | Lokales Optimierungsbudget im Pilot |
| `restart-confirmation-manjaro-001.tar.gz` | Erste rauschfreie Bestätigung |
| `restart-budget-confirmation-manjaro-001.tar.gz` | Zweite Bestätigung, Erfolgszahlen in Tabelle 4 |
| `noise-pilot-manjaro-001.tar.gz` | Rauschpilot, damals gültiges Fehlermaß |
| `noise-followup-manjaro-001-duration.tar.gz` | Folgestudie zur Dauer des Rauschhintergrunds |
| `assessment_report.json` oder `main-study-manjaro-002-shared.tar.gz` | Acht technische Worker mit 103 Messwerten, Einzelbericht genügt |
| `continuation.zip`, `matrix-supplement.zip` | Bindung der beiden vollständigen synthetischen Originalgalerien |
| `window-manjaro-001.zip`, `hanford-case-manjaro-001.zip` | SHA-256 der Vollarchive, keine erneute Auswahl unter allen Kandidaten |
| `window-manjaro-001-run-20261213-051153Z-7jfnfq.log`, `hanford-case-manjaro-001-run-20261215-150926Z-QtnvQi.log` | Getrennte Aufruf- und Prüfdauern |
| `hanford-messdaten-20261212-075225Z.zip`, `hanford-e64-001.zip` | Kalibrierung, Entwicklungsvergleich und unabhängige H1-Prüfung |
| `hanford-preprocessing-001.zip`, `hanford-preprocessing-002.zip` | Kontrollfenster der Vorverarbeitung |
| `julia-loss-154080771461.log` | Auszug des [CI-Jobs](https://github.com/craexxn/ringdown-sr/actions/runs/49984788630/job/154080771461) zum technischen Verlustvergleich, beschränkte Druckpräzision |

### Technischen Vorlauf 002 lokal einbinden

Für den Vorlauf auf PDF-Seite 32 genügt die unveränderte Datei
`technical/completion/assessment_report.json` des ursprünglichen Laufs
`main-study-manjaro-002`. Das große Shared-Archiv mit Eingaben und
Grafiken bleibt in der Forschungsablage. Allein die 80 wissenschaftlichen
Hintergrundreihen mit je 4096 s bei 4096 Hz belegen unkomprimiert
[10 GiB](main_study.md#umfang-speicher-und-reihenfolge). Für die
Kennzahlen der vier wissenschaftlichen Serien reichen die vier oben
genannten Transfers aus.

Mit dem ursprünglichen Laufordner oder alternativ dem vollständigen
Pfad zum Shared-Archiv als erstem Argument aus dem Repository ausführen.

```bash
quelle="$HOME/Projects/ringdown-main-study-run-002/results/main-study-manjaro-002"
bash scripts/copy_thesis_preflight.sh "$quelle" "$HOME/Ringdown/Belege"
```

Das Skript liest zuerst die Einzeldatei, andernfalls das Archiv im
Unterordner `archives`. Es stellt nur den geprüften Bericht bereit und
überschreibt keine vorhandene Datei. Das Originalarchiv bleibt unverändert.
Wer das Archiv selbst in den Eingabeordner verlinkt, veranlasst zusätzlich
die vollständige SHA-256-Prüfung und das Lesen des Archivs. Der Export
prüft auch bei beiden Eingaben die Bindung an
`final/results.json → source_receipt.technical_report_sha256` aus
`lauf-002-auswertung.tar.gz`. Der Einzelbericht belegt Workerstatus,
Seeds und Iterationen. Der Abgleich des gesamten Shared-Archivs oder
eine neue Prüfung der einzelnen Workerdateien ist damit nicht belegt.

### Zusätzliche Pilotarchive

Bei Rauschpilot und Folgestudie wird die Prüfkopie des Serienberichts
über ihren eigenen Archivpfad auf Bytegleichheit kontrolliert. Für die
Auswertung zählt jede Serie einmal. Die Zuordnung der Einzelberichte
erfolgt über Fallkennung und SHA-256 im Serienbericht.

Für die zweite Bestätigung können die vier Übertragungsteile
im Eingabeordner wieder zusammengesetzt werden. Das bereits vorhandene
Original hat Vorrang. Die Eingabeprüfung vergleicht den SHA-256 auch
unabhängig von der beigelegten Prüfsummendatei mit dem [Ergebnisindex](results_index.md).

```bash
(
  set -eC
  name=restart-budget-confirmation-manjaro-001.tar.gz
  cat "$name".part-00{0,1,2,3} > "$name"
  sha256sum --check "$name.sha256"
)
```

Der [abgebrochene Lauf 001](results_index.md#hauptserie-manjaro-001)
ist im Ergebnisindex dokumentiert. Für die erneute Berechnung seiner
Dauer fehlen die Originalzeitbelege. Der SHA-256 des dort genannten
`main-study-manjaro-001-partial.tar.gz` ist offen. Der Export übernimmt
keine gerundete Zeit aus der Arbeit. Hier ist ein separater Quellenabgleich
vor Erweiterung des Lesers erforderlich.

## Aufruf und Prüfung

Die Pfade einmalig an die lokale Ablage anpassen. Für den Papierstand
eine PDF-Datei bereitstellen. Ohne `--manuscript` ist die Ergebnisrechnung
ebenfalls möglich. Einen neuen Zielordner verwenden.

```bash
set -euo pipefail
eingaben="$HOME/Ringdown/Belege"
pdf="$HOME/Ringdown/Masterarbeit.pdf"
ausgabe="$HOME/Ringdown/Ausgabe-$(date -u +%Y%m%dT%H%M%SZ)"
exporter=(uv run --locked --python 3.12.14 python scripts/export_thesis.py)
"${exporter[@]}" --input "$eingaben" --check-inputs
"${exporter[@]}" --input "$eingaben" --manuscript "$pdf" --output "$ausgabe" --repeat "$ausgabe-zweitlauf"
"${exporter[@]}" --verify "$ausgabe"
"${exporter[@]}" --compare "$ausgabe" "$ausgabe-zweitlauf"
```

Der zweite Befehl erzeugt und prüft das gesamte verfügbare Material
zweimal. Im Schreiballtag genügt der Aufruf ohne `--repeat`. Die
Eingabeprüfung prüft Dateiidentitäten. Die fachliche Gegenrechnung
läuft bei der Erzeugung. `--verify` kontrolliert danach den exakten
Bestand, SHA-256, Identitäten, Fallzuordnung und Kontrollzahlen lesend.
`--compare` vergleicht alle Dateihashes einschließlich Grafiken und
Protokollen. Der getrennte Aufruf
`"${exporter[@]}" --require-complete "$ausgabe"` liefert bei der
Teilausgabe ausdrücklich Exitcode 2. Ein technischer Fehler endet
ungleich null. Ein Ordner mit `UNFERTIG` oder ohne verifizierbare
`SHA256SUMS` ist nicht als Ergebnis zu verwenden.

## Weg vom Text zu den Belegen

1. `index.html` lokal öffnen. Tabellen aus `haupttext/` und `anhang/`
   lassen sich in Word als Tabelle kopieren und bearbeiten. PDF ist
   vektorbasiert, PNG verwendet 320 dpi. Die Abbildungsdaten liegen
   getrennt als `digital/plot_*.csv` und JSON vor.
2. In `haupttext/textwerte.html` die Kennung `window.example.count`
   suchen. Die Zahl kommt aus `window_delta.200.AR1.negative`. Für den
   Nenner zählen nur Paare mit beiden Werten. In
   `digital/window_example.csv` stehen sämtliche geplanten Blöcke mit
   kurzen und langen Verwendungskennungen. Pro Zeile wird L₂₅ der
   kurzen Formel von L₂₅ der langen abgezogen. Nur Δ < 0 zählt als
   Verbesserung. Das Hauptraster hat für beide Formeln dieselben 1.024
   Zeiten. Bei einer fehlenden Auswahl bleibt Δ leer.
3. Umgekehrt über `digital/locations.csv` von der PDF-Seite, Zeile und
   Spalte im Layouttext zur möglichen Kennung navigieren. Dieser
   Suchindex markiert auch mehrdeutige Funde. Er beweist keine
   inhaltliche Zuordnung. `digital/comparisons.csv` enthält die expliziten
   Zell- und Textbezüge der geprüften Fassung, `pruefung/abgleich.html`
   die Abweichungen und fehlenden Belege. Textziele sind teils manuell
   lokalisierte, normalisierte Prüfangaben einschließlich Zahlwörtern.
   Sie sind ausschließlich Kontrollen. Gleiche Zahlen an anderen
   Stellen müssen separat geprüft werden.
4. Über `digital/uses.csv` mit der `use_id` zur `package_id` und über
   `digital/inputs.csv` zur Datei und zum Ausführungsstand gehen.
   `digital/formulas.json` bewahrt den geordneten Baum. Der
   Fallindex der Ausgabe heißt `digital/faelle.html`
   und verknüpft Formel, Grafik und Punktdaten einschließlich Ausfällen.
   Die Originalgalerien für H1 und Fenster sind im Transfer enthalten.
   Synthetische 25-ms-Seiten entstehen aus den gespeicherten
   Vorhersagen und den Originalbäumen mit getrennter Skalierung je
   Raster und ohne Verbindung über Definitionslücken hinweg.
5. `digital/catalog.csv` verzeichnet Datensätze und Spalten.
   JSON erhält die Datentypen einschließlich `null`. CSV verwendet
   UTF-8, Komma als Feldtrenner, Dezimalpunkt und rücklesbare
   Gleitkommazahlen. Leere numerische Felder bedeuten fehlend bzw.
   nicht anwendbar, abhängig vom Grundfeld und Versuchsplan.
   Verschachtelte Werte in CSV sind als JSON kodiert.
   `pruefung/status.json` dokumentiert Umgebung, Code, PDF und offene
   Punkte. Das Verzeichnis ist ein lokales Arbeitsprodukt. Das Format
   einer eventuellen digitalen IU-Abgabe ist noch offen.

## Berechnung und Aussagegrenzen

Die verlinkten [Einzelpläne und Befunde](study_synthesis.md) bestimmen
Richtung, Hauptendpunkt und Intervallregeln. Der Export verwendet die
gebundenen Lese-, Schätzer-, Struktur- und Statistikfunktionen erneut.
In der Ergänzung werden die ursprünglichen 200-Hz-Pakete am
Referenzpegel anhand aller übernommenen Felder abgeglichen. Der
250-Hz-Pegel mit σ = 0,05 bleibt getrennt. Fensterübernahmen müssen in
Identität, Kandidat, Kosten und Fehlern übereinstimmen. Eine identische
Baumform begründet keine gemeinsame Herkunft. Zeitaufwand der
Originalaufrufe und Abbrüche wird separat von den darin enthaltenen
Worker- und Fitzeiten gezeigt. Der Gesamtaufwand bezieht sich auf die
vier Serien einschließlich ihrer regulären Ausfälle.

Für die synthetischen Differenzen kontrolliert eine zweite Rechnung mit
exakten Brüchen die Operanden der gespeicherten Fehler und die Rundung
jeder vorgesehenen binären Subtraktion. Die Kontrollwerte in
`verify.py` dürfen keine Tabelleneingaben sein. Andere numerische
Vergleiche übernehmen die Grenzen aus den bisherigen Prüfprogrammen,
etwa 256 × Maschinenpräzision × max(1, |x|, |y|) für die unabhängigen
skalaren H1- und Fensterrechnungen. Direkte LU-Gegenrechnungen bleiben
separate Diagnosen. Die PDF-Druckprüfung verwendet die tatsächlich
angegebene Dezimalstelle, einschließlich des Exponenten.
Im Weißrauschvergleich der Tabelle 14 (PDF-Seite 49, Druckseite 43)
passen die drei Spalten des Entwurfs bei Druckpräzision zu K − O,
E64 − O und E512 − O. Die Überschriften verlangen E64 − O, E512 − O
und E4096 − O. Von 30 Werten weichen 28 ab, zwei Anzahlen stimmen
zufällig überein. Die Zuordnung steht in `digital/white_audit.csv`.
`haupttext/white_ordinary.html` berechnet die in den Überschriften
angegebenen Methoden. Auch die zugehörigen Textaussagen sind vor
Übernahme zu prüfen.

`digital/series_inventory.csv` erschließt die früheren Studien und
technischen Vorprüfungen im [Ergebnisindex](results_index.md).
Die Aufnahme im Verzeichnis ist keine erneute Rohdatenprüfung. Für
die [dauerhafte Sicherung](results_archiving.md) sind die Originale
und die unabhängige zweite Kopie separat nachzuweisen. Das
Ausgabeverzeichnis ersetzt keine der beiden Kopien.

## Erweiterung beim Schreiben

Neue Berechnungen in einem fachlichen Modul unter
`scripts/thesis_export/` ergänzen und in `pipeline.py` aufrufen.
`Book.data` hält die Einzelwerte, `Book.table` registriert jede
Zelle unter Tabellenkennung, stabilem Zeilenschlüssel und Spalte.
`Book.metric` erfasst zusätzliche Textangaben. `Book.figure` bekommt
die tatsächlichen Plotdaten und den Auswahlgrund. Eine neue
Manuskriptfassung benötigt eine geprüfte SHA-256-Zuordnung und passende
Leseregeln für geänderte Tabellen und Texte. Den Hash allein
auszutauschen genügt nicht. `Book.cell` nimmt nur Vergleichswerte auf.
Für fehlende Belege `Book.issue` mit genauem Prüfbedarf verwenden.
Die gemeinsame Darstellung liegt in `style.py`, Ausgabe und Prüflogik
in `views.py`, `manuscript.py` und `verify.py`.
