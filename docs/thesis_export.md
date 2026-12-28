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

## Den eigenen Entwurf abgleichen

Die nachträgliche Prüfung erweitert die Teilausgabe aus PR 129. Die beiden
Abläufe und ihre Befunde bleiben getrennt. Der [Ergebnisindex](results_index.md)
belegt den ursprünglichen Ausführungszeitpunkt je Serie. Die Spalten
`execution` und `controller` in `digital/inputs.csv` sowie der Prüfstand
`code.commit` in `pruefung/status.json` unterscheiden Ausführung, Steuerung
und Nachrechnung. Die Fassung wird über Dateiname und SHA-256 bezeichnet.
Das Datum der Niederschrift und das Prüfdatum zusammen mit dem jeweiligen
lokalen Bericht ablegen. Ein Zeitstempel im Word-Paket belegt keine
wissenschaftliche Entscheidung.

### Erster Durchgang auf Manjaro

Im Git-Arbeitsverzeichnis mit Bash, uv, Git, Poppler und einem frischen
Ziel arbeiten. Die [Eingaben](#eingaben-auf-manjaro) bleiben unverändert.
`--check-inputs` prüft alle registrierten Identitäten und nennt fehlende
bzw. falsch zugeordnete Dateien getrennt. Bei einer fehlerhaften oder
fehlenden Pflichtdatei erst die konkret betroffene Datei aus der Ablage
wiederherstellen. Der Export mit vier Transfers funktioniert ohne
Zusatzarchive, der Nachweisumfang verringert sich entsprechend.

```bash
arbeit="${RINGDOWN_ARBEIT:-$HOME/Ringdown/Manuskript}"
eingaben="${RINGDOWN_BELEGE:-$HOME/Ringdown/Belege}"
docx="$arbeit/Masterarbeit.docx"
pdf="$arbeit/Masterarbeit.pdf"
exporter=(uv run --locked --python 3.12.14 python scripts/export_thesis.py)
lauf=$(mktemp -d "$HOME/Ringdown/Pruefung-XXXXXXXX")
ausgabe="$lauf/Ausgabe"
"${exporter[@]}" --input "$eingaben" --check-inputs
"${exporter[@]}" --docx "$docx" --manuscript "$pdf" --inventory "$lauf/Inventar"
```

Zuerst in `Inventar/fundstellen.csv` Kapitel, Absatz und Text, Tabellenkopf,
Zeile und Spalte bzw. Bild mit Word vergleichen. Die physische PDF-Seite
zählt ab dem Deckblatt. Das Inventar entsteht vor der Berechnung, auch
ohne ein einziges Archiv. Zum Hinzufügen der fachlichen Bezüge die
Vorlage `Inventar/zuordnung.json` außerhalb des Git-Baums als
`$arbeit/zuordnung.json` bearbeiten. Eine bereits geprüfte Zuordnung für
genau diese Fassung kann direkt verwendet werden. Ohne Zuordnung die
Option `--bindings` weglassen. Die Kennzahlen und Einzelrechner stehen
trotzdem zur Verfügung. Bloße Kandidaten bleiben offen.

```bash
optionen=(--input "$eingaben" --docx "$docx" --manuscript "$pdf" --bindings "$arbeit/zuordnung.json")
"${exporter[@]}" "${optionen[@]}" --output "$ausgabe" --repeat "$lauf/Gegenprobe"
"${exporter[@]}" --verify "$ausgabe"
"${exporter[@]}" --compare "$ausgabe" "$lauf/Gegenprobe"
"${exporter[@]}" --inspect "$ausgabe" --key 'white_ordinary.200.Ref.median_e64'
"${exporter[@]}" --inspect "$ausgabe" --key 'window_delta.200.AR1.negative'
"${exporter[@]}" --inspect "$ausgabe" --key 'h1.rank.before'
"${exporter[@]}" --require-complete "$ausgabe"
```

`index.html` lokal öffnen und **Eine Angabe selbst prüfen** wählen.
Die [drei vollständigen Beispiele](thesis_recalculation.md) zeigen
Einzelrechnung, Tabellenkalkulation und Gegenprüfung. Die Suche erfasst
Wortlaut, Kennung, Fall, Tabelle und Abbildung. In der Detailansicht die
Lesestelle mit dem PDF vergleichen. In `pruefung/checkliste.csv`
(UTF-8, Semikolon als Feldtrenner) sind auch nicht verknüpfte Angaben
enthalten. Kombinationszellen haben mehrere Zeilen. Die CSV-Dateien in
`pruefung/einzelwerte` und `digital` verwenden Komma als Feldtrenner und
Dezimalpunkt. Textspalten beim Import als Text markieren, insbesondere
Brüche, Datumsangaben und Formeln. JSON bewahrt die Datentypen.

Im Schreiballtag genügt eine Ausgabe ohne `--repeat`. `--verify` kontrolliert
technische Integrität, die registrierten Quellen und die erneute Ableitung
von Fundstellen, Vergleichen, Rechenwegen und Status. Das ist keine
digitale Signatur. Bei Verdacht auf einen vollständig neu konstruierten
Belegbestand die Originale gegen den unabhängigen Index prüfen und die
Ausgabe mit vertrauenswürdigem Code neu erzeugen. `--compare` vergleicht
den gesamten Bestand zweier getrennter Ausgaben unter gleicher Umgebung.
Ein bytegleicher Export ist eine Reproduzierbarkeitskontrolle.
`--inspect` führt die jeweilige Einzelrechnung aus den gebundenen
Operanden erneut aus. Es akzeptiert auch die Fundstellen-ID. Status 2
bezeichnet einen fachlich offenen Befund, Status 1 einen technischen
Fehler. Bei ungültiger Befehlszeile zeigt die Argumentprüfung die
Benutzung. `UNFERTIG` und eine fehlende oder widersprüchliche
Prüfsummenliste schließen die Verwendung aus.

### Fundstellen und Prüfvermerke

Aus einer Word-Datei lassen sich auch ohne PDF Tabellen, Text, Fußnoten,
Formeln und eingebettete Bilder untersuchen. Ohne Word liefert das PDF
Seitenkandidaten mit weniger Struktur. Ohne Dokumente bleibt die fachliche
Auswertung möglich. Für die Schlussprüfung sind beide Dateien nötig.
Die automatische Zuordnung setzt übereinstimmende längere Textanker
(mindestens vier Fünftel der geprüften längeren Standardabsätze) und
keinen erkannten Widerspruch voraus. Das ist eine Heuristik. Abweichende
Umbrüche, Formelsatz, PDF-Schriften, Vektoren und nicht eindeutig
lokalisierte Stellen brauchen Sichtkontrolle. Die PDF-Seitenbilder dienen
der Prüfung der sichtbaren Fassung. Word- und neu erzeugte Bilder werden
mit Bildgröße, Dateihash, Pixelvergleich und Prüffrage gegenübergestellt.
Auch pixelgleiche Abbildungen fachlich einschließlich Teilbildern, Achsen,
Einheiten und Rechten kontrollieren. Der Erzeugungsbefehl ist der
Exportaufruf oben. Der jeweilige Plot verweist auf Auswahlregel und
`digital/plot_*.csv`. Die Originalbäume stehen in `digital/formulas.json`.

Die folgenden Felder sind eine künstliche Illustration. Die tatsächliche
Zuordnungsdatei benötigt den Hash aus dem Inventar. `id` und `anchor`
stammen aus derselben Zeile, `key` aus `digital/metrics.json`.

```json
{
  "docx": "<SHA-256>",
  "bindings": [
    {"id": "<Fundstelle>", "anchor": "<Kontext>", "key": "<Kennzahl>"}
  ],
  "additions": []
}
```

- Der Kontext umfasst unter anderem Abschnitt, Wortlaut, explizite
  Überschriften, Zeilenwerte, Einheit und Bildidentität. Bei Kombinationszellen
  zwei Einträge mit `transform` gleich `left` bzw. `right` anlegen. Für
  separat gedruckte Bruchbestandteile gilt `part` gleich `numerator` oder
  `denominator`. `footnote` kennzeichnet nur eine Fußnotenmarke,
  `minus` mit begründender `note` eine binäre Subtraktion vor einer
  positiven Konstante. `na` bleibt auf tatsächlich ungeplante Zellen
  beschränkt. `unit` ergänzt fehlende Einheiten. Prozent und Prozentpunkte
  sind verschieden.
- Für Bilder statt `key` die Felder `plot`, `image_sha256` und `panels`
  mit fachlichem Bezug, eingebetteter Bildidentität und Teilbildzuordnung
  eintragen. Das Bild allein belegt keine Übereinstimmung der Achsen.
  Bei Wortbehauptungen beschreibt `condition` die zu prüfende Aussage.
  Für eine strikte untere Schranke ist `relation` gleich `gt` erforderlich,
  für den Einschluss von null `contains_zero`. Vorzeichen, Bruchteile und
  Zählwerte werden getrennt von der Druckrundung geprüft. Gleitkommazahlen
  werden für die Druckprüfung auf die aus Mantisse und Exponent gelesene
  Dezimalstelle gerundet. Bei einem exakten Gleichstand gilt die gerade
  Endziffer. Abweichende Druckkonventionen, gerundete Null und unklare
  Lesarten manuell untersuchen.
- Übersehene Stellen in `additions` mit eigener eindeutiger `id`, `section`
  aus dem Inventar, `text`, `printed`, `reason`, `person`, `date`,
  `evidence` und `source` (Dokumenthash) ergänzen. Nach dem Export die
  Kennung samt Anker aus der Prüfliste zuordnen. Das optionale Feld
  `worklist` enthält lokale Hinweise einer Tabellenkalkulation und wird
  getrennt in `digital/arbeitsliste.csv` ausgegeben. Daraus fließen keine
  Zahlen in die Rechnung ein.

Nach Prüfung im eigenen Namen kann eine **separate lokale JSON-Liste**
über `--reviews "$arbeit/vermerke.json"` eingebunden werden. Jeder
Eintrag enthält `id`, `scope` aus `pruefung/status.json`, `decision`,
`person`, `date` im Format JJJJ-MM-TT, `reason` und `evidence`. Den
konkreten Beleg mit Pfad, Version und eigener Rechnung benennen. Keine
Prüfung wird automatisch im Namen einer Person abgezeichnet.

| Kennung | Entscheidung | Erforderliche Prüfung |
| --- | --- | --- |
| ungebundene Stelle | `exclude` | begründete Ausnahme, etwa literarische Quelle, rein redaktionelle Zahl oder kontrollierter Verweis |
| gebundenes Bild | `visual` | inhaltliche und visuelle Kontrolle einschließlich Teilbildern |
| Aussage | `confirmed` | zusätzlich `population`, `counterexamples` und `limitations`, mit belastbarem Rechenweg |
| Zahl ohne separaten Rechner | `recalculated` | zusätzlich `operands`, `method`, `results` als Objekt mit Kennzahlen und ungerundeten Ergebnissen der externen Gegenrechnung |
| `section:` gefolgt vom Abschnitt | `checked` | Vollständigkeit prüfen, auch Überschriften ohne Inhalt |
| Kennung aus `warning_ids` oder `issue:methods_sources` | `checked` | jeweiliger Lesebefund oder Prüfung an der Originalquelle |
| `issue:aborted_001` | `unused` | nur nach belegter Nichtverwendung der offenen Zeitangabe, fehlende Zeit bleibt unbekannt |
| `backup` | `backup` | unabhängige Kopie gesondert nachgewiesen |
| `final` | `final` | persönliche Feststellung der Schlussfassung |

Die Bestätigungen sind an Dokumente, Zuordnungen, Belege, Rechenregeln,
Code und Umgebung gebunden. Die Statusdatei zählt Fundstellen und
unterschiedliche Kennzahlen, Abweichungen und Rechentiefe getrennt.
Ein verglichener Bericht kann trotz passendem Druckwert offen bleiben.
Für `--require-complete` müssen alle Einzelstellen und Abschnittskontrollen
abgeschlossen, alle erforderlichen Belege und Warnungen geklärt, beide
Fassungen zugeordnet und die Schlussfassung benannt sein. Veraltete
Vermerke und unklare Zuordnungen sperren den Abschluss. Die unabhängige
Archivkopie ist ein eigener Sicherungsstand. Die historische Ausgabe
aus PR 129 bleibt fachlich offen.

### Korrektur oder nächste Fassung

Den früheren Ordner mit den ursprünglichen Dokumenten und Vermerken
aufbewahren. In `pruefung/abweichungen.html` alle betroffenen Verwendungen
und die ungerundeten Operanden prüfen. Nach eigener Änderung der Arbeit
die Word-Felder aktualisieren und das PDF neu erzeugen.

```bash
vorher="$ausgabe"
neu=$(mktemp -d "$HOME/Ringdown/Revision-XXXXXXXX")
"${exporter[@]}" --docx "$docx" --manuscript "$pdf" --previous "$vorher" --inventory "$neu/Inventar"
```

In `pruefvorschlaege.json` stehen frühere Zuordnungen mit einem
Kontextvergleich, soweit vorhanden. Nach Kontrolle nur zutreffende
Einträge in die neue `zuordnung.json` übertragen, neue und geänderte
Stellen ergänzen. Keine früheren Prüfvermerke übernehmen.

```bash
"${exporter[@]}" --input "$eingaben" --docx "$docx" --manuscript "$pdf" \
  --bindings "$neu/Inventar/zuordnung.json" --previous "$vorher" --output "$neu/Ausgabe"
"${exporter[@]}" --verify "$neu/Ausgabe"
```

`digital/revision.csv` unterscheidet neue, entfallene, geänderte und
verschobene Vorkommen sowie behobene und verbleibende Befunde. Ändert
Word eine Absatzkennung oder die Tokenposition, kann eine Verschiebung
als Entfall und Neuzugang erscheinen. Das Paar manuell prüfen.
Ein Altbericht ohne Word-Anker erlaubt nur den Vergleich fachlicher
Schlüssel. Die damalige Spaltenverschiebung darf nur anhand der sichtbaren
neuen Köpfe, des gesonderten Pegels und der einzelnen Blöcke beurteilt
werden.

### Technische Gegenproben

Alle Testdokumente in Git sind künstlich. Die folgenden Tests sind
über `uv run --locked pytest -q tests/test_thesis_*.py` ausführbar.

| Tests unter `tests/` | Abgedeckte Gegenbeispiele |
| --- | --- |
| `test_thesis_word.py` | verbundene Zellen, Kopfwechsel, Vorzeichen, fehlende oder geänderte Fassung, Felder, Noten und Formelzeichen |
| `test_thesis_ledger.py` | vollständiger kleiner Erfolgsfall, neue Aussage, fehlende Belege, falsches Bild, alter Vermerk, Einheiten, Nenner, Grenzen der Rundung und nachträglich neu versiegelter falscher Status |
| `test_thesis_operands.py` | zufällig gleiche Werte bei vertauschter Methode oder vertauschtem Pegel, verschobene Operanden bei gleicher Differenz, doppelte Fälle, fehlende Partner, Kontrollraster und Informationsanteil |
| `test_thesis_plan_checks.py`, `test_thesis_pilot_checks.py`, `test_thesis_contrast_checks.py` | Planwerte, Pilotkriterien, Intervall und Einzelkontraste |
| `test_thesis_structural_checks.py`, `test_thesis_hanford_figures.py`, `test_thesis_extra_cells.py` | geordnete Bäume, Struktur, Definitionslücken, Bildbezug und Gruppennenner |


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

**Historische Fassung vom 21.12.2026**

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
in `views.py`, `reader_views.py`, `reader.js`, `ledger.py` und `verify.py`.
Die historische PDF-Zuordnung bleibt in `manuscript.py`. Neue Rechenwege
in `reading.build` und `reading.recalc` registrieren. Die einzelnen
Operanden und unabhängigen Tests dabei gemeinsam mit der Regel ergänzen.
