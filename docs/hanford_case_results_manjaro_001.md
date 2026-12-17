# Hanford O3b – Ergebnisse der Fallstudie auf Manjaro 001

[Phase 7](ringdown_recovery_roadmap.md) · [Festgelegter Plan](hanford_case_study_001.md) · [Ausführung](hanford_case_manjaro.md) · [Originalbelege](results_index.md#hanford-o3b-fallstudie-manjaro-001)

**E64 verringert bei 25 ms den ungewichteten Kurvenfehler gegenüber O
in fünf von sieben Blöcken bei 200 Hz und sechs von sieben bei 250 Hz.**
Absolut bleiben die meisten Rekonstruktionen weit von der Injektion
entfernt. Nur zwei der 28 freien Formeln bei 25 ms und eine von 27
verfügbaren bei 50 ms schlagen die Nullkurve auf dem gemeinsamen
Prüfraster. Alle drei betreffen E64 bei 250 Hz an zwei Zeitpunkten.
Keine der 55 Formeln ist exakt ein einzelner gedämpfter Kosinus.

## Versuch und Reichweite

Der Lauf vom 15. bis 16.12.2026 auf
`166d944141b63e84acaf58e69b8a074c5c0cb2c9` folgt dem Plan aus
`f1ccddf4a1839df52c617fe2879395b6fd45e3e6`. Die sieben
[Platzierungen](../data/hanford_case_001.json) liegen im selben
295-s-Abschnitt von H1 O3b_4KHZ_R1 im Dezember 2019. Die ursprüngliche
explorative Spektralanalyse umfasste den Abschnitt. Bei der Methodenwahl
und Suchoptimierung blieben die sieben Platzierungen ausgespart.
Die [Ausschlüsse einschließlich kontinuierlicher Hardware-Injektionen](hanford_o3b.md)
blieben erhalten. Jeder Block verwendet denselben Rauschausschnitt für
beide Signale in getrennten Kopien. Rauschzeit und Suchseeds wechseln
gemeinsam zwischen Blöcken. Die Blöcke können abhängig sein. Alle
Vergleiche sind beschreibend, ohne gepoolte Tests oder Konfidenzintervalle.

Beide Signale haben Phase null. Strain in Einheiten von 10⁻²⁰, Abtastung
4.096 Hz, keine zusätzliche Filterung oder Grundpegelkorrektur.
O minimiert den gewöhnlichen quadratischen Trainingsverlust, E64 gewichtet
mit der aus separaten 64 s geschätzten Kovarianz. Der Schrumpfungsparameter
beträgt 10⁻⁶ bei 103 und 3 × 10⁻⁶ bei 205 Messpunkten. Die tatsächliche
Detektorkovarianz ist unbekannt. Die ersten 103 Eingabewerte und die vier
Suchseeds stimmen je Block und Signal über Methoden und Suchlängen
überein. Je Paket vier Starts mit je 1.000 Iterationen, maximaler
Komplexität 20 und lokaler Optimierung 300/5. Auswahl ausschließlich nach
dem nativen Verlust mit den festgelegten Gleichstandsregeln.

| Signal | A in 10⁻²⁰ Strain | R₁₀₃ | R₂₀₅ | Zusätzlicher Informationsanteil |
| --- | ---: | ---: | ---: | ---: |
| 200 Hz, 4 ms | 0,13008559 | 1,00531 × 10⁻⁵ | 5,05107 × 10⁻⁶ | 8,159 % |
| 250 Hz, 6 ms | 0,10631482 | 9,47217 × 10⁻⁶ | 4,76022 × 10⁻⁶ | 8,795 % |

A ist für jede Signalform fest, mit geschätzter gewichteter Norm 10
bei 103 Messpunkten. R ist die mittlere Signalleistung geteilt durch
die empirische Varianz aller 262.144 Trainingssamples (77,82683 in
quadrierten Recheneinheiten). Die große tieffrequente Rohvarianz und das
Abklingen bei festem A erklären die kleinen bzw. mit der Länge sinkenden
Verhältnisse. Weder R noch die geschätzte Norm ist eine optimale SNR mit
bekannter Detektorkovarianz. Die synthetischen Pegel sind anders festgelegt.

## Primärer Vergleich und Einzelwerte

L₂₅ ist der ungewichtete relative L₂-Fehler gegenüber dem sauberen Signal
auf denselben 1.024 unregelmäßigen Prüfzeiten der ersten 25 ms. Die
Nullkurve hat Fehler 1. Die Angaben 25 und 50 bezeichnen das Suchfenster.
Δ ist hier E64 minus O bei 25 ms. Alle Angaben sind dimensionslos.
In allen Tabellen wurde erst nach der Rechnung gerundet.

| Hz | Block | O 25 | E64 25 | Δ primär | O 50 | E64 50 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 200 | 1 | 295,22858 | 34,45064 | −260,77794 | 295,27905 | 32,45070 |
| 200 | 2 | 591,07313 | 693,86397 | 102,79085 | 591,17348 | 37,53700 |
| 200 | 3 | 167,27802 | 4,70966 | −162,56836 | 166,49318 | 166,66388 |
| 200 | 4 | 18,36728 | 130,15452 | 111,78725 | 18,15613 | 9,36692 |
| 200 | 5 | 285,03245 | 69,72747 | −215,30498 | 284,85515 | 37,75857 |
| 200 | 6 | 176,03449 | 33,91160 | −142,12289 | 175,97310 | 62,41086 |
| 200 | 7 | 88,75472 | 75,82239 | −12,93233 | 88,99774 | 39,63110 |
| 250 | 1 | 299,03723 | 26,23250 | −272,80472 | 299,03711 | 26,64318 |
| 250 | 2 | 598,60110 | 0,73694 | −597,86416 | 598,38564 | 0,40666 |
| 250 | 3 | 170,49093 | 58,67275 | −111,81818 | 169,35771 | 110,57918 |
| 250 | 4 | 18,48531 | 123,78540 | 105,30009 | 18,40998 | 17,22554 |
| 250 | 5 | 288,67503 | 0,57075 | −288,10427 | 288,47075 | 1,20005 |
| 250 | 6 | 178,28801 | 83,13902 | −95,14898 | 178,16710 | fehlt |
| 250 | 7 | 90,33214 | 70,16751 | −20,16463 | 90,27639 | 1,38892 |

In `h1-06-f250-n205-E64` blieb beim zweiten Start (Index 1) die
numerische Vorhersagereferenz zu breit. Drei Mitglieder sind als
`completed`, eines als `reference_width_indeterminate` dokumentiert.
Die [Breitenregel](main_study_reference_width_v2.md) schließt deshalb die
Auswahl im ganzen Paket aus. Alle vier Starts zählen. Es gab keinen
Ersatz, keine Wiederholung und keine nachträgliche Lockerung.
Die 14 primären Paare sind vollständig.

## Alle gepaarten Kontraste

Die Spalte Verfügbarkeit zählt in dieser Reihenfolge beide, nur links,
nur rechts und keines der beiden Ergebnisse. Die Vorzeichen beziehen sich
auf die Differenz links minus rechts. Ein negativer Wert begünstigt die
linke Seite. Bei sechs Paaren gelten alle Statistiken bedingt auf
Verfügbarkeit. Pro Kontrast waren sieben Paare geplant. Die Datei
`final/plots/deltas.csv` enthält alle 112 Zeilen mit beiden Ausgangswerten,
109 endlichen Differenzen und drei fehlenden Differenzen aus demselben Ausfall.

| Hz | Kontrast | Verfügbarkeit | − / + / 0 | Median | Mittel | Minimum | Maximum | Spannweite |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 200 | E64 − O 25 ms | 7/0/0/0 | 5/2/0 | −142,12289 | −82,73263 | −260,77794 | 111,78725 | 372,56519 |
| 200 | E64 − O 50 ms | 7/0/0/0 | 6/1/0 | −113,56223 | −176,44411 | −553,63649 | 0,17070 | 553,80719 |
| 200 | O 50 − 25 ms | 7/0/0/0 | 4/3/0 | −0,06139 | −0,12012 | −0,78485 | 0,24302 | 1,02786 |
| 200 | E64 50 − 25 ms | 7/0/0/0 | 5/2/0 | −31,96890 | −93,83160 | −656,32698 | 161,95422 | 818,28120 |
| 200 | O − OLS 25 ms | 7/0/0/0 | 0/7/0 | 170,76490 | 220,02084 | 17,18313 | 558,52252 | 541,33939 |
| 200 | O − OLS 50 ms | 7/0/0/0 | 0/7/0 | 170,69645 | 219,89762 | 16,97111 | 558,60461 | 541,63350 |
| 200 | E64 − GLS 25 ms | 7/0/0/0 | 0/7/0 | 69,62488 | 148,90231 | 4,69652 | 693,83306 | 689,13654 |
| 200 | E64 − GLS 50 ms | 7/0/0/0 | 0/7/0 | 37,71709 | 55,06890 | 9,36645 | 166,64831 | 157,28186 |
| 250 | E64 − O 25 ms | 7/0/0/0 | 6/1/0 | −111,81818 | −182,94355 | −597,86416 | 105,30009 | 703,16425 |
| 250 | E64 − O 50 ms | 6/0/1/0 | 6/0/0 | −180,64070 | −217,74901 | −597,97898 | −1,18444 | 596,79455 |
| 250 | O 50 − 25 ms | 7/0/0/0 | 7/0/0 | −0,12091 | −0,25787 | −1,13322 | −0,00012 | 1,13311 |
| 250 | E64 50 − 25 ms | 6/0/1/0 | 3/3/0 | 0,04020 | −20,45372 | −106,55986 | 51,90642 | 158,46629 |
| 250 | O − OLS 25 ms | 7/0/0/0 | 0/7/0 | 174,84501 | 227,86367 | 17,53780 | 578,95129 | 561,41349 |
| 250 | O − OLS 50 ms | 7/0/0/0 | 0/7/0 | 174,91627 | 227,63819 | 17,54153 | 579,13394 | 561,59241 |
| 250 | E64 − GLS 25 ms | 7/0/0/0 | 0/7/0 | 58,65546 | 51,80621 | 0,47210 | 123,74623 | 123,27413 |
| 250 | E64 − GLS 50 ms | 6/0/1/0 | 0/6/0 | 9,21991 | 26,14588 | 0,26744 | 110,56339 | 110,29595 |

### Bedeutung der Fensterlänge

Bei 200 Hz verkleinert die lange E64-Suche L₂₅ in fünf Paaren.
Block 2 trägt mit −656,327 fast die gesamte Summe der Differenzen.
Block 3 verschlechtert sich um 161,954. Auch der kleinste Fehler bei
200 Hz über beide Methoden und Längen beträgt noch 4,710. Bei 250 Hz ist
die Bilanz für E64 geteilt. Die sechs Paare enthalten je drei
Verbesserungen und Verschlechterungen. Der Median liegt nahe null.
Der Unterschied zwischen den beiden unpaarigen Gruppenmedianen wäre
hier irreführend. O verbessert sich bei 250 Hz siebenmal geringfügig,
bleibt dabei stets schlechter als die Nullkurve.

Der Informationsanteil oben ist 1 − I(Block₁₀₃) / I(C₂₀₅) mit
I(C) = hᵀC⁻¹h für die passende Länge der bekannten Einheitsform.
Block₁₀₃ bezeichnet den führenden Hauptblock derselben C₂₀₅. So kann der
späte Teil im Modell zur Amplitudeninformation beitragen, obwohl die
saubere Schwingung schon fast abgeklungen ist. Der tatsächliche E64-Vergleich
wechselt zusätzlich zwischen zwei separat geschätzten Matrizen.
[Siegel, Isi und Farr (2025), Abschnitte III–IV, Abb. 5–6](https://arxiv.org/abs/2410.02704v2)
zeigen, wie die Weißung bei schmalen Linien die relevante Zeitspanne
verlängern kann. Ihre Untersuchung verwendet andere Signale und eine
andere Zielgröße. Die [Übertragung auf diesen Versuch](hanford_preprocessing_001.md#hochpass-und-literatur)
begründet den Vergleich. Sie liefert keine Vorhersage, dass eine längere
freie Suche eine bessere Formel findet. Die 64 s zur Rauschschätzung
bleiben von der Suchdauer getrennt.

### Kurvenmaß, Grundpegel und klassische Referenzen

Die Tabelle zeigt Mediane. Messung und Stütze beziehen sich auf die
ersten 103 Abtastzeiten bzw. 1.024 Stützzeiten. W ist der relative
geweißte Fehler zur sauberen Injektion im ganzen jeweiligen Messfenster,
für beide Methoden mit derselben E64-Matrix. K₀ ist der Anteil der
konstanten Komponente am quadratischen Fehler auf den ersten 103
Messpunkten. Die Referenzspalte verwendet alle sieben vorzeichenoffenen
Amplitudenschätzungen je Zeile, auch beim Ausfall der freien Suche.
Die SR-Spalten enthalten dort sechs Werte.

| Hz | ms | Methode | L₂₅ | Messung | Stütze | W | K₀ in % | Referenz | L₂₅ Referenz |
| ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| 200 | 25 | O | 176,03449 | 166,60199 | 175,97570 | 1,10210 | 94,91 | OLS | 5,26959 |
| 200 | 25 | E64 | 69,72747 | 66,08713 | 69,62575 | 0,45150 | 93,50 | GLS | 0,03420 |
| 200 | 50 | O | 175,97310 | 166,52866 | 175,87141 | 1,06087 | 94,85 | OLS | 5,27665 |
| 200 | 50 | E64 | 37,75857 | 35,78281 | 37,70187 | 0,46845 | 99,97 | GLS | 0,04148 |
| 250 | 25 | O | 178,28801 | 171,63928 | 178,03586 | 1,22202 | 94,91 | OLS | 3,44300 |
| 250 | 25 | E64 | 58,67275 | 56,49114 | 58,51672 | 0,45911 | 99,47 | GLS | 0,10129 |
| 250 | 50 | O | 178,16710 | 171,56379 | 177,83954 | 1,26816 | 94,86 | OLS | 3,25082 |
| 250 | 50 | E64 | 9,30723 | 9,02652 | 9,27164 | 0,43974 | 21,69 | GLS | 0,13922 |

Alle 27 verfügbaren E64-Formeln liegen in W unter eins (0,297 bis
0,862), bei O vier von 28. Im ungewichteten L₂₅ sind es drei von 27
und null von 28. Die Maße unterscheiden sich in der Gewichtung und im
Raster, bei langen Formeln auch im bewerteten Zeitraum. Selbst auf den
ersten 103 Messzeiten bleiben nur dieselben drei Formeln unter eins.
Bei 15 von 27 E64- und 16 von 28 O-Formeln erklärt eine konstante
Komponente über 90 % der quadratischen Abweichung auf diesen Messpunkten.
Das passt zur [geringen Gewichtung konstanter Fehler](hanford_e64_budget_001_befund.md).
Die Anteile variieren stark. Es wurde kein Offset aus der Zielkurve entfernt.

Bei bekannter Frequenz, Phase und Dämpfung ist L₂₅ = |Â/A − 1|. Alle
28 GLS-Schätzungen liegen unter eins, die größte Abweichung beträgt
16,75 %. Nur zwei von 28 OLS-Schätzungen liegen unter eins.
In allen verfügbaren Paaren ist die zugehörige Referenz präziser als
die freie Formel. Das zusätzliche Vorwissen reduziert die Aufgabe
auf einen einzigen linearen Parameter. Auch ein sehr genauer GLS-Fit
weist keine freie Wiedergewinnung der Formel nach.

### Lange Formeln und Ränder

Mediane auf den verfügbaren langen Formeln. L₅₀ nutzt alle 2.048
Prüfzeiten. Für die späte Hälfte stehen Effektivwert und Maximum des
Fehlerbetrags geteilt durch A jeweils auf den 1.024 späten Prüfzeiten
und den 102 späten Messzeiten. Die Randspalte gibt den absoluten Fehler
relativ zu A bei exakt 50 ms an. Die kurzen Formeln werden nicht verlängert.

| Hz | Arm | n | L₅₀ | RMS spät | Max. spät | RMS spät gemessen | Max. spät gemessen | Rand 50 ms |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 200 | O | 7 | 207,143 | 30,020 | 46,248 | 29,974 | 45,905 | 46,213 |
| 200 | E64 | 7 | 56,033 | 8,071 | 8,095 | 8,071 | 8,094 | 8,070 |
| 250 | O | 7 | 210,150 | 36,740 | 55,973 | 36,686 | 55,786 | 55,995 |
| 250 | E64 | 6 | 13,153 | 2,260 | 3,541 | 2,258 | 3,420 | 2,182 |

Die Einzelwerte aller Raster und Randfehler bei 0, 25 und ggf. 50 ms
stehen in `final/results.json` unter `records[].errors` und `edges_ms`.
Ein Beispiel für die Rasterabhängigkeit ist `h1-02-f250-n103-E64`.
Die Formel erreicht 0,539 an den Messpunkten und 0,737 auf dem
Hauptraster. Genau bei 25 ms weicht sie bereits um 10,636 A ab.
Ihr linearer Nenner t − 0,025009253218536736 s verschwindet erst
9,253 µs jenseits des Randes. Innerhalb des kurzen Fensters ist sie
definiert. Das Beispiel zeigt das Risiko einer Extrapolation.

## Struktur, Definitionsbereich und physikalische Deutung

Die [ursprüngliche Rangprüfung](../scripts/window_rank.py) schließt
54 der 55 Originalformeln als einzelne gedämpfte Kosinusfunktion aus.
Eine solche Funktion hat nach dem Additionstheorem auf Summengittern
g(uᵢ + vⱼ) höchstens Rang zwei. 107 von 110 Determinantenintervallen
schließen null aus. Drei Rechnungen erreichen bei extremen negativen
Exponenten eine Grenze der Intervallarithmetik.

Die [nachträgliche Ergänzung](../scripts/verify_hanford_rank.py)
nutzt auf denselben Gittern für x ≤ −256 die äußere Einschließung
[0, 2⁻²⁵⁶] für exp(x), da e > 2. Die Rechnung setzt exp(x) dabei
nicht auf null. Damit schließen auch die drei übrigen Intervalle null
aus, darunter beide für `h1-05-f250-n103-E64` mit L₂₅ = 0,571.
Eine separate mpmath-Intervallrechnung mit 80 Dezimalstellen bestätigt
die Vorzeichen und liegt für 770 Gitterwerte und 110 Determinanten
innerhalb der mit MPFR und rationaler Rechnung gewonnenen Grenzen.
**Damit ist bei allen 55 ausgewählten Ausgaben die exakte Identität
mit einem einzelnen gedämpften Kosinus ausgeschlossen.** Das lässt
ähnliche Kurven und einzelne verwandte Terme zu.

Auf dem abgeschlossenen Intervall bis 25 ms waren 47 Formeln sofort
als überall definiert bestätigt. Eine nachträgliche Nennerprüfung auf
128 geschlossenen Teilintervallen klärt drei weitere. Fünf haben
mindestens eine Definitionslücke. Bei den 27 langen Formeln sind über
50 ms 23 unmittelbar und zwei zusätzlich vollständig definiert, zwei
haben eine Lücke. Eine davon hat bereits eine Lücke vor 25 ms. Insgesamt
betreffen die Nachweise sechs verschiedene Originalformeln.

| Block | Hz | ms | Arm | Beispiel einer Nennernullstelle in ms |
| ---: | ---: | ---: | --- | ---: |
| 1 | 250 | 25 | E64 | 19,42501 |
| 2 | 250 | 25 | O | 16,47995 |
| 3 | 250 | 25 | O | 1,23810 |
| 7 | 200 | 25 | O | 16,78140 |
| 6 | 250 | 50 | O | 0,19821 |
| 6 | 200 | 50 | O | 49,82786 |

Die Beispiele belegen weder Eindeutigkeit noch generell einen Pol.
In Block 3 enthält die 250-Hz-Formel bei 25 ms mit O den Term
−0,5275498967822261 t / cos(1268,7144292740159 t) neben einem Polynom
(t in Sekunden). Er hat genau zehn einfache Pole im Fenster, denn
⌊0,025 × 1268,7144292740159 / π + 1/2⌋ = 10. Der Zähler verschwindet
an keiner dieser Stellen. Der diskrete Fehler 170,491 bleibt im
Vergleich erhalten, obwohl kein endlicher kontinuierlicher L₂-Fehler
existiert.

Das kleinste L₂₅ von 0,40666 erreicht `h1-02-f250-n205-E64`.
Der unveränderte Ausdruck in Sekunden und 10⁻²⁰ Strain lautet

```text
((0.12651900937159452 + exp(cos(-234.21115360252944 * t) * -3.519730838848451)) * cos(t * -1556.9778248802572)) * exp(-577.6410831955694 * t)
```

Der äußere Kosinus entspricht 247,80 Hz. Die Hüllkurve enthält einen
weiteren oszillierenden Faktor. Deshalb ist die Zeitkonstante des
einzelnen Exponentialfaktors von 1,73 ms keine Schätzung der injizierten
6 ms. Weder der kleinste beobachtete Fehler noch ein ähnlicher
Frequenzwert belegt eine physikalische Identifikation.

## Ausführungszeit und Nachweise

Der wissenschaftliche Starter lief von 15.12.2026 15:09:26 UTC bis
16.12.2026 13:21:09 UTC einschließlich Verifikation (22 h 11 min 43 s
nach den Zeitstempeln). Der Versuch lief auf einem i7-1165G7 mit einer
gebundenen CPU, Python 3.12.14, PySR 2.6.0, Julia 1.13.1 und
SymbolicRegression 2.5.1. Die 56 Versuchsprotokolle enthalten je genau
einen abgeschlossenen Paketversuch. Von 224 Mitgliedern haben 223 den
Status `completed`, eines den oben beschriebenen Breitenbefund.

| Länge und Methode | Workerzeit s | CPU s | Fitzeit s | Verlustaufrufe |
| --- | ---: | ---: | ---: | ---: |
| 25 ms O | 17.388,392 | 17.336,963 | 16.549,358 | 2.431.174.289 |
| 25 ms E64 | 16.800,158 | 16.750,970 | 15.903,984 | 1.713.652.647 |
| 50 ms O | 22.223,017 | 22.161,204 | 21.377,735 | 2.412.093.156 |
| 50 ms E64 | 22.595,542 | 22.533,424 | 21.690,590 | 1.534.536.419 |
| Gesamt | 79.007,109 | 78.782,561 | 75.521,667 | 8.091.456.511 |

Je Zeile 14 Pakete mit 56 Starts. Der Ausfall bindet davon 1.354,330 s
Workerzeit und 88.464.090 Verlustaufrufe. Die Suchbudgets waren gleich,
die Zahl der Verlustaufrufe und die tatsächlichen Laufzeiten verschieden.

Der Aufruf `hanford_run` umfasst 79.697,477 s (CPU 79.448,174 s),
einschließlich der technischen Gegenprüfung, der 56 Referenzfits
(0,00513 s), der Pakete, Bericht und Grafik (17,739 s) und Archivierung
(13,853 s). Die separate Verifikation dauert 200,030 s (CPU 182,056 s).
Fitzeit ist in der Workerzeit enthalten, diese wiederum im Aufruf. Der
äußere Starter erfasst auch den Start der Prozesse und die Importe.

Der separate technische Vorlauf am Entwicklungspunkt um 15:00:41 UTC
am 15.12. benötigte 444,521 s (CPU 441,730 s), die Verifikation 6,326 s
(CPU 5,987 s). Acht Worker mit je zehn Iterationen, 435,313 s Workerzeit,
292,499 s Fitzeit und 1.375.442 Verlustaufrufe. Die zusätzliche
[Gegenprüfung auf Manjaro](../scripts/check_hanford_technical.py)
berichtete in 0,163 s für 33 Kandidaten maximal 5,27 × 10⁻¹¹ absolute
Verlustdifferenz und für acht Referenzen maximal 2,71 × 10⁻¹²
Amplitudendifferenz. Alle Angaben zum Lauf stammen aus den übermittelten
Protokollen und den registrierten Berichten.

## Lesende Nachprüfung vom 17.12.2026

Prüfprogramme auf `b98c385681b53e129aea846443732a8ead2e5b78`.
Keine Suche, neue Paketauswahl oder Anpassung am Messabschnitt.

- Der [Transferprüfer](../scripts/check_hanford_transfer.py) gleicht
  Ausführungsstand, 276 unterschiedliche Quelldateien, technische
  Freigabe, beide Auswertungspakete einschließlich interner Manifeste
  und Verifikationsmeldungen ab. Aus dem Messdaten- und Entwicklungs-ZIP
  stimmen alle registrierten Eingaben. Die ausgewählten Bäume, numerischen
  Vorhersage- und Verlustnachweise, Bewertungen, Kosten und Kontraste
  sind reproduziert. Alle 24 technischen und 170 wissenschaftlichen
  Grafik-, Formel- und Plotdatendateien stimmen bytegenau (41,250 s).
- Die [separate Rechnung](../scripts/verify_hanford_metrics.py)
  verarbeitet 152.124 Kurvenzeilen (8,186 s). Sie bildet Eingaben aus
  Strain und archivierter Injektion, die Zeitraster aus ihren Seeds und
  die Fehler aus den CSV-Werten. Alle 55 L₂₅ stimmen exakt. Bei den
  16 Kontrasten stimmen Verfügbarkeit, Richtung, Extremwerte und Mediane,
  die größte absolute Abweichung im Mittel beträgt 2,84 × 10⁻¹⁴.
  Die maximalen absoluten Abweichungen zwischen direkter LU-Rechnung
  und Cholesky-Weißung betragen gerundet 4,79 × 10⁻¹² bei Â,
  3,42 × 10⁻¹⁰ beim gewichteten
  relativen Fehler, 5,48 × 10⁻¹¹ beim Trainingsverlust und
  2,75 × 10⁻¹¹ beim Informationsanteil. Dies sind gemessene
  Rundungsdifferenzen ohne Änderung der Prüfkriterien.
- Die separate Intervallrechnung dauerte 0,927 s. Die [grafische
  Übersicht mit CSV](../scripts/plot_hanford_results.py) ergänzt die
  Originalausgaben. Die Einzelgrafiken behalten den ursprünglichen
  Prüfstatus vor der nachträglichen Ergänzung.
- Die Manjaro-Verifikation umfasst die Workeroriginale. Im Transfer
  liegen die ausgewählten Kandidaten und Paketnachweise vor. Alle
  unterlegenen Kandidaten und die Originalbäume des fehlenden Pakets
  lassen sich allein daraus nicht erneut prüfen. Die ZIP-Prüfsummen
  sind hier gegen die Laufmeldungen abgeglichen. Der Nachweis der
  getrennten Sicherungen bleibt offen.

Reproduktion aus dem Projektverzeichnis mit den drei Originalarchiven
im Verzeichnis `$ARCHIVE`. Das folgende SIMD-Profil entspricht dem
Prüfrechner mit allen drei genannten Erweiterungen. Auf anderen CPUs
nur die tatsächlich vorhandenen Erweiterungen wie im
[Manjaro-Starter](../scripts/run_hanford_case_manjaro.sh) abschalten.

```bash
set -euo pipefail
export OPENBLAS_CORETYPE=Haswell OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export NPY_DISABLE_CPU_FEATURES=AVX512_SPR,AVX512_ICL,X86_V4
ziel=$(mktemp -d)
messung="$ARCHIVE/hanford-messdaten-20261212-075225Z.zip"
e64="$ARCHIVE/hanford-e64-001.zip"
paket="$ARCHIVE/hanford-uebergabe-IWcbIY.tar.gz"
printf '%s  %s\n' a6774f6adb6ff6acce8a24ff6fc15a692913c3425fc979daf26f61f22ae81999 "$paket" | sha256sum -c -
tar -xzf "$paket" -C "$ziel"
uv run --locked python scripts/check_hanford_transfer.py "$ziel" "$messung" "$e64" > "$ziel/replay.json"
tar -xzf "$ziel/hanford-case-manjaro-001-auswertung.tar.gz" -C "$ziel"
final="$ziel/hanford-case-manjaro-001/final"
uv run --locked python scripts/verify_hanford_metrics.py "$final" --measurements "$messung" --development "$e64" > "$ziel/kennzahlen.txt"
uv run --locked python scripts/verify_hanford_rank.py "$final" > "$ziel/intervalle.txt"
uv run --locked python scripts/plot_hanford_results.py "$final/results.json" --output "$ziel"
printf 'Prüfausgaben in %s\n' "$ziel"
```

Der nächste Schritt ist die gemeinsame Interpretation mit der
[synthetischen Hauptserie](main_study_results_manjaro_002.md),
[Ergänzung](main_study_matrix_results_manjaro_001.md) und dem
[synthetischen Fenstervergleich](window_comparison_results_manjaro_001.md).
Unterschiedliche Pegel, Kovarianzkenntnis und Hintergrundmodelle
begrenzen direkte Vergleiche. Aus der H1-Fallstudie ergibt sich keine
allgemeine Wahl der Fensterlänge und kein Anlass zur nachträglichen
Abstimmung an diesen sieben Zeiten.
