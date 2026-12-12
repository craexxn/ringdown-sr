# Hanford O3b – was die freie Formelsuche im technischen Vorlauf fand

**Keine der acht ausgewählten Formeln traf das saubere Signal auf den ersten 103 Messpunkten besser als die Nullkurve.** Der niedrigste relative Fehler betrug 1,260. Diese Formel fällt exponentiell ab und enthält keine Schwingung. Alle acht Suchen und ihre Nachprüfungen liefen technisch erfolgreich.

Am 12.12.2026 wurden die [acht festgelegten Suchen](hanford_pysr_technical_001.md) in Phase 7 ausgeführt. Sie verwenden dieselbe H1-Rauschrealisierung ab GPS 1260703630 wie der [Vorlauf mit bekannter Form](hanford_o3b_vorlauf_001_befund.md). Dort war nur die Amplitude zu schätzen. Hier kann PySR die Struktur und Konstanten der Formel frei wählen. Pro Kombination gab es einen Start mit zehn Iterationen. Der Test untersucht das Verhalten der Suche an einem Entwicklungsbeispiel. Er erlaubt keine Schätzung einer Erfolgsquote für Hanford.

## Kurvenfehler auf derselben Zeitachse

O minimiert den gewöhnlichen mittleren quadratischen Fehler zur verrauschten Beobachtung. E64 gewichtet die Residuen mit der aus 64 s separatem Hintergrund geschätzten inversen Kovarianz. Der **Kurvenfehler** misst dagegen den Abstand zur sauberen Injektion in den ursprünglichen Strain-Werten, geteilt durch deren Norm. Beide Normen sind euklidisch. Null bedeutet exakte Übereinstimmung an den Messpunkten, eins entspricht dem Fehler einer Nullkurve.

| Ringdown | Suchfenster | Arm | Fehler erste 103 | Fehler ganzes Fenster | r zum Rauschen | Gewichteter Fehler ganzes Fenster |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| 200 Hz / 4 ms | 25 ms | O | 596,996 | 596,996 | konstant | – |
| 200 Hz / 4 ms | 25 ms | E64 | 36,075 | 36,075 | −0,27620 | 0,658 |
| 200 Hz / 4 ms | 50 ms | O | 639,103 | 772,328 | 0,97712 | – |
| 200 Hz / 4 ms | 50 ms | E64 | 1,260 | 1,260 | −0,27903 | 0,722 |
| 250 Hz / 6 ms | 25 ms | O | 652,430 | 652,430 | 0,99967 | – |
| 250 Hz / 6 ms | 25 ms | E64 | 65,273 | 65,273 | konstant | 1,001 |
| 250 Hz / 6 ms | 50 ms | O | 652,299 | 800,401 | 0,99967 | – |
| 250 Hz / 6 ms | 50 ms | E64 | 9,846 | 14,008 | −0,23496 | 0,857 |

Die Pearson-Korrelation r bezieht sich ebenfalls auf die ersten 103 Punkte. Bei einer konstanten Vorhersage ist sie undefiniert. Der gewichtete Fehler normiert mit der gewichteten Signalnorm im jeweiligen Fenster. Drei E64-Kurven liegen damit unter eins. Im ursprünglichen Datenraum liegen alle über eins. Die beiden Maßstäbe beantworten unterschiedliche Fragen.

Die drei zeitabhängigen O-Kurven folgen der langsamen Bewegung im Rauschen. Die vierte O-Kurve erfasst einen konstanten Versatz. E64 ergibt in allen vier Paaren einen kleineren Fehler auf den ersten 103 Messpunkten als O. In beiden E64-Paaren mit gleichem Signal verkleinert sich der Fehler beim Übergang von 25 auf 50 ms. Die beiden längeren E64-Formeln enthalten nur einen abfallenden Exponentialterm, bei 250 Hz zusätzlich einen konstanten Versatz. Der Befund reicht für keine Empfehlung zur Fensterlänge. Mit der Länge ändern sich auch die geschätzte Matrix und der Suchverlauf.

## Nachträgliche Prüfung der Trainingsverluste

Welche Kurve hätte die jeweilige Verlustfunktion bevorzugt, wenn die Suche die eingesetzte Signalform genau gefunden hätte? Für jede Beobachtung wurden die Verluste der Nullkurve und der sauberen Injektion nachgerechnet und dem gespeicherten Verlust der ausgewählten Formel gegenübergestellt. Es gab keine neue Anpassung oder Auswahl. Kleinere Werte sind besser. Die Vergleichseinheit ist jeweils eine Tabellenzeile. O verwendet quadrierte Einheiten von 10⁻²⁰ Strain, E64 liefert einen dimensionslosen Wert.

| Signal | Fenster | Arm | Nullkurve | Injektion | Gewählte Formel |
| --- | ---: | --- | ---: | ---: | ---: |
| 200 Hz | 25 ms | O | 313,7514 | 313,8179 | 34,9492 |
| 200 Hz | 25 ms | E64 | 2,0850 | 0,9981 | 1,3327 |
| 200 Hz | 50 ms | O | 237,3295 | 237,3629 | 2,8891 |
| 200 Hz | 50 ms | E64 | 1,4966 | 0,9926 | 1,1116 |
| 250 Hz | 25 ms | O | 313,7806 | 313,8179 | 0,0240 |
| 250 Hz | 25 ms | E64 | 2,0938 | 0,9981 | 2,0851 |
| 250 Hz | 50 ms | O | 237,3443 | 237,3629 | 0,0234 |
| 250 Hz | 50 ms | E64 | 1,5077 | 0,9926 | 1,2327 |

Bei O würde die exakte Injektion in allen vier Vergleichen gegen die gefundene Kurve verlieren. Schon die Nullkurve hat hier geringfügig weniger Trainingsverlust als die Injektion. Längere Optimierung desselben Kriteriums kann daher auch die Anpassung an den Hintergrund verbessern. Bei E64 liegt der Verlust der gefundenen Formel um rund 12 bis 109 % über dem der sauberen Injektion. Hier besteht Spielraum für die Suche. Auch ein kleinerer Trainingsverlust garantiert keine bessere Rekonstruktion.

## Nachträgliche Prüfung der Originalformeln

Alle 32.776 zusätzlichen Auswertungen auf den acht dichten Rastern waren endlich. Die Intervallprüfung findet dennoch bei **200 Hz, 25 ms, E64** einen einfachen Pol bei rund **0,259439508316056 ms** zwischen dem zweiten und dritten Messpunkt. Der Betrag der Phase im Kosinus des Nenners fällt streng monoton durch π/2. Der Zähler ist dort positiv und die Nennerableitung von null verschieden. Die Kurve ist unbeschränkt. Ein Fehler auf einem endlichen Raster beschreibt hier keinen kontinuierlichen L²-Fehler. Im Plot ist die Verbindung an der Polstelle unterbrochen.

Die sieben übrigen Originalbäume sind bis zum letzten Messpunkt und bis zum jeweiligen nominellen Fensterende definiert. Keine der acht Formeln ist exakt von der Form `A exp(−b t) cos(ω t + φ)` mit A ≠ 0, b > 0 und ω ≠ 0. Der reguläre Strukturprüfer schloss drei Formeln aus. Für die fünf übrigen Bäume hält die Zusatzprüfung die Gründe getrennt fest.

- Der innere Pol schließt Gleichheit mit einem überall endlichen Ringdown aus.
- Die nichtverschwindende rationale O-Formel bei 200 Hz und 50 ms kann nach Multiplikation mit ihrem Nenner keine analytische Identität mit einer Funktion mit unendlich vielen reellen Nullstellen ergeben.
- Die beiden O-Formeln bei 250 Hz sind ganze gerade Funktionen. Übereinstimmung auf einem offenen Intervall würde Gleichheit auf der ganzen reellen Achse erzwingen. Ein in einer Zeitrichtung abklingender einzelner Ringdown mit positiver Dämpfung ist nicht gerade.
- Die E64-Formel bei 250 Hz und 50 ms ist eine ganze Funktion mit einem von null verschiedenen Grenzwert für große positive Zeiten. Der Ringdown strebt gegen null.

Die Originalauswahl bleibt in jedem Fall erhalten. Die Zugehörigkeit zu einer Formelfamilie und der Kurvenfehler werden getrennt beurteilt.

## Folgerung für die begrenzte Fallstudie

Vorerst keine große Messserie mit unveränderten Rohdaten starten. Als nächster Entwicklungsschritt bietet sich ein kleiner, vorab festgelegter Budgetvergleich für E64 auf genau diesen Entwicklungsdaten an. Damit lässt sich prüfen, ob mehr Suchzeit die Kurve im ursprünglichen Datenraum verbessert. Parallel sollte für beide Verfahren eine gemeinsame Vorverarbeitung gegen die langsame Bewegung des Hintergrunds an getrennten Rauschdaten geprüft werden. Jeder lineare Filter muss konsistent auf Beobachtung, Signal und Kandidatenmodell wirken. Die Gewichtung muss im selben Datenraum gelten. Randbehandlung, mögliche Informationsverluste und die Gültigkeit zwischen den Messpunkten sind vor einer Änderung des Vergleichs festzulegen.

Der reservierte Bereich von +272 bis +279 s im Dezemberabschnitt blieb für die Injektionen und Suchen ungenutzt. Die frühere explorative Rauschanalyse umfasste den gesamten Abschnitt. Der technische Test ändert weder die Ausschlussmasken noch die synthetischen Ergebnisse. Der [anschließende Budgetvergleich](hanford_e64_budget_001_befund.md) wurde mit eigenem Protokoll auf derselben Entwicklungszeit durchgeführt. Vorverarbeitung und abschließende Hanford-Fallstudie bleiben offen.

[Originale, Prüfungen, Ausführungsstand und Kosten](results_index.md#hanford-o3b-freie-formelsuche-001)
