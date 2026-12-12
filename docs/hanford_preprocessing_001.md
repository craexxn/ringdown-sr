# Hanford O3b – was lässt sich aus 64 Vorwerten vorhersagen?

Entwicklungsdiagnose vom 12.12.2026, Phase 7. Festlegung vor der Auswertung
der H1-Fenster. Der [Budgetvergleich](hanford_e64_budget_001_befund.md)
zeigt, wie schwach E64 konstante Fehler bestraft. Auch nach rechnerischer
Entfernung des tatsächlichen Fehlermittels bleiben alle vier Kurvenfehler
größer als eins. Die [Rauschprüfung](hanford_o3b_rauschpruefung.md) verortet
99,95 % der integrierten Dezemberleistung unter 20 Hz. Die Frage ist, ob sich
der Grundpegel **und die langsame Bewegung** im Suchfenster aus der Zeit
unmittelbar davor abschätzen lassen. Dazu reichen signalfreie Daten.
Es gibt keine Injektion, Formelsuche, Änderung der Amplitude oder Neuauswahl.

## Genau drei gepaarte Varianten

Der Vektor p enthält die 64 Messpunkte unmittelbar vor dem nominellen Beginn
(15,625 ms), x die 205 Punkte ab Beginn. Beide sind in Einheiten von
10⁻²⁰ Strain angegeben. Für 25 ms zählen stets die ersten 103 Ausgabewerte.
Wir vergleichen einmalig folgende Varianten ohne Anpassung der Vorlaufdauer.

1. **Rohdaten** liefern den Vergleich auf denselben Zeitpunkten.
2. **Vorwertmittel** zieht von jedem x-Wert denselben Mittelwert von p ab.
   Dieser Abzug beseitigt einen gemeinsamen konstanten Versatz. Bei einer
   Drift a + bj mit j ab null bleibt b(j + 32,5). Jede Schwankung um das
   Fenstermittel bleibt unverändert. Bei unabhängigen weißen Messfehlern
   mit Varianz σ² wird die Kovarianz sogar σ²(I + 11ᵀ/64).
3. **Lineare Vorhersage** zieht Bp ab, mit B = Cₓₚ Cₚₚ⁻¹ aus der einmal
   geschätzten gemeinsamen 269-Punkte-Kovarianz von (p, x). Die Normalgleichung
   B Cₚₚ = Cₓₚ minimiert den erwarteten quadratischen Vorhersagefehler
   im angenommenen Nullmittelwertmodell. Sie erfordert keine Gaußannahme.
   Diese Variante kann eine zeitabhängige Bewegung erfassen. Dafür werden
   zusätzliche Koeffizienten aus begrenztem Hintergrund geschätzt.
   Die Matrix bleibt über alle Kontrollstarts und beide Längen gleich.

Mit T = [−B, I] gilt für jedes kausal beginnende Modell m die Identität
T(0, m) = m. Das gilt auch für das Vorwertmittel mit Bᵢⱼ = 1/64 und für
Rohdaten mit B = 0. Die praktische Anwendung kennt nur die Vorwerte und
die Beobachtung. Es gibt keine Fortsetzung einer freien Formel in negative
Zeiten, keinen Filterzustand und keinen Zugriff über das Fensterende hinaus.
Ein Signal vor dem angenommenen Beginn würde diese Voraussetzung verletzen.
Die ungeschrumpfte zweite Momentmatrix im neuen Raum ist T S Tᵀ einschließlich
der Kreuzterme. Wir schätzen sie aus den transformierten Trainingsvektoren
und regularisieren in diesem Raum neu. Für die Vorhersage ist damit eine
Überanpassung an das Training möglich. Ausschlaggebend ist die getrennte Kontrolle.

## Datenrollen und Schätzung

Es gilt ausschließlich der [gebundene Dezemberausschnitt](results_index.md#hanford-o3b-messdatenprüfung-001)
ab GPS 1260703366, H1 O3b_4KHZ_R1, 4096 Hz. Die elf Freigaben und der
Katalogabgleich des [Vorlaufs](hanford_o3b_vorlauf_001.md) gelten weiter.
Die SHA-256-Prüfung bindet die komplette geprüfte Eingabe. Alle Intervalle
sind in Sekunden relativ zum Ausschnitt und rechts offen.

| Rolle | Intervall | Abstand der Blockanfänge | Blöcke |
| --- | --- | ---: | ---: |
| Training | [32, 96) | 269 Samples | 974 |
| Validierung | [104, 136) | 1024 Samples | 128 |
| Entwicklungskontrolle | [224, 256) | 1024 Samples | 128 |

Am Rollenbeginn startet jeweils der erste **Vorwertblock**. Jede Zeile
umfasst 64 + 205 Werte vollständig innerhalb ihrer Rolle. Damit bleiben
alle Schutzabstände erhalten. Die gemeinsame Geometrie vermeidet, dass sich
die Varianten oder Längen durch andere Rauschzeiten unterscheiden. Die
Rohdatenreferenz ist daher neu zu berechnen. Die ursprüngliche E64-Matrix
darf hier nicht als Referenz für den Effekt des Abzugs dienen. Weder der
Injektionsstart +264 noch die Reserve [272, 279) gehen in die Rechnung ein.
Frühere Spektralübersichten umfassten die ganze Epoche. Die Kontrolle ist
bereits exploriert. Zeitliche Trennung gewährleistet keine Unabhängigkeit.

Für die gemeinsame Matrix und dann getrennt für jede Variante und Länge
gilt [der Projektschätzer](../src/ringdown_sr/covariance_estimation.py)
mit dem vollständigen feinen Raster des Vorlaufs, Nullmittelwertannahme,
Konditionsgrenze 10⁸, Cholesky und Validierung nach Logdeterminante plus
mittlerem Q. Die Kontrolle entscheidet über kein α. Keine Ersatzmatrix
oder Wiederholung mit anderen Zeiten bei ungültigen Werten.

## Auswertung und Entscheidungsgrenze

- Pro Fensterlänge vergleichen wir die Effektivwerte (RMS) des
  Fenstermittels, der um dieses Mittel zentrierten Schwankung und des
  gesamten Rauschens über alle Kontrollblöcke. Der Abzug des Fenstermittels
  dient nur der Zerlegung. Die gepaarten Einzelwerte bleiben erhalten.
- Aus C der jeweiligen Variante bestimmen wir Q/N sowie für die konstante
  Eins und die beiden Einheitsringdowns des Vorlaufs die Richtung u mit
  I = uᵀ C⁻¹ u, z = uᵀ C⁻¹ x′ / √I und x′ als transformiertem Rauschen.
  Wir berichten Mittel von z und z² und den empirischen RMS von z/√I.
  Letzterer ist der Fehler eines linearen Amplitudenschätzers bei vorgegebener
  Form. Die Formen dienen nur der nachgelagerten Kalibrierungsdiagnose.
  Die zusätzliche modellierte Information (I₂₀₅ − I₁₀₃)/I₂₀₅ verwendet
  für I₁₀₃ den führenden Hauptblock derselben C₂₀₅.
- Eine Variante rechtfertigt weitere Prüfung gegen langsame Bewegung nur,
  wenn für **beide** Längen Gesamt-RMS und RMS der Fenstermittel sinken
  und die zentrierte Schwankung nicht wächst. Für reinen Mittelabzug gilt
  deren Gleichheit algebraisch. Als zusätzliche Warnschwellen gelten die
  bisherigen Mittelwertbereiche für Q/N (0,75–1,25), z² (0,60–1,40)
  und |Mittel von z| (≤ 0,30), hier zusätzlich für die konstante Richtung.
  Diese Schwellen sind technische Orientierung. Eine verletzte Schwelle
  oder ein Widerspruch zwischen den Diagnosen erfordert eine Einordnung
  vor weiteren Suchen. Es gibt keine automatische Methodenauswahl, keine
  Feinabstimmung am Kontrollblock und keine Freigabe der Fallstudie.
  Insbesondere belegt eine kleinere Rohvarianz keine bessere freie Formel.

## Hochpass und Literatur

Ein Hochpass wäre eine Alternative gegen Restbewegung. Ein rein invertierbarer
Filter F im Suchfenster lässt bei exakt mittransformierter Kovarianz den
quadratischen Verlust unverändert, denn
(Fr)ᵀ(FCFᵀ)⁻¹Fr = rᵀC⁻¹r. Andere Randdaten, Regularisierung und
Informationsverlust können das ändern. Ein vorwärts und rückwärts laufender
Filter kann spätere Signalanteile vor den Beginn tragen. Ein kausaler Filter
braucht einen definierten Vorlauf und seine Einschwingantwort auch für
jeden Modellkandidaten. Eine Filterung kurzer, separat aufgefüllter 25- und
50-ms-Fenster gefährdet das gemeinsame Präfix. Deshalb hier kein Hochpass,
keine Suche nach einer Grenzfrequenz und keine Änderung der Abtastrate.

- Siegel, Isi und Farr (2025), [Analyzing black-hole ringdowns II](https://arxiv.org/abs/2410.02704v2),
  Abschnitt III, Gleichung (15), zeigen die zusätzlichen Terme der
  Log-Likelihood bei verschiedener Konditionierung von Modell und Daten.
  Für die Daten gilt C′ = B_d C B_dᵀ. Unsere Vorwerte erweitern den
  Beobachtungsvektor um reale Messungen. In diesem erweiterten Raum
  verwenden Daten und Modell denselben Operator T.
  Die Identität für die Signalantwort garantiert weder die Erhaltung der
  gesamten Information aus (p, x) noch eine bestimmte SR-Güte.
- In Abschnitt IV, Abbildungen 5–6 und Tabelle I, untersuchen die Autoren
  einen Ringdown bei 67,5 Hz und 15,5 ms mit und ohne eine überlagerte
  schmale Linie im Rauschmodell. Die 4096 s zur Spektralschätzung sind
  von den 50, 100 und 200 ms Analysezeit zu trennen. Die Weißung kann das
  Signal zeitlich verlängern. Die kumulierte quadrierte optimale SNR dient
  dort für eine Injektion ohne additive Rauschrealisierung als Heuristik.
  Bei realisiertem Rauschen ist auch der Kreuzterm mit den Daten relevant
  (Abschnitt IV, S. 11). Deshalb berichten wir neben der modellierten
  Information die empirischen Projektionsfehler. Der Zusatzanteil bis
  50 ms prüft weder eine Sättigung bei 50 ms noch die optimale Länge
  für die freie Suche.
- Für diesen [Literaturabgleich](noise_followup_results_manjaro_001.md#einordnung-in-bisherige-arbeit-und-literatur)
  wurden das bereitgestellte Originalmanuskript arXiv:2410.02704v2 vom
  24.02.2025 (SHA-256 `b6b7e43d8d7d9b03825ac63edacd39d6bb060ff3c2c0c24751b3d7c9a29a32d1`)
  und das
  [Originalnotebook zur Publikation](https://github.com/HarrisonS-Phys/ringdown-data-conditioning/blob/fef8f4577ba5cbb3c84b12173fd63ae2cc44ee30/FinalConditioningDampedSinusoids.ipynb)
  in den Abschnitten „GW190521-like signal, different duration“ und
  „Cumulative SNR“ geprüft.
- Der [Zeitbereichscode des ringdown-Projekts](https://github.com/maxisi/ringdown/blob/4dae2c723214155a53bbdb9e8a2718b9857f65a9/ringdown/data.py#L594-L636)
  illustriert Filterung und Randbeschnitt sowie die
  [Weißung per Cholesky](https://github.com/maxisi/ringdown/blob/4dae2c723214155a53bbdb9e8a2718b9857f65a9/ringdown/data.py#L1387-L1409).
  Hier wird die endliche Kovarianz empirisch geschätzt.
- [Cranmers Originalmanuskript zu PySR](https://github.com/MilesCranmer/pysr_paper/blob/b30687433fb32d3b9784fbedb1480d947dc46fc0/src/tex/ms.tex#L361-L370)
  trennt Evolution und lokale Konstantenoptimierung. Die
  [Modellauswahl](https://github.com/MilesCranmer/pysr_paper/blob/b30687433fb32d3b9784fbedb1480d947dc46fc0/src/tex/ms.tex#L730-L755)
  ist ein weiterer Schritt. Keiner dieser Schritte ist Gegenstand der
  Rauschdiagnose. Die konkrete Vorwertregel ist eine eigene Kontrollfrage.

## Nachrechnung

[Programm](../scripts/hanford_preprocessing.py) ·
[Referenzfälle](../tests/test_hanford_preprocessing.py) ·
[Stand der Ausführung](results_index.md#hanford-o3b-vorverarbeitung-001)

Im sauberen Checkout mit gebundener Python-Umgebung ausführen. Für einen
rein analytischen Test ohne H1-Daten die Zeile mit `--archive` weglassen.
Jeder Aufruf benötigt ein neues Zielverzeichnis.

```bash
set -euo pipefail
export OPENBLAS_CORETYPE=Haswell OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
ziel="$(mktemp -d)/diagnose"
uv run --locked --python 3.12.14 python scripts/hanford_preprocessing.py \
    --archive "$HOME/Downloads/hanford-messdaten-20261212-075225Z.zip" \
    --output "$ziel"
(cd "$ziel" && sha256sum --check SHA256SUMS)
printf 'Ausgabe in %s\n' "$ziel"
```

`tones.csv` enthält den RMS-Faktor für einen durchgehenden Sinus. Die
Leistungen vor und nach Abzug werden jeweils über eine gleichverteilte
Phase gemittelt. Bei 10 Hz ergibt sich für 25 bzw. 50 ms das 1,1952-
bzw. 1,5811-Fache der Ausgangsamplitude im RMS-Maß. Der Mittelabzug
kann also im selben Frequenzband auch verstärken. Das sagt noch nichts
über die Verteilung der Frequenzen im gemessenen Rauschen aus.

`diagnostic.pdf` zeigt alle Plotdaten aus `tones.csv` und bei H1 auch
`controls.csv`. Dort ist `start_sample` der nullbasierte Index des ersten
Analysewerts relativ zu GPS 1260703366. `summary.json` enthält Kennzahlen
und alle Rasterentscheidungen, `matrices.npz` die sieben verwendeten
Kovarianzen sowie B. `run.json` dokumentiert Herkunft und Kosten ab
Programmaufruf nach Importen bis einschließlich Grafik und Herkunftsabfrage.

## Unabhängige numerische Gegenrechnung

Der [separate Prüfer](../scripts/verify_hanford_preprocessing.py) verwendet
denselben an die SHA-256 gebundenen Archivleser. Er bildet die Zeitblöcke
über explizite Indizes, bewertet das Raster per Singulärwertzerlegung und
berechnet die Vorhersage durch ein um den Regularisierungsterm erweitertes
Ausgleichsproblem. Er prüft die sieben α-Entscheidungen, die gespeicherten
Matrizen, alle 768 Kontrollzeilen sowie die Kennzahlen über direkte lineare
Gleichungen. Für die zusätzliche Information löst er das kürzere System
eigens. Die Validierung wird beim linearen Verfahren zweimal verwendet,
für die gemeinsame Matrix und danach für die Restkovarianz. Alle berichteten
Kontrollwerte stammen aus der davon getrennten Entwicklungsrolle.

```bash
uv run --locked --python 3.12.14 python scripts/verify_hanford_preprocessing.py \
    --archive "$HOME/Downloads/hanford-messdaten-20261212-075225Z.zip" \
    --result "$ziel"
```

Raster, Auswahl und Zeitindizes müssen exakt stimmen. Als numerische
Diagnosegrenze gilt vorab 64 · ε₆₄ · 10⁸ ≈ 1,42 × 10⁻⁶ für die skalierten
Abweichungen. Die Konditionsgrenze motiviert den Faktor 10⁸, der Faktor
64 ist eine Reserve für mehrere Rechenschritte. Das ist keine garantierte
Fehlerschranke und ändert keinen Such- oder Replayprüfer. Bei bereits
verworfenen Matrizen gilt für den Vergleich der Konditionszahl deren eigener
höherer Wert als Faktor. Bezugsgröße ist der größere Wert aus eins und dem
Betrag des Referenzwerts, für Kovarianzen das betragsgrößte Matrixelement,
für Information und Amplituden-RMS der Referenzwert selbst. Die Ausgabe
enthält auch die maximalen absoluten Abweichungen. Die gespeicherten
Kovarianzen müssen zusätzlich exakt symmetrisch, positiv definit und
unter der Konditionsgrenze (einschließlich 10⁸) sein. Für jede Richtung v
prüft der größte Betrag der verallgemeinerten Eigenwerte von
(C_gespeichert − C_Referenz, C_Referenz) die Schranke für
|vᵀ(C_gespeichert − C_Referenz)v| / (vᵀ C_Referenz v).
Damit fallen auch große relative Änderungen in Richtungen mit sehr kleiner
Varianz auf.
