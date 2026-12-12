# Synthetischer Fenstervergleich zwischen 25 und 50 ms

Methodisch festgelegt am 12.12.2026, Leitfadenphase 7, vor den neuen
synthetischen 50-ms-Suchen. Die [Vorprüfung der Paarung](window_pairing_001.md)
ist abgeschlossen. Der Plan ist bei der späteren Implementierung über
Commit und SHA-256 an die Ausführung zu binden. Eine Startfreigabe steht
aus. Die [Hauptserie](main_study_plan.md) und ihre
[Ergänzung](main_study_matrix_supplement.md) bleiben unverändert.

## Frage und Wahl der Gewichtung

Wie verändert ein auf 50 ms verlängertes Suchfenster den Fehler der frei
gewählten Formel auf den ursprünglichen 25 ms? Bei vorgegebener Form
beträgt der modellierte zusätzliche Anteil an der Amplitudeninformation
in allen vier synthetischen Bedingungen weniger als 0,022 %. Für freie
Formeln könnten zusätzliche Messpunkte das Verhalten nach dem Abklingen
einschränken. Sie könnten auch die Anpassung an Rauschen verstärken.
Der Unterschied wird zweiseitig untersucht. Der kürzere Abschnitt aus dem
Exposé bleibt der gemeinsame Bewertungsbereich.

**Alle 320 neuen Starts verwenden K**, die bekannte synthetische
Kovarianz. Der führende 103er-Hauptblock von K₂₀₅ ist genau K₁₀₃.
Für einen festen Kandidaten bleibt damit die bisherige Summe der
quadrierten geweißten Residuen als erster Teil der längeren Summe erhalten.
Hinzu kommen die 102 neuen Innovationsquadrate einschließlich der Kopplung
über die Grenze bei AR(1). Die Division durch die jeweilige Punktzahl und
der tatsächliche Suchverlauf bleiben fensterabhängig. Der führende Block
der **inversen** Langmatrix wäre bei AR(1) die falsche Kurzgewichtung.
K isoliert den Fenstervergleich vom zusätzlichen Kovarianzschätzfehler und
ist nur in der Simulation verfügbar.

- E64 allein hätte denselben Suchumfang und bildete den praktischen
  Vergleich mit geschätztem Rauschen ab. Bei 64 s mit 262.144 Messpunkten
  fallen die vollständigen Trainingszeilen von 2545 auf 1278. Zugleich
  steigt die Dimension von 103 auf 205. Die zu schätzende Matrix und
  die Wahl der Schrumpfung ändern sich mit. Ein Vergleich beider Verfahren
  mit allen Blöcken bräuchte 640 zusätzliche Starts und einen eigenen
  Plan für die Interaktion. Diese Erweiterung entfällt.
- O wäre am einfachsten, lässt aber die bekannte Korrelation bei AR(1)
  unberücksichtigt. Bei weißem Rauschen unterscheiden sich K und O für
  eine feste Formel nur um einen positiven Skalenfaktor im Verlust.
  Numerische Suchverläufe müssen dadurch nicht gleich sein.
- Ein Verzicht auf zusätzliche Suchen spart den gesamten Aufwand. Dann
  bliebe für diesen Vergleich bei 25 und 50 ms insbesondere der
  [Hanford-Entwicklungsvergleich](hanford_e64_budget_001_befund.md)
  an einem einzigen Rauschzeitpunkt. Die analytische Amplitudenrechnung
  kann diese Frage nicht beantworten.

## Umfang und Paarung

| Signal, A = 1, Phase = 0 | AR(1), ρ = 0,65 | Weiß | Neue K-Pakete | Neue Starts |
| --- | ---: | ---: | ---: | ---: |
| 200 Hz, 4 ms | 30 | 10 | 40 | 160 |
| 250 Hz, 6 ms | 30 | 10 | 40 | 160 |

Alle 80 registrierten Blöcke der Ergänzung am Pegel R₁₀₃ ≈ 18,494
bleiben im Plan. Es gibt keine Auswahl nach bekannter Qualität oder
Verfügbarkeit, keine neue Rauschstufe und keinen Austausch von Seeds.
Die 25-ms-Ergebnisse sind bereits bekannt. Dies ist ein gepaarter
Ergänzungsversuch auf früheren Realisierungen. Die erneute Verwendung
liefert keine zusätzlichen unabhängigen Replikate. Bei 250 Hz sind für K
bereits zwei AR(1)-Ausfälle bekannt (Blöcke 18 und 28). Beide
50-ms-Pakete bleiben vorgesehen. Die Fallreihenfolge folgt der
[Seedtabelle](../data/main_study_seeds.json), Abschnitt `scientific_cases`,
mit SHA-256 `b03b2ec41a868e6875169c5375639c2fbee5c52838063ae479a3dd990a870381`.
Zuerst 200 Hz, dann 250 Hz, jeweils AR(1) und Weiß im Wechsel für
Blocknummern 01 bis 10, danach die AR(1)-Blöcke 11 bis 30.

- Für tⱼ = j/4096 s liegen im kurzen Fenster j = 0,…,102 und im langen
  j = 0,…,204. Unveränderte Amplitude, Phase, Frequenz, Dämpfung und
  Rauschvarianz. Die [Eingabeprüfung](window_pairing_001.md) legt die
  Skalierungsreihenfolge und die Präfixbindung fest. Der messpunktbezogene
  Pegel ist durch σ = 0,05 bei 200 Hz und σ = 0,05938553758660309
  bei 250 Hz bestimmt. Als Quelle gilt nur `reference/known_covariance`
  der Ergänzung einschließlich der verifizierten Übernahmen aus 002.
  Ihre [beiden Transfers](window_pairing_001.md#belege-und-reichweite)
  und die 80 geprüften Verlängerungen in `results/blocks.csv` mit SHA-256
  `b7fe2f91aa7ff3ed49d5558c6f4e81269938a62ee23d95970a37b70cca7894b3`
  bilden die Referenz für den Eingabeabgleich. AR(1) setzt sich
  über j = 102 hinaus mit demselben Prozess fort. K benötigt keine neue
  Hintergrundschätzung. Es wird keine Hanford-Vorverarbeitung angewendet.
- Für jede Länge die ursprünglichen vier Suchseeds des Blocks in ihrer
  registrierten Reihenfolge. Bestätigtes Profil mit 1.000 Iterationen je
  Start, maximaler Komplexität 20, Konstantenoptimierung 300/5 und den
  [weiteren unveränderten Optionen](main_study_plan.md). Auswahl nur
  innerhalb eines Pakets nach kleinstem endlichen nativen Trainingsverlust,
  danach kleinerer Komplexität, Mitgliedsreihenfolge und ursprünglichem
  Kandidatenindex. Die neue Länge darf den Suchpfad verändern.
- Historische Auswahl und Ausfälle werden vollständig übernommen. Eine
  Abweichung der gebundenen Eingangsdaten sperrt den Start. Für 50 ms
  ist die [Regel bei zu breiter Vorhersagereferenz](main_study_reference_width_v2.md)
  mit denselben Grenzen auf die 205 Trainingspunkte zu übertragen.
  Keine Ersatzsieger bei fehlender numerischer Bestätigung.

## Festgelegte Prüfzeiten

Die ersten 1.024 Prüfzeiten bleiben das ursprüngliche Hauptraster der
25-ms-Serie. Für die zweite Hälfte folgt auf die sechs reservierten
Seedwerte des Hauptplans der eigene Seed 2026112707. Je offenes
Stratum wird ein Wert mit `Generator(PCG64(2026112707)).random(1024)`
bestimmt. Für j = 0,…,1023 gilt in der festgelegten Reihenfolge
`t = 0.025 + ((j + u[j]) / 1024) * 0.025` in Sekunden.
Die [Rasterprüfung](../scripts/window_comparison_grid.py) vergleicht den
neuen Anfangszustand mit reservierten und verwendeten Zufallsströmen.
Sie verwirft Kollisionen, veränderte Achsen, Messzeittreffer oder verletzte
Stratumgrenzen. Es erfolgt keine Neuziehung. Alle 2.048 Werte sind gegen
die exakten rationalen Intervallgrenzen geprüft. Die SHA-256 beziehen sich
auf die aufeinanderfolgenden Little-Endian-Float64-Werte in Sekunden.

| Achse | SHA-256 |
| --- | --- |
| 0 bis 25 ms | `c09eff88de7965e58887346eda727584c98613b417a945df2d09ea130f6af01e` |
| 25 bis 50 ms | `c43a50bc5fc1a18192486a5eabc27ac09ce368ad5f1e8e9751248fecffd224eb` |
| Beide Hälften | `c7509d5e2306a0f8183ff727b5dd813cd632a98eed2daf011a4ddabc0fb8d024` |

Im Projekt prüft `uv run --locked python scripts/window_comparison_grid.py`
die Achsen. Suchworker erhalten nur Messzeiten, Beobachtungen,
Gewichtungsmatrix und die vorgesehenen Suchparameter. Die Prüfraster
und die saubere Referenz bleiben von der Auswahl getrennt.

## Festgelegte Auswertung

Für jeden Block b und jede Suchfensterlänge d sei L₂₅(b,d) der relative
L2-Fehler der gewählten Originalformel auf dem **identischen gespeicherten
Hauptraster** mit 1.024 unregelmäßigen Prüfzeiten zwischen 0 und 25 ms.
Nenner ist die Norm der sauberen Referenz auf diesem Raster.
Primär ist Δᵦ = L₂₅(b,50 ms) − L₂₅(b,25 ms). Ein negativer Wert
bedeutet eine bessere Rekonstruktion der ersten 25 ms durch das längere
Suchfenster. Die Wahrheit dient ausschließlich der Datenerzeugung und
nachgelagerten Bewertung.

1. Je Signal ist AR(1) der primäre Vergleich mit 30 geplanten Paaren.
   Weißes Rauschen liefert je zehn deskriptive Kontrollpaare. Für alle
   Gruppen werden die vier Verfügbarkeitsmuster, jede Differenz, Zahl
   negativer, positiver und gleicher Werte, Mittelwert, Median, Spannweite
   und Stichproben-SD berichtet. Alle endlichen Extremwerte bleiben.
   Eine Differenz setzt zwei endliche Fehler und eine endliche Differenz
   voraus. Andernfalls bleiben Grund und Einzelwerte erhalten, ohne
   Ersatzwert. Bei fehlenden Paaren nur bedingte Beschreibung der
   verfügbaren Paare. Bei null Paaren entfallen alle Lagemaße und
   Streuungen, bei einem Paar entfällt die Stichproben-SD. Die Anzahlen
   bleiben in beiden Fällen vollständig.
   Daher ist bei K der primäre 250-Hz-Vergleich schon vorab deskriptiv.
   Für vollständige AR(1)-Gruppen analog dem Hauptplan MCSE = SD/√30
   und approximatives zweiseitiges 97,5-%-t-Intervall für den Mittelwert.
   Die zwei geplanten Primärvergleiche bleiben Bezugsgröße der Korrektur.
   Die Aussagekraft der Näherung bei Ausreißern ist begrenzt. Die
   Näherung setzt auch eine feste gemeinsame Rasterwahl voraus und
   umfasst keine Unsicherheit über andere Prüfzeitpunkte.
2. Sekundär gleicher Vergleich an den 103 Messzeiten, am ursprünglichen
   Stützraster und an den Randpunkten. Für die lange Formel zusätzlich
   relativer L2-Fehler über 50 ms auf dem alten Raster zusammen mit
   1.024 gleich gewichteten neuen Punkten zwischen 25 und 50 ms.
   Für die zweite Hälfte getrennt RMSE/A und maximaler absoluter
   Fehler geteilt durch A, jeweils auf den neuen Prüfzeiten und auf
   den 102 weiteren Messpunkten. Die Randwerte bei 0, 25 und 50 ms
   werden für die lange Formel zusätzlich separat geprüft.
   Die Normierung mit A vermeidet eine Division durch die sehr kleine
   Norm des späten Signals. Keine Bewertung einer kurzen Formel durch
   Extrapolation.
3. Vollständige Originalbäume und Formeln einschließlich problematischer
   Terme, Messpunkte, Einheiten und alle Plotdaten erhalten. Getrennte
   Domain- und Strukturprüfung für den gemeinsamen Bereich [0, 1/40] s
   und bei langer Suche zusätzlich für [0, 1/20] s. Endliche Rasterwerte
   bleiben bei einer Definitionslücke als diskrete Fehler ausgewiesen.
   Offene Beweisfälle, mathematische Identität, Kurvenfehler und
   physikalische Interpretierbarkeit bleiben getrennte Aussagen.

## Vor einer wissenschaftlichen Ausführung

Der bisherige [Worker für die Breitenregel](../src/ringdown_sr/confirmed_profile.py)
und die [Hauptbewertung](../src/ringdown_sr/main_study_assessment.py)
binden 103 Messpunkte. Der frühere 205er-Hanford-Vorlauf belegt keine
Freigabe der 205er-Ausfallbehandlung für diese Serie. Vor dem Start
ist die technische Bindung der festgelegten Prüfzeiten, Eingaben,
Programmstände und Protokolle nachzuweisen. Die alten Prüfer bleiben
erhalten. Erforderlich sind eine eigene 205er-Anbindung mit Referenzfällen,
unabhängigem Replay und technischem Vorlauf sowie die vollständige CI.
Der technische Vorlauf verwendet die beiden reservierten AR(1)-Testfälle
der Hauptserie mit ihren eigenen Mess- und Suchseeds, je einen K-Worker
mit 205 Messpunkten und zehn Iterationen, sonst das festgelegte Profil.
Beide Worker müssen einschließlich Replay und Plotprüfung erfolgreich
sein. Ihre Kurvenqualität ist kein Freigabekriterium.

Wissenschaftliche Ausführung ausschließlich auf Manjaro. Vor Ort die
historischen Rohbelege und die gebundenen Eingaben gegen die ursprünglichen
Prüfer abgleichen. Wie bei der Ergänzung getrennte Herkunft und Kosten,
ein CPU-Kern, gesperrter Suspend, Prüfung der Uhren, lesender Fortschritt,
belegte Fortsetzung nach technischen Abbrüchen, lesende Abschlussverifikation
und Archiv mit SHA-256. Frühere Kosten werden ausgewiesen und nicht erneut
als neue Rechenzeit verbucht. Die 320 Starts bezeichnen die zusätzlichen
wissenschaftlichen Suchen ohne technische Vorprüfungen. Weder eine feste
Laufzeitprognose noch die Freigabe einer Hanford-Fallstudie folgt daraus.
