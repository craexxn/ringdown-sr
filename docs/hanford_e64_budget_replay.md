# Hanford O3b – Ausführung und Nachprüfung des E64-Budgetvergleichs

Der [Budgetvergleich](hanford_e64_budget_001.md) ist ein Entwicklungstest mit derselben Injektionszeit wie der [Zehnerlauf](hanford_pysr_technical_001.md). Beide benutzen Daten aus einem einzigen H1-Abschnitt. Die späteren synthetischen Fenstervergleiche und die abschließende Hanford-Fallstudie sind separate Versuche auf Manjaro. Keine der folgenden Nachprüfungen startet eine Suche.

## Welcher Stand zu welchen Dateien gehört

| Bestandteil | Herkunft |
| --- | --- |
| Julia, Python, Suchprofil und Paketprüfung | Sauberer Checkout auf `0879ee6ffa780cabff090887526da4cef9533185` |
| Protokoll vor dem ersten Start | `83732078f0535847ea77223bcbf7c61c6080c9c9`, Datei `docs/hanford_e64_budget_001.md` |
| Ausführungstreiber | [budget.py](../scripts/hanford_e64_001/budget.py), SHA-256 `ee82d57c4ba39f0fc0cd48fa06cb0f5996c0b18403e845d4676345db68edb99f` vor dem ersten Start in `binding.json` gebunden |
| Auswertung und Grafik | [evaluate.py](../scripts/hanford_e64_001/evaluate.py) und [plot.py](../scripts/hanford_e64_001/plot.py) |
| Prüfungen | [Kontrollfälle](../scripts/hanford_e64_001/check_controls.py), [separate Nachrechnung](../scripts/hanford_e64_001/audit.py) und [Tests](../tests/test_hanford_e64_budget.py) |

Der Treiber lief außerhalb des sauberen Ausführungscheckouts. Seine Aufnahme in Git erfolgt nach dem Start. Die Zuordnung zum tatsächlichen Suchstand bleibt unverändert. Die Dateien in `scripts/hanford_e64_001/` sind die versionsgebundenen Programme für den Unterordner `code/` des Nachweispakets. Sie lesen die Eingaben und Originale relativ zum Paket. Die Eingabearrays, Worker-Ausgaben und Prüfsummen verbleiben im Archiv. Die Git-Kopie des Programms kann man byteweise mit dem Archiv vergleichen.

Die Ausführung verwendete das allgemeine [Viererprofil](../src/ringdown_sr/confirmed_search.py). Der Treiber prüft zuerst alle vier vorbereiteten Kombinationen aus Beobachtung, Zeitachse und Kovarianz. Der Aufruf `prepare` schreibt die Bindung exklusiv. Anschließend akzeptiert `run` jeweils genau eine dieser Kombinationen, zum Beispiel `f200-n103-E64`. Jede Startmarke und jedes Paketverzeichnis wird nur einmal angelegt. Eine neue Suche oder eine Fortsetzung in vorhandenen Originalen ist nicht Teil der Prüfung.

## Originale lesend verifizieren

Die ZIP-Prüfsumme zuerst gegen den [Ergebnisindex](results_index.md) abgleichen. Der folgende Ablauf beginnt in einem Repository mit den hier versionierten Skripten. Das Archiv ist separat entpackt. Den Paketpfad gegebenenfalls anpassen. Der zusätzliche Checkout sichert den Ausführungsstand unabhängig vom aktuellen Branch. Ein eigenes Zielverzeichnis verhindert Änderungen an Originaldateien.

```bash
set -euo pipefail
paket="$HOME/Downloads/hanford-e64-001"
test -f "$paket/SHA256SUMS"
(cd "$paket" && sha256sum --quiet --check SHA256SUMS)
for modul in budget check_controls evaluate plot audit; do
    cmp "scripts/hanford_e64_001/$modul.py" "$paket/code/$modul.py"
done
cmp docs/hanford_e64_budget_001.md "$paket/protokoll.md"
ziel="$(mktemp -d)"
git worktree add --detach "$ziel/quelle" 0879ee6ffa780cabff090887526da4cef9533185
cd "$ziel/quelle"
unset VIRTUAL_ENV
export PYTHONPATH="$PWD/src" PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_CORETYPE=Haswell OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
uv run --locked --python 3.12.14 python "$paket/code/check_controls.py"
uv run --locked --python 3.12.14 python "$paket/code/budget.py" verify
uv run --locked --python 3.12.14 python "$paket/code/audit.py" "$paket" "$ziel/audit.json"
cmp "$paket/ergebnisse/audit.json" "$ziel/audit.json"
printf 'Prüfbericht in %s\n' "$ziel/audit.json"
```

Der Projektprüfer liest die vier Originalpakete mit allen Mitgliedern und stellt die Auswahl mit dem ursprünglichen Suchcode nach. Die separate Rechnung wertet die gespeicherten Bäume und Formeltexte mit einer eigenen Implementierung aus. Sie prüft Eingaben, Verluste, Auswahl, Kurvenpunkte, die vollständige Tabelle `comparison.csv` und Kosten. Die Intervallrechnung und der Test der notwendigen Rangbedingung ergänzen die reguläre Strukturprüfung. Ein fehlender Beweis bleibt als solcher sichtbar.

Die nachträgliche Diagnose `post_hoc_offset_diagnostic` gibt an, wie stark ein konstanter Fehler in der Größe des Effektivwerts der Injektion auf den ersten 103 Punkten im gesamten Suchfenster gewichtet wird. Zusätzlich gibt sie für die tatsächlich gewählte Kurve den Anteil der konstanten Komponente am quadratischen Fehler auf den ersten 103 Punkten an. Bei exakt verschwindendem Fehler bleibt dieser Anteil undefiniert. Die Originalvorhersagen bleiben unverändert.

## Tabellen und Grafik erneut erzeugen

Im selben Terminal lässt sich der Export an einem neuen Ort aufbauen. Das Skript `evaluate.py` führt die Projektprüfung auch selbst aus. In der CSV stehen die Zeiten in Sekunden seit Beginn der Injektion und die Kurven in Strain. Die Formeln verwenden eine Recheneinheit von 10⁻²⁰ Strain. Der Index der Kandidaten zählt ab null. Die Grafik und die Ergebnistabelle nummerieren die vier Starts eines Pakets ab eins. Der ursprüngliche Paketbericht in `completion/` zählt diese Starts ab null.

```bash
cp -r "$paket/inputs" "$ziel/"
uv run --locked --python 3.12.14 python "$paket/code/evaluate.py" "$ziel/ergebnisse"
uv run --locked --python 3.12.14 python "$paket/code/plot.py" "$ziel" "$ziel/audit.json"
for datei in "$paket"/ergebnisse/*; do
    if [[ "${datei##*/}" != audit.json ]]; then
        cmp "$datei" "$ziel/ergebnisse/${datei##*/}"
    fi
done
printf 'Erneuter Export in %s\n' "$ziel/ergebnisse"
```

Die Reproduktion erfordert den passenden Projektstand und die gebundenen numerischen Bibliotheken. Ein abweichendes Ergebnis muss vor der Verwendung geklärt werden. Die Auswahl der Originale bleibt davon unberührt.

## Nachprüfung auf einer anderen Cloud-CPU am 12.12.2026

Auf einem Intel Xeon Platinum 8573C wich die Neuberechnung der sauberen
200-Hz-Kurve in `check_controls.py` an 8 von 103 Werten ab. Der größte
absolute Unterschied betrug 1,39 × 10⁻¹⁷ in Recheneinheiten. Der exakte
Vergleich stoppte den ersten Aufruf. Die 16 Originalworker liefen auf
AMD EPYC 9V74 mit den NumPy-Pfaden X86_V2 und X86_V3. Auf dem Xeon
erkannte NumPy 2.5.3 zusätzlich X86_V4, AVX512_ICL und AVX512_SPR.
Die Haswell-Vorgabe für OpenBLAS allein legt diese Pfade nicht fest.

Für den **Replay dieses Archivs auf dieser Xeon-Umgebung** wurde vor den
Python-Aufrufen zusätzlich folgender Wert in der Shell gesetzt.

```bash
export NPY_DISABLE_CPU_FEATURES=AVX512_SPR,AVX512_ICL,X86_V4
```

Damit bestanden die unveränderten Kontrollen und die Verifikation aller
vier Pakete mit 255 Kandidaten. Der Prüfbericht und die neun weiteren
Ergebnisdateien einschließlich PDF waren bytegleich. Die 564 internen
Prüfsummen stimmten vor und nach der Nachrechnung. Die Einstellung gilt
nur für die Reproduktion dieser Originale auf der geprüften CPU.
Die Ursache des früheren Shell-Rückgabecodes 1 bleibt offen.
