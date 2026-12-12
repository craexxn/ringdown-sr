# Hanford O3b – technischer Vorlauf 001 vom 12.12.2026

**Die Gewichtung bestand die vorab festgelegte Rauschkontrolle für 25 und 50 ms.** Im Anschluss wurden beide Ringdowns in getrennte Kopien desselben gemessenen H1-Fensters eingefügt. Bei vorgegebener Frequenz, Phase und Abklingzeit lagen die vier Amplitudenschätzungen 6 bis 11 % über der eingesetzten Amplitude. Der Vorlauf belegt die technische Durchführbarkeit dieses eng begrenzten Vergleichs. Der Test der freien Formelsuche steht noch aus.

Die [Festlegung vor der Ausführung](hanford_o3b_vorlauf_001.md) liegt seit Commit `b4a184de59dad1fdbf0e59c7a3171c2a6ea08147` vor. Die numerische Auswertung verwendet die dortigen Module für Signal, Verlust und Kovarianzschätzung. Der Ausführungstreiber, die unabhängige Gegenrechnung und die Punktdaten liegen im [Nachweispaket](results_index.md#hanford-o3b-technischer-vorlauf-001). Messdatenquelle ist der Dezemberausschnitt des GWOSC-Produkts `O3b_4KHZ_R1`. Es gab keine zusätzliche Filterung.

## Rauschkontrolle

Alle elf verlangten Qualitäts- und Injektionsfreigaben sind von +32 bis +279 s ab GPS 1260703366 durchgehend gesetzt. Die acht Sekunden langen Blöcke in Training, Validierung und Kontrolle erreichten in den beiden Frequenzbändern 93,6 bis 107,9 % bzw. 95,2 bis 107,5 % der jeweiligen Trainingsreferenz. Die zulässige Spanne betrug 75 bis 125 %. Alle 16 Blöcke bestanden in beiden Bändern.

| Kennzahl | 25 ms | 50 ms | Grenze |
| --- | ---: | ---: | --- |
| Vollständige Trainingsfenster aus 64 s | 2.545 | 1.278 | 9 bzw. 154 Restsamples |
| Gewählte Schrumpfung α | 0,000001 | 0,000003 | festes Raster |
| Konditionszahl | 8,80 × 10⁷ | 4,05 × 10⁷ | ≤ 10⁸ |
| Mittleres Q/N | 0,887 | 0,877 | 0,75 bis 1,25 |
| Mittleres z², 200 Hz | 0,936 | 0,897 | 0,60 bis 1,40 |
| Mittleres z², 250 Hz | 1,001 | 0,866 | 0,60 bis 1,40 |
| Mittleres z, 200 Hz | −0,117 | −0,098 | −0,30 bis 0,30 |
| Mittleres z, 250 Hz | −0,076 | −0,079 | −0,30 bis 0,30 |

Q/N misst die gewichtete Rauschleistung pro Messpunkt. Die Projektion z beschreibt, wie stark sich das Rauschen entlang der bekannten Signalform auswirkt. Die Grenzen gelten für die Mittel über die 128 Kontrollstarts. Einzelne Fenster können außerhalb liegen. Beide mittleren Q/N liegen rund 11 bis 12 % unter dem Idealwert eins. Für beide Fensterlängen wählte die Validierung erneut den kleinsten nach der Konditionsprüfung zulässigen Rasterwert. Die feine Unterteilung des Rasters ist damit für diesen Ausschnitt praktisch relevant. Die 128 Starts gehören zu derselben Epoche. Die neue Kontrolle war bereits in den früheren zeitlichen und spektralen Übersichten enthalten.

## Was bei der technischen Injektion gemessen wurde

Der gemeinsame Start beider getrennten Kopien liegt bei **GPS 1260703630**. Die ersten 103 Werte stimmen jeweils bitgenau mit dem Präfix der 205 Werte überein. Das Modell lautet `s(t) = A exp(−t/τ) cos(2πft)` mit Zeit t in Sekunden seit Beginn der Injektion. Geschätzt wurde ausschließlich A mit verallgemeinerten kleinsten Quadraten (GLS). In der Tabelle stehen die Amplituden in 10⁻²¹ Strain. Die Prozentangabe in Klammern ist der vorzeichenbehaftete relative Fehler.

| Wellenform | Eingesetzt | Geschätzt bei 25 ms | Geschätzt bei 50 ms |
| --- | ---: | ---: | ---: |
| 200 Hz / 4 ms | 1,30086 | 1,37859 (+5,98 %) | 1,44386 (+10,99 %) |
| 250 Hz / 6 ms | 1,06315 | 1,13147 (+6,43 %) | 1,16448 (+9,53 %) |

Die mittlere Signalleistung der 103 Punkte geteilt durch die breitbandige Trainingsvarianz beträgt 1,005 × 10⁻⁵ bzw. 9,472 × 10⁻⁶. Das tieffrequente Rauschen dominiert die Rohvarianz. Die gewählte geschätzte Signalnorm von zehn ermöglicht eine technische Prüfung bei sichtbarem Einfluss des Rauschens auf die gewichtete Schätzung. Die nominalen 10 % beziehen sich auf die Standardabweichung im idealisierten Modell. Einzelne Schätzfehler dürfen darüber liegen.

## Welchen Beitrag leisten die zusätzlichen 25 ms?

Unter der geschätzten 205-Punkte-Kovarianz entfallen **8,16 % bzw. 8,80 %** der gesamten modellierten Amplitudeninformation auf die Ergänzung um die letzten 102 Messpunkte. Für diese Rechnung stammt die kurze Gewichtung aus dem führenden Hauptblock derselben Matrix. Die Zusatzpunkte können auch über Korrelationen helfen, den Rauschanteil in den ersten 25 ms zu bestimmen. Das erklärt, warum ihr Informationsanteil die sehr kleine [zusätzliche ungewichtete Signalenergie](hanford_o3b.md#was-der-vergleich-der-analysefenster-messen-soll) übersteigen kann. Die Schätzung der Korrelationen selbst unterliegt Unsicherheit.

**Nachträgliche Plausibilitätsprüfung.** Auf den bereits ausgewerteten 128 Kontrollstarts lässt sich für eine bekannte Wellenform der Amplitudenfehler direkt aus der Projektion des Rauschens berechnen. Wegen der Linearität von GLS gilt `(Â−A)/A = (hᵀ C⁻¹ x)/(A hᵀ C⁻¹ h)`. Die Tabelle zeigt die Wurzel des Mittels der quadrierten relativen Fehler. Diese Zusatzrechnung nutzte ausschließlich vorhandene Rauschfenster und änderte keine Entscheidung des Vorlaufs.

| Form | 25 ms, eigene Schätzung | 25 ms, Hauptblock aus C₂₀₅ | 50 ms, C₂₀₅ |
| --- | ---: | ---: | ---: |
| 200 Hz / 4 ms | 9,67 % | 10,17 % | 10,29 % |
| 250 Hz / 6 ms | 10,01 % | 10,24 % | 9,88 % |

Das zusätzliche Fenster zeigt auf diesen Messwerten keinen einheitlichen Vorteil. Bei 200 Hz wächst der Fehler etwas, bei 250 Hz sinkt er etwas. Auch die einzelne Injektionszeit erlaubt keine Auswahl der Fensterlänge. Die Beschränkung auf eine Epoche und die Abhängigkeit zwischen Kontrollfenstern begrenzen die Übertragbarkeit.

## Nachprüfung und Anschluss

Die unabhängige Rechnung verwendete eine Singulärwertzerlegung der Trainingsvektoren, eine eigene Fourier-Rechnung für die Bänder und das Schur-Komplement für den Informationszuwachs. Sie reproduzierte die Auswahl von α, die Kontrollentscheidung, alle vier Amplitudenschätzungen und die beiden Informationsanteile. Die gemessenen Kosten der ersten Rechnung umfassen Messdatenprüfung, Schätzung, Kontrolle und technische Injektionen. Die separate Gegenrechnung und die Abbildung liegen außerhalb dieser Messung.

Der nächste methodische Schritt ist ein begrenzter technischer Test der freien Suche mit derselben gepaarten Eingabe und den beiden Gewichtungen O und E64. Dabei ist zu prüfen, ob die freie Suche die viel stärkere niederfrequente Bewegung des Rohsignals als Teil der gesuchten Formel übernimmt. Für die spätere Fallstudie müssen Eingabeskalierung, Suchprofil, Fehlermetriken, Zeitpunkte und Abbruchregeln vorab feststehen. Der reservierte Bereich von +272 bis +279 s wurde in diesem Vorlauf nicht für Schätzung oder Injektion verwendet. Die wissenschaftliche Frage zum Fenstervergleich bleibt für beide Signale offen.
