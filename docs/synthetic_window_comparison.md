# Synthetischer Fenstervergleich zwischen 25 und 50 ms

Planentwurf vom 12.12.2026, Leitfadenphase 7. Die
[Vorprüfung der Paarung](window_pairing_001.md) liegt vor. Dieser Entwurf
ist noch kein gebundener Laufzeitplan. Die [Hauptserie](main_study_plan.md)
und ihre [Ergänzung](main_study_matrix_supplement.md) bleiben unverändert.

## Frage und Wahl der Gewichtung

Wie verändert ein auf 50 ms verlängertes Suchfenster den Fehler der frei
gewählten Formel auf den ursprünglichen 25 ms? Bei vorgegebener Form
beträgt der modellierte zusätzliche Anteil an der Amplitudeninformation
in allen vier synthetischen Bedingungen weniger als 0,022 %. Für freie
Formeln könnten zusätzliche Messpunkte das Verhalten nach dem Abklingen
einschränken. Sie könnten auch die Anpassung an Rauschen verstärken.
Der Unterschied wird zweiseitig untersucht. Der kürzere Abschnitt aus dem
Exposé bleibt der gemeinsame Bewertungsbereich.

**Vorschlag für 320 neue Starts ist K**, die bekannte synthetische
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
  Plan für die Interaktion. Der Entwurf beschränkt sich auf eine Frage.
- O wäre am einfachsten, lässt aber die bekannte Korrelation bei AR(1)
  unberücksichtigt. Bei weißem Rauschen unterscheiden sich K und O für
  eine feste Formel nur um einen positiven Skalenfaktor im Verlust.
  Numerische Suchverläufe müssen dadurch nicht gleich sein.
- Ein Verzicht auf zusätzliche Suchen spart den gesamten Aufwand. Dann
  bliebe für die Wirkung auf die freie Rekonstruktion nur der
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
bereits zwei AR(1)-Ausfälle bekannt. Beide 50-ms-Pakete bleiben vorgesehen.

- Für tⱼ = j/4096 s liegen im kurzen Fenster j = 0,…,102 und im langen
  j = 0,…,204. Unveränderte Amplitude, Phase, Frequenz, Dämpfung und
  Rauschvarianz. Die [Eingabeprüfung](window_pairing_001.md) legt die
  Skalierungsreihenfolge und die Präfixbindung fest. AR(1) setzt sich
  über j = 102 hinaus mit demselben Prozess fort. K benötigt keine neue
  Hintergrundschätzung. Es wird keine Hanford-Vorverarbeitung angewendet.
- Für jede Länge die ursprünglichen vier Suchseeds des Blocks in ihrer
  registrierten Reihenfolge. Bestätigtes Profil mit 1.000 Iterationen je
  Start, maximaler Komplexität 20, Konstantenoptimierung 300/5 und den
  [weiteren unveränderten Optionen](main_study_plan.md). Auswahl nur
  innerhalb eines Pakets nach endlichem nativem Trainingsverlust,
  danach kleinerer Komplexität, Mitgliedsreihenfolge und ursprünglichem
  Kandidatenindex. Die neue Länge darf den Suchpfad verändern.
- Historische Auswahl und Ausfälle werden vollständig übernommen. Eine
  Abweichung der gebundenen Eingangsdaten sperrt den Start. Für 50 ms
  ist die [Regel bei zu breiter Vorhersagereferenz](main_study_reference_width_v2.md)
  mit denselben Grenzen auf die 205 Trainingspunkte zu übertragen.
  Keine Ersatzsieger bei fehlender numerischer Bestätigung.

## Vorab vorgesehene Auswertung

Für jeden Block b und jede Suchdauer d sei L₂₅(b,d) der relative
L2-Fehler der gewählten Originalformel auf dem **identischen gespeicherten
Hauptraster** mit 1.024 unregelmäßigen Prüfzeiten in (0, 0,025) s.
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
   Bei fehlenden Paaren nur bedingte Beschreibung der verfügbaren Paare.
   Daher ist bei K der primäre 250-Hz-Vergleich schon vorab deskriptiv.
   Für vollständige AR(1)-Gruppen analog dem Hauptplan MCSE = SD/√30
   und approximatives zweiseitiges 97,5-%-t-Intervall für den Mittelwert.
   Die zwei geplanten Primärvergleiche bleiben Bezugsgröße der Korrektur.
   Die Aussagekraft der Näherung bei Ausreißern ist begrenzt.
2. Sekundär gleicher Vergleich an den 103 Messzeiten, am ursprünglichen
   Stützraster und an den Randpunkten. Für die lange Formel zusätzlich
   relativer L2-Fehler über 50 ms auf dem alten Raster zusammen mit
   1.024 gleich gewichteten neuen Punkten in (0,025, 0,050) s. Die neue
   Hälfte erhält vor dem Lauf einen eigenen fest gebundenen PCG64-Strom
   und wie im Hauptplan je einen offenen Punkt pro gleich breitem Stratum
   ohne Messzeittreffer. Für die zweite Hälfte getrennt RMSE/A und
   Maximum/A auf den neuen Prüfzeiten und den 102 weiteren Messpunkten.
   Damit vermeiden wir eine Division durch die sehr kleine Norm des
   späten Signals. Keine Bewertung einer kurzen Formel durch Extrapolation.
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
sind Methodenentscheidung, zusätzliche Prüfzeiten, Eingaben, Programmstand
und Protokoll festzuschreiben. Die originalen Zeitachsen und Prüfer bleiben
erhalten. Erforderlich sind eine eigene 205er-Anbindung mit Referenzfällen,
unabhängigem Replay und technischem Vorlauf sowie die vollständige CI.

Wissenschaftliche Ausführung ausschließlich auf Manjaro. Vor Ort die
historischen Rohbelege und die gebundenen Eingaben gegen die ursprünglichen
Prüfer abgleichen. Wie bei der Ergänzung getrennte Herkunft und Kosten,
ein CPU-Kern, gesperrter Suspend, Prüfung der Uhren, lesender Fortschritt,
belegte Fortsetzung nach technischen Abbrüchen, lesende Abschlussverifikation
und Archiv mit SHA-256. Frühere Kosten werden ausgewiesen und nicht erneut
als neue Rechenzeit verbucht. Die 320 Starts bezeichnen die zusätzlichen
wissenschaftlichen Suchen ohne technische Vorprüfungen. Weder eine feste
Laufzeitprognose noch die Freigabe einer Hanford-Fallstudie folgt daraus.
