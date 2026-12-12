# Hanford O3b – was die 64 Vorwerte im Dezemberabschnitt leisten

12.12.2026, Phase 7. [Festlegung und Literatur](hanford_preprocessing_001.md) ·
[Archiv und Prüfnachweis](results_index.md#hanford-o3b-vorverarbeitung-001)

**Den Abzug des Vorwertmittels verwerfen wir als Empfehlung für die
gemeinsame Vorverarbeitung.** Er erhöhte den Effektivwert des Rauschens
bei beiden Fensterlängen. Eine lineare Vorhersage aus denselben 64 Messungen
verringerte sowohl den Versatz als auch die Schwankung innerhalb der Fenster.
Ihre geschätzte Kovarianz bewertete die verbleibenden Schwankungen jedoch
zu stark. Damit steht die Methodenentscheidung vor der freien Suche weiter aus.

## Rauschen nach dem Abzug

Jede Zeile fasst dieselben 128 Kontrollzeiten im Dezember 2019 zusammen.
Die drei Spalten mit Effektivwerten (RMS) haben die Einheit 10⁻²⁰ Strain.
Der Gesamt-RMS zum Quadrat ist die Summe der Quadrate aus dem RMS der
Fenstermittel und dem RMS nach Zentrierung innerhalb jedes Fensters.
Die Zentrierung dient ausschließlich der Beschreibung der Schwankungen.

| Fenster | Verfahren | RMS der Mittel | Zentrierter RMS | Gesamt-RMS | Änderung des Gesamt-RMS gegenüber roh |
| --- | --- | ---: | ---: | ---: | ---: |
| 25 ms | Rohdaten | 7,593 | 3,507 | 8,364 | – |
| 25 ms | Vorwertmittel | 8,973 | 3,507 | 9,634 | +15,2 % |
| 25 ms | Lineare Vorhersage | 0,460 | 0,401 | 0,610 | −92,7 % |
| 50 ms | Rohdaten | 6,237 | 6,003 | 8,656 | – |
| 50 ms | Vorwertmittel | 12,032 | 6,003 | 13,446 | +55,3 % |
| 50 ms | Lineare Vorhersage | 1,376 | 1,143 | 1,788 | −79,3 % |

Das Mittel über die letzten 15,625 ms vor dem Start ist hier ein schlechter
Schätzer für das Niveau im anschließenden Fenster. Alle Unterschiede
zwischen den Messwerten innerhalb eines Fensters bleiben beim Abzug einer
Konstanten gleich. Entsprechend liegen in der Grafik die Punkte der ersten
beiden Verfahren für den zentrierten RMS übereinander. Die lineare Vorhersage
liefert dagegen für jeden Zeitpunkt einen eigenen Wert aus den Vorwerten.
Der größere Rest bei 50 ms ist mit der zunehmenden Vorhersagedauer vereinbar.

## Kalibrierung der Gewichtung

Gezeigt sind Mittelwerte auf der getrennten Entwicklungskontrolle.
Für Q/N gilt der Orientierungsbereich 0,75 bis 1,25 und für die quadrierten
Projektionen z² jeweils 0,60 bis 1,40. Auffällige Mittel sind fett markiert.
Die Beträge aller 18 vorzeichenbehafteten z-Mittel blieben unter 0,19
(Grenze 0,30). Die gemeinsame Matrix für die Vorhersage verwendete α = 3 × 10⁻⁶.
Für alle sechs Restmatrizen wählte die Validierung das jeweils kleinste
zulässige α. Keine der sieben Schätzungen fiel aus.

| Fenster | Verfahren | α | Q/N | z² konstant | z² 200 Hz | z² 250 Hz |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 25 ms | Rohdaten | 10⁻⁶ | 0,966 | 1,325 | 1,207 | 0,984 |
| 25 ms | Vorwertmittel | 10⁻⁶ | 0,954 | 1,260 | 1,216 | 0,964 |
| 25 ms | Lineare Vorhersage | 3 × 10⁻⁷ | **1,261** | **1,602** | **1,579** | **1,412** |
| 50 ms | Rohdaten | 3 × 10⁻⁶ | 0,907 | **1,510** | 1,114 | 0,899 |
| 50 ms | Vorwertmittel | 3 × 10⁻⁶ | 0,769 | 1,277 | 0,782 | 0,626 |
| 50 ms | Lineare Vorhersage | 3 × 10⁻⁶ | **1,314** | **2,041** | **1,980** | **1,677** |

Auch die Rohdaten zeigen bei 50 ms eine Warnung in der konstanten Richtung.
Diese Prüfrichtung ist neu. Wegen der 64 Vorwerte beginnt die Analyse
15,625 ms später als im [technischen Vorlauf](hanford_o3b_vorlauf_001_befund.md).
Zudem liefern die gepaarten Blöcke 974 Trainingszeilen je Länge. Der
frühere Kontrollentscheid bleibt auf sein damaliges Raster bezogen.

Der Abzug des Vorwertmittels verstärkt die Gewichtung konstanter Fehler
trotz des höheren Gesamt-RMS. Für die konstante Eins steigt I bei 25 ms
von 0,316 auf 32,75, bei 50 ms von 0,716 auf 34,14. Die lineare Vorhersage
erhöht I sogar auf 8405 und 8570. Diese große Richtungspräzision bedarf
wegen der erhöhten z²-Werte einer kritischen Prüfung. Eine Multiplikation
von C mit einem einzigen positiven Faktor würde alle E64-Verluste gleich
skalieren und ihre mathematische Reihenfolge beibehalten. Die unterschiedliche
Kalibrierung der Richtungen bliebe bestehen.

## Was die zusätzlichen Messpunkte aussagen

Die Amplitudenfehler sind die empirischen RMS von z/√I in 10⁻²⁰ Strain bei
vorgegebener Wellenform. Die beiden Fehlerwerte pro Signal benutzen jeweils
die eigene Schätzung für 25 und 50 ms. Der modellierte Zusatzanteil benutzt
dagegen nur die gemeinsame 205er-Matrix und ihren führenden 103er-Hauptblock.

| Verfahren | 200 Hz, 25 / 50 ms | Zusatzanteil | 250 Hz, 25 / 50 ms | Zusatzanteil |
| --- | ---: | ---: | ---: | ---: |
| Rohdaten | 0,01403 / 0,01448 | 8,07 % | 0,01039 / 0,01053 | 10,08 % |
| Vorwertmittel | 0,01388 / 0,01392 | 5,94 % | 0,01038 / 0,01034 | 7,45 % |
| Lineare Vorhersage | 0,01244 / 0,01368 | 12,38 % | 0,01017 / 0,01064 | 14,26 % |

Die modellierte Zusatzinformation ist in jeder Zeile positiv. Die empirischen
Fehler der Amplitudenschätzung werden beim Übergang zu 50 ms in fünf der sechs
Paare größer. Auch der große Rückgang des Gesamt-RMS unter linearer Vorhersage
überträgt sich nur begrenzt auf diese Fehler. Eine Aussage über die Güte
freier Formeln oder die Sättigung der Information nach 50 ms folgt daraus
nicht. [Einordnung zu Siegel, Isi und Farr](hanford_preprocessing_001.md#hochpass-und-literatur)

## Entscheidung vor weiteren Suchen

Die lineare Vorhersage und die Schätzung der Restkovarianz verwenden dasselbe
Training. Das kann die Trainingsresiduen künstlich verkleinern. Auch die
Validierung geht in beide Schätzungen ein. Zeitliche Änderungen im Rauschen
und die begrenzte Zahl von Zeilen sind weitere mögliche Gründe für die
Abweichungen. Die vorliegende Kontrolle trennt diese Erklärungen nicht.

**Empfehlung zur Entscheidung** ist ein einzelner Test, der die
Restkovarianz aus Vorhersagefehlern auf jeweils ausgelassenen Zeitblöcken
des Trainings schätzt. Dafür müssen Blockteilung, Schutzabstände, Bindung
der Vorhersage und Vergleichskriterien vorab festgelegt werden. Der Vorteil
liegt in der Prüfung des Effekts der doppelten Trainingsnutzung. Der Preis
sind kürzere Trainingszeiten je Teilmodell und mögliche Unterschiede zum
auf allen 64 s trainierten Modell. Alternativ kann man die Entwicklung hier
beenden und die Grenzen der Rohdatengewichtung dokumentieren. Ein Hochpass
würde zusätzlich eine Änderung der Modellbewertung und Randbehandlung
erfordern. Ein Durchsuchen von Grenzfrequenzen, α-Rastern oder neuen
Kontrollzeiten am selben Befund ist nicht vorgesehen.

Die 128 Zeitpunkte gehören zu einer früher explorierten Epoche. Sie sind
keine 128 unabhängigen Detektorepochen. Die elf Freigaben in den verwendeten
Rollen wurden am gebundenen Archiv geprüft. Die Entwicklungsinjektion und
die Reserve wurden nicht ausgewertet. Es gab keine neue Injektion und
keinen Suchstart. Der vorgeschlagene nächste Test ist noch nicht beschlossen.

## Nachweise

Die unabhängige SVD-Rechnung bestätigte die sieben Rasterentscheidungen
und die direkte GLS-Rechnung alle 768 Kontrollzeilen. Die maximale relative
Abweichung der Kovarianzen in beliebiger Richtung betrug 2,58 × 10⁻⁹
(aufgerundet). Die größte absolute Differenz einer einzelnen z-Projektion
lag unter 5 × 10⁻⁹. [Prüfverfahren und Grenzen](hanford_preprocessing_001.md#unabhängige-numerische-gegenrechnung)

Das PDF zeigt die analytische Kontrolle und alle Kontrollfenster.
Die [Übersicht](../scripts/plot_hanford_preprocessing.py) stellt die RMS-Werte
und Kalibrierung gemeinsam dar. Ihre vollständigen Zahlen liegen in
`results/summary.json` des Nachweispakets. Nach der
[Nachrechnung](hanford_preprocessing_001.md#nachrechnung) lässt sie sich
mit folgendem Befehl in einer neuen Datei erzeugen.

```bash
uv run --locked python scripts/plot_hanford_preprocessing.py "$ziel/summary.json" "${ziel}-uebersicht.png"
```
