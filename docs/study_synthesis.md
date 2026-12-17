# Gesamtauswertung der vier Versuchsserien

[Phase 7](ringdown_recovery_roadmap.md) · 17.12.2026 · [Originalbelege und Archivstand](results_index.md)

**Unter AR(1) ging die genauere Kovarianzschätzung nur in einem Teil der
Paare mit einer besseren freien Rekonstruktion einher.** Bei 200 Hz und
bekannter Kovarianz verringerte das längere Suchfenster unter AR(1) den
mittleren Fehler auf den ersten 25 ms. Für 250 Hz ist der Vergleich
unvollständig. In Hanford lag der Fehler mit geschätzter Gewichtung
häufig unter dem der ungewichteten Suche.
Dennoch lagen bei 25 ms nur zwei der 28 freien Ausgaben unter dem Fehler
der Nullkurve. Keine der ausgewählten Formeln der vier Serien stellt exakt
einen einzelnen gedämpften Kosinus dar.

Diese Zusammenführung verwendet die festgelegten Auswertungen. Die
Einzelberichte enthalten die vollständigen Vergleiche, Verweise auf die
Originalformeln, Grafiken, Plotdaten, Nachprüfungen und Kosten. Es gibt
weder eine neue Formelauswahl noch einen gemeinsamen statistischen Test.

## Vergleichsgrundlage und Bezug zum Exposé

- Beide Signale haben Phase null, 200 Hz und 4 ms bzw. 250 Hz und 6 ms.
  Frequenz und Dämpfungszeit ändern sich zusammen. Ein Unterschied zwischen
  den Signalen lässt sich daher keiner der beiden Größen allein zuschreiben.
  Bei 4096 Hz enthalten die Suchfenster 103 bzw. 205 Messpunkte. Bei
  Verlängerung bleiben Signalbeginn, Amplitude, die ersten 103 Werte und
  die vier Suchseeds innerhalb eines Paars gleich.
- Die synthetischen Serien verwenden dieselben 80 Blöcke, je Signal 30 mit
  stationärem gaußschem AR(1)-Rauschen (ρ = 0,65) und zehn mit weißem
  gaußschem Rauschen. Methoden teilen die Beobachtung, Pegel die standardisierte
  Rauschziehung. Die statistische Einheit ist der Block. Vier PySR-Starts
  ergeben gemeinsam höchstens eine Auswahl.
- Das [Suchprofil](main_study_plan.md) umfasst 4 × 1.000 Iterationen,
  maximale Komplexität 20 und lokale Konstantenoptimierung 300/5. Innerhalb
  jedes Pakets entscheidet der kleinste native Trainingsverlust, bei
  Gleichstand Komplexität, Mitgliedsreihenfolge und Kandidatenindex.
  Die saubere Injektion dient der Bewertung und bleibt bei der Auswahl außen vor.
- O minimiert die gewöhnliche mittlere quadratische Abweichung. K verwendet
  die bekannte synthetische Kovarianz in der freien Suche. E64, E512 und
  E4096 verwenden geschätzte Kovarianzen. Die Zahlen bezeichnen Sekunden
  **Schätzertraining**. Synthetisch sind die Trainingsabschnitte verschachtelt,
  zusätzlich gibt es separat 128 Validierungs- und 256 Kontrollfenster je Block.
- L₂₅ ist die euklidische Norm des Fehlers relativ zur Norm der sauberen
  Injektion auf 1.024 vorab festgelegten unregelmäßigen Prüfzeiten in den
  ersten 25 ms. Die Nullkurve hat L₂₅ = 1. Das ist ein Bezugspunkt. Auch ein
  kleiner Wert garantiert weder Stetigkeit noch einen kleinen Fehler über
  das ganze Intervall. Die langen Formeln werden zusätzlich über 50 ms bewertet.

## Wie viel bringt die Rauschgewichtung?

In der [Hauptserie 002](main_study_results_manjaro_002.md) war bei Amplitude 1
die marginale Standardabweichung σ = 0,05 für beide Signale gleich.
Damit betrug das Verhältnis R der mittleren Signalleistung zur Rauschvarianz
bei 200 Hz rund 18,494 und bei 250 Hz rund 26,089. R ist von der optimalen
Signal-Rausch-Relation der Gravitationswellenanalyse zu unterscheiden.

Unter AR(1) lagen die Gruppenmediane von L₂₅ zwischen 0,14728 und 0,17105
bei 200 Hz sowie 0,10782 und 0,13510 bei 250 Hz. Die folgende Tabelle
zeigt die **sekundären gepaarten** Vergleiche aus 002. Für Δ = L₂₅(gewichtet)
− L₂₅(O) begünstigen negative Werte die Gewichtung. Nenner sind verfügbare
Paare von jeweils 30 geplanten. Median und Mittel beziehen sich auf die
Differenzen innerhalb der Blöcke.

| Hz | Gegen O | Δ < 0 | Median Δ | Mittel Δ |
| ---: | --- | ---: | ---: | ---: |
| 200 | K | 17/30 | −0,00342 | +0,06281 |
| 200 | E64 | 14/28 | −0,00120 | +0,15461 |
| 200 | E4096 | 17/30 | −0,00760 | +0,08419 |
| 250 | K | 24/30 | −0,01972 | −0,01872 |
| 250 | E64 | 23/30 | −0,01349 | +0,00102 |
| 250 | E4096 | 22/30 | −0,01669 | +3,2484 × 10⁹ |

Bei 250 Hz verringerte K den Fehler in 24 Paaren und auch im Mittel.
E4096 war in 22 Paaren besser als O, doch ein einziger Extremfall dominiert
den Mittelwert. Bei weißem Rauschen skaliert K den gewöhnlichen Verlust
mit einem positiven konstanten Faktor. Die [Skalierungsprüfung](white_loss_scaling.md)
zeigt, warum trotzdem verschiedene Suchverläufe möglich sind.

## Wie wirken Hintergrunddauer und Rauschpegel?

**Hauptserie.** Bei 4096 gegenüber 64 s sank der relative Frobeniusfehler
der geschätzten Kovarianz in allen 60 AR(1)-Blöcken. Der primäre Vergleich
D = L₂₅(E4096) − L₂₅(E64) fiel bei 200 Hz in 12/28 und bei 250 Hz in
16/30 Paaren negativ aus. Bei 200 Hz fehlen zwei E64-Ausgaben. Bei
250 Hz umfasst das approximative 97,5-%-Intervall für den Mittelwert
die Null. Seine Aussagekraft leidet unter der extremen Schiefe.

**[Ergänzung](main_study_matrix_results_manjaro_001.md).** Erst die
[gemeinsamen Pegel](main_study_matrix_supplement.md) R ≈ 18,494 und 4,6235
erlauben den Vergleich beider Signale bei jeweils gleichem R. Beim
zweiten Pegel vervierfacht sich die Varianz. Die mediane gepaarte Zunahme
von L₂₅ bei stärkerem Rauschen betrug über die beiden Signale und drei
Schätzdauern unter AR(1) 13,33 bis 16,86 Prozentpunkte, unter weißem
Rauschen 7,21 bis 12,74 Prozentpunkte.

Bei stärkerem AR(1)-Rauschen sank der Matrixfehler bei jedem Schritt von
64 über 512 auf 4096 s in allen 60 Blöcken. Für die primäre Wechselwirkung
D(stärker) − D(Referenz) ergab sich bei 200 Hz ein Mittel von +0,04032
(28/30, deskriptiv), bei 250 Hz −0,02449 (30/30, approximatives
97,5-%-Intervall [−0,35259, +0,30361]). Ein größerer Rekonstruktionsgewinn
durch längeren Hintergrund bei stärkerem Rauschen bleibt ebenso offen
wie die Gleichwertigkeit beider Dauern.

## Was ändert ein längeres Suchfenster?

Der [synthetische Vergleich](window_comparison_results_manjaro_001.md)
verwendet K am Referenzpegel der Ergänzung. Der führende Kovarianzblock
bleibt exakt erhalten. Die Amplitude wird für 50 ms nicht nachgeregelt.
Für Δ = L₂₅(50 ms) − L₂₅(25 ms) gilt unter AR(1) gemäß
[Versuchsplan](synthetic_window_comparison.md) Folgendes.

- **200 Hz** verbessert sich in 23/30 Paaren. Der Mittelwert −0,05240
  entspricht 5,24 Prozentpunkten bezogen auf die Norm der sauberen Kurve.
  Das approximative 97,5-%-Intervall beträgt [−0,09627, −0,00853].
- **250 Hz** verbessert sich in 15/27 Paaren. Der Mittelwert von +0,00292
  beschreibt nur die vollständigen Paare. Zwei kurze und eine lange
  Ausgabe fehlen. Die Weißrauschkontrollen sind bei beiden Signalen deskriptiv.

Die [zusätzliche Amplitudeninformation](window_pairing_001.md#wie-viel-information-kommt-im-modell-hinzu)
bei bekannter Form beträgt synthetisch weniger als 0,022 % der Information
über 50 ms. Eine freie Formelsuche muss zusätzlich den zeitlichen Verlauf
lernen. Der gemessene Fenstereffekt lässt sich aus dieser Modellgröße
allein nicht erklären.

## Wie weit trägt der Befund in Hanford?

Die [Masken und Ereignisausschlüsse](hanford_o3b.md) einschließlich
kontinuierlicher Hardware-Injektionen lassen 295 s im Dezember 2019
und 32 s im März 2020 übrig. Damit entfällt ein zusammenhängendes
4096-s-Training. Die [Fallstudie](hanford_case_results_manjaro_001.md)
verwendet sieben Platzierungen künstlicher Signale im selben Dezemberabschnitt
von H1 O3b_4KHZ_R1. Die frühe explorative Spektralanalyse umfasste den
Abschnitt. Die sieben Zeiten blieben bei Methodenwahl und Suchoptimierung
ausgespart. Sie können abhängig sein. Alle Vergleiche sind beschreibend.

Die [Rauschkontrollen](hanford_preprocessing_001_befund.md) zeigten nach
Abzug des Mittels der 64 Vorwerte einen höheren Rausch-RMS. Bei der
[linearen Vorhersage](hanford_preprocessing_002_befund.md) blieben vier
von 14 Kalibrierungsbedingungen verletzt. Der [Plan](hanford_case_study_001.md)
behielt die Daten in Einheiten von 10⁻²⁰ Strain ohne zusätzliche Filterung
oder Pegelkorrektur bei. E64 verwendet 64 separate Sekunden. K entfällt
wegen unbekannter Detektorkovarianz. Die feste Amplitude je Signal ergibt
eine geschätzte gewichtete Norm von 10 bei 25 ms. R liegt mit der
empirischen Trainingsvarianz bei etwa 10⁻⁵. Ein direkter Vergleich der
Fehlerhöhen mit den synthetischen Pegeln wäre irreführend.

- Bei **25 ms** liegt E64 in 5/7 bzw. 6/7 Paaren vor O (200 bzw. 250 Hz).
  Die Mediane von L₂₅ für E64 liegen dennoch bei 69,73 bzw. 58,67.
  Über beide Längen erreichen 3/27 verfügbare E64- und 0/28 O-Formeln
  L₂₅ < 1. Alle drei betreffen 250 Hz an nur zwei Zeitpunkten.
- Der relative geweißte Fehler zur sauberen Injektion liegt bei allen
  27 E64-Formeln unter eins. Neben der Gewichtung wechselt das Raster,
  bei langen Formeln auch die Dauer. Bei 15/27 E64-Ausgaben entfallen
  über 90 % des quadratischen Fehlers an den ersten 103 Messpunkten auf
  den konstanten Anteil. Eine Zielkurvenkorrektur erfolgte nicht.
- **50 gegenüber 25 ms** verringert L₂₅ bei E64 in 5/7 bzw. 3/6 Paaren.
  In Block 6 fehlt die lange 250-Hz-Ausgabe. Mit der Länge wechselt auch
  die separat geschätzte Matrix. Die modellierten späten Informationsanteile
  von 8,159 % bzw. 8,795 % verwenden dagegen jeweils die 205er-Matrix und
  deren führenden Block bei bekannter Form.

## Kurventreue, Formelfamilie und physikalische Aussage

In Hauptserie 002, 250 Hz, AR(1), Block 18, E4096, stieg der Fehler von
0,08876 an den Messpunkten auf 9,74524 × 10¹⁰ am Prüfraster. Der Wert
bleibt in allen vorgesehenen Vergleichen erhalten. Selbst die Formel mit
dem kleinsten Rasterfehler der Ergänzung (0,01656) hat eine Polstelle.
Für 18/79 lange synthetische Originalformeln sind Definitionslücken
innerhalb von 50 ms nachgewiesen. Fehlender Nachweis garantiert keine
Lückenfreiheit.

Die nachträglichen Struktur- und Intervallprüfungen schließen alle
1.083 ausgewählten Ausgaben als exakten einzelnen gedämpften Kosinus aus.
Die 13 Pakete ohne Auswahl bleiben dabei unbewertet. Unter 316 Ausgaben
von 002 enthalten 19 ausdrücklich einen gedämpften Kosinusterm mit
Zusätzen. Bei 250 Hz, AR(1), Block 10, E4096, entspricht ein solcher
Term 249,32 Hz und 5,996 ms. Die vollständige Formel bleibt maßgeblich.
Das Einzelbeispiel erlaubt keine Aussage zur allgemeinen Genauigkeit
physikalischer Parameterschätzungen.

**Klassische Referenzen.** In H1 wird bei bekannter Frequenz, Phase und
Dämpfung nur die vorzeichenoffene Amplitude geschätzt. L₂₅ liegt bei
28/28 gewichteten GLS- und 2/28 ungewichteten OLS-Fits unter eins. Alle
verfügbaren direkten Paare begünstigen die jeweilige klassische Referenz.
Dieses Vorwissen begrenzt die Vergleichbarkeit. Die synthetische Hauptserie
sah keine neuen klassischen Fits vor. Die 130 [Referenzfits des Piloten](noise_background_results_manjaro_002.md)
verwenden eine [vorgegebene Familie](reference_fit.md) und ein anderes
Fehlermaß (RMSE relativ zu |A|). Eine allgemeine Methodenrangfolge
lässt sich daraus nicht ableiten.

## Umfang und Rechenkosten ohne Doppelzählung

Die ersten beiden Zahlenspalten geben den jeweiligen Bericht einschließlich
Übernahmen wieder. Ab „Neu“ wird jedes Paket nur bei der ersten Verwendung
gezählt. „Auswahl“ zählt Pakete mit Auswahl, auch bei gleicher Formel.
Alle Ausfälle dieser Bilanz unterliegen der [Breitenregel](main_study_reference_width_v2.md).

| Serie | Pakete im Bericht | davon übernommen | Neu | Auswahl neu | Ausfälle neu | Starts neu | Worker-h neu | davon Fit-h |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Hauptserie 002](results_index.md#hauptserie-manjaro-002) | 320 | 0 | 320 | 316 | 4 | 1.280 | 101,22 | 95,55 |
| [Ergänzung](results_index.md#synthetische-ergänzungsserie-manjaro-001) | 800 | 160 | 640 | 633 | 7 | 2.560 | 204,57 | 193,32 |
| [Fenstervergleich](results_index.md#synthetischer-fenstervergleich-manjaro-001) | 160 | 80 | 80 | 79 | 1 | 320 | 38,39 | 36,95 |
| [Hanford](results_index.md#hanford-o3b-fallstudie-manjaro-001) | 56 | 0 | 56 | 55 | 1 | 224 | 21,95 | 20,98 |
| **Einmal gezählt** | | | **1.096** | **1.083** | **13** | **4.384** | **366,13** | **346,80** |

Die 24 ursprünglichen und 56 fortgesetzten Fälle bilden zusammen 002.
Die Ergänzung übernimmt 160 Pakete bei 200 Hz am Referenzpegel einschließlich
zweier Ausfälle. Der Fenstervergleich übernimmt die 80 kurzen K-Pakete
am Referenzpegel einschließlich zweier Ausfälle, je 40 Pakete aus 002 und
der Ergänzung. Damit ergeben sich 791 Auswahlen in der Ergänzung und 157
im Fenstervergleich, davon 77 vollständige Paare.

**Nachrechnung aus den vier per SHA-256 abgeglichenen Auswertungstransfers.**
In `final/results.json` zählen bei 002 alle `sections[Signal].assessments`,
bei der Ergänzung nur `records` mit `matrix_origin = fresh`, beim
Fenstervergleich und in H1 jeweils `records[].package`. Die 160 Übernahmen
stimmen nach Entfernen der `matrix_`-Felder mit 002 überein. Für alle
80 kurzen K-Pakete stimmen Quellenkennung, Originalkandidat, Fehler und
Kosten mit der Ergänzung überein. Die gepaarten Differenzen unter
`sections[Signal].summary.signals[Signal].models` in 002 wurden an den
Einzelwerten der Pakete geprüft.

Gezählt wurden `status = success` und die Summe von `search_calls`.
Die Summen von `costs.worker_wall_seconds` und `costs.fit_wall_seconds`
wurden vor dem Runden durch 3.600 geteilt. Insgesamt sind
119.913.083.846 Callback-Aufrufe erfasst (`costs.callback_calls_during_fit`).
Die summierte Workerzeit umfasst die Ausfälle dieser Pakete. Pilot,
technische Kontrollen, zusätzliche Abbrucharbeit, Steuerung, Nachprüfung
und Archivierung bleiben in den jeweiligen Einzelbelegen getrennt.

## Literatur und Übergang zur Schreibarbeit

- [Siegel, Isi und Farr (2025), Abschnitt III–IV, Abb. 5–6](https://arxiv.org/abs/2410.02704v2)
  zeigen für andere Signalparameter, wie schmale Linien die relevante
  Dauer nach Weißung verlängern können. Die [Prüfung am Original](hanford_preprocessing_001.md#hochpass-und-literatur)
  begründet den Fenstertest. Eine allgemeine Empfehlung für 50 ms folgt daraus nicht.
- Die [PySR-Implementierung 2.6.0](https://github.com/astroautomata/PySR/blob/v2.6.0/pysr/sr.py#L3404-L3414)
  unterscheidet Verlustminimum und scorebasierte Auswahl. Hier gilt die
  gebundene Paketregel. [SRBench 2.0](https://github.com/cavalab/srbench/blob/v2.0/experiment/assess_symbolic_model.py#L51-L74)
  prüft unter anderem auf konstante Differenz oder konstanten Quotienten
  nach Rundung. Das ist ein anderes Kriterium als die hier geprüfte
  exakte Zugehörigkeit zur gedämpften Kosinusfamilie.
- Die [Literaturnotizen](noise_followup_results_manjaro_001.md#einordnung-in-bisherige-arbeit-und-literatur)
  ordnen Wang und Shao (2024) mit 64 und 4092 s aus einer 4096-s-Aufnahme
  ein. Verfahren und Endpunkte unterscheiden sich. Für diese Zusammenführung
  waren die Volltexte von Wang und Shao, Cranmer (2023), La Cava et al.
  (2021) und Morris et al. (2019) nicht erneut abrufbar (HTTP 403).
  Für wörtliche oder weitergehende Aussagen im Manuskript die Originalstellen prüfen.

Die geplanten Versuchsserien sind abgeschlossen. Für die Arbeit bleiben
die Auswahl der Abbildungen mit Bezug zu Originalformeln und Plotdaten,
Literaturdiskussion und Schlussfolgerungen. Die dauerhaft gesicherte
zweite Kopie der Originalarchive ist im [Ergebnisindex](results_index.md)
noch offen. Die beobachteten Fälle dienen keiner weiteren Methodenwahl.
