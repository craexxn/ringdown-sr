# Hanford O3b – Rauschen und E64-Gewichtung vor der ersten Injektion

Stand 12.12.2026, Anschluss an Phase 7. Der 295-s-Abschnitt vom 18.12.2019 bietet Platz für einen begrenzten Versuch mit 64 s lokalem Hintergrund. In den Frequenzbändern der beiden geplanten Ringdowns hängt die gemessene Rauschamplitude wenig davon ab, wo diese 64 s beginnen. Die aus der synthetischen Studie übernommene Gewichtung ist am ungefilterten H1-Strain allerdings schlecht kalibriert. Eine gezielte Änderung an der Kovarianzschätzung verbessert den Befund. Alle hier berichteten Rechnungen verwenden Messungen ohne eingefügtes Signal. [Segment- und Katalogauswahl](hanford_o3b.md) · [Daten- und Nachweispakete](results_index.md#hanford-o3b-messdatenprüfung-001)

## Messwerte und Qualitätsmasken

Geprüft wurden die beiden übertragenen Ausschnitte aus dem öffentlichen GWOSC-Produkt `O3b_4KHZ_R1`, Kanal `H1:DCS-CALIB_STRAIN_CLEAN_SUB60HZ_C01`. Der Strain ist dimensionslos und mit 4096 Hz abgetastet. Alle sechs Arrays für Messwerte, Datenqualität und Injektionsfreigaben entsprechen ihren SHA-256-Prüfsummen. Länge, Zeitbezug und Datentyp stimmen mit den GPS-Intervallen überein. Alle 1.339.392 Strain-Werte sind endlich. Für jede der 327 Sekunden stimmen alle acht erforderlichen eingebetteten Qualitäts- und Injektionsbits mit den archivierten Segmentantworten überein. [GWOSC-Datenveröffentlichung](https://doi.org/10.3847/1538-4365/acdc9f)

| Abschnitt (GPS, Ende exklusiv) | Messzeit | Verwendung |
| --- | ---: | --- |
| [1260703366, 1260703661), Dezember | 295 s | Ein lokaler Abschnitt mit Platz für E64-Training und getrennte Datenrollen. |
| [1268825422, 1268825454), März | 32 s | Zweite Aufnahme für die Rauschbeschreibung. Sie ist für ein eigenes 64-s-Training zu kurz. |

Die zusätzlichen Freigaben `BURST_CAT2` und `BURST_CAT3` fehlen im Dezember bei +6 bis +9 s und +21 bis +24 s (jeweils Ende exklusiv). Sie gehörten nicht zu den acht gewählten Kriterien. Ein zusätzliches Burst-Veto ließe ab GPS 1260703390 einen zusammenhängenden 271-s-Abschnitt übrig. Es betrifft drei Sekunden des unten verwendeten Trainingsabschnitts. Die über diesen 271-s-Abschnitt gemittelten spektralen Amplituden in den beiden Zielbändern ändern sich um weniger als 0,3 %. Für das wissenschaftliche Training muss die Maskenwahl vorab feststehen. Eine entsprechende neue Kovarianzprüfung wäre bei verändertem Trainingsabschnitt erforderlich.

## Zeitverlauf, Ränder und Frequenzlinien

Für jede volle Sekunde wurde die Bandamplitude aus der integrierten Leistung eines einseitigen Hann-Periodogramms bestimmt. Für jeden der 232 möglichen ganzzahligen Starts eines 64-s-Fensters im Dezember wurde anschließend der Median seiner 64 Sekundenwerte berechnet. Die nächste Tabelle gibt dessen kleinsten und größten Wert relativ zum Median aller 295 Sekunden an. Die Fenster überlappen sich. Die Spanne beschreibt die Empfindlichkeit gegenüber der Platzierung innerhalb dieser einen Epoche.

| Frequenzband | Kleinster Fenstermedian | Größter Fenstermedian |
| --- | ---: | ---: |
| 180 bis unter 220 Hz | 95,4 % | 103,0 % |
| 230 bis unter 270 Hz | 96,6 % | 102,9 % |

Eine zweite Rechnung verwendet mittlere Welch-Leistungsspektren mit 4-s-Hann-Fenstern, 50 % Überlappung und 0,25 Hz Frequenzauflösung. Die bandäquivalente Amplitudenspektraldichte ist die Quadratwurzel der über das jeweilige 20-Hz-Band gemittelten Leistungsdichte. Einheit ist Strain pro Quadratwurzel Hertz.

| Frequenzband | Dezember | März |
| --- | ---: | ---: |
| 190–210 Hz | 5,13 × 10⁻²⁴/√Hz | 4,79 × 10⁻²⁴/√Hz |
| 240–260 Hz | 5,14 × 10⁻²⁴/√Hz | 4,68 × 10⁻²⁴/√Hz |

Direkt bei 200 und 250 Hz ergibt sich im gemittelten Dezember-Spektrum das 0,99- bzw. 0,95-Fache der medianen Leistungsdichte der benachbarten Frequenzen in 1 bis 3 Hz Abstand. An den beiden Zentren zeigt sich damit keine dominierende dauerhafte Linie. Die kurzen gedämpften Ringdowns besitzen eine größere spektrale Breite als die Tabellenbänder. Auffällig sind unter anderem schmale Strukturen bei 504–505 Hz.

Im 20–80-Hz-Band liegt der Median der ersten acht Dezembersekunden beim 1,46-Fachen des Abschnittsmedians. Die Sekunde bei GPS 1260703378 erreicht das 4,63-Fache. Daraus allein lässt sich keine instrumentelle Ursache ableiten. Im integrierten Welch-Spektrum liegen im Dezember 99,95 % und im März 98,26 % der Leistung zwischen 0 und 20 Hz. Die breitbandige Rohvarianz und eine Amplitude, die daraus bestimmt wird, hängen somit stark vom tieffrequenten Anteil ab. Die Befunde zur Platzierung der Zielbänder gelten für diese Ausschnitte und die angegebenen Statistiken.

## Was die Gewichtung auf gemessenem Rauschen leistet

Die Datenrollen für diese technische Diagnose wurden vor der Auswertung der Messamplituden geometrisch festgelegt. Alle Zeiten sind Sekunden ab GPS 1260703366, Ende exklusiv. Das Training liegt bei [16, 80), die Validierung bei [96, 128), die Kontrolle bei [144, 208). Der Bereich [224, 279) kam in der Kovarianzdiagnose nicht zum Einsatz. Die Zeit- und Spektralübersichten umfassen auch diesen Bereich. Auf der Validierung und der Kontrolle beginnen alle 0,25 s kurze Analysefenster. Beide Fensterlängen teilen sich dieselben 128 Validierungs- und 256 Kontrollstarts. Diese Starts stammen alle aus derselben Detektorepoche.

Geprüft wird die gewichtete Rauschleistung pro Messpunkt, `Q/N = xᵀ C⁻¹ x / N`, mit dem Rauschvektor `x` und der aus dem Training geschätzten Kovarianzmatrix `C`. Bei zentriertem Rauschen und zutreffender Kovarianz ist der Erwartungswert eins. Für diese Orientierung ist keine Gaußannahme erforderlich. Kleine Werte zeigen, dass die Gewichtung die gemessenen Rauschschwankungen insgesamt schwächer bewertet als erwartet. Die Rechnung verwendet die Fenster der Hauptserie mit 103 bzw. 205 Messpunkten und den ungefilterten Strain unter der Nullmittelwert-Annahme. Eine Änderung der Amplitudeneinheit oder der Abzug des skalaren Trainingsmittels ändert den Befund des ursprünglichen Rasters kaum.

Die empirische Kovarianz überschreitet mit Konditionszahlen von 3,52 × 10¹⁰ und 6,63 × 10¹⁰ die bestehende Grenze 10⁸. Die implementierte Schrumpfung mischt die empirische Matrix mit einem Vielfachen der Identität. Das bisherige Raster wählt jeweils den kleinsten zulässigen Wert, α = 0,001. Damit ist die Matrix numerisch lösbar. Die gewichtete Rauschleistung bleibt schon im Training und ebenso in Validierung und Kontrolle weit unter eins.

Nach diesem Befund wurde einmalig der Bereich zwischen null und 0,001 feiner unterteilt. Datenrollen, Konditionsgrenze und Auswahlregel blieben gleich. Unter den zulässigen Kandidaten minimiert die Validierung die Summe aus Log-Determinante und mittlerer quadratischer Form. Die Kontrolle nahm an der Auswahl von α nicht teil. Da ihre Ausgangswerte den Anlass für den Rastervergleich gaben, bleibt sie Teil der Methodenentwicklung.

| Fenster | α, bisher | Mittleres Q/N, Kontrolle | α, feiner | Mittleres Q/N, Kontrolle |
| --- | ---: | ---: | ---: | ---: |
| 25 ms, 103 Punkte | 0,001 | 0,104 | 0,000001 | 0,896 |
| 50 ms, 205 Punkte | 0,001 | 0,080 | 0,000003 | 0,863 |

Auch in den Richtungen der bekannten gedämpften Kosinusvektoren `h` verbessert sich die Kalibrierung. Gemessen wurde das mittlere Quadrat von `hᵀ C⁻¹ x / √(hᵀ C⁻¹ h)`, ebenfalls mit Referenzwert eins. Für 200 und 250 Hz steigen die Werte bei 25 ms von 0,027 und 0,017 auf 0,882 und 1,022. Bei 50 ms steigen sie von 0,022 und 0,015 auf 0,802 und 0,952. Beide Rasterergebnisse wurden mit der Kovarianzschätzung des Repositorys gegengerechnet. Es wurden weder Software-Injektionen noch Rekonstruktionsläufe ausgeführt.

## Konsequenz für den Hanford-Versuch

Der nächste Schritt ist ein **vorab festgelegter technischer E64-Vorlauf im Dezember**. Erste Wahl für die Prüfung ist das feinere Raster mit derselben Konditionsgrenze. Es brachte bereits ohne zusätzlichen Filter eine messbare Verbesserung. Vor Einsatz sind Maskenwahl, Datenrollen einschließlich Schutzabständen, zulässige Abweichungen der Rauschdiagnosen und die Entscheidung für den Fall einer unzureichenden Kalibrierung schriftlich festzulegen. Für eine neue Rauschkontrolle lassen sich eigene Zeitpunkte innerhalb des für die Kovarianzdiagnose ausgesparten Bereichs reservieren. Die dafür nötige Zeit ist von den späteren Injektionszeiten zu trennen. Auch so bleibt die Übertragbarkeit auf andere Detektorepochen offen.

Die Amplitudenregel muss angeben, in welchem Datenraum die mittlere Signalleistung und die Rauschvarianz bestimmt werden. Bei zusätzlicher Filterung sind Filter, Randbehandlung und die Behandlung der Modellkurven vorab festzulegen. Für den Vergleich von 25 und 50 ms bleiben GPS-Start, Rauschrealisierung, Injektionsamplitude und Ringdown jeweils identisch. Erst die Injektionsversuche können zeigen, wie gut sich die Kurven und Formeln unter gemessenem Detektorrauschen rekonstruieren lassen. Ein zusätzlicher 512- oder 4096-s-Arm ist mit diesen Intervallen ausgeschlossen. [Fenstervergleich und Literatur](hanford_o3b.md#was-der-vergleich-der-analysefenster-messen-soll)
