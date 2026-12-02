# Ergänzung zur synthetischen Hauptserie: drei Hintergrunddauern bei zwei Leistungspegeln

Stand 02.12.2026, [Leitfadenphase 7](ringdown_recovery_roadmap.md).
Grundlage für die Zuordnung zum Exposé vom 29.09.2026 ist der übermittelte
Methodenauszug. Er nennt zwei Ringdown-Signale mit fester Phase, ein
25-ms-Fenster bei 4096 Hz, drei Hintergrundlängen, zwei Rauschstufen und
das Verhältnis mittlerer Signalleistung zur Rauschvarianz. Die Zahlenwerte
der drei Dauern und beiden Leistungspegel sind die hier begründete
Konkretisierung. Dieser Plan beschreibt die Ergänzung zum bereits
begonnenen [Hauptversuch](main_study_plan.md).

## Gleiche Leistungspegel bei unterschiedlichen Ringdowns

Es gilt `s(t) = A exp(−t/τ) cos(2π f t + φ)` mit `A = 1` und `φ = 0`.
Die Signale sind 200 Hz mit 4 ms Abklingzeit und 250 Hz mit 6 ms
Abklingzeit. Für die mittlere saubere Signalleistung zählt jeder der 103
tatsächlichen Messpunkte gleich. Grundlage sind die gebundenen
Signaldaten des jeweiligen Falls.

```text
t_j = j / 4096 s, j = 0, …, 102
P_s = (1/103) Σⱼ s(t_j)²
R = P_s / σ²
R_ref = P_s(200 Hz, 4 ms) / 0.05²
```

Hier bezeichnet σ² die theoretische marginale Varianz des weißen oder
stationären AR(1)-Rauschens, jeweils in Amplitudeneinheiten zum Quadrat.
Für AR(1) gilt ρ = 0,65. Das Verhältnis R ist dimensionslos. Ein
detektorgewichtetes Optimal-SNR würde die spektrale Gewichtung einbeziehen.
Eine empirische Normierung jeder einzelnen Rauschrealisierung würde die
geplante Verteilung ändern. Als zweiter Pegel gilt `R_ref/4`. Das
verdoppelt bei jedem Signal die marginale Standardabweichung und
vervierfacht die Varianz. Die Größenordnung des Kontrasts ist für beide
Rauschmodelle gleich.

| Signal | Mittlere Leistung P_s | σ bei R_ref ≈ 18,4940 | σ bei R_ref/4 ≈ 4,62349 |
| --- | ---: | ---: | ---: |
| 200 Hz, 4 ms | 0,046234889 | 0,05 | 0,10 |
| 250 Hz, 6 ms | 0,065221562 | 0,059385538 | 0,118771075 |

Für 200 Hz sind die ursprünglichen 0,05 und deren Doppeltes die
Ausführungswerte. Für die numerische Umsetzung wird der Signal-RMS
auf dem gespeicherten Raster mit der skalierten Norm des Hauptversuchs
gebildet. Für `c = max_j |s_j|` gilt
`RMS = c · hypot(s_0/c, …, s_102/c) / sqrt(103)`.
Es gilt `R_ref = (RMS_200/0.05)²`. Für 250 Hz folgt der erste Wert aus
`σ = (RMS_250/RMS_200) · 0.05`, der zweite aus seiner Verdopplung. Die
Dezimalzahlen in der Tabelle sind gerundet. Der amplitudenbezogene Pegel
0,05 im ursprünglichen 250-Hz-Lauf ergibt `R ≈ 26,0886`. Seine Ergebnisse
gehören weiterhin zum Originalvergleich im [Hauptplan](main_study_plan.md#bewertung-primärkontraste-und-unsicherheit).

## Hintergrundstaffelung, Paarung und Suchaufwand

E64, E512 und E4096 verwenden 64, 512 und 4096 Sekunden aus dem Anfang
derselben signalfreien Trainingsreihe jedes Blocks. 512 s ist das
geometrische Mittel der beiden bisherigen Dauern. Beide Schritte
verachtfachen die Datenmenge. Bei 4096 Hz umfasst der mittlere Präfix
2.097.152 Samples. Das ergibt 20.360 vollständige 103er-Vektoren und 72
Restsamples. Für die Schätzung zählen die vollständigen Vektoren. Die
128 separaten Validierungsfenster für die Schrumpfung und die 256
Kontrollfenster für ihre Beurteilung haben für jede Dauer dieselbe Größe.
Der Schätzer und die Regeln für eine unzulässige Matrix folgen dem
[ursprünglichen Verfahren](main_study_plan.md#hintergrunddaten-schätzung-und-zulässige-information).

Je Signal gibt es dieselben 30 unabhängigen AR(1)- und zehn unabhängigen
Weißrauschblöcke. Innerhalb eines Blocks teilen die Pegel die
standardisierten Rauschziehungen für Messung und Hintergrund. Der neue
Pegel skaliert das Rauschen und die zugehörigen Hintergrundrollen
konsistent. Die saubere Signalkurve bleibt dieselbe. Alle Methoden eines
Signal-/Modell-/Block-/Pegels erhalten identische verrauschte Messdaten
und dieselben vier Suchseeds. Gepaarte Varianten desselben Blocks zählen
als eine unabhängige Einheit. Es gilt das feste Suchprofil mit viermal
1000 Iterationen, lokaler Konstantenanpassung 300/5 und der bisherigen
Auswahl nach Trainingsverlust. Zeit und CPU-Verbrauch werden zusätzlich
ausgewiesen. Die Wahrheit wird erst für die Beurteilung herangezogen.

Neben den drei geschätzten Kovarianzen gibt es je Pegel zwei
Referenzmethoden. O nutzt die gewöhnliche MSE, K die bekannte synthetische
Modellkovarianz. Beide brauchen je Block und Pegel genau eine Paketausgabe.

| Signal und Pegel | Übernahme aus verifiziertem Lauf 002 | Neu pro Block | Neue Pakete | Neue Suchstarts |
| --- | --- | --- | ---: | ---: |
| 200 Hz, R_ref | O, K, E64, E4096 | E512 | 40 | 160 |
| 200 Hz, R_ref/4 | – | O, K, E64, E512, E4096 | 200 | 800 |
| 250 Hz, R_ref | – | O, K, E64, E512, E4096 | 200 | 800 |
| 250 Hz, R_ref/4 | – | O, K, E64, E512, E4096 | 200 | 800 |
| **Summe** | **160 Pakete** | | **640** | **2560** |

Die Ergänzungsmatrix umfasst 800 geplante Pakete. Die weiteren 160 Pakete
bei 250 Hz und σ = 0,05 aus dem Hauptversuch bleiben mit ihrem ursprünglichen
Pegel dokumentiert. Das Zusammenführen setzt den verifizierten Abschluss
von Lauf 002 voraus. Übernommene Pakete behalten ihre ursprüngliche
Auswahl, ihren Status einschließlich fehlender Ausgaben und ihre belegten
Kosten. Zu den neuen Suchen zählen ausschließlich die 640 zusätzlichen
Pakete. Ergebnisse aus abgebrochenen Versuchen werden gemäß der
[Fortsetzungsregel](main_study_case_continuation.md) verbucht.

Wang und Shao verglichen bei GW190521 unter anderem 64 und 4092 s
Detektordaten sowie verschiedene Verfahren zur PSD-/ACF-Bestimmung. Dies
motiviert den Kurz-lang-Vergleich. Die geometrische Zwischenstufe und der
Pegelabstand sind Entscheidungen für das vorliegende synthetische Design.
Aus dem Detektorvergleich folgt keine erwartete Verbesserung für die
freie Formelsuche. [Wang und Shao (2024)](https://link.aps.org/accepted/10.1103/PhysRevD.109.043027)

## Auswertung der Ergänzung

Das ursprüngliche Primärziel bleibt die gepaarte Differenz
`L(E4096) − L(E64)` unter AR(1) je Signal bei ursprünglichem σ = 0,05.
Die Ergänzung untersucht als eigene Fragestellung, wie sich dieser
Dauereffekt bei stärkerem Rauschen verändert. L bezeichnet jeweils den
relativen L2-Fehler der ausgewählten Originalformel auf dem gebundenen
unregelmäßigen Prüfraster. Beide Differenzen beziehen sich auf denselben
AR(1)-Block.

```text
D(R) = L(E4096, R) − L(E64, R)
I = D(R_ref/4) − D(R_ref)
```

Ein negativer Wert von I bedeutet, dass sich der Fehlerunterschied zwischen
langem und kurzem Hintergrund bei stärkerem Rauschen zugunsten des langen
Hintergrunds verschiebt. Er besagt für sich genommen noch nicht, dass die
lange Dauer bei beiden Pegeln den kleineren Fehler liefert. Dafür werden
beide D-Werte mit ausgewiesen.

Die zwei primären Interaktionskontraste der Ergänzung werden getrennt für
die beiden Signale ausgewertet. Bei jeweils 30 vollständig bewertbaren
Blockkontrasten werden Mittelwert, Monte-Carlo-Standardfehler
`SD(I)/sqrt(30)` und ein zweiseitiges 97,5-%-t-Intervall je Mittelwert
berichtet. Das ergibt nach Bonferroni approximative gemeinsame
95-%-Abdeckung innerhalb dieser beiden Kontraste. Die Unsicherheit hängt
von der tatsächlich beobachteten Streuung ab. Die neue Familie erweitert
die ursprünglichen Kontraste nicht rückwirkend.

Je Gruppe werden alle Einzelwerte, geplante und bewertbare Blöcke,
Verfügbarkeit je Arm sowie fehlende Kombinationen ausgewiesen. Für einen
Blockkontrast müssen alle vier beteiligten Fehlerwerte endlich sein.
Bei unvollständiger Gruppe werden die verfügbaren Kontraste deskriptiv
zusammengefasst. Einzeldifferenzen, Median und Spannweite machen die
Rolle großer Abweichungen sichtbar. Umfang und Ergebnis der
wissenschaftlichen Replikation werden auf Blockebene berichtet.
[Morris, White und Crowther (2019)](https://doi.org/10.1002/sim.8086)

Sekundär zeigen die gepaarten Schritte E512−E64 und E4096−E512, in
welchem der beiden Dauerbereiche sich die Fehler verändern. Die
Weißrauschblöcke werden je Signal separat als Kontrolle ausgewertet.
O und K ordnen die geschätzten Gewichtungen am jeweils passenden Pegel
ein. Häufigkeiten der Originalbaumstrukturen, Belege zur Ringdownfamilie
und zum Definitionsbereich, Ausfälle, Originalformeln, Punktdaten, Plots
und gemessene Kosten ergänzen die Fehlerauswertung. Eine Methodenwahl
oder Fallzahländerung anhand dieser Ergebnisse ist nicht vorgesehen.

## Anschluss an die Hanford-Anwendung

Der übermittelte Exposé-Auszug sieht künstliche Ringdown-Injektionen in
gemessenem Hanford-Hintergrund (H1) aus O3b vor. Ihre bekannte Wellenform
ermöglicht die Beurteilung der Rekonstruktion. Die synthetische Matrix
oben liefert dafür eine kontrollierte Vergleichsbasis. Für den separaten
Hanford-Versuch sind das konkrete Strain-Datenprodukt, Qualitätskriterien,
GPS-Intervalle, zeitliche Schutzabstände und Ausschlüsse vorab zu
dokumentieren. Katalogisierte Ereignisse und Hardware-Injektionen sind
aus den verwendeten Abschnitten auszuschließen. Die drei Trainingslängen
dürfen je Block verschachtelt sein. Signal-/Injektionsfenster,
Schätzertraining, Validierung und Kontrollfenster benötigen getrennte
Datenbereiche, mit vorab festgelegter Prüfung der Stationarität.

Vorverarbeitung und Pegelbestimmung müssen auf denselben Signal- und
Rauschraum bezogen sein. Filterung oder Änderung der Abtastrate sind samt
Transformation von Signalmodell und Kovarianz festzulegen. Für gemessenes
Detektorrauschen ist die wahre Kovarianz K unbekannt. Das 25-ms-Fenster
begrenzt die Aussage über die Rekonstruktion eines kurzen Ringdowns.
Langsame zeitliche Änderungen der Rauschstatistik und schmale
Spektrallinien erfordern für die Detektoranwendung eigene Prüfungen.
[Siegel, Isi und Farr (2025)](https://arxiv.org/abs/2410.02704)
