# Synthetische Hauptserie auf Manjaro, Lauf 002

03.12.2026, [Leitfadenphase 7](ringdown_recovery_roadmap.md). Im untersuchten synthetischen Ringdown-Versuch ergab sich für keines der beiden Signale ein belastbarer Vorteil von 4096 s gegenüber 64 s Rauschhintergrund für die freie Formelrekonstruktion. Die Einzelpaare, die fehlenden Ausgaben und die starken Spitzen zwischen Messpunkten begrenzen die Aussage über den mittleren Effekt. Eine Gleichwertigkeit beider Dauern ist daraus ebenfalls nicht ableitbar.

## Versuch und primärer Endpunkt

Für jedes Signal wurden 30 unabhängige AR(1)-Blöcke (ρ = 0,65) und zehn Weißrauschblöcke untersucht. Innerhalb eines Blocks erhielten alle vier Verfahren dieselbe Beobachtung mit 103 Messpunkten bei 4096 Hz und dieselben Suchseeds. O minimiert die gewöhnliche MSE, K gewichtet mit der bekannten synthetischen Kovarianz. E64 und E4096 schätzen die Kovarianz aus verschachtelten, signalfreien Trainingsabschnitten. Je Paket waren vier Suchen mit je 1000 äußeren Iterationen vorgesehen. Der marginale Rauschpegel σ = 0,05 bei Signalamplitude 1 entspricht bei 200 Hz / 4 ms einem Verhältnis von mittlerer Signalleistung zu Rauschvarianz von rund 18,494 und bei 250 Hz / 6 ms von rund 26,089. [Verbindlicher Hauptversuchsplan](main_study_plan.md)

Der relative L2-Fehler `L` misst die Norm des Fehlers der ausgewählten Formel relativ zur Norm des sauberen Signals. Dazu dient das vorab gezogene, unregelmäßige Prüfraster mit 1024 Punkten im 25-ms-Intervall. Eine Differenz `Δ = L(E4096) − L(E64)` unter null bedeutet einen geringeren Fehler bei 4096 s. Jeder Vergleich verwendet ein Paar aus demselben Rauschblock. Beide AR(1)-Vergleiche waren primär, die beiden Weißrauschvergleiche dienten als sekundäre Kontrollen. [Auswertung und Unsicherheitsregel](main_study_plan.md#bewertung-primärkontraste-und-unsicherheit)

| Signal | Rauschen | Verfügbare Paare | Δ < 0 | Mittlere Differenz | Median der Differenzen |
| --- | --- | ---: | ---: | ---: | ---: |
| 200 Hz / 4 ms | AR(1) | 28/30 | 12 | −0,06171 | +0,01692 |
| 250 Hz / 6 ms | AR(1) | 30/30 | 16 | +3,2484 × 10⁹ | −0,00144 |
| 200 Hz / 4 ms | Weiß | 10/10 | 7 | −0,11161 | −0,00575 |
| 250 Hz / 6 ms | Weiß | 9/10 | 5 | −0,14596 | −0,00262 |

Bei 200 Hz unter AR(1) reichen die 28 verfügbaren Differenzen von −3,99447 bis +1,38101. In 16 dieser Paare war E64 besser. Bei zwei weiteren Blöcken fehlt der E64-Endpunkt. Der Plan erlaubt in diesem Fall nur die Beschreibung der verfügbaren Paare. Bei 250 Hz unter AR(1) liegt das vorab festgelegte approximative 97,5-%-t-Intervall für den Mittelwert bei [−4,4303 × 10⁹, +1,0927 × 10¹⁰], der Monte-Carlo-Standardfehler bei 3,2484 × 10⁹. Die starke Schiefe durch einen einzigen Block schränkt die Aussagekraft der t-Näherung ein. Der Fall bleibt in allen planmäßigen Kennzahlen enthalten.

## Was die längere Hintergrundaufnahme verbessert hat

Eine ergänzende Auswertung vergleicht die tatsächlich verwendete geschrumpfte Kovarianzmatrix mit der bekannten synthetischen Modellkovarianz. Gemessen wurde der relative Frobeniusfehler `‖Ĉ − C‖F / ‖C‖F` über die gesamte Matrix. Ein kleinerer Wert bedeutet eine genauere Schätzung. Die lokal aus dem ursprünglichen wissenschaftlichen Softwarestand deterministisch reproduzierten Eingaben stimmen für alle 320 Pakete mit den im Abschlussbericht gebundenen Eingabeprüfsummen überein. Damit sind die verwendeten Matrizen auch für die vier Pakete mit fehlendem Formel-Endpunkt identifizierbar.

| Signal und Rauschen | Median Matrixfehler, 64 s | Median Matrixfehler, 4096 s | Blöcke mit kleinerem Matrixfehler bei 4096 s |
| --- | ---: | ---: | ---: |
| 200 Hz, AR(1) | 12,970 % | 1,641 % | 30/30 |
| 250 Hz, AR(1) | 12,908 % | 1,634 % | 30/30 |
| 200 Hz, weiß | 0,3052 % | 0,0110 % | 8/10 |
| 250 Hz, weiß | 0,1648 % | 0,0310 % | 7/10 |

Die längere Hintergrundaufnahme lieferte bei AR(1) in jedem Block eine genauere Kovarianz. Dennoch verbesserten sich die Formeln nur in 12/28 bzw. 16/30 auswertbaren Paaren. Damit lässt sich der Gewinn bei der Rauschschätzung hier bis zur Gewichtungsmatrix nachverfolgen. Für die frei gesuchte Formel ist der Gewinn auf dem unabhängigen Prüfraster uneinheitlich. Das ergänzt den Pilotbefund, dessen Endpunkt und Messraster andere waren. Wang und Shao verglichen bei GW190521 unter anderem 64 und 4092 s Detektorhintergrund mit ACF-/PSD-Verfahren. Ihre Ergebnisse motivieren den Dauervergleich. Aussagen über die Genauigkeit einer so gewonnenen Rauschbeschreibung und über die Rekonstruktionsgüte einer frei gesuchten Formel betreffen verschiedene Zielgrößen. [Dauerpilot](noise_followup_results_manjaro_001.md) · [Wang und Shao (2024)](https://doi.org/10.1103/PhysRevD.109.043027)

## Eine gut angepasste Formel mit einer Spitze zwischen Messpunkten

Bei 250 Hz, AR(1), Block 18 erreichte E64 einen relativen L2-Fehler von 1,41782. Für E4096 betrug der Fehler auf den 103 Messzeiten gegenüber dem sauberen Signal 0,08876. Auf dem primären Prüfraster stieg er auf **9,74524 × 10¹⁰**. Die von E4096 gewählte Originalformel aus `member-02` verwendet `t` in Sekunden und liefert einen dimensionslosen Signalwert.

```text
(cos(t / -0.0006347758414507508) * exp(((t / -0.006094559814041084) - -0.019083692829339454) - (0.005575521796720986 / cos(t / 0.0008727697450201593)))) - -0.019083692829339458
```

Bei 23,306193 ms liefert der gespeicherte Baum **+7,67638 × 10¹¹** bei einem sauberen Signalwert von **+0,00951**. Der Kosinus im Nenner des Exponenten liegt dort nahe null. Der Prüfpunkt liegt zwischen den Messzeitpunkten 23,193359 und 23,437500 ms. Auf dem zweiten, eigenständig gezogenen Prüfraster im Messstützbereich beträgt der relative Fehler derselben Formel 0,13431. Die Diskrepanz zeigt, wie stark die diskrete Fehlernorm einer solchen Formel davon abhängt, ob das Raster nahe an eine Ausschlussstelle trifft. Sie liefert keine Schätzung der kontinuierlichen Fehlernorm. Die protokollierte Domainprüfung weist neun Ausschlussstellen aus. [Domain- und Bewertungsregeln](main_study_plan.md#bewertung-primärkontraste-und-unsicherheit)

## Kontrollen, Verfügbarkeit und Formelstruktur

Die folgenden Mediane beschreiben die verfügbaren Fehler eines Arms. Die Vergleiche in der ersten Tabelle beruhen auf den Differenzen innerhalb jeder Paarung.

| Signal und Rauschen | O | K | E64 | E4096 |
| --- | ---: | ---: | ---: | ---: |
| 200 Hz, AR(1) | 0,16178 | 0,16178 | 0,14728 | 0,17105 |
| 200 Hz, weiß | 0,09641 | 0,10740 | 0,10486 | 0,10122 |
| 250 Hz, AR(1) | 0,13510 | 0,10782 | 0,11693 | 0,10975 |
| 250 Hz, weiß | 0,08351 | 0,08224 | 0,08274 | 0,07901 |

**316 von 320 Paketen** lieferten eine ausgewählte Formel mit endlichem Hauptendpunkt. Für die folgenden vier vollständigen Viererpakete war das numerische Referenzintervall zu breit. Die Breitenregel betraf E64 bei 200 Hz / AR(1) in Block 16 und 21 sowie bei 250 Hz / Weiß in Block 5. Der vierte Fall war K bei 250 Hz / Weiß in Block 7. Der frühere technische Zeitnachweisfehler bei 200 Hz / AR(1) in Block 15 ist im ursprünglichen Abbruch verbucht. [Breitenregel](main_study_reference_width_v2.md) · [Fallfortsetzung](main_study_case_continuation.md)

Von 320 geplanten Paketen haben 268 eine Formel mit bewiesener vollständiger Definition auf dem geschlossenen Analyseintervall. Für 45 der 316 ausgewählten Formeln blieb der Domainstatus ungeklärt, zwei hatten eine nicht hebbare Singularität, eine eine hebbare Lücke. Die formale Prüfung der Ringdownfamilie widerlegte die Zugehörigkeit für 32 Originalformeln, 284 blieben unentschieden. Für die vier Pakete ohne Formel entfiel die Strukturprüfung. Somit liegt kein positiver Familiennachweis vor. Eine physikalische Identifikation von Frequenz und Dämpfungszeit wurde für diesen Lauf nicht vorgenommen.

## Durchführung, Rechenkosten und Prüfumfang

Die Fortsetzung übernahm 24 auf Manjaro nachgerechnete Fälle aus dem ursprünglichen 200-Hz-Abschnitt und schloss weitere 16 Fälle bei 200 Hz sowie alle 40 Fälle bei 250 Hz ab. Alle 56 neuen Fallversuche endeten beim ersten Versuch der Fortsetzung. Die 320 einbezogenen Pakete umfassen 1280 Suchstarts. Zusätzliche Arbeit im früher abgebrochenen Fall wird getrennt verbucht.

| Gemessener Umfang | Laufzeit |
| --- | ---: |
| Ursprünglicher 200-Hz-Abschnitt bis zum Abbruch, einschließlich seiner 24 fertigen Fälle | 30,17 h |
| Aufruf der Fortsetzung einschließlich Nachrechnung und Veröffentlichung | 73,06 h |
| Summe der beiden zeitlich getrennten Aufrufe, ohne Vorbereitung, Unterbrechung und separate Verifikation | 103,24 h |
| Anschließende lesende Verifikation einschließlich Archivabgleich | 19 min 26 s |

Die Workerzeiten der 320 einbezogenen Pakete summieren sich auf 101,22 h, darin 95,55 h Fitzeit. Diese Zeiten sind in den übergeordneten Aufrufzeiten enthalten. Die Gesamtsumme von 103,24 h wurde aus den ungerundeten Messwerten berechnet.

Das Manjaro-Prüfprotokoll meldet den erfolgreichen Abgleich von Quelllauf, Fortsetzung, Originalgalerie und beiden Originalarchiven. Das separat übermittelte `verify.log` und sein Pendant im Auswertungspaket sind bytegleich. Hier wurden die 320 Pakete, die beiden Signalabschnitte, die Kostenprotokolle und die gepaarten Differenzen aus `final/results.json` geprüft. Mit dem ursprünglichen wissenschaftlichen Softwarestand wurden Zeitachsen und saubere Referenzen anhand der archivierten Fingerabdrücke abgeglichen. Die Nachrechnung reproduzierte für alle 316 gewählten Formeln alle 1264 Fehlermetriksätze auf Messraster, Hauptraster, Stützbereichsraster und Randpunkten. Für die Messzeiten dienten die gespeicherten nativen Vorhersagen, für die übrigen Raster die ausgewählten Originalbäume. Die vollständigen Archive mit den Suchverläufen und allen Kandidaten lagen zur hiesigen Nachprüfung nicht vor. Für alle 316 Auswahlen wurden zusätzlich die gewöhnliche MSE und der mit der wahren Kovarianz gewichtete Verlust pro Messpunkt aus den rekonstruierten Beobachtungen und den gespeicherten nativen Vorhersagen nachvollzogen. Dateihashes, Ausführungsstände und Sicherungsstatus sind im [Ergebnisindex](results_index.md#hauptserie-manjaro-002) dokumentiert.

## Weitere Verwendung

Lauf 002 beantwortet den ursprünglichen Vergleich für zwei Signale und einen gemeinsamen marginalen Rauschpegel. Die bereits festgelegte Ergänzungsserie prüft mit 64, 512 und 4096 s sowie zwei gemeinsamen Verhältnissen von Signalleistung zu Rauschvarianz, ob sich der Dauereffekt unter stärkerem Rauschen verändert. Die 160 überlappenden Paketausgaben des 200-Hz-Signals am Referenzpegel gehen mit ihrem ursprünglichen Status ein. Der Extremfall bei 250 Hz bleibt in Lauf 002 und begründet keine nachträgliche Änderung der Formelauswahl. Der spätere Versuch mit O3b-Hanford-Daten ist eine eigene Studie. [Ergänzungsplan](main_study_matrix_supplement.md) · [Manjaro-Anleitung](main_study_matrix_run.md)
