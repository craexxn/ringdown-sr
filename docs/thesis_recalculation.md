# Drei Ergebnisse selbst nachrechnen

Die Beispiele setzen eine neue, technisch geprüfte Ausgabe nach der
[Exportanleitung](thesis_export.md) voraus. Die historische PDF-Teilausgabe
aus PR 129 enthält noch keine Einzelrechner. Im Projektverzeichnis in
Bash arbeiten. `ausgabe` bezeichnet den erzeugten Ordner mit `index.html`.
Bei einem neuen Terminal den Pfad entsprechend setzen.

```bash
ausgabe="${ausgabe:-$HOME/Ringdown/Ausgabe}"
exporter=(uv run --locked --python 3.12.14 python scripts/export_thesis.py)
"${exporter[@]}" --verify "$ausgabe"
```

In `index.html` **Eine Angabe selbst prüfen** öffnen und die jeweilige
Kennung suchen. Vor dem Zahlenvergleich Überschrift, Zeile, Spalte,
Einheit und Kontext im Dokument und gegebenenfalls im PDF prüfen.
**Alle Verwendungen** führt zu den übrigen verknüpften Stellen.
Ohne Zuordnung zur betreffenden Fassung lässt sich die Rechnung trotzdem
über die Kennung prüfen. Die Fundstelle bleibt dann offen.

`--inspect` prüft zuerst die Ausgabe und zeigt Regel, Einzelwerte,
Nachrechnung, Exportwert und vorhandene Textbezüge. Bei einer offenen
Zuordnung oder Abweichung kann der Aufruf trotz richtiger Rechnung mit
Status 2 enden. Bei einem technischen Fehler zuerst die Integrität klären.
Die folgenden Befehle einzeln ausführen. Ein erfolgreicher Einzelvergleich
beantwortet keine Frage zur Vollständigkeit des Manuskripts.

## Vom Fall zum Operanden

Für die ersten beiden Beispiele **Einzelwerte als CSV** öffnen. Alternativ
in `pruefung/rechenwege.csv` (Semikolon) nach der Kennung suchen.
Die Spalte `Datei` ist relativ zu `pruefung/`. Die Einzeldatei in Calc
oder Excel über den Textimport laden. UTF-8, Feldtrenner Komma und
Dezimalpunkt wählen, etwa über die Importsprache Englisch (USA).
Kennungen als Text, E bis G als Zahlen einlesen. Nur in einer Arbeitskopie
außerhalb der geprüften Ausgabe rechnen. Die Formeln unten verwenden
deutsche Funktionsnamen.

In beiden Dateien stehen in E und F die ungerundeten Operanden `left`
und `right`, in G die archivierte oder daraus ermittelte Differenz
`value`, in H ein etwaiger Ausfallgrund `reason`. In der freien Spalte Z
in Z2 `=WENN(ANZAHL(E2:F2)=2;E2-F2;"")` eintragen und nach unten kopieren.
Spalte G zum Gegenlesen behalten. Eine fehlende Zahl lässt die Differenz
leer und zählt damit nicht als Messwert null.
Die Tabellenkalkulation kann bei der Einfuhr langer Dezimalzahlen Stellen
verlieren. Bei knappen Vorzeichen oder Rundungsgrenzen die JSON-Werte und
den Terminalvergleich heranziehen.

Mit `use_id_1` und `use_id_2` in `digital/uses.csv` die Rollen beider
Seiten prüfen. `package_id` führt zur tatsächlichen Ausführung, auch bei
Wiederverwendung. `source_path` und `digital/inputs.csv` liefern Quellpfad
und Archivbindung samt SHA-256. Unter `points` stehen die Rasterdaten.
Für eine eigene Kontrolle von L₂₅ nur die 1.024 Zeilen mit `grid = main`
verwenden. Zeiten und Referenzkurve müssen bei beiden Partnern
übereinstimmen. Das Fehlermaß lautet
`L₂₅ = √[Σ(prediction − truth)² / Σtruth²]`.

[Die Grundkontrolle](../scripts/thesis_export/operands_points.py)
skaliert die Abweichungen vor dem Quadrieren zum Schutz vor Überlauf.
In `digital/l25_check.csv` ergibt sich `direct` aus
`scale × √(sum_scaled_error_squared / sum_truth_squared)`. Die
Gegenrechnung lässt für skalare Rundungsunterschiede höchstens
`256 × ulp(1) × max(1, |direct|, |L25|)` zu. Die Paarstatistik verwendet
weiterhin die unveränderten L₂₅-Werte. Die [Nachrechnung der Statistik](../scripts/thesis_export/operands.py)
muss den Exportwert exakt ergeben. Erst danach die Druckrundung prüfen.

## 1. Weißes Rauschen bei 200 Hz, E64 gegenüber O

```bash
"${exporter[@]}" --inspect "$ausgabe" --key white_ordinary.200.Ref.median_e64
"${exporter[@]}" --inspect "$ausgabe" --key white_ordinary.200.Ref.decrease_e64
```

Gesucht ist am gemeinsamen Referenzpegel der Median der blockweisen
Fehlerdifferenzen. E64 bezeichnet geschätzte Gewichtung mit 64 s
Hintergrund, O die ungewichtete Suche. Beide verwenden dasselbe
25-ms-Fenster. Diese 200-Hz-Pakete der [Ergänzung](main_study_matrix_results_manjaro_001.md)
stammen aus [Hauptserie 002](main_study_results_manjaro_002.md).

1. In der Einzeldatei die Blöcke 1 bis 10 jeweils einmal und die Richtung
   E64 − O prüfen. Z2 bis Z11 ausfüllen. Mit `=ANZAHL(Z2:Z11)` die Anzahl
   vollständiger Paare bestimmen. Ausfälle in H einzeln nachverfolgen.
2. Mit `=MEDIAN(Z2:Z11)` den Median und mit `=ZÄHLENWENN(Z2:Z11;"<0")`
   die Zahl der kleineren E64-Fehler ermitteln. Bei zehn vollständigen
   Paaren bilden die Positionen fünf und sechs der sortierten Differenzen
   das mittlere Paar. Ihr arithmetisches Mittel ist das Ergebnis.
3. In `digital/synthetic_pairs.csv` nach `hz=200`, `model=white`,
   `level=reference`, `contrast=E64-O` filtern und die Einzelwerte prüfen.
   Dieselben Filter in `digital/synthetic_contrasts.csv` verwenden. Die
   Felder `median`, `negative` und `available` müssen mit den drei
   Rechnungen übereinstimmen. In `digital/white_ordinary.csv` gehören sie
   in Zeile `200.Ref` zu `median_e64` und `decrease_e64` (Zähler/Nenner).

Zur Handrechnung die Differenzen sortieren. Der folgende Aufruf liest
die ursprünglichen Einzelwerte der Verwendungen, gibt die Rechnung
für jeden Block sowie beide mittleren Werte aus und prüft das Ergebnis
gegen die Tabelle. Der Zahlenvergleich verwendet die ungerundeten Werte.
Die letzte Zeile zeigt zusätzlich die Darstellung mit fünf Nachkommastellen.

```bash
uv run --locked python - "$ausgabe" <<'PYTHON'
import json
import sys
from pathlib import Path

data = Path(sys.argv[1]) / "digital"
uses = json.loads((data / "uses.json").read_text(encoding="utf-8"))
blocks = {}
for r in uses:
    if (r["series"], r["hz"], r["noise"], r["level"]) != ("matrix", 200, "white", "reference"):
        continue
    if r["method"] in {"E64", "O"}:
        pair = blocks.setdefault(r["block"], {})
        assert r["method"] not in pair
        pair[r["method"]] = r["L25"]
assert sorted(blocks) == list(range(1, 11))
diffs = []
for number, pair in sorted(blocks.items()):
    a, b = pair["E64"], pair["O"]
    if a is None or b is None:
        print(number, "Partner fehlt", pair)
        continue
    print(number, a, "−", b, "=", a - b)
    diffs.append(a - b)
assert len(diffs) == 10
diffs.sort()
middle = (diffs[4] + diffs[5]) / 2
count = sum(x < 0 for x in diffs)
table = json.loads((data / "white_ordinary.json").read_text(encoding="utf-8"))
row = next(r for r in table if r["id"] == "200.Ref")
assert middle == row["median_e64"] and f"{count}/{len(diffs)}" == row["decrease_e64"]
print("Mittlere Werte", diffs[4:6], "Median", middle, "negativ", count, "von", len(diffs))
print("Gerundet", f"{middle:.5f}".replace(".", ","))
PYTHON
```

Zur Kontrolle der Spaltenfolge alle 19 Vergleiche in
`digital/white_contrasts.csv` heranziehen. Bei zwei Frequenzen und zwei
gemeinsamen Pegeln sind es jeweils K, E64, E512 und E4096 gegen O.
Am separaten 250-Hz-Pegel mit σ = 0,05 sind drei Vergleiche vorgesehen.
E512 war dort ungeplant. Den [historischen Spaltenversatz](thesis_export.md)
für jede neue Fassung anhand der sichtbaren Überschriften neu prüfen.

## 2. Warum 23 von 30 beim synthetischen Fenstervergleich?

```bash
"${exporter[@]}" --inspect "$ausgabe" --key window_delta.200.AR1.negative
"${exporter[@]}" --inspect "$ausgabe" --key window_delta.200.AR1.pairs
```

Im [Fenstervergleich](window_comparison_results_manjaro_001.md) stehen
bei 200 Hz und AR(1) in E die Fehler der 50-ms-Suche und in F die der
25-ms-Suche. Beide Suchen nutzen K mit bekannter Kovarianz und dieselbe
Rauschziehung auf den ersten 103 Messpunkten. Beide Fehler beziehen sich
auf das gemeinsame Prüfraster der ersten 25 ms. Der zusätzliche Abschnitt
der langen Suche gehört hier nicht zum bewerteten Bereich.

1. In `digital/window_blocks.csv` nach `group=200.AR1` und `grid=main`
   filtern. Für jeden Block die Kennungen `long_use` und `short_use` mit
   der Einzeldatei vergleichen. Die 30 Blöcke dürfen nur einmal vorkommen.
2. In der Einzeldatei Z2 bis Z31 ausfüllen. `=ANZAHL(Z2:Z31)` ergibt 30,
   `=ZÄHLENWENN(Z2:Z31;"<0")` ergibt 23. Ein Gleichstand zählt zum
   Nenner. Bei einem kleineren Nenner zuerst die Partner und Ausfälle
   prüfen. Mit dem Filter Z < 0 lassen sich die 23 Fälle einzeln zeigen.
3. Als Richtungsprobe `=MITTELWERT(Z2:Z31)` bilden. Auf fünf Nachkommastellen
   gerundet ergibt sich −0,05240 gemäß [Gesamtauswertung](study_synthesis.md).
   Die Anzahl der Verbesserungen allein sagt nichts über deren Größe aus.

## 3. Wie werden aus 54 ursprünglich ausgeschlossenen Formeln 55?

```bash
"${exporter[@]}" --inspect "$ausgabe" --key h1.rank.before
"${exporter[@]}" --inspect "$ausgabe" --key h1.rank.after
"${exporter[@]}" --inspect "$ausgabe" --key h1.rank.initial
"${exporter[@]}" --inspect "$ausgabe" --key h1.rank.extra
"${exporter[@]}" --inspect "$ausgabe" --key h1.rank.total
```

Die [Hanford-Fallstudie](hanford_case_results_manjaro_001.md) liefert
55 ausgewählte Originalformeln. Die fehlende Auswahl des 56. Pakets
bleibt außerhalb der Rangprüfung. Für einen einzelnen gedämpften Kosinus
zerlegt das Additionstheorem die Matrix mit Einträgen `g(uᵢ + vⱼ)` in
die Summe zweier Matrizen vom Rang höchstens eins. Für
`g(t) = A exp(−λt) cos(ωt + φ)` erhält man aus
`cos(a+b) = cos(a) cos(b) − sin(a) sin(b)` mit `a = ωuᵢ + φ` und
`b = ωvⱼ` zwei Produkte aus je einem Zeilen- und einem Spaltenfaktor.
Der Faktor `exp(−λ(uᵢ + vⱼ))` zerfällt ebenfalls in ein Produkt.
Jede definierte 3×3-Determinante muss daher null sein. Ein gültiges Intervall vollständig
oberhalb oder unterhalb von null genügt für den Ausschluss. Ein Intervall
mit null lässt die Frage offen.

1. In `digital/h1_certificates.json` die `use_id`
   `h1.h1-05-f250-n103-E64` suchen. Den geordneten Baum mit denselben
   Originalkonstanten über `package_id` in `digital/formulas.json`
   prüfen. `original` bewahrt den ersten Stand. `supplements` nennt die
   nachgerechneten Gitter, `certificates` enthält den ergänzten Stand.
2. Für `hankel` und `sum_grid` die Zeiten aus `time_numerators` geteilt
   durch 8192 in Sekunden lesen. Die neun Matrixeinträge stehen nach
   Zähler unter `values`. Die Grenzen von `determinant` sind rationale
   Zahlen aus `numerator_hex` und `denominator_hex`. Bei positivem
   Nenner genügt für die Vorzeichenprüfung ein strikt positiver unterer
   oder strikt negativer oberer Zähler. Für diesen Fall waren beide
   Gitter ursprünglich ungeklärt. Beide liefern nach der Ergänzung einen
   Ausschluss. Die Formel zählt einmal.
3. Die [Ergänzung](../scripts/verify_hanford_rank.py) verwendet bei
   128 Bit MPFR-Präzision für x ≤ −256 die äußere Grenze [0, 2⁻²⁵⁶]
   für exp(x). Die Funktion bleibt strikt positiv. Der
   [Einzelrechner](../scripts/thesis_export/proof_ledger.py) prüft
   zusätzlich die Gitterwerte und Determinanten mittels unabhängiger
   mpmath-Intervallrechnung mit 80 Dezimalstellen.
4. Über alle Formeln `before` nach verschiedenen `use_id` zählen und
   mit `after` vergleichen. Aus 107 ursprünglichen und drei ergänzten
   Ausschlüssen auf Gitterebene ergeben sich 110 Determinanten.
   Eine der drei Ergänzungen betrifft eine schon zuvor ausgeschlossene
   Formel. Deshalb steigt die Zahl ausgeschlossener Formeln um eins.

Der Nachweis betrifft die exakte Identität mit einem einzelnen gedämpften
Kosinus. Kurvenfehler, Definitionslücken außerhalb der Gitter und die
physikalische Deutung einzelner Terme erfordern jeweils eigene Prüfungen.
