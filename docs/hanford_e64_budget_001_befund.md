# Hanford O3b – was bringt die längere Formelsuche?

12.12.2026, Phase 7. [Versuchsprotokoll](hanford_e64_budget_001.md) · [Prüfanleitung](hanford_e64_budget_replay.md) · [Originale und Kosten](results_index.md#hanford-o3b-e64-budgetvergleich-001)

**Mehr Suchzeit senkte den Trainingsverlust in allen vier Fällen.** Auf den ersten 25 ms lag nur eine der vier Paketausgaben näher an der sauberen Kurve als im kurzen Vorlauf. Die Suche mit 50 ms lieferte für beide Signale das bessere der beiden Paketergebnisse. Keiner der 16 Einzelstarts erreichte beim ungewichteten Kurvenfehler die Güte der Nullkurve.

## Was hier verglichen wird

Die beiden künstlichen Ringdowns beginnen bei GPS 1260703630 in getrennten Kopien **derselben** Hanford-Messdaten. Die lange Beobachtung enthält alle 103 Messpunkte der kurzen und 102 weitere Punkte. Beide Fenster nutzen dieselben 64 s zur Rauschschätzung, aber je eine eigene Kovarianzmatrix. Die vier Pakete mit jeweils vier frischen Suchen sind ein Entwicklungsversuch an einem einzigen Rauschbeispiel. Die Zeit ab GPS 1260703638 blieb für diese Suchen ausgespart.

Für den Vergleich dient der relative L₂-Fehler zur sauberen Injektion auf den ersten 103 Messpunkten. Ein Wert von 0 bedeutet exakte Übereinstimmung, 1 entspricht der Nullkurve. Im [Vorlauf](hanford_pysr_technical_001_befund.md) gab es pro Kombination einen E64-Start mit zehn Iterationen. Der erste neue Start nutzt denselben Seed für 1.000 Iterationen. Die Paketauswahl berücksichtigt alle vier neuen Starts mit je 1.000 Iterationen. Das Prüfraster umfasst 1.024 weitere Zeitpunkte in den ersten 25 ms.

| Signal | Fenster | Vorlauf | Start 1 | Paket | Paket am Prüfraster | Gewählter Start |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 200 Hz / 4 ms | 25 ms | 36,075 | 1,492 | 39,368 | 41,441 | 3 |
| 200 Hz / 4 ms | 50 ms | 1,260 | 34,700 | 1,773 | 1,790 | 4 |
| 250 Hz / 6 ms | 25 ms | 65,273 | 35,642 | 35,642 | 37,001 | 1 |
| 250 Hz / 6 ms | 50 ms | 9,846 | 13,821 | 13,821 | 14,169 | 1 |

Bei 200 Hz verringerte sich der Fehler der Paketausgabe mit 50 ms gegenüber 25 ms um 95,5 %, bei 250 Hz um 61,2 %. Das unregelmäßige Prüfraster bestätigt die Richtung. Der Vergleich einzelner Starts mit gleichem Seed zeigt die Unsicherheit dieses Befunds. Bei 200 Hz schnitt das längere Fenster in zwei von vier Paaren besser ab, bei 250 Hz in drei von vier. Die acht Paare teilen sich denselben Rauschabschnitt. Daraus entsteht keine belastbare Schätzung eines allgemeinen Fenstereffekts.

Der erste längere Start verbesserte die Messpunktfehler gegenüber dem Vorlauf in beiden 25-ms-Fällen. Er verschlechterte sie in beiden 50-ms-Fällen. Die Paketauswahl fiel bei 200 Hz zweimal auf einen anderen Start. Die beiden Budgetstufen unterscheiden sich sowohl in der Iterationszahl als auch in der Zahl der Starts. Bei 200 Hz und 25 ms hatte die [frühere Formel](hanford_pysr_technical_001_befund.md) zudem eine Polstelle zwischen zwei Messpunkten. Der Zahlenvergleich dort gilt ausschließlich für die endlichen Raster.

## Warum der Trainingsverlust ein anderes Bild ergibt

Die Suche minimiert die gewichtete Abweichung zur verrauschten Beobachtung im ganzen Suchfenster. Der anschließende Vergleich zur sauberen Injektion misst die Rekonstruktionsgüte. Die rechte Spalte normiert diese Abweichung mit derselben gewichteten Signalnorm im ganzen Fenster. Alle Trainingsverluste sind innerhalb einer Zeile vergleichbar. Die saubere Injektion und die Nullkurve dienen als nachträgliche Referenzen.

| Signal | Fenster | Verlust Nullkurve | Verlust Injektion | Verlust Vorlauf | Verlust Paket | Gewichteter relativer Kurvenfehler |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 200 Hz | 25 ms | 2,0850 | 0,9981 | 1,3327 | 0,8906 | 0,420 |
| 200 Hz | 50 ms | 1,4966 | 0,9926 | 1,1116 | 0,9070 | 0,468 |
| 250 Hz | 25 ms | 2,0938 | 0,9981 | 2,0851 | 0,8371 | 0,464 |
| 250 Hz | 50 ms | 1,5077 | 0,9926 | 1,2327 | 0,9109 | 0,663 |

Alle vier ausgewählten Formeln erreichen einen geringeren Trainingsverlust als die saubere Injektion. Ein Teil der Rauschrealisierung lässt sich mitanpassen. In der gewichteten Norm sind alle vier Vorhersagen näher an der Injektion als die Nullkurve. Im ursprünglichen Strain ist das Verhältnis jeweils umgekehrt. Bei der Gewichtung werden mit der Fensterlänge zugleich die Matrix, die Zahl der Punkte und die Bezugsnorm verändert.

Nur bei 200 Hz und 50 ms hatte die ausgewählte Formel auch den kleinsten ungewichteten Fehler der vier Starts. Besonders deutlich wird der Unterschied bei 200 Hz und 25 ms. Der Übergang von Start 1 zu Start 3 senkt den Trainingsverlust von 0,9295 auf 0,8906 und erhöht den Fehler von 1,492 auf 39,368. Die saubere Kurve durfte für die Auswahl keine Rolle spielen. Auch der nachträglich günstigste der 16 Einzelstarts blieb über 1. Diese Aussage betrifft die pro Start ausgewählte Formel. Die übrigen Kandidaten waren keine weiteren Methodenausgaben.

## Was die Gewichtung übersieht

Die folgende Zerlegung ist eine **nachträgliche Diagnose**. Für den Fehlervektor e zwischen ausgewählter Formel und Injektion auf den ersten 103 Punkten ist der Anteil des konstanten Versatzes an der Fehlerquadratsumme gleich `103 · Mittelwert(e)² / ‖e‖²`. Der Restfehler ist die Norm der Abweichung vom Fehlermittelwert, geteilt durch die Norm der sauberen Injektion. Dazu muss die Injektion bekannt sein. Die Originalvorhersagen bleiben unverändert.

Als Kontrolle dient ein konstanter Fehler, dessen Betrag dem Effektivwert der Injektion auf den ersten 103 Punkten entspricht. Sein relativer Fehler auf diesen Punkten ist genau 1. Die letzte Spalte zeigt, wie stark die E64-Matrix diesen Fehler über das jeweilige gesamte Fenster gewichtet. Dafür wird seine gewichtete Norm durch die gewichtete Norm der Injektion geteilt.

| Signal | Fenster | Konstanter Anteil am Fehlerquadrat | Relativer Restfehler | Gewichteter Fehler der konstanten Kontrolle |
| --- | ---: | ---: | ---: | ---: |
| 200 Hz | 25 ms | 93,32 % | 10,174 | 0,001496 |
| 200 Hz | 50 ms | 25,81 % | 1,527 | 0,002604 |
| 250 Hz | 25 ms | 99,86 % | 1,329 | 0,001452 |
| 250 Hz | 50 ms | 83,83 % | 5,558 | 0,002470 |

Die geschätzte Kovarianz gewichtet konstante Abweichungen sehr schwach. In drei Paketen erklärt der Mittelwert mehr als vier Fünftel der Fehlerquadratsumme. Selbst bei exakt bekanntem Fehlermittelwert bliebe in allen vier Fällen ein Restfehler über 1. Ein bloßer Abzug eines konstanten Werts von den fertigen Kurven wäre damit unzureichend. Eine geänderte Vorverarbeitung **vor** der Suche kann auch den Suchverlauf verändern. Ihre Wirkung ist hier offen.

## Kurven und Formeln

Keine der vier ausgewählten Kurven wechselt auf den ersten 103 Messpunkten das Vorzeichen. Am nächsten kommt der Injektion die 200-Hz-Formel aus dem 50-ms-Fenster. Sie enthält einen Kosinus mit rund 204,61 Hz innerhalb einer Exponentialfunktion. Ihr Anfangswert ist rund 2,62-mal so groß wie der eingesetzte Wert. Sie verfehlt bereits die erste negative Halbwelle. Die Frequenz des inneren Terms allein wäre als zurückgewonnene Ringdown-Frequenz irreführend.

Die Projektprüfung bestätigt für alle vier Originalbäume die Definition im geschlossenen Suchfenster und lässt die genaue Formelfamilie offen. Die unabhängige Intervallrechnung bestätigt die Definitionsbereiche. Fünf äquidistante Funktionswerte eines einzelnen gedämpften Kosinus erfüllen eine Rekursion zweiter Ordnung. Die zugehörige 3×3-Hankel-Determinante muss daher verschwinden. Für jede der vier Formeln liegt mindestens ein eingeschlossenes Determinantenintervall vollständig außerhalb von null. Damit ist die exakte Zugehörigkeit zur einzelnen gedämpften Kosinusfamilie in allen vier Fällen ausgeschlossen. Die Nachweise stehen mit ihren Zeitpunkten in `ergebnisse/audit.json`.

## Prüfung und Ausführung

Der Entwicklungsversuch lief in der Cloud mit vier zeitlich überlappenden Paketen. Alle 16 Worker erreichten 1.000 Iterationen und endeten mit Rückgabecode 0. Es gab keine Ausfälle, Ersatzstarts oder ausgelassenen Fälle. Der äußere Shell-Aufruf endete trotz vier erfolgreicher Paketberichte mit Code 1. Die Ursache ist aus den gespeicherten Protokollen nicht eindeutig rekonstruierbar. Der Erfolgsnachweis stützt sich auf die einzeln geprüften Originale und Abschlussberichte. Der Projektprüfer und die getrennte Nachrechnung bestätigten alle vier Pakete mit 255 Kandidaten und ihrer Auswahl. Alle 16.388 dichten und 4.096 unregelmäßigen Auswertungen der vier ausgewählten Bäume waren endlich.

Zwischen erster Start- und letzter Endmarke lagen 2.367,510 s. Die Summe der überlappenden Workerzeiten betrug 8.201,291 s, davon 7.734,914 s im Fit. Zusammen wurden 8.024,171 CPU-s für die Worker gemessen. Die Zeiten schließen die spätere Auswertung und Archivierung aus. Das Nachweispaket enthält die Originalformeln, alle Plotpunkte, die vier Suchpakete und die sieben Seiten des PDF-Berichts.

## Was daraus folgt

Die begrenzte H1-Fallstudie bleibt bis zur Prüfung der Vorverarbeitung offen. Als ersten Schritt bietet sich eine kleine Kontrolle mit den 64 Messpunkten unmittelbar vor einer möglichen Injektion an. Ihr Mittelwert könnte den lokalen Grundpegel schätzen. Das Modell hat vor Signalbeginn den Wert null. Ein geschätzter Grundpegel aus den 103 oder 205 Signalpunkten würde hingegen auch Signalanteile entfernen und die gemeinsame erste Fensterhälfte verändern. Die Kontrolle muss zeigen, wie viel langsame Bewegung nach einem solchen Abzug übrig bleibt. Sie muss die Schätzung des Grundpegels in jedem Rauschfenster identisch wiederholen und die Kovarianz anschließend neu bestimmen. Zu klären sind zeitliche Trennung, Stabilität, Signalantwort und Randbehandlung. Eine nachträgliche Zentrierung mit Kenntnis der sauberen Kurve scheidet für die praktische Anwendung aus.

Die synthetische Frage nach 25 gegenüber 50 ms bleibt eigenständig. Ihre Auswertung erfordert dieselben vorderen Messpunkte und denselben Bewertungsmaßstab in beiden Fenstern. Die Übernahme vorhandener 25-ms-Ergebnisse setzt den belegten Abgleich der Daten, Seeds, Methoden und Bewertungsregeln voraus. Beide Hauptversuche sind für die lokale Ausführung auf Manjaro vorgesehen. Der vorliegende Entwicklungsversuch ändert die abgeschlossene synthetische Studie nicht.
