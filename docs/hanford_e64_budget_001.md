# Hanford O3b – E64 mit dem vollständigen Suchprofil 001

Festlegung vom 12.12.2026 vor dem ersten Start, Phase 7. Der [technische Vorlauf](hanford_pysr_technical_001_befund.md) fand nach zehn Iterationen auf denselben Entwicklungsdaten in allen vier E64-Fällen eine Formel mit höherem Trainingsverlust als die saubere Injektion. Hier wird geprüft, wie sich die freie Rekonstruktion bei größerem Budget verhält. Das ist eine Diagnose an einer einzigen Rauschrealisierung. Die spätere Fallstudie bleibt getrennt.

## Festgelegte Daten und Methoden

Der [Vorlauf mit Injektionen](hanford_o3b_vorlauf_001.md) und die [acht technischen Suchen](hanford_pysr_technical_001.md) legen Daten und Einheiten fest. Der Beginn liegt bei GPS 1260703630, die Abtastrate beträgt 4096 Hz. Je Signal enthält das 25-ms-Fenster die ersten 103 Werte des 205 Punkte langen 50-ms-Fensters. Dieselben separaten 64 s Rauschhintergrund liefern die beiden bereits bestimmten Gewichtungsmatrizen. Zeit in Sekunden seit Beginn, eine Einheit der Vorhersage entspricht 10⁻²⁰ Strain. Keine weitere Filterung, kein anderer Pegel und keine neue Schätzung. Die Reserve ab GPS 1260703638 bleibt für die Suchen ungenutzt.

Gebunden ist das [Vorlaufarchiv](results_index.md#hanford-o3b-freie-formelsuche-001) mit SHA-256 `da38500ac646a860203d2ec6b1cc77061e7167ecd390a438dea8e9e5b4ad5b87`. Aus ihm stammen die Datei `hanford-pysr-eingaben-001.npz` mit SHA-256 `159131c5817b830e127c7ec326de18e1685b04d463344123727d18f67585f43f` und die Vergleichstabelle `tasks.json` mit SHA-256 `28c706d5ae074ee8644bcb9ced630f0f2f748d50d9bda16b1139a1f76df82717`. Vor dem ersten Start werden alle Eingaben und Seeds gebunden. Die Suche erhält ausschließlich Zeit, verrauschte Beobachtung und die Kovarianz für das jeweilige Fenster.

## Vier Pakete mit jeweils vier frischen Suchen

| Signal, Phase null | Fenster | Seeds in fester Reihenfolge |
| --- | --- | --- |
| 200 Hz, 4 ms | jeweils 25 und 50 ms | 159810800, 889462860, 1586108337, 668049722 |
| 250 Hz, 6 ms | jeweils 25 und 50 ms | 1270129815, 8372531, 1609775466, 537961797 |

Der erste Seed ist je Signal der des technischen Vorlaufs. Die weiteren drei entstehen aus den ersten vier Bytes von SHA-256 über den ASCII-Text `hanford-e64-001/{f}/{i}` mit ganzzahliger Frequenz f in Hz und i von 2 bis 4, als vorzeichenlose Zahl in Big-Endian-Reihenfolge modulo 2147483647 plus eins. Es wird kein Suchzustand übernommen. Der Einzelvergleich mit gleichem Seed ist keine Garantie für identische frühe Suchschritte.

Ausführungsstand des Projekts ist `0879ee6ffa780cabff090887526da4cef9533185`. Der externe Treiber verwendet [run_confirmed_package](../src/ringdown_sr/confirmed_search.py) mit dem allgemeinen Profil `r4x1000-local300x5-v1`, 1.000 Iterationen je Worker, maximaler Komplexität 20, den Operatoren +, −, ×, /, exp, sin, cos und lokaler Optimierung 300/5. Für beide Fenster gilt derselbe reguläre Prüfer. Die Sonderbehandlung für zu breite Referenzintervalle des synthetischen 103-Punkte-Plans ist auf 205 Punkte nicht anwendbar. Ungeklärte Fehler brechen das betroffene Paket ab. Klassifizierte Ausfälle und die Auswahl unter verfügbaren Ergebnissen folgen dem allgemeinen Profil. Kein Austausch von Starts und keine Ersatzauswahl.

Die vier unabhängigen Pakete dürfen gleichzeitig laufen. Je Paket laufen vier Worker nacheinander auf derselben zugewiesenen CPU. Die numerische Umgebung muss innerhalb eines Pakets identisch sein. Zwischen Paketen ist nur die CPU-Zuordnung als Unterschied vorgesehen. Es gelten die vorhandenen Schutzgrenzen von 1.800 s je Worker und 7.800 s je Paket. Die CPU- und Workerzeiten werden getrennt von der verstrichenen Gesamtdauer erfasst.

## Bewertung

- Ein Paket liefert maximal eine Ausgabe nach kleinstem nativem gewichteten Trainingsverlust, dann Komplexität, dann Startreihenfolge. Alle 16 geplanten Starts sind mit Status auszuweisen. Das lesende Projektreplay und eine numerische Gegenrechnung prüfen Eingaben, Originalkandidaten, Auswahl und Fehler. Bei Abbrüchen werden die Teilbelege gesichert.
- Hauptdiagnose ist wie im Vorlauf der relative L2-Fehler der ausgewählten Kurve zur sauberen Injektion auf den ersten 103 Messpunkten. Die Nullkurve hat den Wert eins. Pro Signal und Fenster werden die Werte des Zehnerlaufs, des ersten neuen Einzelstarts und der Paketauswahl gegenübergestellt. Aus der Differenz zwischen Vorlauf und Paket allein lässt sich kein reiner Iterationseffekt bestimmen.
- Zusätzlich wird der Fehler der Originalformeln an den 1.024 unregelmäßigen Prüfzeiten des [synthetischen Hauptplans](main_study_plan.md#bewertung-primärkontraste-und-unsicherheit) auf den ersten 25 ms berechnet. Die Messpunktfehler im ganzen Fenster, die zugehörigen gewichteten relativen Fehler, die Korrelation zum ursprünglichen Rauschen auf den ersten 103 Punkten und der Trainingsverlust gegenüber Nullkurve und Injektion ergänzen das Bild. Maßstab für die Gewichtung ist die jeweilige gewichtete Signalnorm.
- Die vier ausgewählten Originalbäume werden für das ganze nominelle Fenster auf Definitionslücken und Zugehörigkeit zur einzelnen gedämpften Kosinusfamilie geprüft. Ein offener Nachweis bleibt offen. Kurven, vollständige Originalformeln, Messpunkte und je 4.097 äquidistante Darstellungswerte einschließlich beider Grenzen werden mit Einheiten archiviert. Nicht endliche Werte und nachgewiesene Polstellen werden kenntlich gemacht. Ein endliches Raster beweist keine Stetigkeit.
- Keine Nachanpassung, Auswahl nach sauberer Kurve oder Verallgemeinerung auf weitere H1-Zeiten. Das Ergebnis dient der Entscheidung über die weitere Vorverarbeitung. Es gibt keine automatische Wahl des günstigeren Fensters.
