# Synthetischer Fenstervergleich auf Manjaro 001

[Phase 7](ringdown_recovery_roadmap.md) · [Versuchsplan](synthetic_window_comparison.md) · [Ausführung](window_comparison_manjaro.md) · [Originalbelege](results_index.md#synthetischer-fenstervergleich-manjaro-001)

Der Lauf auf `9b5719a23642ecd851a5495a32048cbc6e7fda9f` begann am
13.12.2026 um 05:11:53 UTC. Am 14.12.2026 um 21:51:38 UTC meldete
der Starter das Ende der separaten lesenden Abschlussprüfung.
Beide Durchgänge bestätigen dieselbe Reihenfolge und dieselben
Paketstatus für alle 80 Blöcke. Der technische Vorlauf mit zwei
eigenen AR(1)-Testfällen zählt separat.

## Frage und verfügbare Ausgaben

Für die beiden Signale mit 200 Hz und 4 ms bzw. 250 Hz und 6 ms
erhielt die neue Suche je 205 Messpunkte. Die ersten 103 stimmen bitgenau mit
den früheren Eingaben am gemeinsamen Referenzpegel R₁₀₃ ≈ 18,494
überein. Das ist das Verhältnis der mittleren Signalleistung zur
Rauschvarianz bei A = 1 und Phase null. Für AR(1) gilt ρ = 0,65.
Das [geprüfte Präfix](window_pairing_001.md), die bekannte Kovarianz K
und dieselben vier Suchseeds pro Block ermöglichen den gepaarten
Vergleich. Pro Start gelten 1.000 Iterationen, maximale Komplexität 20
und die lokale Konstantenoptimierung 300/5. Beide Fenster haben dieselbe
Amplitude und Rauschvarianz. Die mittlere Signalleistung sinkt beim
Verlängern, weil das Signal abklingt.

Der primäre Endpunkt ist die Differenz Δ der relativen L2-Fehler der
ausgewählten Originalformeln auf denselben 1.024 Prüfzeiten der ersten
25 ms. Ein negativer Wert bedeutet, dass die über 50 ms gesuchte Formel
auf diesem gemeinsamen Raster besser abschneidet. Die saubere Kurve
dient erst nach der nativen Paketauswahl zur Bewertung. Die kurzen
Formeln werden nicht über ihren Suchbereich hinaus extrapoliert.

| Signal | Rauschen | Geplant | Beide Pakete erfolgreich | Nur 25 ms | Nur 50 ms | Beide ausgefallen |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 200 Hz, 4 ms | AR(1) | 30 | 30 | 0 | 0 | 0 |
| 200 Hz, 4 ms | weiß | 10 | 10 | 0 | 0 | 0 |
| 250 Hz, 6 ms | AR(1) | 30 | 27 | 1 | 2 | 0 |
| 250 Hz, 6 ms | weiß | 10 | 10 | 0 | 0 | 0 |

Die 25-ms-Ausgaben fehlen in den AR(1)-Blöcken 18 und 28 bei 250 Hz
wegen der [Breitenregel](main_study_reference_width_v2.md).
Das Protokoll weist für die 50-ms-Pakete genau einen Ausfall aus,
bei 250 Hz unter AR(1) im Block 12. Von den 320 zusätzlichen Starts
entfallen vier auf dieses Paket. Es gibt keinen Ausschluss des Blocks
aus dem geplanten Nenner. Für die 250-Hz-Gruppe unter AR(1) ist nur
eine bedingte Beschreibung verfügbarer Paare vorgesehen.

Alle 77 beidseitig verfügbaren Paare haben endliche Fehler und
Differenzen. Beim neuen Ausfall weist der Paketbericht für das dritte
Mitglied (Index 2) `reference_width_indeterminate` aus. Die Referenz für
die numerische Vorhersage war zu breit, um die geforderte Genauigkeit zu
bestätigen. Damit entfällt gemäß Plan die Auswahl aus dem ganzen Paket.
Alle 80 neuen Paketversuche sind abgeschlossen, ohne Ersatz oder Neustart.
319 Mitglieder haben Status `completed`, eines blieb numerisch unbestimmt.

## Rekonstruktion auf den ersten 25 ms

Δ = L₂₅(50 ms) − L₂₅(25 ms), dimensionslos. Alle Extremwerte gehen ein.
Die Vorzeichen zählen Verbesserungen (−), Verschlechterungen (+) und
Gleichstände (0) im selben Block. SD bezeichnet die Stichprobenstreuung.

| Signal und Rauschen | − / + / 0 | Mittel Δ | Median Δ | SD | Minimum | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 200 Hz AR(1) | 23 / 7 / 0 | −0,05240 | −0,02742 | 0,10165 | −0,39244 | +0,04535 |
| 250 Hz AR(1) | 15 / 12 / 0 | +0,00292 | −0,01262 | 0,51810 | −1,30725 | +1,37085 |
| 200 Hz weiß | 8 / 2 / 0 | −1,70544 | −0,02388 | 4,91267 | −15,63232 | +0,05162 |
| 250 Hz weiß | 9 / 1 / 0 | −0,27461 | −0,02586 | 0,79654 | −2,54119 | +0,00143 |

**200 Hz unter AR(1).** Der mittlere Fehler sinkt von 0,22766 auf
0,17526. Die Differenz von −0,05240 bezieht sich auf die Norm der
sauberen Kurve. Der Monte-Carlo-Standardfehler beträgt 0,01856. Das
vorab festgelegte approximative zweiseitige 97,5-%-t-Intervall für den
Mittelwert der Differenzen beträgt **[−0,09627, −0,00853]** mit 29
Freiheitsgraden. Die Korrektur berücksichtigt beide geplanten primären
Vergleiche. Auf dem festen Raster spricht das für einen Vorteil der
längeren Suche in dieser Bedingung. Die beiden stärksten Verbesserungen
in Block 19 und 25 tragen zusammen knapp die Hälfte zur vorzeichenbehafteten
Summe bei. Solche Extremwerte begrenzen die Aussagekraft der t-Näherung.
Das Intervall erfasst keine Unsicherheit über andere Prüfzeitpunkte.

**250 Hz unter AR(1).** In den 27 vollständigen Paaren liegen die
Mittel bei 0,21513 und 0,21805. Große Änderungen in beide Richtungen
heben sich im Mittel fast auf. Der Median ist negativ. Für die drei
unvollständigen Paare fehlen die Gegenwerte. Die getrennten Mittel
aller 28 kurzen und 29 langen Ausgaben würden sogar die Richtung
umkehren. Nur die gepaarte Beschreibung ist hier aussagekräftig.
Es gibt weder ein zweites Intervall noch einen Beleg für Gleichwertigkeit.

**Weißes Rauschen.** Die zehn Kontrollpaare je Signal sind deskriptiv.
Bei 200 Hz wechselt der Fehler in Block 10 von 15,73362 auf 0,10131,
bei 250 Hz in Block 04 von 2,65937 auf 0,11818. Beide Änderungen prägen
die jeweiligen Mittelwerte. An den 103 Messzeiten verschlechtert sich
der Fehler gerade in diesen beiden Blöcken geringfügig.

### Abhängigkeit von den Prüfzeiten

Die Tabelle zeigt je Gruppe die Zahl der Paare mit Δ < 0 und den
Median von Δ. Alle vier Auswertungen messen den Fehler gegenüber der
sauberen Kurve. Auch an den Messzeiten ist dies ein anderes Maß als
der gewichtete Trainingsverlust gegenüber verrauschten Beobachtungen.

| Gruppe | Paare | 103 Messpunkte | Stützraster | Ränder bei 0 und 25 ms |
| --- | ---: | ---: | ---: | ---: |
| 200 Hz AR(1) | 30 | 19 / −0,01093 | 20 / −0,02184 | 19 / −0,01034 |
| 250 Hz AR(1) | 27 | 17 / −0,01107 | 15 / −0,01256 | 15 / −0,00465 |
| 200 Hz weiß | 10 | 7 / −0,01280 | 8 / −0,02275 | 5 / +0,00634 |
| 250 Hz weiß | 10 | 8 / −0,01460 | 9 / −0,02548 | 7 / −0,01938 |

Gegenüber dem Hauptraster wechselt die Richtung in 8 von 77 Paaren an
den Messzeiten, in 3 am Stützraster und in 37 an den Rändern. Die
Einzelwerte und Gruppenkenngrößen liegen in `final/results.json`
unter `records` und `summary.signals`. Die Grafik `final/plots/deltas.pdf`
mit `deltas.csv` enthält alle 80 Blöcke einschließlich der Ausfälle.
Jeder Fallordner enthält für beide Fenster ein PDF mit Messpunkten,
eine vollständige CSV und die Originalformel bzw. den Ausfallgrund.

## Verhalten der langen Formeln bis 50 ms

Alle 79 verfügbaren langen Ausgaben gehen ein, auch die zwei ohne kurze
Vergleichsformel. L₅₀ verwendet 2.048 Prüfzeiten. Für die zweite Hälfte
sind RMS und maximaler Betrag des Fehlers jeweils durch die Amplitude
A = 1 dividiert. Angegeben sind die Mediane der Einzelkennzahlen.

| Gruppe | n | L₅₀ | RMS / A spät | Max / A spät | RMS / A an 102 späten Messzeiten | Max / A an 102 späten Messzeiten |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 200 Hz AR(1) | 30 | 0,17131 | 0,01887 | 0,03424 | 0,01770 | 0,03531 |
| 250 Hz AR(1) | 29 | 0,14310 | 0,01840 | 0,03548 | 0,01412 | 0,03494 |
| 200 Hz weiß | 10 | 0,11606 | 0,01133 | 0,01786 | 0,01133 | 0,01783 |
| 250 Hz weiß | 10 | 0,10320 | 0,01465 | 0,02926 | 0,01464 | 0,02898 |

Bei sieben Formeln übersteigt der größte absolute Fehler auf dem späten
Prüfraster die Anfangsamplitude. An den 102 späten Messpunkten tritt das
keinmal auf. Bei 250 Hz unter AR(1) in Block 05 erreicht er 5,82351 A,
an den späten Messpunkten höchstens 0,10996 A. Die drei Randfehler bei
0, 25 und 50 ms stehen für jede lange Formel separat unter `long.edges_ms`.

## Originalformeln und Definitionsbereiche

| Formel und Bereich | Überall definiert laut Lauf | Nicht hebbare Singularität laut Lauf | Offen laut Lauf | Davon nachträglich Lücke nachgewiesen |
| --- | ---: | ---: | ---: | ---: |
| Kurz, 0–25 ms | 61 | 0 | 17 | 15 |
| Lang, 0–25 ms | 71 | 0 | 8 | 5 |
| Lang, 0–50 ms | 60 | 4 | 15 | 14 |

Die letzte Spalte bezieht sich ausschließlich auf die offenen Fälle.
Die [ergänzende Prüfung](../scripts/window_rank.py) sucht einen
stetigen Originalnenner mit strikt entgegengesetzten Vorzeichen an
zwei Zeitpunkten. Nach außen gerundete MPFR-Intervalle prüfen auch
alle inneren Divisionen auf dem gesamten Teilintervall. Der
Zwischenwertsatz belegt dann mindestens eine Definitionslücke im
Originalausdruck. Über 50 ms bestätigt die Prüfung auch die vier bereits
festgestellten Fälle. Insgesamt sind damit bei 18 der 79 langen
Originalformeln Lücken innerhalb von 50 ms nachgewiesen. Die Suche
mit höchstens 128 Teilintervallen je Formel und Bereich entscheidet
weder die Hebbarkeit noch die Anzahl. Ohne Nachweis bleibt die
bisherige Einstufung bestehen. Diskrete Fehler bleiben unverändert.

Die archivierte Strukturprüfung schloss auf dem gemeinsamen Bereich
13 kurze und vier lange Ausgaben als Einzelringdown aus. Bei den übrigen
war die Zugehörigkeit offen. Die nachträgliche Rangprüfung schließt
**alle 78 kurzen und alle 79 langen Originalformeln** als exakte
einzelne gedämpfte Kosinusfunktion aus. Alle 314 Determinantenintervalle schließen null aus. Ein kleiner
Rasterfehler allein erlaubt keine physikalische Deutung der gefundenen
Konstanten.

### Beispiel für eine Verbesserung trotz Polstellen

Bei 200 Hz unter AR(1) in Block 19 beträgt Δ auf dem Hauptraster
−0,39244, am Stützraster dagegen +1,16772. Die lange Formel hat auf
den ersten 103 Messpunkten einen Fehler von 0,08079, auf dem Hauptraster
1,48955. Dort ist selbst die Nullkurve besser. Der unveränderte Ausdruck
aus `final/plots/signal_200_4ms-ar1-19/50ms.formula.txt` verwendet t in
Sekunden und eine dimensionslose Ausgabe.

```text
0.9931774621222276 * ((((-1.1262154378723546 * t) / cos(t * -131791.1354381371)) + cos(-50192.528110573454 * t)) / exp(t * 239.72986075140065))
```

Der additive Kosinus entspricht rund 7.988,39 Hz. Auf dem Messraster
mit 4.096 Hz sind seine Werte bis auf Rundung dieselben wie bei
203,61 Hz. Dazwischen entfällt diese Aliasgleichheit. Unabhängig davon
verschwindet der Kosinus im Nenner bei t = (k + ½)π/ω für ganzzahlige
k ≥ 0 mit ω = 131791,1354381371 rad/s. An diesen Stellen ist der Zähler
ungleich null. Der additive Kosinus bleibt endlich und der äußere
Faktor verschwindet nicht. Die Anzahl einfacher Pole bis T ist
⌊ωT/π + ½⌋, also 1.049 bis 25 ms und 2.098 bis 50 ms. Bereits die
Schranken 333/106 < π < 355/113 ergeben jeweils dieselbe ganze Zahl.
Damit kann dieses diskrete L2-Maß trotz endlicher Werte keine endliche
kontinuierliche Fehlernorm belegen.

## Einordnung für die Fallstudie

Bei fest vorgegebener Form entfallen in allen vier Bedingungen weniger
als 0,022 % der [Amplitudeninformation über 50 ms](window_pairing_001.md#wie-viel-information-kommt-im-modell-hinzu)
auf den hinzugekommenen Teil. Die zusätzlichen Messungen ändern bei
freier Suche trotzdem den Verlust und die Auswahl konkurrierender
Ausdrücke. Ein Effekt auf die Rekonstruktion ist mit dem geringen
Informationszuwachs für eine feste Form vereinbar. Der Vergleich
isoliert keinen einzelnen Mechanismus des Suchverlaufs.

Siegel, Isi und Farr (2025), [Abschnitte III–IV, besonders Abb. 5–6](https://arxiv.org/abs/2410.02704v2),
beurteilen die nötige Dauer anhand der geweißten Wellenform und zeigen
die Bedeutung schmaler Spektrallinien. Ihre Heuristik für eine Injektion
ohne additive Rauschrealisierung liefert keine allgemeine Fensterlänge
für die freie Formelsuche. Die bekannte synthetische Kovarianz steht
in H1 nicht zur Verfügung. Die früheren Blöcke sind keine unabhängige
Wiederholung der Hauptserie. Weitere synthetische Optimierung ist aus
diesem Vergleich nicht vorgesehen. Vor einer H1-Ausführung sind Verfahren,
Zeitrollen, Fenster und Bewertung separat festzulegen. Die
[Reserve von +272 bis +279 s](hanford_o3b_vorlauf_001.md#messdaten-und-feste-zeitpunkte)
bleibt für die Methodenwahl ausgespart. Die explorative Rauschanalyse
umfasste bereits den gesamten Dezemberabschnitt.

## Rechenaufwand und technische Kontrollen

Zwischen erster und letzter Uhrmessung lagen 40 h 39 min 45 s. Der
Abstand zwischen Bootzeit und monotoner Uhr blieb an den vier
Messpunkten bis auf weniger als eine Mikrosekunde konstant. Das
Protokoll gibt damit keinen Hinweis auf Suspend während des Laufs.
Alle drei Aufrufmessungen vermerken vollständige CPU-Messungen.
Der äußere Shell-Rückgabecode ist im Log nicht eigens gespeichert.

| Getrennte Aufrufe | Wandzeit in s | CPU-Zeit in s einschließlich abgeholter Kinder |
| --- | ---: | ---: |
| Technischer Vorlauf | 99,171 | 98,412 |
| Wissenschaftlicher Aufruf mit Quellenprüfung und Archivierung | 142701,967 | 141804,751 |
| Lesende Abschlussprüfung | 3575,923 | 3051,723 |

Im wissenschaftlichen Aufruf sind 3.369,56 s für die Eingabe- und
Quellenprüfung sowie 138.199,58 s Workerzeit enthalten. In dieser
Workerzeit stecken 133.013,83 s Fitzeit. Die zusätzliche Abschlussprüfung
enthält eine weitere Quellenprüfung. Die Zeitwerte dieser verschachtelten
Schritte dürfen nicht zu den Aufrufzeiten addiert werden.

| K-Pakete je 80 Blöcke | Workerzeit in h | Fitzeit in h | Aufrufe der Verlustfunktion während der Fits |
| --- | ---: | ---: | ---: |
| 25 ms aus den historischen Belegen | 26,63 | 25,22 | 8.598.213.194 |
| 50 ms laut Abschlussprotokoll | 38,39 | 36,95 | 7.653.958.841 |

Die Summe der Workerzeiten der langen Suche lag um 44,1 % höher,
obwohl die Zahl der Aufrufe während der Fits um 11,0 % niedriger war.
Jede Auswertung umfasst im langen Fenster mehr Messpunkte und eine
größere Kovarianzmatrix. Der Vergleich misst den tatsächlich angefallenen
Aufwand dieser Durchläufe. Er isoliert keine einzelne Ursache des
Zeitunterschieds. Die früheren Suchen wurden nicht wiederholt.

## Reichweite des Belegabgleichs

Beide Transfers und die vier Prüfsummendateien stimmen mit dem
Laufprotokoll überein. Der technische Vorlauf und seine beiden späteren
Nachprüfungen lieferten dieselbe Quittung. Dies gilt auch für die
zwei wissenschaftlichen Quittungen untereinander. Die beiden
vollständigen ZIPs wurden auf Manjaro geprüft. Ihre Inhalte sind in
den kleineren Übertragungspaketen nur teilweise enthalten.

Für den technischen Vorlauf wurden 257 verschiedene gebundene Dateien
mit dem Git-Stand abgeglichen. Die Eingaben beider Testfälle, die
Bewertung beider ausgewählten Formeln und sämtliche CSV-, PDF- und
Formeldateien ließen sich exakt reproduzieren. Der Maximalbetrag der
Verlustdifferenz bei unabhängiger Rechnung über AR(1)-Innovationen
betrug 1,78 × 10⁻¹⁵. Diese Testfälle gehen in keine wissenschaftliche
Gruppenstatistik ein.

Für die wissenschaftliche Serie stimmen die neu aufgebauten Eingaben
einschließlich der historischen Ausgaben, die Bewertungen aller Blöcke,
die Kosten, die Zusammenfassung und alle 482 Grafik-, Daten- und
Formeldateien mit dem Transfer überein. Bei 157 Kandidaten beträgt die
größte absolute Abweichung der Innovationsrechnung vom nativen Verlust
6,67 × 10⁻¹⁶ oder weniger. Der Vergleich der Hauptfehler mit einer
unabhängigen Normberechnung liefert exakte Übereinstimmung. Diese
Abweichungen sind Diagnosewerte. Der Prüfer verlangt unabhängig davon
exakte Übereinstimmung mit den gespeicherten Vorhersage- und
Verlustnachweisen.

Die [Gegenrechnung](../scripts/verify_window_metrics.py) aus 160 Plot-CSV
mit 434.640 Datenzeilen bestätigt alle 628 endlichen Einzelfehler auf den vier gemeinsamen
Rastern, 308 Differenzen und 79 Vollfensterfehler exakt. Die Grenzen
des t-Intervalls weichen bei unabhängiger Integration der t-Dichte um
weniger als 2,7 × 10⁻¹⁶ ab. Eine [zweite Auswertung der Originalbäume](../scripts/verify_window_rank.py)
mit `mpmath.iv` bei 80 Dezimalstellen bestätigt die Vorzeichen aller
314 Determinanten und die gefundenen Lücken. Diese Kontrollrechnung
mit experimenteller Intervallbibliothek dient zur Gegenprobe. Die
Belege der Rang- und Nennerprüfung verwenden MPFR mit 128 Bit.

Die [lesende Transferprüfung](../scripts/check_window_transfer.py)
benötigt den Ausführungscommit in der lokalen Git-Historie sowie
`window.commit`, das Aufrufprotokoll, die vier Prüfsummendateien und
den technischen Transfer im angegebenen Verzeichnis. Ohne die beiden
historischen Argumente beschränkt sich die Nachrechnung auf die
Laufquittungen und den technischen Transfer. Für die vollständige
Nachrechnung zusätzlich den wissenschaftlichen Transfer in dasselbe
Verzeichnis legen. `BELEGE` bezeichnet dieses Verzeichnis, `HAUPTSERIE`
den Pfad zu `lauf-002-auswertung.tar.gz` und `ERGAENZUNG` den Pfad zu
`matrix-auswertung.tar.gz`. Für die zwei separaten
Gegenrechnungen zeigt `FINAL` auf das entpackte Verzeichnis
`window-manjaro-001/final`. Die Befehle verwenden den Stand der
[Prüfprogramme](results_index.md#synthetischer-fenstervergleich-manjaro-001).
Die Prüfberichte entstehen in einem neuen Verzeichnis. Die Eingaben
bleiben unverändert.

```bash
set -euo pipefail
audit_dir=$(mktemp -d)
printf '%s\n' "$audit_dir"
export OPENBLAS_CORETYPE=Haswell MPLBACKEND=Agg
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
uv run --locked --python 3.12.14 python scripts/check_window_transfer.py "$BELEGE" \
  --main "$HAUPTSERIE" --matrix "$ERGAENZUNG" > "$audit_dir/transfer.json"
uv run --locked --python 3.12.14 python scripts/verify_window_metrics.py "$FINAL" \
  > "$audit_dir/independent_metrics.txt"
uv run --locked --python 3.12.14 python scripts/verify_window_rank.py "$FINAL" \
  > "$audit_dir/independent_rank.txt"
```

Der vollständige Prüfweg reproduziert aus den ausgewählten K-Ausgaben
die Vorhersage- und Verlustnachweise sowie die registrierten
Gruppenvergleiche und Grafiken. Die [nachträgliche Rangprüfung](../scripts/window_rank.py)
nutzt die [beiden festen Zeitraster der Hauptserie](main_study_results_manjaro_002.md#ein-ausschluss-unabhängig-von-der-schreibweise)
für die unveränderten Originalbäume. Die Matrix der Funktionswerte
g(uᵢ + vⱼ) hat nach dem Additionstheorem für jeden einzelnen gedämpften
Kosinus Rang höchstens zwei. Ein Determinantenintervall, das null ausschließt,
widerlegt daher die Zugehörigkeit zur Familie eines
einzelnen gedämpften Kosinus. Ein Intervall mit null lässt die Frage
offen. Die Nachprüfung ändert weder die Formelwahl noch die Bewertung
auf den registrierten Rastern. Für eine erneute Prüfung aller
ursprünglichen Kandidaten und ihrer Auswahl werden die vollständigen
Workerbelege auf dem Ausführungsrechner benötigt.
