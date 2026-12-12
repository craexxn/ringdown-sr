# Hanford O3b – was sich mit ausgelassenen Zeitblöcken ändert

12.12.2026, Phase 7. [Vorabfestlegung](hanford_preprocessing_002.md) ·
[Archiv und Prüfnachweis](results_index.md#hanford-o3b-vorverarbeitung-002)

**Die blockweise Schätzung verbessert die Kalibrierung, verfehlt aber
vier der 14 vorab festgelegten Bedingungen.** Damit endet die Erprobung
der linearen Vorhersage aus 64 Vorwerten. Wir empfehlen sie für die
Hanford-Fallstudie nicht als Standard.

## Gleiche Vorhersage, andere Gewichtung

Für die 128 bereits untersuchten Kontrollzeiten bleibt die Vorhersage
in beiden Varianten identisch. Nur beim Schätzen der Restkovarianz wird
jede Trainingszeile einmal mit einem Prädiktor ausgewertet, der ihren
Zeitblock und die Schutzabstände ausgelassen hat. Der Gesamt-RMS des
Kontrollrauschens bleibt damit bei 0,610 für 25 ms und 1,788 für 50 ms
in Einheiten von 10⁻²⁰ Strain.

Die Tabelle zeigt Mittelwerte. Für Q/N gelten 0,75 bis 1,25 und für z²
jeweils 0,60 bis 1,40. Werte außerhalb dieser Bereiche sind fett markiert.
Die Beträge aller zwölf vorzeichenbehafteten z-Mittel blieben unter 0,084
(Grenze 0,30). Die Entscheidung verwendet ungerundete Werte.

| Fenster | Restkovarianz | Q/N | z² konstant | z² 200 Hz | z² 250 Hz | Warnungen |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 25 ms | bisher | **1,261** | **1,602** | **1,579** | **1,412** | 4/7 |
| 25 ms | blockweise | 1,114 | **1,449** | 1,392 | 1,255 | 1/7 |
| 50 ms | bisher | **1,314** | **2,041** | **1,980** | **1,677** | 4/7 |
| 50 ms | blockweise | 1,172 | **1,787** | **1,845** | **1,534** | 3/7 |

Q/N erfasst die mittlere gewichtete Energie über alle Messrichtungen.
Ein passender Gesamtwert kann bei bestimmten Projektionen zu große
normierte Fehler verdecken. Gerade die konstante Richtung, die den
[Ausgangspunkt der Diagnose](hanford_e64_budget_001_befund.md) bildete,
ist bei beiden Längen auffällig. Bei 50 ms betrifft es auch beide
Ringdowns. Die Prüfungen teilen sich Kontrollzeiten und sind voneinander
abhängig. Vier Warnungen sind keine geschätzte Ausfallwahrscheinlichkeit.

Alle acht Teilmodelle mit 608 bis 731 Trainingszeilen und das volle
Modell mit 974 Zeilen wählten α = 3 × 10⁻⁶. Bei den Restmatrizen
ergab sich in beiden Varianten α = 3 × 10⁻⁷ für 25 ms und 3 × 10⁻⁶
für 50 ms. Der Rückgang der normierten Fehler passt zur Vermutung,
dass die Vorhersage auf ihren eigenen Trainingsdaten zu günstige Fehler
liefert. Die kürzeren Trainingszeiten der Teilmodelle, zeitlich veränderliches
Rauschen und die gemeinsame Validierung lassen keinen eindeutigen Schluss
auf die Ursache zu.

## Was bedeutet das für die Amplitude?

Für die beiden festen Einheitsringdowns ist der empirische Amplitudenfehler
der RMS von z/√I in 10⁻²⁰ Strain. Die Werte für 25 und 50 ms verwenden
getrennte Kovarianzschätzungen. Der modellierte Zusatzanteil
(I₂₀₅ − I₁₀₃)/I₂₀₅ verwendet zusammengehörig die 205er-Matrix und ihren
führenden 103er-Hauptblock.

| Restkovarianz | 200 Hz, 25 / 50 ms | Zusatzanteil | 250 Hz, 25 / 50 ms | Zusatzanteil |
| --- | ---: | ---: | ---: | ---: |
| bisher | 0,01244 / 0,01368 | 12,38 % | 0,01017 / 0,01064 | 14,26 % |
| blockweise | 0,01252 / 0,01405 | 13,58 % | 0,01025 / 0,01080 | 15,30 % |

Alle vier empirischen Amplitudenfehler sind nach der Umstellung leicht
größer. Das ist mit kleineren z² vereinbar, weil auch die modellierte
Information I abnimmt. Zum Beispiel fällt I bei 200 Hz und 50 ms von
10.588 auf 9.344 in inversen quadrierten Einheiten des skalierten Strain.
Weder der positive Zusatzanteil noch die Kalibrierung beantworten, wie
gut eine freie Suche die Kurve oder die Formel findet.
[Einordnung der Fensterlänge nach Siegel, Isi und Farr](hanford_preprocessing_001.md#hochpass-und-literatur)

## Konsequenz

Es folgt keine weitere Abstimmung an diesem Abschnitt. Den einfachen
Vorwertmittelabzug hatte bereits [Diagnose 001](hanford_preprocessing_001_befund.md)
wegen des größeren Rausch-RMS verworfen. Ein Hochpass würde neue Festlegungen
zur Modellantwort und zu den Rändern erfordern. Für die spätere begrenzte
Fallstudie bleibt die bisherige ungefilterte Messreihe eine nachvollziehbare
Referenz. Ihre Schwächen bei konstanten Abweichungen sowie die Warnung
für die konstante Projektion bei 50 ms auf dem Raster von 001 bleiben
auszuweisen. Das ursprüngliche E64-Raster ist davon zu unterscheiden.

Als Nächstes steht die getrennte Planung des synthetischen Fenstervergleichs
an. Die Festlegung der wissenschaftlichen H1-Versuche bleibt offen.
Es wurde keine Injektion oder Suche ausgeführt. Die Entwicklungsinjektion
und die Reserve gingen in keine Rechnung ein.

## Nachrechnung

Die [Implementierung](../scripts/hanford_blocked_prediction.py) verwendet
den unveränderten Archivleser und Schätzer aus 001.
[Referenzfälle](../tests/test_hanford_blocked_prediction.py) prüfen unter
anderem Zeilenausschluss, Schutzabstände, gemeinsame Vorhersage,
Warnschwellen und den Export mit synthetischen Daten.
Die [unabhängige Rechnung](../scripts/verify_hanford_preprocessing.py)
über SVD, erweiterte Ausgleichsprobleme und direkte lineare Gleichungen
bestätigte alle 13 Rasterentscheidungen, neun Vorhersagematrizen, 974
blockweise gebildeten Residuenvektoren, 512 Kontrollzeilen und Warnungen.
Der größte relative Kovarianzfehler in beliebiger Richtung blieb unter
2,58 × 10⁻⁹. Die größte absolute Differenz einer einzelnen z-Projektion
blieb unter 5 × 10⁻⁹. Der Vergleich mit dem ursprünglichen ZIP bestätigte
die gemeinsame Schätzung und den vollständigen linearen Vergleichsarm
einschließlich der 256 Kontrollzeilen exakt.

Zur optionalen Nachrechnung im sauberen Python-Checkout
`04d9e4057e9aef86a2f03298aa3850a3341e63ec` genügt das Messdatenarchiv.

```bash
set -euo pipefail
export OPENBLAS_CORETYPE=Haswell OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
archiv="$HOME/Downloads/hanford-messdaten-20261212-075225Z.zip"
ziel="$(mktemp -d)/diagnose"
uv run --locked --python 3.12.14 python scripts/hanford_blocked_prediction.py \
    --archive "$archiv" --output "$ziel"
(cd "$ziel" && sha256sum --check SHA256SUMS)
uv run --locked --python 3.12.14 python scripts/verify_hanford_preprocessing.py \
    --blocked --archive "$archiv" --result "$ziel"
printf 'Ausgabe in %s\n' "$ziel"
```

Der zusätzliche exakte Abgleich verwendet am letzten Python-Aufruf
`--reference "$HOME/Downloads/hanford-preprocessing-001.zip"`.
Für neu berechnete Ergebnisse können andere Prozessoren oder Bibliotheken
die letzten Stellen ändern. Der Archivabgleich bleibt exakt. Die davon
getrennte Gegenrechnung nutzt die vorab festgelegten numerischen Grenzen.

`summary.json` enthält die vollständigen Zahlen der `diagnostic.pdf`,
Raster, Blockgrenzen und Warnungen. `controls.csv` liefert alle Einzelwerte.
`start_sample` zählt den ersten Analysewert ab GPS 1260703366, beginnend
bei null. `matrices.npz` enthält die 13 Kovarianzen, neun Prädiktoren
und die blockweisen Trainingsresiduen. `run.json` dokumentiert
Ausführungsstand und Kosten. Alle fünf Dateien sind in `SHA256SUMS` gebunden.
