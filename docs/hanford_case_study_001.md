# Hanford O3b – Versuchsplan der begrenzten Fallstudie 001

[Phase 7](ringdown_recovery_roadmap.md), 15.12.2026. Festlegung vor den
wissenschaftlichen Injektionen. Die [synthetischen Versuche](window_comparison_results_manjaro_001.md)
und ihre jeweiligen Protokolle bleiben unverändert. Die lokale Ausführung
erfordert eine gesondert geprüfte Steuerung auf Manjaro.

## Frage und Umfang

Wie verändert die aus 64 s Hintergrund geschätzte Gewichtung E64 gegenüber
dem gewöhnlichen quadratischen Verlust O die freie Rekonstruktion künstlicher
Ringdowns in diesem H1-Ausschnitt? Der primäre Vergleich folgt dem Exposé
mit **25 ms**. In einem gepaarten Zusatzvergleich wird auch über **50 ms**
gesucht. Bei beiden Suchen beurteilen wir dieselben ersten 25 ms.

| Je Signal | Zeitpunkte | Gewichtungen | Suchfenster | Pakete | Neue Starts |
| --- | ---: | ---: | ---: | ---: | ---: |
| 200 Hz, 4 ms | 7 | 2 | 2 | 28 | 112 |
| 250 Hz, 6 ms | 7 | 2 | 2 | 28 | 112 |
| Gesamt | 7 gemeinsame | 2 | 2 | 56 | 224 |

Jeder Zeitpunkt liefert eine Messreihe für beide Signale in getrennten
Kopien. Hinzu kommen insgesamt 56 analytische Amplitudenschätzungen bei
vorgegebener Form. Dafür sind keine PySR-Starts erforderlich. Die wahre
Rauschkovarianz ist unbekannt. Die in der Simulation verwendete Referenz
K entfällt.

## Messdaten und zeitliche Trennung

Verwendet wird der [geprüfte Dezemberabschnitt](results_index.md#hanford-o3b-messdatenprüfung-001)
von H1, Produkt O3b_4KHZ_R1, 4.096 Hz, GPS 1260703366 bis ausschließlich
1260703661. Die SHA-256 des Messdaten-ZIP lautet
`886a6ebe7f7b57df31145c43d8775ab7e03c8288733e20ab8b0433967e91b373`.
Die [Masken und der Abgleich der 45 Katalogzeiten](hanford_o3b.md#abgleich-mit-veröffentlichten-ereigniszeiten)
gelten unverändert. Auch symmetrische Ausschlussbereiche von
±4.096 s um diese Zeitpunkte lassen beide Abschnitte frei. Der [Katalogstand](results_index.md#hanford-o3b-segmentprüfung-001)
ist die Grundlage dieser Aussage. Das Messdaten-ZIP allein enthält keine
Katalogprüfung. Die 32 s im März erlauben kein eigenes lokales
64-s-Training. Eine Verbindung beider Epochen entfällt.

Von +32 bis ausschließlich +279 s müssen in jeder Sekunde DATA, CBC CAT1
und CAT2, Burst CAT1 bis CAT3 und alle fünf Freigaben für Hardware-Injektionen
einschließlich CW gesetzt sein. Fehlende Freigaben oder nicht endliche
verwendete Daten sperren die Ausführung. Alle folgenden Intervalle sind
relativ zum Beginn des Dezemberabschnitts und rechts offen.

| Sekunden | Zweck |
| --- | --- |
| [32, 96) | Training der Kovarianz, 64 s |
| [104, 136) | Auswahl der Schrumpfung |
| [224, 256) | Rauschkontrollen des Vorlaufs |
| Ab 264, genau 205 Messpunkte | Bereits verwendeter Entwicklungszeitpunkt, nur für technische Prüfungen |
| [272, 279) | Sieben vorab bestimmte wissenschaftliche Platzierungen |

Die frühe explorative Zeit- und Spektralanalyse umfasste den gesamten
Abschnitt. Die Reserve wurde von den Entwicklungsinjektionen und der
Suchoptimierung ausgespart. Sie bleibt bis zur freigegebenen Ausführung
von der Methodenwahl ausgeschlossen. Die Prüfung von Metadaten,
Masken und Archivhashes bleibt möglich.

### Zeitpunkte und Seeds ohne Auswertung der Messwerte

Ein Fenster je reservierter Sekunde verteilt sieben Platzierungen über
die gesamte kurze Reserve. Eine dichtere Folge würde den Aufwand erhöhen,
ohne zusätzliche unabhängige Detektorepochen zu liefern. Die mittlere
Hälfte jeder Sekunde verhindert Überlappungen und lässt Abstand zu den
Grenzen. Die Lage variiert, damit nicht jedes Fenster mit demselben
Abstand zur vollen GPS-Sekunde beginnt. Abhängigkeit durch schmale
Linien oder langsame Bewegung bleibt möglich.

| Block b | Ganze GPS-Sekunde | Zusätzliche Samples bei 4.096 Hz |
| ---: | ---: | ---: |
| 1 | 1260703638 | 1248 |
| 2 | 1260703639 | 1427 |
| 3 | 1260703640 | 2045 |
| 4 | 1260703641 | 2804 |
| 5 | 1260703642 | 2276 |
| 6 | 1260703643 | 1094 |
| 7 | 1260703644 | 2536 |

Die [verbindliche Tabelle](../data/hanford_case_001.json) hat SHA-256
`e4595afc09e26e316e60922e2cc75e83b44a4189448ddbf1e24ea1e743fb9546`.
Die [Erzeugung](../scripts/hanford_case_plan.py) verwendet ganzzahlige
Sampleindizes. Sei W(p) der vorzeichenlose Big-Endian-Wert der ersten vier
SHA-256-Bytes des ASCII-Texts `hanford-case-001/` gefolgt von p. Alle
Indizes stehen dezimal ohne führende Nullen. Der Zusatz ist
1024 + (W(`time/{b}`) modulo 2048).
Der Startindex ab GPS 1260703366 ist (271 + b) × 4096 plus Zusatz.
Der Seed für Frequenz f in Hz und Mitglied i von 1 bis 4 ist
1 + (W(`search/{b}/{f}/{i}`) modulo 2147483647). Die Tabelle enthält
auch die abgeleiteten Seeds des Suchprogramms.

Alle vier Kombinationen aus Länge und Gewichtung eines Blocks und
Signals verwenden dieselben vier Seeds. Es gibt 56 verschiedene
Suchseeds. Keine Ziehung hängt von Strain, Fehler oder Erfolg ab. Die
Reihenfolge der Blöcke ist aufsteigend, pro Block zuerst 200, dann 250 Hz.
Die Grundfolge (25 O, 25 E64, 50 O, 50 E64) wird zyklisch um b−1
Positionen nach links verschoben, bei 250 Hz um zwei weitere Positionen.
So steht nicht immer dieselbe Kombination am Anfang. Die Tabelle legt die
genaue Reihenfolge fest. Zwischen Blöcken ändern sich Rauschausschnitt
und Suchseeds gemeinsam.

## Datenraum, Gewichtung und Amplitude

Der veröffentlichte Strain wird mit 10²⁰ multipliziert. Eine
Vorhersageeinheit entspricht 10⁻²⁰ Strain. Keine weitere Filterung,
Änderung der Abtastrate, Entfernung eines Trends oder Subtraktion eines
lokalen Mittelwerts. Modell und Daten verwenden dieselbe Skala,
Kovarianzen die quadrierte Skala. Es gibt keine nachträgliche
Korrektur anhand des bekannten Fehlers.

- Der Abzug des Mittels der 64 Vorwerte erhöhte den
  [Rausch-RMS](hanford_preprocessing_001_befund.md) bei beiden Längen.
  Die lineare Vorhersage blieb auch nach [blockweiser Schätzung](hanford_preprocessing_002_befund.md)
  in vier von 14 Kriterien außerhalb der Kalibrierungsgrenzen.
- Ein Hochpass würde zusätzliche Vorgaben für die Modellantwort, Vorlauf,
  Ränder und Gewichtung erfordern. Der [Literaturabgleich](hanford_preprocessing_001.md#hochpass-und-literatur)
  mit Siegel, Isi und Farr (2025), [Abschnitte III–IV](https://arxiv.org/abs/2410.02704v2),
  begründet die konsistente Behandlung und die Prüfung beider Längen.
  Eine schmale Spektrallinie kann die geweißte Wellenform verlängern.
  Daraus folgt keine bevorzugte Länge für freie Formeln.
- Diese Wahl lässt die [schwache Gewichtung konstanter Fehler](hanford_e64_budget_001_befund.md)
  bestehen. In Diagnose 001 gab es bei 50 ms für die konstante Richtung
  auch bei den Rohdaten eine Warnung. Dort waren die Zeilen anders
  eingeteilt und die Messfenster um 64 Samples verschoben. Die
  Konstantenprojektion wird ergänzend berichtet.

E64 reproduziert den [ursprünglichen Vorlauf](hanford_o3b_vorlauf_001.md#gewichtung-und-gemeinsame-entscheidung)
mit dessen vollständigem Schrumpfungsraster, Mittelwertannahme null,
Konditionsgrenze 10⁸, Validierung und allen dort festgelegten Grenzwerten.
Für N = 103 bzw. 205 beginnen die 2.545 bzw. 1.278 vollständigen,
disjunkten Trainingszeilen jeweils bei +32 s. Die 128 Validierungs- und
Kontrollfenster beginnen jeweils ab der ersten Probe ihrer Rolle mit
Schrittweite 1.024. Die bekannten Kontrollwerte dienen der Nachprüfung.
Bei einem Widerspruch folgt eine technische Klärung ohne Umwahl von
Raster, Zeitpunkten oder Methode.

Für tⱼ = j/4096 s ab Injektionsbeginn ist h(t) = exp(−t/τ) cos(2πft),
Phase null. Die Amplitude wird wie im Entwicklungsversuch bei 25 ms aus
Form und geschätzter Kovarianz bestimmt. Sie ist je Signal über alle
Platzierungen, Längen und Methoden konstant.

```text
I₁₀₃ = h₁₀₃ᵀ C₁₀₃⁻¹ h₁₀₃
A = 10 / √I₁₀₃
s = A h₂₀₅
y = x + s
Rₙ = (Σⱼ₌₀…ₙ₋₁ sⱼ² / n) / Var(x_Training)
```

Zuerst die Einheitsform auswerten, dann mit A multiplizieren. Die Addition
erfolgt einmal pro Signal und Block auf 205 Werten. Die ersten 103 Werte
sind bitgleich für beide Längen, O und E64 sowie die klassischen
Vergleiche. Für die spätere Ausführung sind die Eingaben und das
numerische Profil vor den Suchen zu binden.

Die geschätzte gewichtete Norm zehn ermöglicht einen Vergleich bei
messbarem Rauscheinfluss entlang der bekannten Form und hält den
Entwicklungspegel konstant. Das ist eine eigene Festlegung für H1.
Die stark tieffrequente Rohvarianz würde bei Übernahme der synthetischen
Leistungspegel sehr große Injektionen relativ zur gewichteten Signalrichtung
erfordern. Rₙ mit der empirischen Varianz aller 262.144 Trainingssamples
(Divisor 262.144) bleibt als Leistungsmaß des Exposés für beide Längen
auszuweisen. Es ist von der gewichteten Norm und von einer optimalen
SNR bei bekannter Detektorkovarianz zu unterscheiden.

## Verfahren und Auswahl

Pro Methode und Länge vier getrennte Starts mit dem
[bestätigten Profil](../src/ringdown_sr/confirmed_profile.py)
`r4x1000-local300x5-v1`, je 1.000 Iterationen, maximaler Komplexität
20 und lokaler Konstantenoptimierung 300/5. Operatoren +, −, ×, /, exp,
sin und cos. Keine Startformel. Der Suchprozess erhält nur Messzeiten
in Sekunden, y, bei E64 die zugehörige Matrix und die gebundenen
Suchparameter. Auswahl nach kleinstem endlichen nativem Trainingsverlust
im jeweiligen Paket. Bei Gleichstand entscheiden kleinere Komplexität,
Mitgliedsreihenfolge und ursprünglicher Kandidatenindex. Rauschanteil,
sauberes Signal, Prüfpunkte und klassische Fits spielen bei der Auswahl
keine Rolle.

Für r = y − g(t) minimiert O die Größe rᵀr/N und E64 die Größe
rᵀCₙ⁻¹r/N. Zusätzlich je Fenster und Signal auf denselben y die beiden
klassischen Referenzen mit bekannter Form und einziger freier,
vorzeichenbehafteter Amplitude berechnen.

```text
Â = (hᵀ W y) / (hᵀ W h)
OLS mit W = Identität
GLS mit W = Cₙ⁻¹
```

Die Lösung erfolgt über Skalarprodukte bzw. Cholesky-Weißung. Keine
Beschränkung auf positive Amplituden und keine zusätzliche Konstante.
Das Vorwissen über Frequenz, Phase und Dämpfung ist ein Vorteil der
Referenzen. Sie prüfen die Amplitudenschätzung unter der richtigen Form.
Sie sind keine freie Formelwiedergewinnung und zählen nicht als SR-Treffer.

## Endpunkte und Ausfälle

1. **Primär** je Signal und Zeitpunkt der ungewichtete relative Fehler
   L₂₅ = ‖g − s‖₂ / ‖s‖₂ auf dem festen
   [Hauptraster mit 1.024 unregelmäßigen Zeiten](synthetic_window_comparison.md#festgelegte-prüfzeiten)
   der ersten 25 ms. Der Kontrast L₂₅(E64, 25) − L₂₅(O, 25) ist bei
   Vorteil von E64 negativ. Nullkurve als gemeinsamer Bezug mit Fehler
   eins. Für OLS und GLS gilt auf jedem solchen Raster |Â/A − 1|.
2. **Sekundär** je Methode L₂₅(50) − L₂₅(25) und bei 50 ms E64 minus O.
   E64 schließt dabei den Wechsel der geschätzten Matrix ein. Zur Einordnung
   getrennt den modellierten Informationsanteil aus C₂₀₅ und ihrem führenden
   103er-Hauptblock angeben. Der Hauptblock ersetzt niemals C₁₀₃ im Fit.
   O gegenüber OLS und E64 gegenüber GLS bei gleicher Länge und Platzierung
   beschreiben. Weder Länge noch Methode anhand dieser Ergebnisse auswählen.
3. Ergänzend Fehler auf den 103 Messzeiten, Stützraster und Rändern sowie
   für die lange Formel über beide Hälften auf dem
   [gemeinsamen und ergänzten Raster](synthetic_window_comparison.md#festgelegte-auswertung).
   Für die zweite Hälfte RMS und Maximum des absoluten Fehlers relativ zu A
   auf den 1.024 späten Prüfzeiten und 102 späten Messzeiten getrennt.
   Keine Extrapolation der kurzen Formeln. Auf den ersten 103 Messpunkten
   zusätzlich N·Mittel(e)² / Σe² für e = g − s, N = 103, bei Nenner null
   undefiniert. Im jeweiligen Messfenster zusätzlich für beide Methoden
   ‖L⁻¹(g − s)‖₂ / ‖L⁻¹s‖₂ mit LLᵀ = Cₙ. Trainingsverluste verschiedener
   Verfahren sind kein gemeinsamer Kurvenmaßstab.
4. Vollständige Originalformeln, Bäume, Messpunkte, Einheit, Zeitbezug,
   Plots und Plotdaten einschließlich Ausfällen sichern. Die Prüfung auf
   Definitionslücken und exakte einzelne gedämpfte Kosinusform erfolgt
   getrennt auf [0, 25 ms] und bei der langen Suche auch auf [0, 50 ms].
   Die [Rang- und Nennerprüfungen](../scripts/window_rank.py) ergänzen den
   regulären Strukturtest. Diskrete Fehler bleiben auch bei nachgewiesenen
   Lücken erhalten. Ungeklärte Fälle bleiben offen.
5. Sieben geplante Paare je Signal und Kontrast. Alle Einzelwerte und
   vier Verfügbarkeitsmuster berichten. Differenzen nur bei zwei endlichen
   Fehlern und endlicher Differenz. Anzahl negativ, positiv und gleich,
   Median, Mittelwert und Spannweite auf den verfügbaren Paaren, bei
   fehlenden Paaren ausdrücklich bedingt, ohne Paar keine Lagemaße.
   Alle endlichen Extremwerte bleiben erhalten. Keine gepoolten Tests
   oder Konfidenzintervalle aus den sieben abhängigen Platzierungen.
6. Die [Breitenregel](main_study_reference_width_v2.md) gilt für beide
   Methoden und Längen bei unveränderten Präzisionsstufen und Grenzen.
   Eine ausschließlich wegen der Referenzbreite unentscheidbare
   Vorhersage muss anhand des Originalbaums und aller Nachweise bestätigt
   werden. Alle vier Starts zählen, das gesamte betroffene Paket bleibt
   ohne Auswahl. Sonstige klassifizierte Ausfälle folgen dem Profil.
   Ungeklärte Widersprüche stoppen den Ablauf. Kein Ersatzkandidat,
   keine Ersatzzeit und keine Änderung der Seeds.

## Vor der Ausführung

Der Plan und die Tabelle sind vor dem ersten wissenschaftlichen Start
getrennt zu versionieren und an den Ausführungsstand zu binden. Die
Vorprüfung darf nur Trainings-, Validierungs-, Kontroll- und
Entwicklungsdaten nutzen. Für beide Längen und Methoden muss vor dem
Einsatz auf der Reserve der H1-spezifische Prüfweg einschließlich
Ausfallbehandlung, getrennter technischer Worker am Entwicklungszeitpunkt
und lesender Verifikation bestanden sein. Ein technischer Fehler darf
weder eine Auswahl nach Kurvengüte noch eine Anpassung an die Reserve
auslösen.

Der Manjaro-Lauf muss Abbrüche und alle Versuche erhalten. Nur einen
technisch unterbrochenen Abschnitt nach Prüfung der bereits bestätigten
Folge mit unveränderten Eingaben fortsetzen. Suspend-Schutz und Vergleich
von Bootzeit, monotoner Uhr und Echtzeit beibehalten. Worker- und Fitzeiten,
CPU-Zeiten, Aufrufe der Verlustfunktion, technische Zusatzkosten,
Referenzrechnungen, Fehlversuche und gesamte Laufzeit separat erfassen.
Vollständiges Originalarchiv und Auswertung mit SHA-256 und unabhängiger
lesender Abschlussverifikation sichern. Alle Aussagen beziehen sich auf
diese Injektionen und diesen Ausschnitt einer einzigen Detektorepoche.
