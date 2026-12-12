# Hintergrunddauer und Rauschpegel in der synthetischen Ergänzungsserie

Am 12.12.2026 war die Untersuchung der beiden Ringdowns (200 Hz mit 4 ms und 250 Hz mit 6 ms) auf Manjaro abgeschlossen. Die längeren Hintergrundabschnitte verbesserten unter korreliertem Rauschen die Schätzung der Kovarianz. Ein entsprechend größerer Nutzen für die frei gesuchte Signalkurve bei höherem Rauschpegel ließ sich für keines der beiden Signale belegen.

## Welche Vergleiche der Versuch trägt

Alle Methoden eines Blocks erhielten dieselben verrauschten 103 Messwerte im 25-ms-Fenster und dieselben Suchseeds. Pro Signal lagen 30 unabhängige AR(1)-Blöcke (ρ = 0,65) und zehn Weißrauschblöcke vor. Die beiden Pegel teilen innerhalb jedes Blocks die standardisierte Rauschrealisierung. Das Verhältnis der mittleren sauberen Signalleistung zur marginalen Rauschvarianz betrug rund 18,494 und 4,6235. Beim zweiten Pegel war die Rauschvarianz viermal so groß. 160 Pakete des 200-Hz-Signals am Referenzpegel stammen aus Hauptserie 002. Für die übrigen 640 liefen 2.560 neue Suchen. Die Wiederverwendung liefert keine zusätzlichen unabhängigen Blöcke. Der ursprüngliche 250-Hz-Lauf verwendete ein anderes Leistungsverhältnis. [Festgelegter Plan](main_study_matrix_supplement.md) · [Ergebnisse der Hauptserie 002](main_study_results_manjaro_002.md)

Der Endpunkt L ist die relative L2-Abweichung der ausgewählten Formel vom sauberen Signal an 1.024 vorab festgelegten unregelmäßigen Prüfzeiten. Der gepaarte Unterschied D = L(4096 s) − L(64 s) fällt negativ aus, wenn die längere Dauer die Kurve besser rekonstruiert. Die primäre Wechselwirkung I = D(stärkeres Rauschen) − D(Referenz) misst, ob sich dieser Unterschied mit dem Pegel zugunsten der längeren Dauer verschiebt. Alle Differenzen und Intervalle in der folgenden Tabelle sind in Einheiten von L angegeben.

| AR(1)-Signal | Vollständige Blöcke | I < 0 | Mittelwert I | Median I | Bereich oder approximatives 97,5-%-Intervall für den Mittelwert |
| --- | ---: | ---: | ---: | ---: | --- |
| 200 Hz, 4 ms | 28/30 | 15 | +0,04032 | −0,01435 | Beobachtete Spannweite −1,371 bis +4,351. Auswertung laut Plan deskriptiv. |
| 250 Hz, 6 ms | 30/30 | 13 | −0,02449 | +0,01050 | Intervall −0,35259 bis +0,30361. Monte-Carlo-Standardfehler 0,13880. |

Bei 200 Hz fehlen in den Blöcken 16 und 21 die übernommenen 64-s-Ausgaben des Referenzpegels. Ein großer positiver Einzelwert im Block 27 trägt zum Vorzeichenunterschied zwischen Mittelwert und Median bei. Bei 250 Hz umfasst das Intervall sowohl eine Verbesserung als auch eine Verschlechterung. Eine Gleichwertigkeit der Hintergrunddauern ist damit ebenfalls offen. Getrennt nach Pegel hatten 4096 s bei 200 Hz in 12/28 Referenzpaaren und 15/30 Paaren mit stärkerem Rauschen den kleineren Fehler. Bei 250 Hz waren es 15/30 und 13/30. Die Weißrauschkontrollen lieferten bei jeweils zehn vollständigen Blöcken Interaktionsmediane von +0,00355 und −0,01586. [Auswertungs- und Unsicherheitsregel](main_study_matrix_supplement.md#auswertung-der-ergänzung)

## Typische Rekonstruktionsfehler und die 512-s-Stufe

Die Tabelle zeigt den **Median des relativen L2-Fehlers in Prozent** der sauberen Signalnorm unter den verfügbaren Ausgaben je Zelle. O minimiert die gewöhnliche MSE, K verwendet die bekannte simulierte Kovarianz. Die drei übrigen Spalten verwenden eine Schätzung aus dem jeweils angegebenen Hintergrund. Für Aussagen über eine Änderung innerhalb desselben Blocks zählen die gepaarten Differenzen.

| Signal | Rauschen | Pegel | O | K | 64 s | 512 s | 4096 s |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 200 Hz | AR(1) | Referenz | 16,18 | 16,18 | 14,73 | 17,29 | 17,10 |
| 200 Hz | AR(1) | stärker | 35,70 | 34,29 | 32,59 | 34,58 | 32,16 |
| 250 Hz | AR(1) | Referenz | 15,03 | 13,44 | 12,94 | 11,94 | 12,23 |
| 250 Hz | AR(1) | stärker | 32,07 | 28,10 | 30,77 | 29,78 | 30,40 |
| 200 Hz | weiß | Referenz | 9,64 | 10,74 | 10,49 | 9,77 | 10,12 |
| 200 Hz | weiß | stärker | 25,27 | 23,24 | 21,98 | 20,63 | 21,08 |
| 250 Hz | weiß | Referenz | 9,66 | 9,96 | 9,34 | 9,45 | 10,51 |
| 250 Hz | weiß | stärker | 20,06 | 18,97 | 18,37 | 19,97 | 19,45 |

In jeder der zwölf Kombinationen von Signal, Rauschmodell und geschätzter Hintergrunddauer war der mediane **gepaarte** Kurvenfehler bei stärkerem Rauschen höher. Die Anstiege reichten unter AR(1) von 13,33 bis 16,86 Prozentpunkten und unter weißem Rauschen von 7,21 bis 12,74 Prozentpunkten.

Bei AR(1) verbesserte der Schritt von 64 auf 512 s die Kurve bei 200 Hz in 15/28 (Referenz) bzw. 18/30 Blöcken (stärker) und bei 250 Hz in 18/29 bzw. 17/29 Blöcken. Der Schritt von 512 auf 4096 s ergab bei 200 Hz 16/30 bzw. 16/30 Verbesserungen und bei 250 Hz 14/29 bzw. 13/29. Diese sekundären Befunde begründen keine allgemeine Rangfolge der drei Dauern.

## Was an der Kovarianzschätzung messbar besser wurde

Der relative Frobeniusfehler misst die Abweichung der tatsächlich geschätzten Kovarianz von der bekannten synthetischen Kovarianz. Bei stärkerem Rauschen sank er bei **jedem** der 60 AR(1)-Blöcke sowohl von 64 auf 512 s als auch von 512 auf 4096 s. Die folgende Tabelle enthält die Gruppenmediane bei stärkerem Rauschen in Prozent. Alle Werte sind Schätzerdiagnosen aus dem Lauf.

| Signal | Rauschen | 64 s | 512 s | 4096 s | Blöcke mit Verbesserung je Schritt |
| --- | --- | ---: | ---: | ---: | --- |
| 200 Hz | AR(1) | 12,97 | 4,66 | 1,64 | 30/30 und 30/30 |
| 250 Hz | AR(1) | 12,91 | 4,58 | 1,63 | 30/30 und 30/30 |
| 200 Hz | weiß | 0,305 | 0,072 | 0,011 | 8/10 und 9/10 |
| 250 Hz | weiß | 0,165 | 0,128 | 0,031 | 6/10 und 7/10 |

400 frisch berechnete Kovarianzbedingungen enthalten diese Diagnose einschließlich ihres Bezugs zur registrierten Eingabe. Bei den drei 250-Hz-Dauern und der 200-Hz-Zwischenstufe sind die relativen Matrixfehler pro Block für beide Pegel identisch. Die beiden Pegel skalieren dieselbe Rauschziehung. Die 80 übernommenen 200-Hz-Bedingungen mit geschätzter Kovarianz enthalten im Transfer allein den ursprünglichen Ergebnissatz. Die kurz/lang-Matrixfehler dieser Referenzbedingungen sind in der Hauptserie dokumentiert. Der Gewinn an Kovarianzgenauigkeit erklärt, weshalb längerer Hintergrund für die Rauschbeschreibung sinnvoll sein kann. Eine Garantie für bessere freie Formeln folgt daraus nicht. Der Literaturvergleich von Wang und Shao betraf Rauschbeschreibungen aus Detektordaten mit anderen Endpunkten. [Hauptserie 002](main_study_results_manjaro_002.md#was-die-längere-hintergrundaufnahme-verbessert-hat) · [Wang und Shao (2024)](https://doi.org/10.1103/PhysRevD.109.043027)

## Kurven zwischen den Messzeiten und physikalische Form

Im AR(1)-Block 14 des 250-Hz-Signals wählte die 512-s-Methode am Referenzpegel die untenstehende Originalformel. Die Zeit t wird in Sekunden eingesetzt, die Ausgabe ist dimensionslos.

```text
(cos(t * 1576.9376332850125) / 0.9298806014649537) * (exp(((7.033982699221253 / cos(1576.019724304926 * t)) - 155.00047640602688) * t) - 0.026065081711314678)
```

Der relative Fehler gegenüber dem sauberen Signal betrug auf den Messzeiten 0,10027, auf dem Hauptraster 8,0254 × 10¹⁹⁵. Ein Kosinus im Nenner des Exponenten kann zwischen Messzeiten nahe null kommen. Auf dem zweiten Prüfraster betrug der Fehler derselben Formel rund 568.564. Auch die separat ausgewählte 512-s-Formel desselben Blocks am stärkeren Pegel enthielt einen Kosinus im Nenner eines Exponenten und erreichte auf dem Hauptraster einen Fehler von 6,0717 × 10¹⁰. Diese endlichen Extremwerte gehen in die 512-s-Vergleiche ein. Die primäre Wechselwirkung verwendet ausschließlich die 64- und 4096-s-Ausgaben. Eine diskrete Rasternorm ist bei solchen Ausdrücken stark von den getroffenen Zeiten abhängig. Für die physikalische Beurteilung einer Rekonstruktion sind zusätzliche Prüfzeiten und die Untersuchung von Definitionslücken deshalb wichtig.

Selbst die Auswahl mit dem kleinsten Fehler unter allen 791 Formeln hat eine Polstelle. Bei 250 Hz, weißem Rauschen, Block 8, Referenzpegel, 64 s, beträgt L auf dem Hauptraster 0,01656. Der Originalausdruck (t in Sekunden) lautet

```text
(t / (-395.75608789486415 - (-31177.98681799225 * t))) + (cos(1570.515968052101 * t) / exp(163.01145765497628 * t))
```

Der rationale Summand hat bei t ≈ 12,69345 ms einen einfachen Pol. Dort verschwindet sein linearer Nenner, während sein Zähler ungleich null und der zweite Summand endlich sind. Dieser nachträgliche Einzelbefund erklärt, warum selbst ein sehr kleiner diskreter Kurvenfehler keine physikalische Gültigkeit auf dem gesamten Intervall belegt.

Die Auswahlregeln lieferten **791 auswertbare Formeln in 800 Paketen**. Alle neun fehlenden Ausgaben entfielen auf AR(1) und hatten ein zu breites numerisches Referenzintervall. Davon betrafen zwei die oben genannten primären Paare. Die ursprüngliche Strukturprüfung schloss 117 Formeln als exakte einzelne gedämpfte Schwingung aus und ließ 674 offen. Eine nachträgliche Prüfung der gespeicherten Originalbäume schließt alle 791 aus. Eine Schwingung mit beliebiger Amplitude, Phase, positiver Dämpfung und Frequenz erfüllt eine notwendige Rangbedingung. Bei den ausgewählten Bäumen schließen gerichtete Intervalle auf beiden bereits für Lauf 002 dokumentierten Zeitanordnungen die notwendige Nulldeterminante aus. Eine getrennte Implementierung mit Arb-Intervallen bestätigt alle 791 Ausschlüsse sowohl auf dem gemeinsamen äquidistanten als auch auf einem dritten Raster. Alle 791 Intervallpaare überlappen auf dem gemeinsamen Raster. Die Auswahl der Pakete blieb die des ursprünglichen Versuchs. [Mathematische Prüfbedingung](main_study_results_manjaro_002.md#ein-ausschluss-unabhängig-von-der-schreibweise)

In 28 der ausgewählten Formeln ist ein gedämpfter Kosinus ausdrücklich als Summand neben zusätzlichen Termen geschrieben. Acht dieser Pakete wurden übernommen, 20 stammen aus den neuen Suchen. Die enge syntaktische Zählregel erkennt nur diese Schreibweise. Im 250-Hz-AR(1)-Block 10 am Referenzpegel enthält die neue 512-s-Ausgabe einen solchen Summanden mit 249,30 Hz und 5,882 ms. Die vollständige Formel hat auf dem Hauptraster 8,32 % relativen Fehler. Annäherung an die Kurve, Parameter eines einzelnen Terms und exakte Identität des gesamten Ausdrucks sind damit separat belegbar.

## Durchführung, Prüfumfang und Folgerung

Alle 640 neuen Pakete endeten im ersten registrierten Versuch, 633 mit auswertbarem Endpunkt. Bei den 160 übernommenen Paketen waren es 158. Der Ergänzungsaufruf auf Manjaro dauerte 207 h 02 min 29 s einschließlich Quellenprüfung und Archivierung. Darin enthalten sind 204,57 h neue Workerzeit und darin 193,32 h Fitzeit. Die anschließende lesende Verifikation dauerte 54 min 25 s. Das übermittelte Paket enthält den Abschlussbericht, die Registrierungen, die vier Blocktabellen, die Archivprüfsumme und beide Laufprotokolle. Hier wurden alle 40 berichteten Kontraste aus den 800 Einzelpaketen nachvollzogen und die vier Originaltabellen abgeglichen. Die Nachrechnung der 791 Kurven auf je vier Rastern bestätigte alle Rasterzuordnungen anhand ihrer Zeithashes. Gegenüber den protokollierten relativen L2-Fehlern betrug die größte relative Abweichung rund 2,3 × 10⁻¹³. Einige lokal berechnete saubere Signalvektoren weichen in den letzten Stellen von ihren gespeicherten Fingerabdrücken ab. Der Vergleich der Kurvenfehler ist daher eine numerische Nachrechnung. Der Replay der vollständigen Roharchive und Galerie ist auf dem Ausführungsrechner protokolliert. [Prüfsummen und Archivstatus](results_index.md#synthetische-ergänzungsserie-manjaro-001)

Der geplante synthetische Vergleich über drei Hintergrunddauern und zwei gemeinsame Leistungspegel ist damit abgeschlossen. Für diese beiden Signale hat sich längerer Hintergrund unter AR(1) als wirksames Mittel zur genaueren Kovarianzschätzung erwiesen. Die Rekonstruktion sollte eigenständig an Kurvenfehler, Verhalten zwischen Messpunkten und Formelstruktur beurteilt werden. Die Übertragbarkeit auf gemessenen H1-O3b-Hintergrund und die Rolle der gewählten 25 ms erfordern den eigenen Hanford-Versuch. [Abgrenzung zur Detektoranwendung](main_study_matrix_supplement.md#anschluss-an-die-hanford-anwendung)
