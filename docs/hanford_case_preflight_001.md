# Hanford O3b – technische Vorprüfung der Fallstudie 001

15.12.2026, [Phase 7](ringdown_recovery_roadmap.md). Auf dem sauberen Stand
`d1755aa82bfa586d7a00f6419ddcf93e6a367413` wurde der
[Versuchsplan](hanford_case_study_001.md) mit der [Falltabelle](../data/hanford_case_001.json)
abgeglichen. Die sieben Platzierungen, die Seeds und die Reihenfolge der
56 Pakete sind vorab bestimmt. **Keine der 224 Suchen wurde gestartet.**
Die Vorprüfung umfasst die Kalibrierung und acht analytische
Amplitudenschätzungen am bereits verwendeten Entwicklungszeitpunkt.

## Geprüfte Eingaben und Kalibrierung

Der [Prüfer](../scripts/check_hanford_case.py) bindet das
[Messdatenarchiv](results_index.md#hanford-o3b-messdatenprüfung-001) und das
[E64-Archiv](results_index.md#hanford-o3b-e64-budgetvergleich-001) über ihre
SHA-256. Die [Kalibrierung](../scripts/hanford_case_calibration.py) prüft
alle elf Masken für [32, 279) s ab GPS 1260703366. Der aus dem Messdaten-ZIP
gelesene Strain endet vor +256 s. Die Entwicklungsdaten für GPS 1260703630
stammen aus dem E64-Archiv. Die sieben späteren Rauschausschnitte wurden
für diese Prüfung weder extrahiert noch bewertet. Die frühere explorative
Beschreibung des Gesamtabschnitts bleibt bei der Einordnung zu beachten.

| Länge | Trainingszeilen | Schrumpfung | Mittleres Q/N | Mittleres z² der Konstanten |
| --- | ---: | ---: | ---: | ---: |
| 25 ms | 2.545 | 0,000001 | 0,88704 | 1,2260 |
| 50 ms | 1.278 | 0,000003 | 0,87659 | 1,3293 |

Alle Vorgaben des [technischen Vorlaufs](hanford_o3b_vorlauf_001.md)
einschließlich der 32 Bandverhältnisse sind erfüllt. Q bezeichnet die
gewichtete quadratische Rauschenergie, N die Anzahl der Messpunkte.
Die zusätzliche Projektion auf die konstante Richtung dient der Diagnose.
Die [Warnung bei 50 ms](hanford_preprocessing_001_befund.md) bleibt
bestehen. Dort wurden andere Trainingszeilen und um 64 Samples versetzte
Kontrollfenster verwendet. Die wiederholte Rechnung mit dem ursprünglichen
Raster ist keine unabhängige Bestätigung der Rauschstabilität.

## Amplituden am Entwicklungszeitpunkt

Alle Amplituden in Einheiten von 10⁻²⁰ Strain. Frequenz, Phase und
Abklingzeit sind hier vorgegeben. Die Schätzung ist vorzeichenoffen.

| Signal | Fenster | Eingesetzt | OLS | GLS mit E64 | Relative GLS-Abweichung |
| --- | ---: | ---: | ---: | ---: | ---: |
| 200 Hz, 4 ms | 25 ms | 0,130086 | −5,464507 | 0,137859 | +5,98 % |
| 200 Hz, 4 ms | 50 ms | 0,130086 | −5,466553 | 0,144386 | +10,99 % |
| 250 Hz, 6 ms | 25 ms | 0,106315 | −2,638692 | 0,113147 | +6,43 % |
| 250 Hz, 6 ms | 50 ms | 0,106315 | −2,612828 | 0,116448 | +9,53 % |

Auf diesem einen Rauschausschnitt überwiegt bei OLS die negative
Projektion des Hintergrunds auf die Einheitsform. GLS reproduziert die
[früheren Abweichungen](hanford_o3b_vorlauf_001_befund.md). Das erlaubt
keine Vorhersage über den Erfolg freier Formelsuchen. Die Grafik stellt
Messreihe und OLS sowie Injektion und GLS auf jeweils eigener Skala dar.
Die 616 Plotzeilen enthalten Messpunkte, Formeln und Amplituden.

Für 200 bzw. 250 Hz ergeben sich bei der gewichteten Norm zehn
Leistungsverhältnisse R₁₀₃ von 1,00531 × 10⁻⁵ und 9,47217 × 10⁻⁶.
R₂₀₅ beträgt 5,05107 × 10⁻⁶ und 4,76022 × 10⁻⁶. Bezugsgröße ist die
empirische Trainingsvarianz von 77,82683 in quadrierten Ausgabeeinheiten.
Die letzten 102 Werte tragen im Modell mit C₂₀₅ gegenüber dessen führendem
103er-Block 8,16 % bzw. 8,80 % der gesamten Information zur bekannten
Amplitude bei. Der Anteil ist kein gemessener Gewinn an Kurvengüte.

Die Gegenrechnung mit den aus den archivierten Injektionen gebildeten Einheitsformen
h = s / s(0) und direkter Lösung von C u = h zeigt den Einfluss der
Matrixwahl. Angegeben ist die modellierte Information hᵀu in inversen
quadrierten Ausgabeeinheiten, gerundet auf ganze Zahlen.

| Signal | Eigene C₁₀₃ | 103er-Block aus C₂₀₅ | Ganze C₂₀₅ |
| --- | ---: | ---: | ---: |
| 200 Hz, 4 ms | 5.909 | 4.597 | 5.006 |
| 250 Hz, 6 ms | 8.847 | 7.157 | 7.847 |

Die beiden rechten Spalten isolieren den Beitrag der zusätzlichen
Messpunkte unter derselben geschätzten Kovarianz. Vergleicht man
stattdessen die beiden äußeren Spalten, sinkt der Modellwert um 15,29 %
bzw. 11,31 % (aus ungerundeten Werten). Dabei ändern sich zugleich
Trainingszeilen, Matrixdimension und Schrumpfung. Ein tatsächlicher
Informationsverlust durch die längere Messung lässt sich daraus
nicht ableiten.

## Reproduktion des technischen Befunds

Beim ersten Abgleich auf einem Intel Xeon Platinum 8573C stoppte der
exakte Vergleich bei `truth_200` nach 2,771 s äußerer Laufzeit. Mit dem
für das [E64-Replay](hanford_e64_budget_replay.md) dokumentierten
NumPy-Profil auf dieser CPU stimmen Zeitraster, Kovarianzmatrizen,
Injektionen und Messreihen bitgenau. Keine Toleranz wurde angepasst.
Die separate Gegenrechnung der GLS-Amplitude über das direkte lineare
Gleichungssystem weicht von der Cholesky-Rechnung um höchstens
2,35 × 10⁻¹² absolut ab. Für diesen Vergleich unterschiedlicher
Rechenwege gilt die relative Grenze 2 × 10⁻⁸ ohne absoluten Zuschlag.

Für die Wiederholung im genannten Checkout auf dieser Cloud-CPU enthält
`ARCHIVE` beide Eingabe-ZIPs. Das Ausgabeziel muss neu sein. Die
CPU-Einstellungen gelten für die Nachrechnung auf diesem Rechner.
Das Profil für den Manjaro-Lauf ist noch technisch zu prüfen.

```bash
set -euo pipefail
: "${ARCHIVE:?Verzeichnis mit den beiden Originalarchiven angeben}"
export OPENBLAS_CORETYPE=Haswell OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export NPY_DISABLE_CPU_FEATURES=AVX512_SPR,AVX512_ICL,X86_V4
out="$ARCHIVE/hanford-case-preflight-001"
check=(uv run --locked --python 3.12.14 python scripts/check_hanford_case.py
  --measurements "$ARCHIVE/hanford-messdaten-20261212-075225Z.zip"
  --development "$ARCHIVE/hanford-e64-001.zip")
"${check[@]}" --output "$out"
"${check[@]}" --verify "$out"
(cd "$out" && sha256sum --check SHA256SUMS)
```

Die lesende Prüfung erzeugte `preflight.json`, `development.pdf` und
`development.csv` bytegleich im Speicher. Sie erhält den ursprünglichen
Laufzeitbeleg `run.json` und prüft Skripthashes, Zeiten, Bestand und
Prüfsummen. Eine neue Ausführung hat eigene Laufzeiten. Die externe
Archivprüfsumme bindet auch den ursprünglichen Laufzeitbeleg.
`--verify` allein bestätigt keine identische Softwareumgebung. Die
Projekt- und Pakethashes des Laufzeitbelegs wurden für diesen Export
separat gegen den Ausführungsstand geprüft.
[Archiv und Kosten](results_index.md#hanford-o3b-fallstudie-vorprüfung-001)

## Bis zum Manjaro-Lauf

Offen sind der an diesen Plan gebundene Treiber, die H1-spezifische
Vorhersageprüfung für beide Längen und Gewichtungen sowie technische
Worker am Entwicklungszeitpunkt. Die bisherige synthetische Prüfung für
205 Werte ist auf bekannte Kovarianz ausgelegt. Vor dem wissenschaftlichen
Start sind außerdem Wiederaufnahme, Suspend-Schutz, Fortschrittsanzeige,
lesende Verifikation und Archivierung am vollständigen Ablauf zu prüfen.
Bis dahin bleibt die Reserve von den Suchen ausgeschlossen.
