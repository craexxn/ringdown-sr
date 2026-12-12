# Hanford O3b – Schätzung der Restkovarianz auf ausgelassenen Zeitblöcken

12.12.2026, Phase 7. Einmalige technische Diagnose, festgelegt vor der
neuen Rechnung. Die [erste Diagnose](hanford_preprocessing_001_befund.md)
zeigte weniger Rauschen nach linearer Vorhersage, aber zu große normierte
Fehler. Werden diese Fehler mit einer Schätzung der Restkovarianz aus
blockweise ausgelassenen Trainingszeitpunkten ausreichend kalibriert?

## Was fest bleibt

Grundlage ist [Diagnose 001](hanford_preprocessing_001.md) auf dem Stand
`ff66660daca280342e7bdb77ed21080211026a02`. Es gelten ihre Bindung an
das [Messdatenarchiv](results_index.md#hanford-o3b-messdatenprüfung-001),
alle elf Freigaben, der Katalogabgleich, die Einheit 10⁻²⁰ Strain und
die frühere Einordnung von [Siegel, Isi und Farr, Abschnitte III–IV](hanford_preprocessing_001.md#hochpass-und-literatur).
Die Blockteilung ist eine eigene methodische Festlegung.

H1 O3b, 4096 Hz, Zeit relativ zu GPS 1260703366. Die 974 lückenlos
aufeinanderfolgenden vollständigen Trainingszeilen liegen in [32, 96) s.
Je 128 Zeilen im Abstand von 1024 Messpunkten dienen der Validierung
in [104, 136) s und der Entwicklungskontrolle in [224, 256) s. Die erste
Zeile beginnt am jeweiligen Rollenanfang. Keine Verwendung der Injektionszeit
+264 s oder der Reserve [272, 279) s. Keine neue Injektion oder Suche.

Eine Zeile besteht aus den letzten 64 Vorwerten p und den folgenden
205 Beobachtungen x. Für das volle Training wird einmal B = Cₓₚ Cₚₚ⁻¹
aus der gemeinsamen Schätzung bestimmt. Die Transformation T = [−B, I]
liefert r = x − Bp und lässt jedes ab dem Start einsetzende Modell
(0, m) unverändert. Validierung und Kontrolle erhalten in **beiden**
Varianten dasselbe volle B, für 25 ms die ersten 103 und für 50 ms alle
205 Ausgaben. Es gibt keinen Abzug eines aus x geschätzten Mittelwerts.

## Ein einziger Vergleich

1. **Bisherige Schätzung** (`linear`). Auch die Trainingsresiduen zur
   Schätzung der Restkovarianz werden mit dem vollen B gebildet.
   Diese Referenz muss den linearen Teil der Diagnose 001 reproduzieren.
2. **Blockweise Schätzung** (`blocked`). Wir teilen die 974 Zeilen
   chronologisch in acht möglichst gleich große Blöcke von rund acht
   Sekunden. Die ersten sechs enthalten je 122 Zeilen, die letzten beiden
   je 121. Für jeden Block wird ein eigenes Bₖ geschätzt. Dabei entfallen
   der Block und an beiden Seiten je 122 weitere Zeilen, begrenzt durch
   die Trainingsränder. Diese 32.818 Messpunkte entsprechen dem bisherigen
   Acht-Sekunden-Abstand zwischen Training und Validierung, auf volle Zeilen
   aufgerundet. Die acht Blöcke lassen selbst mit beidseitigem Abstand
   mindestens 608 Zeilen zur Schätzung von 269 Dimensionen. Die Unterteilung
   begrenzt den Rechenaufwand und vermeidet eine zufällige Durchmischung
   zeitlich benachbarter Messungen. Der Abstand garantiert keine Unabhängigkeit.
   Jede Zeile geht genau einmal mit rᵢ = xᵢ − Bₖ pᵢ aus ihrem ausgelassenen
   Block in die Schätzung der Restkovarianz ein. Das ist eine rückblickende
   Rechnung mit Daten beiderseits des Blocks.

Für jede gemeinsame Matrix einschließlich der acht Teilmodelle wird α
mit denselben externen **untransformierten** Validierungszeilen neu gewählt.
Für die vier Restkovarianzen verwenden wir jeweils Σᵢ rᵢ rᵢᵀ / 974 in der
jeweiligen Länge und dieselben mit dem vollen B transformierten
Validierungszeilen. Stets gilt der Projektschätzer aus 001 mit bekanntem
Nullmittel, unverändertem 18-Punkte-Raster, Cholesky, Konditionsgrenze 10⁸
und Minimum von Logdeterminante plus mittlerem Q. Die Kontrolle wählt kein α.
Keine Ersatzmatrix, kein Austausch von Zeitpunkten bei Ausfall.

## Entscheidung und Grenzen

Die Kontrollresiduen und damit alle ungewichteten RMS müssen zwischen
den Varianten identisch sein. Die bereits beobachtete RMS-Reduktion wird
hier nicht erneut als Evidenz gewertet. Wir prüfen die folgenden Mittel
über alle 128 Kontrollzeiten für **jede** Länge wie in Diagnose 001.

- Q/N zwischen 0,75 und 1,25 mit Q = rᵀ C⁻¹ r.
- Für die konstante Eins sowie die beiden festen Einheitsringdowns
  bei 200 Hz / 4 ms und 250 Hz / 6 ms gilt I = uᵀ C⁻¹ u und
  z = uᵀ C⁻¹ r / √I. Mittel von z² zwischen 0,60 und 1,40 und Betrag
  des Mittels von z höchstens 0,30. Alle Grenzen sind eingeschlossen.
  Zusätzlich werden die Amplitudenfehler und Informationsanteile wie
  in 001 berichtet. Sie entscheiden über keine Variante.

Nur wenn alle 14 Bedingungen für die blockweise Schätzung erfüllt sind,
entfällt die bisherige technische Warnung für diese Variante. Auch dann
bedarf eine freie Suche einer eigenen Entscheidung. Bei verbleibender
Warnung endet diese Erprobung ohne Empfehlung der linearen Vorhersage
als Standard. Keine weitere Variation von Blöcken, Abständen, Vorwertzahl,
Rastern oder Kontrollzeiten. Keine automatische Freigabe der Fallstudie.

Die Teilmodelle haben weniger Trainingszeit und überlappen einander.
Ihre gemittelte Restkovarianz schätzt die Fehler verschiedener Prädiktoren
und kann die Fehler des vollen B über- oder unterschätzen. Die wiederholte
Nutzung derselben Validierung bleibt bestehen. Eine Veränderung lässt sich
deshalb nicht allein der doppelten Trainingsnutzung zuschreiben.
Die Kontrollzeiten sind aus 001 bekannt. Die Grenzen sind technische
Warnschwellen für diese Epoche, keine statistischen Tests.

Die unabhängige Gegenrechnung verwendet die
[Verfahren und Toleranzen von 001](hanford_preprocessing_001.md#unabhängige-numerische-gegenrechnung)
auch für die acht Teilmodelle. Blockzuordnung, Rasterentscheidungen,
Warnungen und Kontrollzeiten müssen exakt stimmen. Für die einzelnen
Trainingsresiduen gilt die dortige Skalierung mit max(1, |Referenzwert|).
