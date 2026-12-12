# Welche 25-ms-Ergebnisse lassen sich für 50 ms paaren?

Technische Vorprüfung vom 12.12.2026, Phase 7. Alle 80 Beobachtungen
am gemeinsamen Referenzpegel lassen sich auf 205 Messpunkte verlängern.
Die ursprünglichen ersten 103 Werte stimmen bitgenau. Es gibt noch **keine
50-ms-Suchergebnisse** für diese synthetischen Fälle.

## Belege und Reichweite

Der [Prüfer](../scripts/check_window_pairing.py) bindet vor dem Lesen
die vollständigen SHA-256 der beiden Auswertungspakete aus
[Hauptserie 002](results_index.md#hauptserie-manjaro-002) und
[Ergänzung 001](results_index.md#synthetische-ergänzungsserie-manjaro-001).
Die in der Ergänzung gebundenen Hashes von Hauptbericht, Registrierung,
Plan und Eingabeverzeichnis stimmen. Die Quellstände der wissenschaftlichen
Funktionen unter `src/` sowie Julia, Python-Lockdatei und Seedtabelle
entsprechen dem Ausführungsstand `b13a8eef308959bffcca4cf4ffa5cc11feebf781`.
Die verwendete Ergänzungslogik ist seit dem Steuerungsstand
`1ef9622f0ba245ec1618233785b2c0d3929365ea` unverändert.

- Die beiden Berichte enthalten 320 und 800 Pakete. Alle vier Achsen
  und ihre jeweiligen sauberen Referenzen sind anhand der gespeicherten
  Fingerabdrücke geprüft. Blocknummern, Rauschmodelle, Mess- und
  Hintergrundseeds sowie je vier Suchseeds der 80 Blöcke stimmen mit der
  eingefrorenen [Seedtabelle](../data/main_study_seeds.json) überein.
- Die 160 übernommenen Einträge sind nach Abtrennen der vier Matrixfelder
  im kanonischen JSON identisch mit Lauf 002. Für alle 640 neuen
  Einträge stimmen Eingabe- und Schätzerbindung mit der Registrierung.
  Die beiden Berichte teilen sich die Übernahmen.
- Durch temporäre Neuerzeugung eines historischen Falls nach dem anderen
  wurden alle 320 ursprünglichen Eingabehashes bestätigt. Für die
  Ergänzung wurden zusätzlich am Referenzpegel alle 240 Eingabe- und
  Schätzerbindungen von O, K und E64 nachgerechnet. Das schließt fehlende
  Ausgaben ein. Die 002-Eingaben enthalten auch Matrizen für 4096 s.
  Die Ergänzung bindet weniger Arrayrollen. Deshalb werden zuerst beide
  unterschiedlichen Hashes gegen ihre jeweilige Quelle und dann die
  gemeinsamen Arrays der Übernahmen einzeln geprüft.
- Für jede der 80 Paarungen sind Zeit, Signal, Rauschen und Beobachtung
  im Präfix sowie der führende Hauptblock der bekannten Kovarianz bitgleich.
  Das gilt für die hier gebundene numerische Umgebung. Die
  [getrennte Rechnung](../scripts/verify_window_pairing.py) rekonstruiert
  die 205er-Vektoren per PCG64 und direkter AR(1)-Rekursion. An allen
  236 verfügbaren 25-ms-Ausgaben stimmen die archivierten Residuen exakt
  mit der rekonstruierten Beobachtung minus gespeicherter nativer Vorhersage
  überein. Das prüft die Zuordnung der Messdaten. Ein erneuter Replay der
  einzelnen Worker, der Kandidatenwahl und der Roharchive auf Manjaro bleibt
  davon getrennt.

## Verfügbarkeit auf dem Referenzpegel

Je Signal stammen 30 Blöcke aus AR(1) und zehn aus weißem Rauschen.
O ist die gewöhnliche MSE, K die bekannte Modellkovarianz und E64
die Schätzung aus 64 s Hintergrund. Gezählt sind verfügbare Hauptendpunkte
unter den jeweils 40 geplanten 25-ms-Ausgaben.

| Signal | Ursprung | σ | O | K | E64 |
| --- | --- | ---: | ---: | ---: | ---: |
| 200 Hz, 4 ms | Lauf 002 | 0,05 | 40 | 40 | 38 |
| 250 Hz, 6 ms | Ergänzung 001 | 0,05938553758660309 | 40 | 38 | 40 |

Bei 200 Hz fehlen E64 in den AR(1)-Blöcken 16 und 21, bei 250 Hz K
in den AR(1)-Blöcken 18 und 28. Jeweils vier Suchaufrufe und
`reference_width_exceeds_bound` sind dokumentiert. Die
[Breitenregel](main_study_reference_width_v2.md) bleibt bestehen.
Damit sind vor möglichen 50-ms-Ausfällen für K und E64 einzeln höchstens
78 Paare verfügbar, für eine gemeinsame Interaktion beider Methoden
höchstens 76 vollständige Blöcke. Eine frühere fehlende Ausgabe streicht
keinen Block aus dem Plan.

Für beide Signale gilt R₁₀₃ ≈ 18,494. Der ursprüngliche 250-Hz-Lauf mit
σ = 0,05 hatte R₁₀₃ ≈ 26,089 und gehört nicht zu diesem Vergleich.
Die Skalierung bei 250 Hz folgt der [Ergänzung](main_study_matrix_supplement.md).
Zuerst wird mit σ₀ = 0,05 erzeugt, dann das Rauschen mit σ/σ₀ und die
Kovarianz mit (σ/σ₀)² multipliziert. Eine direkte Neuberechnung mit σ
kann letzte Bits ändern. Mit unverändertem A = 1 und unverändertem σ
ergeben sich R₂₀₅ ≈ 9,2921 und 9,2941. Das fast halbierte Verhältnis
liegt am Mittel über die längere, weitgehend abgeklungene Kurve. Eine
Nachnormierung würde das gemeinsam beobachtete Präfix verändern.

## Wie viel Information kommt im Modell hinzu?

Für eine vorgegebene Form h und unbekannte Amplitude ist Iₙ = hᵀ Kₙ⁻¹ h
die Fisher-Information zur Amplitude im Gaußmodell. Die stationäre
AR(1)-Dichte zerfällt in die Dichte des Anfangswerts und die bedingten
Dichten der nachfolgenden Werte. Mit ρ = 0 für weißes Rauschen bzw.
ρ = 0,65 für AR(1) ergibt sich daher

```text
hⱼ = exp(−tⱼ/τ) cos(2π f tⱼ),   tⱼ = j/4096 s
σ² Iₙ = h₀² + Σⱼ₌₁…ₙ₋₁ (hⱼ − ρ hⱼ₋₁)² / (1 − ρ²)
```

Der Anteil (I₂₀₅ − I₁₀₃)/I₂₀₅ beginnt mit der Innovation aus h₁₀₃ und
h₁₀₂. Ein Neustart des AR-Prozesses an der Fenstergrenze wäre falsch.
Der Nenner bezieht sich auf 50 ms. Eine Sättigung gegenüber unendlicher
Dauer wird damit nicht belegt.

| Signal | Weiß | AR(1) |
| --- | ---: | ---: |
| 200 Hz, 4 ms | 0,0003245 % | 0,0001870 % |
| 250 Hz, 6 ms | 0,0217332 % | 0,0198484 % |

Eine Cholesky-Weißung der vollen Kovarianz bestätigt die Anteile mit
maximal 8,14 × 10⁻²⁰ absoluter Differenz als Bruchteil. Die Grenze
von 64 · ε₆₄ ≈ 1,42 × 10⁻¹⁴ gilt für diese Gleitkommarechnung und den
Abgleich der Leistungsquotienten. Bei den Hashes und Präfixen gilt exakte
Übereinstimmung. Die [Tests](../tests/test_window_pairing.py) prüfen auch
den Übergang zwischen den Fenstern und Änderungen einzelner Bits.

Siegel, Isi und Farr (2025), [arXiv:2410.02704v2](https://arxiv.org/abs/2410.02704v2),
Abschnitte III–IV, insbesondere Abb. 5–6 und S. 11, begründen die Betrachtung
der geweißten Form. Eine schmale Spektrallinie kann ihre zeitliche
Ausdehnung erhöhen. Die Autoren betrachten die kumulierte optimale SNR²
bei einer Injektion ohne additive Rauschrealisierung als Heuristik und
weisen für realisiertes Rauschen zusätzlich auf den Kreuzterm hin.
[Originalquellen und Abgrenzung](hanford_preprocessing_001.md#hochpass-und-literatur).
Hier verwenden wir die bekannte synthetische Kovarianz. Diese Rechnung
betrifft die Amplitude bei fester Wellenform. Zusätzliche Messungen können
in einer freien Suche etwa langsam abklingende oder versetzte Kandidaten
benachteiligen oder die Anpassung an Rauschen fördern. Die Wirkung auf
Kurvenfehler und Formelstruktur ist offen.

## Reproduktion der Vorprüfung

Sauberer Checkout `eb4b0178041a877680f9716d156eeba36ecddee4` oder späterer
inhaltlich identischer Stand. Python genügt. Die temporären Trainingsdaten
belegen jeweils etwa 134 MB. Die Berechnung verwendet die unveränderte
NumPy-Prozessorerkennung. In einer gesonderten Plattformprobe änderte das
für den früheren Hanford-Replay verwendete Abschalten von AVX-512-Merkmalen
die Signalhashes auf drei der vier Raster je Signal. Diese Einstellung
wird für den synthetischen Abgleich nicht verwendet.

```bash
set -euo pipefail
export OPENBLAS_CORETYPE=Haswell OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 MPLBACKEND=Agg
unset NPY_DISABLE_CPU_FEATURES
quelle="$HOME/Downloads"
ziel="$(mktemp -d)"
daten=(--main "$quelle/lauf-002-auswertung.tar.gz" --matrix "$quelle/matrix-auswertung.tar.gz")
uv run --locked --python 3.12.14 python scripts/check_window_pairing.py \
    "${daten[@]}" --output "$ziel/results"
uv run --locked --python 3.12.14 python scripts/verify_window_pairing.py \
    "${daten[@]}" --result "$ziel/results" | tee "$ziel/verification.json"
uv run --locked --python 3.12.14 python scripts/plot_window_information.py \
    --output "$ziel/plot"
printf 'Prüfbericht und Grafik in %s\n' "$ziel"
```

`results/blocks.csv` enthält die fünf Prüfsummen je 205er-Eingabe, die
Pegel, Informationsanteile und den Status der früheren Ausgaben.
`results/audit.json` bindet diese Tabelle und den Ausführungsstand.
`plot/signals.csv` enthält sämtliche 205 gezeigten Messzeiten mit beiden
sauberen Signalen. Die [Grafik](../scripts/plot_window_information.py)
zeigt analytische Referenzen. Es wurden keine neuen Formeln ausgewählt.
[Ausführungs- und Archivstatus](results_index.md#synthetische-fensterpaarung-001)
