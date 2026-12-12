# Technischer Hanford-Vorlauf 001 mit 64 s Hintergrund

Festlegung vom 12.12.2026 vor der neuen Rauschkontrolle, Phase 7. Ausgangspunkt sind die [Segment- und Katalogprüfung](hanford_o3b.md) und die [explorative Kalibrierung](hanford_o3b_rauschpruefung.md) auf Stand `3fb5b857dee588cb84e00ce32a389a088b337e66`. Dieser Vorlauf prüft, ob die Rauschgewichtung auf zusätzlichen Zeitpunkten für beide Fenster technisch brauchbar ist. Bei Erfolg folgt ein Test der Einfügung und der Rückgewinnung der Amplitude bei **vorgegebener Wellenform**. Eine freie Formelsuche und eine wissenschaftliche Serienauswertung benötigen ein eigenes Protokoll.

## Messdaten und feste Zeitpunkte

Es gilt der geprüfte GWOSC-Ausschnitt H1, O3b_4KHZ_R1, 4096 Hz ab GPS 1260703366. Das [Messdatenarchiv](results_index.md#hanford-o3b-messdatenprüfung-001) ist durch SHA-256 `886a6ebe7f7b57df31145c43d8775ab7e03c8288733e20ab8b0433967e91b373` gebunden. Die acht Masken und die Katalogausschlüsse aus der Segmentprüfung gelten fort. Für den gesamten verwendeten Bereich von +32 bis +279 s werden zusätzlich alle Burst-Qualitätsfreigaben verlangt. Das Training beginnt acht Sekunden nach der letzten fehlenden Burst-Freigabe. Die Strain-Werte bleiben im veröffentlichten Datenraum, ohne weitere Filter, Abtastratenänderung oder Abzug eines geschätzten Offsets.

| Rolle | Sekunden ab Beginn, Ende exklusiv | GPS | Verwendung |
| --- | --- | --- | --- |
| Schätzertraining | [32, 96) | [1260703398, 1260703462) | Alle vollständigen, aufeinanderfolgenden Fenster je Länge ab Trainingsbeginn |
| Validierung | [104, 136) | [1260703470, 1260703502) | 128 Fenster mit Startabstand 0,25 s ab Rollenbeginn |
| Neue Rauschkontrolle | [224, 256) | [1260703590, 1260703622) | 128 Fenster mit genau demselben Zeitraster relativ zum Rollenbeginn |
| Technische Injektion | ab +264 | 1260703630 | Ein gemeinsamer Start, getrennte Kopien für beide Signale |
| Reserve | [272, 279) | [1260703638, 1260703645) | Für diesen Vorlauf ausgespart |

Zwischen den Rollen liegen mindestens acht volle Sekunden bis auf den Abstand vom Ende des 205-Punkte-Injektionsfensters zur Reserve von gut 7,94 s. Bei der Injektion sind nur die ersten 205 Messpunkte ab Start belegt. Zwischen Training und Validierung sowie vor der Injektion dienen die Abstände der zeitlichen Trennung. Die Zeit- und Spektralübersicht der vorausgegangenen Exploration umfasste den gesamten Abschnitt. Die neue Kontrolle war für die Prüfung der Gewichtung ausgespart. Alle Fenster stammen aus einer einzigen Detektorepoche. Die zeitlichen Abstände garantieren keine statistische Unabhängigkeit.

## Gewichtung und gemeinsame Entscheidung

Für 25 ms (N = 103) und 50 ms (N = 205) wird die [Kovarianzschätzung](../src/ringdown_sr/covariance_estimation.py) separat aufgerufen. Dabei gilt die Arbeitsannahme eines Mittelwerts von null. Vor den Matrixrechnungen wird Strain mit 10²⁰ multipliziert. Die Ausgaben für die Wellenformen werden in Strain zurückgerechnet. Unter den Kandidaten mit erfolgreicher Zerlegung und Konditionszahl höchstens 10⁸ minimiert die Validierung die Summe aus Log-Determinante und mittlerem Q. Ein Gleichstand bevorzugt das kleinere α. Die Trainingsmatrix S wird mit `C = (1−α) S + α tr(S) I/N` geschrumpft. Das Raster aus der Exploration lautet

```text
0, 1e-8, 3e-8, 1e-7, 3e-7, 1e-6, 3e-6, 1e-5, 3e-5, 1e-4, 3e-4,
0.001, 0.01, 0.05, 0.1, 0.2, 0.5, 1
```

Der Kontrollvektor x und die Einheitsform h werden gleich gewichtet. Die Form ist `h(t) = exp(−t/τ) cos(2πft)` mit `t = j/4096 s`, `j = 0,…,N−1`, für 200 Hz / 4 ms und 250 Hz / 6 ms. Als Kontrolle der Gewichtung dienen `Q = xᵀ C⁻¹ x` und die vorzeichenbehaftete Projektion `z = hᵀ C⁻¹ x / √(hᵀ C⁻¹ h)`. Bei korrekter Kovarianz und Mittelwert null liegen die Erwartungswerte von Q/N, z² und z bei 1, 1 und 0.

| Kriterium | Technische Grenze, einschließlich Rand |
| --- | --- |
| Mittel von Q/N über die 128 Kontrollfenster, je N | 0,75 bis 1,25 |
| Mittel von z² über die Kontrollfenster, je N und Form | 0,60 bis 1,40 |
| Betrag des Mittels von z über die Kontrollfenster, je N und Form | höchstens 0,30 |
| Relative Bandamplitude jedes vollständigen 8-s-Blocks in Training, Validierung und Kontrolle, je Band | 0,75 bis 1,25 |

Für die Bandprüfung wird pro voller Sekunde ein einseitiges Hann-Periodogramm mit lokalem Mittelwertabzug berechnet. Die Bandamplitude ist die Wurzel der integrierten Leistung für [180, 220) bzw. [230, 270) Hz. Jeder 8-s-Block liefert den Median der acht Amplituden, geteilt durch den Median der acht Trainingsblockmediane dieses Bandes. Der lokale Mittelwertabzug dient ausschließlich dieser Spektraldiagnose.

Die Grenzen sind technische Toleranzen für diesen Vorlauf. Für die zeitliche Stabilität und die mittlere Rauschleistung wird eine Abweichung um höchstens ein Viertel akzeptiert. Die einzelnen Richtungsprojektionen streuen stärker. Zur Größenordnung ergeben sich unter idealisierten unabhängigen Standardnormalprojektionen bei 128 Starts Standardfehler von rund 0,125 für das zweite Moment und 0,088 für den Mittelwert. Das motiviert die etwas mehr als dreifachen Toleranzen. Die tatsächliche zeitliche Abhängigkeit ist unbekannt. Die Grenzen sind keine Konfidenzintervalle.

**Alle Kriterien müssen erfüllt sein.** Fehlende Masken, unzulässige Matrizen, nicht endliche Rechnungen oder ein Grenzverstoß stoppen den Vorlauf vor der Injektion. Auch bei einem Grenzverstoß werden die verfügbaren Diagnosen berichtet. Eine erneute Wahl von Raster, Grenzen oder Zeitpunkten anhand dieser Kontrolle ist ausgeschlossen.

## Technische Injektion und gepaarte Fenster

Für jede Form gilt in den Recheneinheiten `A = 10 / √(h₁₀₃ᵀ C₁₀₃⁻¹ h₁₀₃)`. Die Amplitude hängt ausschließlich von Form und der mit Training und Validierung bestimmten Kovarianz ab. 10 ist ein technischer Referenzwert. Bei zutreffender Kovarianz ergibt er für die lineare Amplitudenschätzung mit bekannter Form bei 25 ms eine relative Standardabweichung von 10 %. Die starke tieffrequente Leistung des Rohsignals motiviert diese Wahl. Zusätzlich wird das Verhältnis der mittleren Signalleistung der 103 Punkte zur empirischen Rohvarianz der 64 Trainingssekunden (Divisor Anzahl der Samples) im Sinne des [Exposé-Abgleichs](main_study_matrix_supplement.md#gleiche-leistungspegel-bei-unterschiedlichen-ringdowns) ausgewiesen. Die technische Referenz ist getrennt von den beiden Pegelstufen der synthetischen Studie zu interpretieren.

Je Form wird einmal `y = x + A h` in einer Kopie des 205-Punkte-Fensters erzeugt. Die ersten 103 Werte ergeben das kürzere Fenster. In beiden Fenstern wird `Â = (hᵀ C⁻¹ y)/(hᵀ C⁻¹ h)` berechnet. Eine Gegenrechnung prüft die Identität `Â = A + (hᵀ C⁻¹ x)/(hᵀ C⁻¹ h)` sowie die exakte Paarung beider Präfixe. Das Schätzergebnis dient der technischen Diagnose. Ein einzelner Amplitudenfehler löst keine Auswahl oder Wiederholung aus.

Zur Frage nach zusätzlicher Information wird die Größe `I = hᵀ C⁻¹ h` der bekannten Form für 205 Punkte mit derjenigen des führenden 103×103-Blocks **derselben** Matrix C₂₀₅ verglichen. Berichtet wird der Anteil `(I₂₀₅ − I₁₀₃) / I₂₀₅`. Das ist eine modellabhängige Aussage zur Amplitudenschätzung unter der geschätzten Gewichtung. Für getrennt geschätzte Matrizen ist eine monotone Zunahme von I nicht garantiert. Die Frage der freien Rekonstruktion bleibt offen. [Fenstervergleich und Literatur](hanford_o3b.md#was-der-vergleich-der-analysefenster-messen-soll)
