# Fortsetzungsstand: Ringdown-Kontrollpfade

## Manuskriptabgleich vom 21.12.2026

[Phase 7](ringdown_recovery_roadmap.md). Auf `codex/thesis-export`
entsteht der [lesende Export](thesis_export.md) auf Basis von
`338d8be699f8eac988bacd89d9a3810cc572c36b`. Die erste
Integrationsprüfung mit allen vier Transfers bestätigt die Bilanz und
die 2.400 synthetischen Blockkontraste. Beim Weißrauschvergleich in
Tabelle 14 passen die Zellen zu versetzten Methoden. Der weitere
Abgleich benötigt ergänzende Pilotbelege, Sichtprüfung und die endgültige
Manuskriptfassung. Keine neuen Suchen oder Änderungen der Versuchspläne.
Der PR dokumentiert den geprüften Code- und CI-Stand.

## Gesamtauswertung vom 17.12.2026

[Phase 7](ringdown_recovery_roadmap.md). Die [Hanford-Fallstudie](hanford_case_results_manjaro_001.md)
auf `166d944141b63e84acaf58e69b8a074c5c0cb2c9` und die lesende Prüfung
auf Manjaro sind abgeschlossen. PR 127 mit Kopfstand
`85ba31486ecbd1eefc68e0f52820dbb63f7cc5c5` wurde nach der
[vollständigen CI](https://github.com/craexxn/ringdown-sr/actions/runs/49984788630)
als `65a653142a7c9776beec6d9ffcf1833c4af33251` übernommen.

Auf dieser Basis verbindet `codex/study-synthesis` die vier Serien in der
[Gesamtauswertung](study_synthesis.md). Die lesende Gegenrechnung aus
den vier Auswertungstransfers bestätigt die Übernahmen, Paketkosten und
gepaarten Differenzen der Hauptserie. Keine Änderungen an Code, Protokollen
oder Originalausgaben. Es bleiben die Darstellung in der Arbeit und der
[Nachweis der Archivkopien](results_index.md).

## Hanford-Fallstudie vom 15.12.2026

[Phase 7](ringdown_recovery_roadmap.md). Auf `codex/hanford-case-protocol`
bindet `d1755aa82bfa586d7a00f6419ddcf93e6a367413` den
[Versuchsplan](hanford_case_study_001.md) und die 56 Pakete vor jeder
wissenschaftlichen Suche. Die [Vorprüfung](hanford_case_preflight_001.md)
reproduzierte auf diesem Commit die Entwicklungseingaben und bestätigte
die acht Amplitudenschätzungen mit einer Gegenrechnung.
[Archiv und Kosten](results_index.md#hanford-o3b-fallstudie-vorprüfung-001)
Der Plan wurde nach der vollständigen
[CI](https://github.com/craexxn/ringdown-sr/actions/runs/49514664179)
als `f1ccddf4a1839df52c617fe2879395b6fd45e3e6` übernommen.

Auf `codex/hanford-case-runner` implementiert
`496ae26a50213f51f9b68fedba7de6f06823a861` den H1-Prüfweg, die
Registrierung, die Paketfolge und die Auswertung. Der
[Manjaro-Starter](hanford_case_manjaro.md), die lesende Anzeige und die
Gegenrechnung folgten auf `e720339d1738ac034dbe3d1cf755915f2d138f04`.
Der [technische Probelauf in der Cloud](results_index.md#hanford-o3b-fallstudie-technik-cloud-001)
bestätigte alle acht Worker. Nach Korrektur der zusätzlichen
Kostenprüfung und der Normierung an den Rändern und späten Zeiten
wurden die gespeicherten Ausgaben auf
`5cff0c289aa23fe57f57a5356d5916c26630f7f2` nachgerechnet.
Zum damaligen Stand vor der technischen Abnahme auf dem Laptop
standen alle 224 wissenschaftlichen Starts noch aus.

## Fenstervergleich auf Manjaro vom 13. bis 15.12.2026

[Phase 7](ringdown_recovery_roadmap.md). Der Lauf auf
`9b5719a23642ecd851a5495a32048cbc6e7fda9f` und die getrennte
lesende Prüfung auf Manjaro sind abgeschlossen. Auf
`codex/window-manjaro-results` reproduziert der Prüfer
`d0260e206a552963c40f618f61685c9e89c75b81` aus den Transfers
die Bewertung aller 80 Blöcke einschließlich der Ausfälle.
Der [Befund](window_comparison_results_manjaro_001.md) trennt
die 77 gepaarten Fehlerdifferenzen von den nachträglichen
Formel- und Definitionsbereichsprüfungen. Die
[Originale und Prüfbelege](results_index.md#synthetischer-fenstervergleich-manjaro-001)
bleiben separat. PR #124 wurde nach der vollständigen
[CI](https://github.com/craexxn/ringdown-sr/actions/runs/49472260510) als
`1c78d55f3afe797fc5e36741ff9882ee83951f87` übernommen.

## Synthetische Fensterpaarung vom 12.12.2026

[Phase 7](ringdown_recovery_roadmap.md). Auf `codex/synthetic-window-pairing`
bestätigt die [Vorprüfung](window_pairing_001.md) mit
`875c83fb060443a6dec65e400f3c83f2d28572cd` die reproduzierten Eingaben
aus 002 und der Ergänzung sowie das gemeinsame Präfix aller 80 Fälle.
Die Gegenrechnung bestätigt alle 236 verfügbaren Residuenvektoren der
drei geprüften Methoden. [Nachweise](results_index.md#synthetische-fensterpaarung-001)
und [Versuchsplan zum Vergleich](synthetic_window_comparison.md) trennen die
abgeschlossene Prüfung vom ausstehenden Manjaro-Versuch. Festgelegt
sind K, 320 neue Starts und das zweigeteilte Prüfraster. Auf
`codex/window-comparison-runner` bindet die [Manjaro-Steuerung](window_comparison_manjaro.md)
den Vergleich an den Planstand `ab96ea54bacf808618c22e584dec73319b1d4ffc`.
Die [technischen Prüfungen](results_index.md#synthetischer-fenstervergleich-technik)
bleiben von der lokalen Abnahme getrennt. Vor den wissenschaftlichen
Suchen sind die vollständige CI, der Merge sowie auf Manjaro der technische
Vorlauf und die Nachrechnung der alten Rohbelege erforderlich.

## Hanford-Vorverarbeitung vom 12.12.2026

[Phase 7](ringdown_recovery_roadmap.md). Die [synthetische Hauptserie](main_study_results_manjaro_002.md)
und [ihre Ergänzung](main_study_matrix_results_manjaro_001.md) sind abgeschlossen.
Die [Hanford-Entwicklung](hanford_e64_budget_001_befund.md) führte bis zum
vollen E64-Budget an einem Zeitpunkt. Auf `codex/hanford-preprocessing`
ist die [Rauschdiagnose](hanford_preprocessing_001.md) seit
`94aeec545e1ac87caaf9351291d07af9ea15bcaf` festgelegt. Die
[Auswertung](hanford_preprocessing_001_befund.md) auf
`279de880f110fda960ec7d870a53cbad30a9b91c` und die getrennte
Gegenrechnung bestätigen die Warnungen zur Kalibrierung der linearen
Vorhersage. Der [abschließende Test](hanford_preprocessing_002_befund.md)
auf `codex/hanford-blocked-prediction` verwendete acht ausgelassene
Trainingsblöcke. Der saubere Ausführungsstand
`04d9e4057e9aef86a2f03298aa3850a3341e63ec` reproduzierte die lineare
Referenz aus 001 exakt. Vier Warnungen bleiben. Die Vorhersage wird
nicht als Standard empfohlen. Als Nächstes steht die Planung des
gepaarten synthetischen Fenstervergleichs samt Prüfung der vorhandenen
25-ms-Eingaben und -Ausgaben an. Keine wissenschaftliche Serie freigegeben.
[Prüf- und Ausführungsstand](results_index.md#hanford-o3b-vorverarbeitung-002)

## Fortsetzung des geprüften Fallbestands vom 30.11.2026

Leitfadenphase 7. [Manjaro 002](results_index.md#hauptserie-manjaro-002)
erreichte 24 auf dem Zielrechner nachgerechnete Fallberichte. Für die
[Fortsetzung](main_study.md#fortsetzung-von-lauf-002) wird die
Steuerung vom wissenschaftlichen Checkout des ursprünglichen Laufs getrennt.
Ein wissenschaftlicher Abschluss beider Signalabschnitte steht aus.

## Hauptserie nach dem Abbruch vom 25.11.2026

Leitfadenphase 7. Das Teilarchiv von Manjaro 001 ist lokal mit dem Quellbestand
abgeglichen. Umfang und Grenzen der Nachprüfung stehen im
[Ergebnisindex](results_index.md#hauptserie-manjaro-001). Die
[Ergänzung für v2](main_study_reference_width_v2.md) bindet die Behandlung
eines reinen Breitenfehlers vor einer neuen vollständigen Ausführung.

## Hauptserie nach vollständiger CI am 23.11.2026

23.11.2026, Leitfadenphase 7. Der [Pilotabschluss](pilot_closeout.md) und
Hauptentwurf sind nach geprüftem KI-Review und erfolgreicher
[Dokumentations-CI 45209502428](https://github.com/craexxn/ringdown-sr/actions/runs/45209502428)
mit [PR106](https://github.com/craexxn/ringdown-sr/pull/106) als
`a0ddad1ad7751ed858a40534a8a2fd41b73be523` übernommen. Der Mergetree
entspricht dem geprüften Stand. Die folgende Hauptumsetzung liegt im
Branch `codex/main-study` auf dieser Basis.

Der [verbindliche Hauptplan](main_study_plan.md) und
[die vollständige Seedtabelle](../data/main_study_seeds.json) sind in
`126b39e311eceeb12102cf09e6da57deb735025b` vor wissenschaftlichen
Beobachtungen gebunden. 480 wissenschaftliche und sechs technische Seeds
sind aus 486 Ziehungen ohne Verwerfung erzeugt; die Tabelle enthält den
vollständigen historischen Ausschluss aus 471 UTF-8-Blobs der Basis.
Die Seedziehung erzeugt keine Signalbeobachtungen oder Hintergrundreihen.

Festgelegt sind zwei Signale, 80 unabhängige Blöcke, vier Arme und insgesamt
1280 wissenschaftliche Worker. Die technische Anbindung ergänzt N103,
zwei getrennte Signalabschnitte, relativen L2-Fehler auf dem gebundenen
Prüfraster sowie getrennte Struktur-/Domainbefunde. Hauptdomain exakt
`[0,1/40] s`, zusätzliche Stützbereichsdiagnose `[0,102/4096] s`;
historische N128-Pläne bleiben unverändert. Das Suchprofil bleibt
R4×1000, lokal 300/5, mit separat gemessenen tatsächlichen Kosten.

[Bedienung und Startfolge](main_study.md) führen den begrenzten technischen
Vorlauf mit acht N103-Zehnerworkern, die Bindung aller 80 Hauptfälle, die
640 Worker je Signalabschnitt, lesende Verifikation, vollständige Darstellung
und drei gebundene Originalarchive. Eingaben, Quellen, Vorläufe und Serien
müssen denselben sauberen Ausführungsstand binden. Die neue Anbindung ist
in [PR107](https://github.com/craexxn/ringdown-sr/pull/107) implementiert.
Am unveränderten Ausführungscommit
`7fa2a45f55d3084dee16baf6952ed7053605f953` bestehen **4.955 Python-Tests**
in 1.016,39 s, Ruff/Format, Dokumentationsprüfung und Seedreproduktion.
Der getrennte Cloud-Vorlauf 002 besteht mit **acht N103-Zehnerworkern**,
separatem Replay und geprüften Originalplots; alle 261 Originaldateien
bleiben unverändert. Der gesamte Vorlauf misst 669,334 s Wandzeit;
Kosten, erhaltener Umgebungsabbruch 001 und Aussagegrenzen stehen in der
[Entwicklungsabnahme](main_study.md#technische-entwicklungsabnahme),
die Originalbindung im [Ergebnisindex](results_index.md).

Das gezielte KI-basierte Integrationsreview für PR107 auf diesem Head gegen
`a0ddad1ad7751ed858a40534a8a2fd41b73be523` prüft Inputs, technischen Vorlauf,
Runner, Bewertung, Darstellung und wesentliche CLI-/Archivierungsübergänge.
Zwei Befunde sind korrigiert und gegengeprüft: RNG-Zustandskollisionen werden
vor Datenerzeugung geprüft; σ/A und σ/RMS(s) sind an das ursprüngliche
N103-Signal gebunden und in Bewertung/Darstellung sichtbar. Keine offenen
korrekturpflichtigen Befunde. Das KI-Review ersetzt keine wissenschaftliche
Validierung. Die neue native CI-Prüfung erweitert das Inventar auf
35 Fachschritte; die 180-Minuten-Jobfrist bleibt unverändert.

Ein lokaler Cloud-Vorlauf ersetzt keinen Vorlauf am Zielrechner. Der
Manjaro-Vorlauf ist noch unbestätigt; wissenschaftliche Hauptinputs und
Hauptsuchen wurden hier nicht erzeugt. Die
[Ready-CI 45234592530](https://github.com/craexxn/ringdown-sr/actions/runs/45234592530)
ist inzwischen vollständig bestanden: 4.955 Python-Tests in 623,72 s,
alle 35 nativen Fachschritte und das Abschlussgate. Der abschließende
KI-basierte Dokumentationsabgleich auf Head
`e366f50b9cbff0e8d6dd4fc8035e0c09cdc103f7` hat ebenfalls keinen offenen Befund.
Geprüft wurde Mergecommit `e3226e6c26a7ee02325939b32b6ff7ca06fffea0` gegen
die unveränderte Basis `a0ddad1ad7751ed858a40534a8a2fd41b73be523`.
Der tatsächliche Merge `2774b9ebce7276f29af4d7d592264bcf092d033c` hat dieselben
Eltern und denselben Baum; Einzelheiten in der [CI-Dokumentation](ci.md#vollständiger-hauptserienabschluss-pr107).

Die [Startbefehle](main_study.md#geprüfter-ausführungscheckout) verwenden den
geprüften Head `e366f50b9cbff0e8d6dd4fc8035e0c09cdc103f7` in einem neuen
unveränderten Checkout. Der gemeinsame Start führt erst den technischen
Manjaro-Vorlauf und danach beide wissenschaftlichen Abschnitte aus.
Keine routinemäßige Wiederholung der bestandenen vollständigen CI.
Dieser Dokumentationsabgleich entsteht getrennt auf `codex/main-study-start`
ab dem PR107-Merge; er verändert weder Code noch Laufzeitpläne oder Seeds.

## Vorheriger Stand: Pilotabschluss und konkreter Hauptversuchsplan

23.11.2026, Leitfadenphase 7. Die [lesende Schlussprüfung](pilot_closeout.md)
auf unveränderten Quellen `aef40517334da106a6d6582963e720525056fbb0`
klassifiziert alle 468 ausgewählten Originalausgaben der 156 bekannten Pakete.
18 technische Vorprüfungen, ein separater Replay ohne Cache und ein
unabhängiger Evidenz-/Zensusaudit sind abgeschlossen. Der erste Replayabbruch
durch einen Tuple-/JSON-Vergleich bleibt erhalten; vier gezielte Gegenprüfungen
begleiten die getrennte Verifierkorrektur. Kein neuer Fit, keine Suche oder
Neuauswahl. Original/Same-grid/Off-grid haben 0/48/41 nachgewiesene Mitglieder
und 147/102/112 ungeklärte Familienfragen; kein neuer Parameterbeweis.
Vollständiger Befund, Domainfälle und Kosten stehen im Abschlussbericht,
Originalformeln/Plots/Punktdaten und Archive im [Ergebnisindex](results_index.md).

Die Pilotentwicklung ist beendet. Das [Hauptversuchsprotokoll](main_study_protocol.md)
hält die beschlossene Verwendung von R4×1000, lokal 300/5, mit zusätzlicher
Kostenmessung fest. Vorgeschlagen sind zwei Exposé-Signale, O/K/E64/E4096,
80 unabhängige Blöcke, 320 Paketausgaben und 1280 Worker, relativer L2-Fehler
sowie getrennte Struktur-/Domainbefunde. Das Dokument ist ein konkreter
Planungsentwurf, keine Laufzeiteingabe oder bereits ausgeführte Hauptserie.
Nächster Schritt: endgültige Protokoll-/Seedbindung, neue N103-Serienanbindung
und acht kleine technische Integrationsworker vor dem Hauptlauf.
Keine weitere offene Pilotoptimierung. Unabhängige Archiv-Zweitkopien bleiben
unbestätigt. Der Dokumentationsbranch `codex/pilot-closeout` baut auf
`aef4051` nach PR105 auf; endgültiger Head, gezieltes KI-Review und
Dokumentationsprüfungen werden im zugehörigen PR geführt.

## Vorheriger Stand: White-Skalierung und gezielte Auswahlprüfung abgeschlossen

23.11.2026, Leitfadenphase 7. Die Umsetzung entstand im Branch
`codex/white-loss-scaling-pilot`, ausgehend von PR103-Head
`9d63fff65c833b2e2de9ee66c4fcd720177bc6d7`.
PR103 ist nach erfolgreicher Dokumentations-CI `45035553844` in
`3ee6e22e9a78e867dae1923152c8df69d73791aa` übernommen. PR104 ist nach
vollständiger Ready-CI `45176973402` als
`a4bafe8551dc3e62a6c149cc32323a2410c4e124` in `main` übernommen.
Der [Plan](white_loss_scaling_plan.md) ist vor Beobachtungen in
`222b4bc2263e6200bf29b2424c2a5e6bd318bdd2` gebunden. Getrennte O/S/K-Pfade,
72 feste lokale Diagnosen, 18 freie Kurzsuchen und drei vorbestimmte
Wiederholungen sind implementiert. Nach vollständiger technischer Vorprüfung
ist `white-scaling-cloud-001` auf dem unveränderten Commit
`d72202e341a51df0d19a4f86c67dbb1eb900c7b2` nach 72 festen Optimierungen
und erster nativer Suche an einer signierten Baselineprüfung abgebrochen.
Der getrennte Lauf 002 auf `5ae263a5cddd65417aa5d5466646218168d074e7`
ist nach gezielter Korrektur vollständig lesend bestätigt: 72 feste Optimierungen,
21 erfolgreiche freie Suchen einschließlich drei exakter Wiederholungen.
Die feste Stufe erreicht praktisch gleiche Endkurven; die freien Fronten
unterscheiden sich in sämtlichen sechs Paaren beider Kontraste. Nur zwei
unabhängige Rauschfenster, keine universelle Methodenrangfolge.
Unabhängiger Kosten-/Bestandsaudit und geschützter Export bestätigen
1132 unveränderte Quelldateien und 93 Originalausgaben. Nachgebesserte
Abschlussprüfungen lassen den wissenschaftlichen Ausführungsstand unverändert.
Prüf-, Review- und Ergebnisstand im [Laufdokument](white_loss_scaling.md).
Die [einzelne Auswahlintervention](offgrid_selection_plan.md) ist in
`6f41817cd0102d7a204a4e28cb5b3a77fc74271f` vor ihrer Ausführung festgelegt;
auf `9f13a6714bb902101a55feea75053a64c85cb4ef` sind alle 156 Pakete und
468 Ausgaben vollständig nachgerechnet, ohne neue Fits/Suchen. 8344 Kandidaten,
16688 Scores und sämtliche Plotpunkte geprüft; keine Ausfälle oder Enthaltungen.
Der primäre Off-grid-minus-Same-grid-Vergleich ist gemischt: fünf Gruppenmittel
kleiner, sieben größer; AR(1)/O wird fast vollständig von `ar1-08` getragen.
Sekundär sinken die Off-grid-Mittel gegenüber der Originalauswahl in allen
zwölf Gruppen; zusätzliche Beobachtungen und bei gewichteten Armen die neue
Auswahlmetrik verhindern eine alleinige Zuschreibung ans Raster.
Report, Originalformeln und Grenzen im [Befund](white_loss_scaling.md).
Keine allgemeine Verlustumstellung, kein Komplexitätsschnitt und keine Änderung
historischer Protokolle. Die damals vorgeschlagene lesende Struktur-/
Domainbewertung ist inzwischen im oben verlinkten Pilotabschluss ausgeführt;
der konkrete Hauptentwurf führt keine zusätzlichen Signalbeobachtungen als
Selektionsinformation ein.
Im ersten Ready-Lauf `45155705726` auf `fd5e7d0` bestehen 4.791 Python-Tests
und 30/34 native Fachschritte. Der native Job wird nach 120 min 15 s
abgebrochen; das Abschlussgate verweigert korrekt die Freigabe.
Die [CI-Dokumentation](ci.md#aktuelle-jobfrist-nach-pr104-abbruch) begründet
180 statt 120 Minuten ausschließlich für den seriellen nativen Job.
Keine fachliche Prüfung oder wissenschaftliche Frist wird geändert;
der neue Workflowstand `3b2c5691c069d4ba3a9386d3ee2167c2bf9eecea` besteht
den vollständigen [Ready-Lauf 45176973402](https://github.com/craexxn/ringdown-sr/actions/runs/45176973402):
4.791 Python-Tests, alle 34 nativen Fachschritte und das Abschlussgate.
Geprüfter Mergecommit, Baumgleichheit bei der Übernahme und technische
Jobzeiten sind in der verlinkten CI-Dokumentation belegt. Die wissenschaftlichen
Ausführungscommits und Ergebnisse bleiben unverändert.

## Ausgangsbefund: Auswertung und Nachprüfung der Manjaro-Folgestudie

Stand 22.11.2026, [Leitfadenphase 7](ringdown_recovery_roadmap.md).
Die [Ergebnisauswertung](noise_followup_results_manjaro_001.md) bindet das
übermittelte Übersichtspaket an SHA-256
`911bf9249783848b9ff9c0543c7419fd52e089f8c48190849a5f9eaef086a3f6`.
Ausführungscommit laut Quellenbindungen ist
`8a1a4a1437f4b01daf1f070b56add248074c5907`; PR #102 ist nach voller
[Ready-CI](https://github.com/craexxn/ringdown-sr/actions/runs/44554906705)
als `0f5a29f78c06a4fcdc3dabd5ae7ced6143dff6c8` übernommen.
Aktueller Dokumentationsbranch `codex/noise-followup-results-manjaro-001`
baut auf diesem Merge auf; endgültiger Dokumentationshead und CI stehen im PR.

624 wissenschaftliche Einzelworker und sechs technische Worker sind erfolgreich
abgeschlossen, ohne Fehler oder Timeout; 156 eindeutige Paketausgaben erfolgreich,
52 in B wiederverwendete O/K-Kontrollen stimmen exakt mit A überein.
Sechs Publikationsmanifeste, Quellenhashes und die Bytegleichheit der gelieferten
Serien-/Verifikationsdateien sind geprüft. Die unabhängige Zahlenrechnung
bestätigt 288 Zusammenfassungsfelder und alle 20 Kontraste. Die ausgewählten
Bäume werden auf fingerprintgleichen Zeit-/Wahrheitsachsen neu dargestellt;
alle 936 RMS-/Maximalwerte und 318.396 Plotpunktzeilen sind nachvollziehbar.
Nachgereichte Ergebnisarchive und kompakte Shared-Prüfkopie sind vollständig
transport- und inventargeprüft. Alle 39 ausgelassenen NPY sind bitgenau mit
Originalhashes und Generatorrecords rekonstruiert; 22.152 Originalnutzdateien
plus drei Archivbelege stimmen. Technischer Vorlauf, Eingaberegeneration,
48 Schätzungen und drei Originalplotexporte bestehen die offiziellen Verifier.
Beide offiziellen Serienreplays sind bestanden; die frischen Exporte sind
bytegleich. Keine neuen Fits oder Suchen.

Primär AR(1): E4096s−E64s +0,22428 Prozentpunkte, marginales approximatives
95%-t-Intervall [−0,04855; +0,49710]; Jitter-K−Uniform-K −2,93505 pp,
Intervall [−7,18011; +1,31002]. Zwei Uniform-K-Ausgaben tragen fast den
gesamten mittleren Rasterkontrast. Schmale Spitzen bestehen weiterhin;
die weißen Kontrollen begründen keine pauschale Jitterüberlegenheit.
Die 48 Schätzermatrizen sind bytegleich zur Cloud-Diagnose 002, also eine
Wiederholung derselben Entwicklungsfälle. Serienaufrufe A/B zusammen:
192.710,002 s = 53 h 31 min 50 s; verschachtelte Kosten nicht addieren.
Die nun bekannten technischen/Schätzer-Gesamtkosten betragen 303,735/80,015 s;
Summe aller getrennt gemessenen Aufrufe 54 h 5 min 38 s, keine vollständige
Skriptzeit. Die ursprünglichen komprimierten Shared-Bytes wurden nicht
übertragen; deren Hash ist von der eigenen rekonstruierten Inhaltsprüfung
zu unterscheiden. Archiv-Zweitkopie weiterhin unbestätigt.

Zusätzliche Diagnose an allen tatsächlichen Studieneingaben: AR(1)-Matrixfehler
15,85096 → 2,03282 %, besser in 20/20 Fällen, Formel nur in 8/20.
333 Kandidaten aus 24 Workern in sechs gezielten Problemfällen zeigen bereits
vorhandene Alternativen mit kleineren RMS- und Spitzenfehlern auf beiden
Zusatzrastern. Auswahl nach Trainingsverlust korrekt; die nachträgliche
Wahrheitsdiagnose ist keine validierte Auswahlregel. ar1-12 besitzt auch eine
gute Alternative mit derselben Komplexität 20 in einem anderen Paketworker.

Nächster vorgeschlagener Schritt nach dem lesenden Abschluss: kleine
White-Skalierungskontrolle vor einer einzelnen begründeten Methodenintervention.
Dies sind Vorschläge,
kein neuer Versuchsplan oder Laufauftrag. [Archivstand](results_index.md)
und unabhängige Zweitkopie bleiben separat offen.

## Historisch: Folgestudie zu Hintergrunddauer und Messraster implementiert

Stand 19.11.2026, [Leitfadenphase 7](ringdown_recovery_roadmap.md).
Der vor neuen Studienbeobachtungen gebundene
[Versuchsplan](noise_followup_plan.md) ist auf Branch
`codex/noise-duration-sampling-study` in
[PR #102](https://github.com/craexxn/ringdown-sr/pull/102) umgesetzt.
Basis ist der PR101-Stand `7f52cfb2fe94ad13cda1ff28e11daa261e57bd21`;
Vorabplancommit `a37bf90fe439619fd263d6c06d868c6ff4ea00e8`.
Die erste vollständige Implementierung und lokale Entwicklungsabnahme binden
`34ef0094d7ae52cbf56f6b012a76451325348444`; die anschließende Ergänzung an
`04d9a760fc1e3eb8808fdb0763032b526fc9c568` betrifft Ressourcenangaben und einen
von der Zeitauflösung abhängigen Test. Die erneute eigene Diagnose 002
reproduziert dieselben 48 Schätzungen mit bytegleichen Eingaben und Matrizen.
Ein wissenschaftlicher Suchlauf oder zugehöriges Ergebnisarchiv liegt noch nicht vor.

26 frische Fälle umfassen 20 AR(1)- und sechs getrennt ausgewertete weiße
Kontrollen. Block A vergleicht auf dem Uniformraster O, K sowie Schätzung
aus 64/4096 s kontinuierlichem Hintergrund: 104 Viererpakete, 416 Worker.
Block B ergänzt ungleichmäßige O/K-Akquisition mit 52 neuen Viererpaketen,
208 Workern. Seine 52 Uniform-O/K-Kontrollreferenzen stammen aus A; keine
erneute Suche, unabhängige Stichprobe oder doppelte Anrechnung neuer Kosten.
Zusammen sind 156 neue Pakete und 624 wissenschaftliche Worker vorgesehen.
R mit 4 × 1.000 bei lokal 300/5 und die ursprüngliche `accuracy`-Auswahl
bleiben unverändert. Eine bessere Kovarianzschätzung beseitigt keine
mathematische Mehrdeutigkeit identischer gleichmäßiger Samplewerte.

Implementiert sind getrennte sechs N128-Zehnerworker als technischer Vorlauf,
eine vorgeschaltete Kovarianz-/PSD-/ACF-Diagnose ohne SR mit eigenen
Entwicklungsfällen, vorab gebundene Eingaben beider Raster, Serienlauf und
lesende Verifikation. Vollständige unveränderte Originalformeln, PNG/SVG,
Punkt-CSV, gepaarte Kontraste und marginale Intervalle werden einschließlich
Ausfällen und Kontrollreferenzen separat quellengebunden ausgegeben.
Die gemeinsamen Start-, Test-, Archivierungs- und Fortschrittsbefehle stehen
im [Laufweg](noise_followup.md); die Diagnose wählt keinen neuen SR-Schätzer.

Die [Entwicklungsabnahme](noise_followup_development_001.md) belegt sechs
erfolgreiche native N128-Zehnerworker, getrennten Replay und vollständige
technische Plots. Die separate Rauschdiagnose berechnet und reproduziert
48/48 Schätzungen ohne SR. Unter korreliertem Rauschen sinkt der Matrixfehler
mit dem langen Hintergrund; die weißen Kontrollen zeigen keinen allgemeinen
Vorteil. Das ändert weder den festen Schätzer noch die Formelauswahl.
Gezielte Methoden-/Implementierungsreviews sind abgeschlossen; 4.600
Pythonfälle bestehen in der Draft-CI; nach der Berichtergänzung bestehen
alle 229 eigenen Folgestudientests. Die vollständige Ready-CI und der
endgültige Freigabestand werden im PR geführt. Danach folgt der feste lokale
Ausführungscheckout gemäß Laufanleitung. Noch keine neue wissenschaftliche
Suchserie ausgeführt und kein wissenschaftlicher Erfolg behauptet.
Der 23.11. morgens bleibt ein weiches Planungsziel, keine Abbruchregel.

## Historisch: Aliasdiagnose und getrennte Anschlussfragen

Stand 19.11.2026, [Leitfadenphase 7](ringdown_recovery_roadmap.md).
Die [lesende Aliasdiagnose](noise_background_alias_diagnostic_001.md)
inventarisiert alle 260 zuvor gewählten Originalbäume mit 342
trigonometrischen Knoten. 229 Phasen sind exakt affin zertifiziert,
113 bleiben ausdrücklich ungeklärt. Die drei vorab festgelegten
Beispiele zeigen nahezu identische Trainingswerte bei stark verschiedenen
Zusatzrasterwerten. Die konstruierten Repräsentanten sind ausschließlich
Diagnoseartefakte und ersetzen keine historische Formel oder Auswahl.

Arbeitsbranch `codex/noise-background-alias-analysis`, Basis
`bb14b5a29163c330f4ba38237ce55419b9fa944f`, Vorabplancommit
`3033bb957ed535f7039efbb18fb53e6d1abb44ad`,
[PR #101](https://github.com/craexxn/ringdown-sr/pull/101).
Hauptauswertung, drei vollständige PNG-/SVG-Paare, Originalformeln und
6.123 Punktzeilen liegen vor. Die unabhängige Gegenrechnung besteht
87.159 Prüfungen und bestätigt sämtliche 18.166 Originaldateien sowie
1.048 Dateien des vorausgehenden Piloten unverändert. Alle drei PNGs sind
separat visuell geprüft. Das kompakte Nachweispaket mit 36 Nutzdateien und
internem Manifest ist einschließlich Dateihashes und ZIP-CRC geprüft;
Bindungen und gemessene Kosten stehen im Bericht und Ergebnisindex.
Keine Fits, Suchen oder neuen wissenschaftlichen Eingaben ausgeführt.

Es ergeben sich zwei getrennte Anschlussfragen: die Genauigkeit der
Hintergrundschätzung und die Informationsgrenze des gleichmäßigen Rasters.
Der Literaturvergleich von 64 gegen rund 4096 s Rauschdaten ist durch
die bisherigen unabhängigen 128er-Fenster nicht beantwortet. Vor einer
langen Suchserie wird ein günstiger, eigener Dauer-/Schätzervergleich
empfohlen. Ein Vergleich tatsächlich ungleichmäßiger Akquisition ist
eine zweite begründete Option mit neuer kontinuierlicher Rauschannahme.
Der Methodenbericht hält Befunde und Grenzen fest; ein neuer Studienplan,
seine Implementierung und ein wissenschaftlicher Start stehen noch aus.
Die verfügbare Laufzeit bis 23.11. morgens ist ein weiches Planungsziel,
keine wissenschaftliche Abbruchregel. Dauerhafte Archivablage und
unabhängige Zweitkopie bleiben offen.

## Historisch: negativer Entwicklungsbefund der gepoolten best-Auswahl

Stand 19.11.2026, [Leitfadenphase 7](ringdown_recovery_roadmap.md).
Der [Methodenvergleich](noise_background_selector_pilot_001.md) ist ausgeführt
und unabhängig nachgerechnet: alle 6.985 gespeicherten Kandidaten aus
130 Paketen und 520 Workern, ursprüngliche Trainingsverlustwahl gegen die
vor Auswertung festgelegte gepoolte PySR-`best`-Regel. Alle 130 Auswahlpaare
wurden gespeichert, bevor die saubere Wahrheit geladen wurde. Die 260
gewählten Ausgaben und 530.660 Punkte sind vollständig verfügbar. Auswahl,
Quellen, Scores und Originalformeln stimmen unabhängig; 497.380 zusätzliche
Baumvorhersagen sind bitgleich, 33.280 native Trainingswerte bleiben erhalten.
Alle 18.166 Originaldateien bleiben unverändert. Der Auditaufruf benötigt
17,899 s, die unabhängige Gegenprüfung 31,870 s; keine Fits oder Suchen.

In allen zehn Modell-/Armgruppen ist der mittlere unregelmäßige RMSE unter
`best` höher. Beim vorher benannten Fokus AR(1)/E1024 steigt er von
**0,04071315 auf 0,08743199**, Differenz **+0,04671884**. Zwölf der zwanzig
Einzelpaare werden zwar besser, acht schlechter; die neuen großen Fehler
überwiegen im Mittel. Kleine Baumkomplexität begrenzt keine Oszillationsfrequenz.
Der Bericht enthält alle Gruppen, die sechs bekannten auffälligen Ausgaben
und neue Gegenbeispiele einschließlich vollständiger Originalformeln.

Arbeitsbranch `codex/noise-background-selector-pilot`, Basis
`c7964457aa06296cd6e48ab7d1df72f30ab81888` aus
[PR #99](https://github.com/craexxn/ringdown-sr/pull/99).
Der vor Auswertung veröffentlichte Plancommit ist
`2e538ec92142be4fd2f1d2fdf4883b7af7ce200f`; Scope, Auditwerkzeuge,
Prüfbelege und grafische Ausgaben sind separat quellengebunden.
Die bisherigen 26 Fälle bleiben retrospektive Entwicklungsdaten, keine
unabhängige Bestätigung der Auswahlregel. Endliche Rasterwerte ersetzen
keinen kontinuierlichen Familien- oder Domainnachweis.

Die bedingt vorgeschlagene frische 504-Worker-Serie mit dieser Heuristik
wird nach dem negativen Pilotbefund nicht vorbereitet. Keine nachträgliche
Anpassung des Faktors 1,5 oder der Komplexitätsgrenze und keine automatische
Ersatzmethode. Nächster fachlicher Schritt ist die Begründung einer eigenständigen
Intervention gegen die verbliebenen Auswahl-/Identifizierbarkeitsprobleme.
Dauerhafte Archivablage und unabhängige Zweitkopie bleiben offen.

## Historisch: gespeicherte Kandidaten der auffälligen Ausgaben geprüft

Stand 19.11.2026, [Leitfadenphase 7](ringdown_recovery_roadmap.md).
Die beauftragte [lesende Kandidatenprüfung](noise_background_candidates_manjaro_002.md)
ist nach einem vor Auswertung festgehaltenen Umfang durchgeführt: alle
636 gespeicherten Kandidaten aus 48 Workern der sechs bereits besprochenen
auffälligen Fall-Arme und der gewöhnlichen Gewichtung derselben Fälle.
Alle 1.298.076 Punkte sind verfügbar. Eine unabhängige Gegenrechnung mit dem
kanonischen alten Baumauswerter bestätigt 1.216.668 Zusatzrasterwerte bitgenau;
81.408 native Trainingswerte bleiben unverändert. Die ursprüngliche Worker-
und Paketauswahl nach Trainingsverlust und Komplexität ist exakt reproduziert.
Alle 18.166 Originaldateien bleiben vor und nach der Diagnose bytegleich.
Die vollständige Galerie mit 636 Kandidatenplots, Formeln und Punktdaten
ist samt separatem Nachweispaket im [Ergebnisindex](results_index.md) gebunden.
Zwölf Frontübersichten und Kontaktbögen sowie sechs Original-/Zeugenpaare
in voller Auflösung sind zusätzlich visuell geprüft; Grenzen stehen im Bericht.

In **allen sechs auffälligen Ausgaben** enthält bereits der ausgewählte
Worker Alternativen mit kleineren RMSE und Maximalfehlern auf beiden
Zusatzrastern. Die hierfür vorab definierte Diagnosegruppe liefert über
alle vier Worker Beispiele mit 3,55–10,47 % höherem Trainingsverlust.
Das erklärt ihre Nichtauswahl durch die bestehende Regel, beweist aber keine
allgemeine Ursache aller Zwischenpunktfehler. Nachträglich anhand der Wahrheit
ausgewählte Beispiele ersetzen keine wissenschaftlichen Originalausgaben.

Der Dokumentationsbranch `codex/noise-background-candidate-audit` baut auf dem
unveränderten Ergebnis-Head `2d19e7eb43944a50dbc4da129111d87a7478f0cf` aus
[PR #98](https://github.com/craexxn/ringdown-sr/pull/98) auf. Implementierung,
eingefrorene Protokolle und Originalauswahl bleiben erhalten. Auswertung und
Grafiken sind separat quellengebunden; die Originalserie wird nicht wiederholt.
Der Kandidatenbericht führt den vollständigen Umfang, numerische Gegenprüfungen,
Kosten, Originalformeln, Punktdaten und die Grenzen der Diagnose.

Nächster fachlicher Schritt ist eine begründete Planung der Auswahlfrage mit
Informationen, die bei unbekannter Wahrheit verfügbar wären. Die zuvor
diskutierte reine Suchseed-Wiederholung könnte weiterhin Suchvariation messen;
eine Behebung des hier sichtbaren Auswahlproblems ist dadurch nicht begründet.
Keine neue Auswahlregel, Seeds, Frequenzgrenzen oder wissenschaftlichen Läufe
sind beschlossen. Dauerhafte Archivablage und unabhängige Zweitkopie bleiben
laut [Ergebnisindex](results_index.md) offen.

## Historisch: Originalarchivauswertung vor der Kandidatenprüfung

Stand 19.11.2026, [Leitfadenphase 7](ringdown_recovery_roadmap.md).
Der [Ergebnisbericht](noise_background_results_manjaro_002.md) trennt den
erfolgreichen wissenschaftlichen Lauf, die Plotreparatur und ihre Prüfungen.
Alle 19 Transportteile und der vollständige Archivhash sind selbst bestätigt:
`b2a4ace2d9097099822ab524377537dae24d59c7ba59e137de11ae5ba3e4214d`.
Alle **18.166 Originaldateien bleiben nach der gesamten Prüfung bytegleich**;
keine Fits oder Suchen gestartet. Die vollständige Serienverifikation am
ursprünglichen sauberen `bd42634` besteht in **559,396 s** gemessenem Aufruf.
Alle vier Verify-Exportdateien sind bytegleich zur gelieferten Manjaro-Prüfung
`verification-002`; das schließt den vollständigen Serienbericht ein.

Unabhängige Prüfungen bestätigen bereits alle 520 abgeschlossenen Worker,
130 erfolgreiche Pakete ohne Timeout, die gebundenen Seeds/Optionen/Quellen,
alle 130 Originalformeln und 265.330 Plotpunkte. Die 248.690 Zusatzrasterwerte
sind bitgleich aus den Originalbäumen reproduziert; native Trainingswerte
bleiben unverändert. Statistiken, alle acht Kontraste je Modell, Matrixdiagnosen
und bekannte Kosten sind unabhängig nachgerechnet. Alle 130 Plots wurden
auf Kontaktbögen gesichtet; Übersichten und die größte Spitze zusätzlich in
voller Auflösung. Der reparierte Export stammt nachweislich von `7b0417` aus
[PR #97](https://github.com/craexxn/ringdown-sr/pull/97); ursprüngliche
Ausführungs- und Verifikationsquellen bleiben `bd42634`.

Fachlich verbessert mehr Hintergrund die AR(1)-Matrixdiagnosen in allen
20 Blöcken, ohne beobachteten mittleren SR-Vorteil von E1024. Primär E1024−O:
**+0,01697744**, approximatives marginales 95%-Intervall
**[−0,01576760; +0,04972247]**. Die größte gespeicherte Zwischenpunktspitze
beträgt **16,310949 A**. Der Bericht erhält alle Einzelwerte, ungeklärte
Struktur-/Domainbefunde und Kosten; keine nachträgliche Siegerwahl.

Ergebnisbranch `codex/noise-background-results-manjaro-002` baut getrennt auf
dem unveränderten PR97-Head `7b0417db802eb8d97aea407b2a47f715c2a53bba` auf.
Hier werden nur Dokumente ergänzt; Protokolle, Implementierung und Originale
bleiben erhalten. Die volle Ready-CI von PR97 ist weiterhin separat zu prüfen;
kein Mergeauftrag. Nächster abgegrenzter Schritt ist die Abnahme des
Ergebnisnachtrags. Als fachlicher Anschluss wird eine
begrenzte lesende Endfrontdiagnose vorgeschlagen; eine neue wissenschaftliche
Serie benötigt eine eigene vorherige Planung. Dauerhafte Archivablage und
unabhängige Zweitkopie bleiben laut [Ergebnisindex](results_index.md) offen.

## Historisch: gemeldeter Abschluss und Plotreparatur am 19.11.2026

Stand 19.11.2026, [Leitfadenphase 7](ringdown_recovery_roadmap.md):
Für `noise-background-manjaro-002` liegen ein übermittelter Serienabschluss
und die Erfolgsmeldung der vollständigen lesenden Verifikation vor. Der
anschließende Plotexport bricht in der Kovarianzübersicht ab; seine Korrektur
wird in [PR #97](https://github.com/craexxn/ringdown-sr/pull/97)
auf `codex/noise-background-plot-recovery`, Basis
`1bab305f0aad9e050c2cd0b24b2cc7ee808d6189` (PR96), bearbeitet. Dieser
Dokumentationsmerge ersetzt den Ausführungsstand `bd42634` nicht.
Wissenschaftliche Originaldateien von 002 sind noch nicht zur eigenen Prüfung
verfügbar; daraus folgt noch kein selbst bestätigter Ergebnisbefund.

**Übermittelte Abschlussbelege vom 19.11.2026:** `series-call.json` meldet
`status=completed`, `cpu_measurement_complete=true` und den Umfang
`entry_through_publication_and_handler_teardown_excluding_timing_write_and_final_rechecks`.
Gemessener Serienaufruf: **182.531,209976585 s** (50 h 42 min 11,21 s),
CPU user 181.146,017119 s, CPU system 908,661636 s;
`source_report_sha256=659f60e8521ba21d012ce3d2202d556e666c1f1cc8b01cf7452cc7f81dc6fdd3`.
Diese Werte stammen aus der übermittelten Aufrufdatei, nicht aus eigener
Nachrechnung des Originalarchivs.

Die erste Verifikation endete nach 2,970853045 s mit
`Expected an existing technical preflight without symlinks.`; der Pfad zum
technischen Vorlauf war falsch. Dieser Fehlversuch und seine Kosten bleiben
erhalten. Mit dem unveränderten technischen Vorlauf 001 ist die neue
Verifikation nach `verification-002` laut übermittelter CLI-Ausgabe bestanden:
`Background-study read-only verification passed; no fits or searches executed.`
Ihre Laufzeit liegt noch nicht vor. Danach scheitert der Plotexport mit
`TypeError: unhashable type: 'dict'` in `_overview_payloads`: Die gespeicherten
Kontrollscores unter `background_check.estimated.value` und
`background_check.true.value` enthalten jeweils einen Record mit `score` und
weiteren Diagnosen. Der Export übergibt diesen Record statt seines numerischen
Scores an Matplotlib. Das ist ein Darstellungsfehler nach erfolgreicher
Verifikation, kein Anlass für neue wissenschaftliche Suchen.

Die Korrektur liest nun das Zahlenfeld `score`; fehlende Diagnosen bleiben
fehlend. Eine Regression mit real erzeugten AR(1)- und white-Eingaben
reproduziert den ursprünglichen Fehler und prüft die Scores zusätzlich über
eine unabhängige Matrixrechnung. Der separate Reparaturstarter lädt ausschließlich
den korrigierten Plotter, während die vollständige Verifikation weiterhin im
unveränderten Ausführungscheckout erfolgt. Renderer und Starter werden an ihre
eigene Git-Version und Dateihashes gebunden; Änderungen während des Exports
widerrufen dessen Veröffentlichung. Der [Laufweg](noise_background.md#5-nach-abschluss-lesend-verifizieren-grafisch-auswerten-und-archivieren)
schreibt nach `plots-002` und erhält den fehlgeschlagenen Export.

Lokale Prüfung dieser Korrektur am 19.11.2026: **44 Plot-/Reparaturtests
bestanden in 42,54 s**, Ruff und Formatprüfung für 365 Pythondateien sowie
Dokumentationsprüfung für 113 Markdown-Dateien bestanden. Alle sechs
Bash-Blöcke im Laufweg sind syntaktisch geprüft, nicht hier ausgeführt.
Zusätzlicher Kompatibilitätsnachweis auf
`9c0bde8eceb101f4b2c6d1e498ce7f8b519946ec`: Der neue Renderer wird über den
Reparaturstarter mit dem echten unveränderten `bd42634`-Paket geladen; dessen
strenge Verifikation des vorhandenen Manjaro-Vorlaufs besteht in **4,440 s**.
Alle **206 Originaldateien bleiben bytegleich**. Das prüft die getrennte
Codebindung am technischen Original, noch nicht den Export der hier nicht
verfügbaren wissenschaftlichen Dateien von 002.

Gezieltes KI-basiertes Review von PR97 auf diesem Head gegen Basis
`1bab305f0aad9e050c2cd0b24b2cc7ee808d6189`: kein korrekturbedürftiger Befund
im Plotfix, den Quellen-/Widerrufspfaden und den CLI-/Archivbefehlen. Vier
zusätzliche unabhängige Gegenprüfungen bestehen: versteckte Änderungen beider
neuen Quellen, fremder Paketimport und vorab importiertes Paket werden
abgewiesen. Die vollständige Ready-CI ist noch ausstehend; deren aktueller
Nachweis wird in PR97 geführt. Kein neuer wissenschaftlicher Laufstand
und keine eigenständige Mergefreigabe.

**Nächster abgegrenzter Schritt:** Die vollständige technische Prüfung der Korrektur
abschließen, dann den getrennten Plotexport auf 002 anwenden.
Originale, fehlgeschlagene Exporte und Aufrufkosten
von 001 und 002 unverändert bewahren. Anschließend vollständige Archive und
alle 130 geplanten Originalausgaben samt Formeln und Punktdaten lesend prüfen,
erst danach den wissenschaftlichen Befund und eine mögliche Anschlussstudie
ableiten. Gemeinsame Archivablage und unabhängige Zweitkopien bleiben offen;
der [Ergebnisindex](results_index.md) trennt die derzeit verfügbaren Belege.

### Übernommener Laufweg und gesperrter Versuch 001

Das Protokoll ist mit [PR #94](https://github.com/craexxn/ringdown-sr/pull/94)
auf ausdrücklichen Auftrag als `8b8b3569dd78ca2282704d2799d81fe1d73bfb42`
übernommen. Der [neue Laufweg](noise_background.md) wurde auf
`codex/noise-background-study` mit diesem Merge als Basis entwickelt. Unveränderte
Laufzeitbindung des Plans: Commit `0c4b52868d8cc9809f38db02fe066ab540bcfeb3`,
SHA-256 `d3bb289cf4a2ac75a31f88c34721ca72da348c5af6d9d6a3917d4a6cc90f52f7`.

Die Umsetzung trennt Eingabevorbereitung, fünfarmige Serie, lesende
Gesamtverifikation und grafischen Export. Ein neuer technischer N128-Vorlauf
mit fünf Zehnerworkern prüft sämtliche Hintergrundstufen. Die CI-Anbindung
ergänzt diesen Lauf, separate Verifikation und technischen Plotexport;
der nun konsumierte Plan gehört zum vollständigen CI-Scope. Bestehende
Prüfblöcke und eingefrorene wissenschaftliche Budgets bleiben erhalten.

Implementierungs-PR [PR #95](https://github.com/craexxn/ringdown-sr/pull/95)
ist nach lokaler technischer Abnahme, gezielten KI-basierten Reviews und
vollständiger Ready-CI ausdrücklich freigegeben und als
`bd42634b888c2dbaa5a92726b9a1f9851c766a48` übernommen. Seine Eltern sind
`8b8b3569dd78ca2282704d2799d81fe1d73bfb42` und geprüfter Head
`5cb688d1867c4692f28e644fc3ecc241d66180b9`.
Die [Ready-CI 43828824819](https://github.com/craexxn/ringdown-sr/actions/runs/43828824819)
besteht mit allen drei Jobs einschließlich **4.364 Pythonfällen in 464,79 s**.
Tatsächlicher CI-Checkout: `ed99643773ab4dc9c92745b2a803d436ee3bc5d7`;
sein Baum `884c6406a078eef36b8d7e8177a68f596ea028b8` ist identisch mit
Head und übernommenem Merge. Die native Logspanne beträgt 89 min 20 s.

Auch der neue Manjaro-N128-Vorlauf samt Ressourcenbewertung ist unten am
Originalarchiv bestätigt. Die danach übermittelte Ausgabe des
[wissenschaftlichen Startblocks](noise_background.md#3-nach-bestätigtem-ressourcenbefund-die-gesamte-serie-starten)
belegt 26 vorbereitete Eingaben und einen begonnenen, gesperrten
Ausführungsversuch. Der gebundene Ausführungscommit bleibt `bd42634`;
Methoden, numerische Umgebung und Fristen werden nicht geändert.
Der reine Dokumentationsbranch `codex/noise-background-manjaro-preflight`
ersetzt diesen Laufcheckout nicht. Der damalige Abbruch bleibt getrennt vom
oben zugeordneten Abschlussbeleg für Versuch 002 erhalten.

**Übermittelter Ausführungsnachtrag vom 16.11.2026:** Der Elterntrace endet
über Fall, Paket, Mitglied und Fehlerklassifikation mit
`Unclassified worker failure or integrity violation.` Betroffen ist
`ar1-01/estimated_64/member-04`, `phase=failed`, `failed_during=replay`.
Nach Rückkehr von `model.fit` meldet `SearchBudgetClock.record` bei `after_fit`
den Juliafehler `Native wall clock changed relative to the monotonic clock.`
Übermittelter Workerstart: `2026-11-16T13:33:42.551961+00:00`
(14:33:42 CET). `before_fit` 13:33:53.595049 UTC und `after_fit`
13:43:05.889766 UTC ergeben 552,294717 s Kalenderzeit; übermittelte monotone
Fitzeit `fit_wall_seconds=368.39018024300094`, Differenz **183,904536757 s**.
`failed_at` liegt bei 13:43:06.034351 UTC.

Das Zuklappen des Laptops zum Tragen ist als Auslöser bestätigt.
Das übermittelte UTC-Systemjournal belegt System-Suspend ab 13:34:25 UTC
mit eingefrorenem `user.slice` bis zur Rückkehr um 13:37:30 UTC
(14:34:25–14:37:30 CET), innerhalb dieses Fits. Damit ist eine Unterbrechung
belegt, die von der monotonen Fitzeit nicht erfasst wird; der Integritätswächter
sperrt den Lauf korrekt. Der erst um 14:11:39 UTC protokollierte
`timesyncd`-Serverkontakt liegt nach dem Abbruch und belegt keine NTP-Ursache.

| Übermittelte Abbruchmessung | Monotone Zeit / s | CPU user / s | CPU system / s |
| --- | ---: | ---: | ---: |
| Serie | 4.674,278524944002 | 4.636,851258 | 19,230079 |
| Fall `ar1-01` | 4.670,669358621002 | 4.633,596022 | 18,890126 |

Die Serie meldet `status=aborted`; beide Aufrufdateien melden
`cpu_measurement_complete=false` und den Umfang
`entry_through_abort_excluding_failure_record_write`. Der Fall ist in der
Serie enthalten; die Zeiten nicht addieren. Die monotonen Zeiten schließen
den Suspend aus und sind keine gesamten Kalenderdauern; die Vollständigkeit
der CPU-Messungen ist nicht bestätigt. Die exakte Zahl abgeschlossener
Suchrunden bleibt unbekannt.
Diese Angaben stammen aus übermittelten Metadaten-/Logauszügen; die
wissenschaftlichen Originaldateien liegen zur eigenen Prüfung noch nicht vor.

**Getrennter Wiederholungsweg nach dem Abbruch:** Der Laufweg erhielt Befehle
zur Archivierung von 001 und zum manuellen Start von Versuch 002 mit
`systemd-inhibit --what=sleep:idle:handle-lid-switch`. Keine automatische
Wiederholung oder Fortsetzung von 001, kein Umbuchen als numerischer Fehler
und keine Änderung von Uhrenwächter, Methoden oder Fristen. Versuch 002
verwendet dasselbe vollständige eingefrorene Protokoll ohne Übernahme der
Teilresultate aus 001; Grund ist ausschließlich der belegte Betriebsabbruch.
Der vollständig bestätigte technische Vorlauf bleibt davon unberührt.

Prüfnachweise vom 16.11.2026:

- Vollständiger lokaler Pythonlauf auf `19724eeead4797b8d3037638ce3eea46e41f49ff`:
  **4.353 bestanden in 607,48 Sekunden**. Ein vorheriger Lauf während einer
  Quellenänderung wurde durch die Herkunftsprüfung gesperrt und ist kein
  vollständiger Erfolgsnachweis. Nach dem unten beschriebenen Exportfix
  bestehen zusätzlich 192 gezielte Fälle einschließlich elf neuer Regressionen.
- KI-basiertes Kernreview auf `dd950f20973f68388ccf9ca63ece7d4a7ecba10f` gegen
  die PR-Basis: 91 Prüfungen, darunter 35 zusätzliche Gegenfälle und unabhängige
  bitgleiche Nachrechnung aller 26 Rausch-/Hintergrundblöcke. Methoden-/Plotreview:
  zunächst 296 Repositoryfälle; ein P2 zur unvollständigen Plot-Nachprüfung
  wurde behoben. Das Nachreview auf `19724ee` besteht mit 31 Plottests und
  sieben eigenen Gegenprüfungen. Abschlussbericht, vollständiges Inventar,
  Grafiken, Daten und Originalformeln sind nun gemeinsam gebunden.
- Der erste echte technische Vorlauf `noise-background-technical-001` brach
  nach vier Workern korrekt ab: Bei einer reinen Konstantenfront wandelte
  PySR/Pandas den CSV-Formeltext `0.02227957360447647` in
  `0.0222795736044764` um. Die strenge Frontprüfung verweigerte die Freigabe;
  Originale und gemessene Abbruchkosten von 242,260 Sekunden bleiben erhalten.
  Der allgemeine Export liest den ursprünglichen Text jetzt direkt aus der
  nativen CSV und bindet Zeilenzahl, Komplexität und Verlustbits exakt an die
  nativen Mitglieder. Auswahl, Baum, Vorhersagen und Prüftoleranzen bleiben
  unverändert. Gezieltes KI-Nachreview des Fixes auf
  `cfa2ff54ae773f4c33a42c6f8847b592a6f568b1` gegen `19724ee`:
  **161 Prüfungen einschließlich 16 zusätzlicher Gegenfälle bestanden**;
  der reale Fehlfall wurde ausschließlich in einer Speicherkopie nachgerechnet.
- Auf dem sauberen technischen Prüfstand `cfa2ff54ae773f4c33a42c6f8847b592a6f568b1`
  wurden alle 26 wissenschaftlichen Eingaben ohne Fits/Suchen vorbereitet und
  lesend bestätigt: 55 unveränderte Dateien, 181 gebundene Quellen einschließlich
  aller 69 Python-Paketdateien. Gemessene Vorbereitung: 9,399 Sekunden.
- Neuer echter N128-Vorlauf `noise-background-technical-002`: fünf erfolgreiche
  Zehnerworker bei lokal 300/5, vollständiger Aufruf **304,637 Sekunden**.
  Workerzeiten O/K/E64/E256/E1024: 61,286 / 57,875 / 58,000 / 63,374 / 59,172
  Sekunden. Separater CLI-Replay und Export aller fünf Grafiken, Originalformeln
  und Punktdaten bestehen; sämtliche **165 Originaldateien bleiben bytegleich**.
  Auch die separate Plot-Nachprüfung besteht; gemessener Plotexport 5,250 Sekunden.
  Diese kleinen technischen Läufe belegen keine wissenschaftliche Signalqualität
  und sind keine Manjaro- oder Tausenderlaufprognose.
- Ruff und Formatprüfung aller 363 Pythondateien, Dokumentationsprüfung aller
  113 Markdown-Dateien und Diffprüfung bestanden. Historischer Pilotplan und
  eingefrorener Hintergrundplan sind unverändert. Die oben belegte vollständige
  Ready-CI hat den endgültigen PR-Stand einschließlich Exportfix geprüft.

### Technischer Manjaro-N128-Nachweis vom 16.11.2026

Original `noise-background-preflight-manjaro-001.tar.gz`:
**5.778.824 Bytes**, SHA-256
`c23b99472a27e3732234d56ba8e16ef8a89807d99c03a52ff14bcb1b26df8ae9`.
206 reguläre Dateien; Archivhash, Manifeste, tatsächliche Herkunft und Kosten
wurden selbst lesend geprüft. Ausführungs- und neuer lesender Prüfcommit sind
beide `bd42634b888c2dbaa5a92726b9a1f9851c766a48`.
Alle 181 gebundenen Softwarequellen einschließlich der 69 Python-Paketdateien
stimmen mit diesem Git-Stand überein; Eltern- und Workerherkunft sind sauber.

Manjaro mit Intel i7-1165G7, Python 3.12.14, Julia 1.13.1, PySR 2.6.0,
SymbolicRegression 2.5.1, PythonCall/JuliaCall 0.9.36, NumPy 2.5.3 und
SciPy 1.18.1. Tatsächlich gebundene Affinität `[0]`, Julia-/GC-/BLAS-Threads
jeweils 1, interaktive Threads 0; Haswell-BLAS vor und nach jedem Worker.
Die mitgelieferten Geräteprotokolle belegen Ruff, Formatprüfung aller 363
Pythondateien, Dokumentationsprüfung aller 113 Markdown-Dateien,
**4.364 Pythonfälle in 629,28 s** und die technische Umgebungsprüfung.
Diese übermittelten Tests wurden bei der Archivprüfung nicht erneut ausgeführt.

Fünf getrennte frische `equation_search`-Aufrufe für O/K/E64/E256/E1024:
je N=128, zehn tatsächlich abgeschlossene äußere Runden und 20
Populationszyklen, lokal 300/5, Häufigkeitsschalter an und
`should_simplify=false`. Gemeinsamer technischer Pythonseed `2026111613`,
nativer Suchseed `369735138`; keine Timeouts. Die Armfolge wird aus den
Originalausgaben bestätigt; technische Signalqualität ist kein Abnahmekriterium.

| Arm | Endfrontkandidaten | Workerzeit / s | Fitzeit / s | Native Schleife / s | Verlustcallbacks im Fit |
| --- | ---: | ---: | ---: | ---: | ---: |
| O | 5 | 47,996 | 32,834 | 3,345 | 317.583 |
| K | 5 | 48,049 | 32,168 | 2,907 | 142.974 |
| E64 | 5 | 49,229 | 33,335 | 3,965 | 251.349 |
| E256 | 1 | 47,422 | 31,829 | 1,032 | 80.076 |
| E1024 | 4 | 49,237 | 33,284 | 4,058 | 268.692 |
| Summe | 20 | 241,933 | 163,452 | — | 1.060.674 |

Vollständiger gespeicherter technischer Aufruf **245,763572306 s**, CPU user
240,661293 s, system 4,058227 s; am 16.11.2026 etwa 11:15:59–11:20:05 Uhr
Europe/Vienna. Die 1,212264 s Eingabevorbereitung und Workerzeiten sind darin
enthalten, Fit-/Schleifenzeiten wiederum in den Workern; nicht addieren.
Der Messumfang endet nach Veröffentlichung und Wiederherstellung der
Signalhandler, vor Zeitdatei und letzten Wächtern. Julia-Einrichtung und der
vollständige Python-Testlauf liegen davor. Der separate ursprüngliche Plotexport
benötigt **5,110615889 s**, CPU user 4,672823 s, system 0,411641 s.
Das ursprüngliche separate CLI-Verifikationslog belegt Erfolg, aber keine Dauer;
diese historische Prüfzeit bleibt unbekannt.

GNU `time` misst den äußeren Prozess mit 246,38 s, CPU user 241,21 s und
system 4,12 s, Exitcode 0. Gemeldetes Maximum RSS: **1.588.460 KiB
(1,515 GiB)**; dies ist kein aggregierter gleichzeitiger Prozessbaumpeak.
Die `/proc/meminfo`-Momentaufnahmen davor/danach zeigen 6.485.996/6.567.708 KiB
verfügbaren RAM bei 16.083.100 KiB insgesamt und jeweils 8 KiB belegten Swap;
GNU `time` meldet null Swaps. Daraus folgt keine kontinuierliche Messung des
Speicherbedarfs oder eine RAM-Garantie für die wissenschaftliche Serie.

Eigener separater technischer CLI-Replay auf dem sauberen Ausführungscommit:
**4,035072807 s**, CPU user 3,536911 s, system 0,505971 s.
Die eigene Plot-Nachprüfung bestätigt alle fünf Ausgaben in **0,108375014 s**,
einschließlich exakter Bindungen von Grafiken, unveränderten Originalformeln
und numerischen Punktdaten. Sämtliche **206 Originaldateien bleiben bytegleich**;
keine neuen Fits oder Suchen, keine Ausführung archivierter Programme.
Getrennte KI-basierte Gegenprüfungen bestätigen Herkunft und Ressourcen sowie
alle 20 nativen Endfrontformeln und 10.205 exportierten Plotpunkte
(je Arm 128 Trainings-, 889 Diagnose- und 1.024 unregelmäßige Punkte).
Archivzuordnung und offene Sicherung stehen im
[Ergebnisindex](results_index.md#technischer-hintergrundstudien-vorlauf-vom-16112026).

**Ressourcenentscheidung vor wissenschaftlicher Ausführung, 16.11.2026:**
Die technische Startvoraussetzung ist erfüllt. Höchstens 49,237 s je Worker
und 245,764 s für den gespeicherten Gesamtaufruf liegen unter den technischen
600/7.200-s-Fristen. Kein konkreter Anlass zur Änderung der eingefrorenen
wissenschaftlichen Fristen: 1.800 s je Worker, 7.800 s je Paket, 40.800 s je
Fall und 1.075.200 s für die Serie; Vorbereitung 2.400 s, Verifikation 14.400 s.
Fünf Zehnerworker belegen weder Laufzeit noch Speicherbedarf oder Erfolgsrate
der 520 Tausendersuchen. Zum Zeitpunkt dieser technischen Abnahme war die
beschlossene Serie mit 26 frisch vorbereiteten wissenschaftlichen Eingaben
im selben sauberen Ausführungscheckout und derselben Umgebung der nächste
Schritt; ein Dokumentationscommit darf diesen Stand nicht ersetzen.
Technische Seeds zählen nicht als wissenschaftliche Wiederholungen.
Der anschließend gemeldete, nach Suspend gesperrte Ausführungsversuch 001
und die Abschlussbelege für 002 sind oben getrennt zugeordnet. Die eigene
Prüfung beider wissenschaftlicher Originalbestände, Archivablage und
unabhängige Zweitkopien bleiben offen.

## Übernommenes Protokoll der begrenzten Hintergrundstudie

Stand 16.11.2026, [Leitfadenphase 7](ringdown_recovery_roadmap.md):
Der [neue Methodenplan](noise_background_plan.md) legt 20 frische AR(1)-Blöcke
und sechs frische white-Kontrollblöcke fest: **520 Suchen, 130 Paketausgaben**.
Je Block O/K einmal neu sowie E64/E256/E1024 mit exakt geschachtelten
Trainingsdaten; Validierung 128 und Kontrolle 256 bleiben fest. Bestätigtes
4 × 1.000-Profil bei lokal 300/5, bekanntes Signal und Pegel unverändert.
Primärer Kontrast E1024 minus O auf einem neuen vorab gespeicherten
unregelmäßigen Raster; E1024 minus E64 sekundär. Keine automatische Wahl des
besten Arms, neue Erfolgsgrenze oder Änderung des historischen Pilotendpunkts.
Alle zukünftigen Ergebnisse mit Plot, unveränderter Originalformel und
nachprüfbaren Plotdaten; Ausfälle und Spitzen sichtbar erhalten.

Protokollentwicklung auf `codex/noise-background-protocol`, Basis
`d1140178b2996c2bbf0bfa7e7ee98ced39dc856a`. PR93 ist auf ausdrücklichen Auftrag
nach vollständiger Dokumentations-CI `43813136337` übernommen. Seine Eltern
sind `eb663a0` und geprüfter Head `44be8ec`; Mergebaum
`27ab2bf97b5917f9df2d888d5a4264fb3686505d` entspricht dem tatsächlich geprüften
CI-Checkout `5ed865169ff691979705653052703f9e3a44e5d1`.

Der neue Plan enthält vollständige Seeds, Reihenfolge, Eingabe-/Rasterbindung,
Auswahl, Ausfälle, deskriptive Unsicherheit und Betriebsfristen. Seedprüfung:
156 eindeutige neue Werte, Ausschluss von 2.119 historischen Dezimaltokens;
109 verschiedene Daten-/Raster-Anfangszustände einschließlich technischer
Rollen, auch gegenüber den alten Pilotrollen kollisionsfrei. Die historische
72er-Seedtabelle samt Ausschlusshash wurde exakt reproduziert. Keine neuen
Mess-/Hintergrunddaten, Fits oder wissenschaftlichen Suchen erzeugt.

Protokoll-PR: [PR #94](https://github.com/craexxn/ringdown-sr/pull/94).
Gezieltes KI-basiertes Methodenreview und unabhängige Zahlen-/Statusprüfung
gegen Basis `d1140178b2996c2bbf0bfa7e7ee98ced39dc856a` auf Head
`590649a14636d5ff7a30a3bfd6d1e5b04c26e82b`: keine korrekturbedürftigen
Befunde im geprüften Umfang. Seeds, gepaarte Endpunkte, Ausfälle und
Fristenarithmetik nachgerechnet; Student-t-Quantile zusätzlich unabhängig
über die Beta-Verteilungsfunktion geprüft. Dokumentationsprüfung aller
112 Markdown-Dateien und Diffprüfung bestanden. Danach ausschließlich
GitHub-Mathematikdarstellung und dieser Prüfnachtrag ergänzt; keine
Methodenänderung. Der historische Pilotplan bleibt bytegleich.

Der damalige nächste Schritt, getrennte Protokollübernahme, ist mit PR94
abgeschlossen; Implementierung, vollständige Ready-CI, autorisierte PR95-
Übernahme und neuer Manjaro-N128-Vorlauf mit Ressourcenbewertung sind oben
zugeordnet. Der inzwischen gemeldete wissenschaftliche Ausführungsversuch
ist oben mit Sperrgrund und bekannten Teilkosten dokumentiert; die bisherigen
144er-Befehle führen diesen Vergleich nicht aus. Ausführung, lesende Prüfung
und Archivierung bleiben getrennte Schritte. Rund 46,14 extrapolierte
Worker-Stunden sind eine unsichere Aufwandsorientierung, keine gemessene
Gesamtlaufzeit der Studie.

## Abgeschlossener 144er-Rauschpilot vollständig lesend bestätigt

Abgleich vom 16.11.2026, [Leitfadenphase 7](ringdown_recovery_roadmap.md):
Der [wissenschaftliche Manjaro-Lauf 001](noise_pilot_results_manjaro_001.md)
ist auf dem sauberen PR92-Merge `eb663a0bf008f7c8697ef7ec5386b3e11545a19f`
ausgeführt und vollständig lesend bestätigt. Alle 144 Worker beenden je 1.000
äußere Iterationen; 36 Originalpaketausgaben, keine Ausfälle oder Timeouts.
Das aus vier Teilen zusammengesetzte Originalarchiv hat SHA-256
`86a099ebe193669c945abbb918e8b18dd15b21b6341da44622bc1f6efdc69688`.
Alle 4.916 Originaldateien blieben unverändert; vier eigene Verify-Exportdateien
sind bytegleich zum mitgelieferten Export. Getrennte KI-basierte Gegenprüfungen
bestätigten Integrität/Kosten und die wissenschaftlichen Nachrechnungen; Details,
Einzelwerte und Aussagegrenzen stehen im Ergebnisbericht.

Mittlerer primärer Fehler E_A für gewöhnliche / bekannte / geschätzte Gewichtung:
white 0,016240 / 0,016659 / 0,016658; AR(1) 0,024122 / 0,024056 / 0,027415.
Der mittlere primäre Kontrast geschätzt minus gewöhnlich ist damit in beiden
Modellen positiv; keine automatische Armwahl oder neue Erfolgsgrenze.
Alle 36 Ausgaben sind D nach der unveränderten rauschfreien Skala; kein gültiges
Originalfamilienmitglied nachgewiesen, 34 Nachweise ungeklärt und zwei Originale
wegen Definitionslücken nachweislich keine Mitglieder. Parameter bleiben
`not_assessed`. Die vorhandenen Zusatzraster zeigen bei AR(1)/Block 5/bekannter
Kovarianz Maximalfehler bis 1,83038 A trotz Trainings-RMSE/A 0,01400;
Definitionsnachweis und Trainingsfehler allein erfassen diese Spitze nicht.
Vollständiger Serienaufruf 47.491,474 s, historische separate
Verifikation 96,010 s; enthaltene Teilzeiten nicht nochmals addieren.

Der daraus abgeleitete nächste Schritt ist inzwischen oben als begrenzte
Hintergrundstudie konkretisiert. Das historische 144er-Protokoll, seine
Implementierung und Bewertungsregeln bleiben unverändert; keine neue
Suchintervention und keine automatische Anschlussausführung.
Archivablage und unabhängige hashgeprüfte Zweitkopie bleiben im
[Ergebnisindex](results_index.md#wissenschaftlicher-rauschpilot-manjaro-001) offen.

### Technische Umsetzung und Übernahme

Technischer Übernahmestand vom 15.11.2026, [Leitfadenphase 7](ringdown_recovery_roadmap.md):
PR90 ist nach erfolgreicher Dokumentations-CI `43622947853` als
`3aa02bcfadc536adb1a4dd2477176dd4c211d8e3` übernommen. Das am 14.11.2026
beschlossene [144er-Protokoll](noise_pilot_plan.md) ist mit PR91 nach
[Dokumentations-CI 43627504504](https://github.com/craexxn/ringdown-sr/actions/runs/43627504504)
als `899bf09756a0aa899827896fcf462afbd8752421` übernommen. Geprüfter
Protokollhead `27367a707b0f78c2d8e4ec397e0af6d958f5c527` und CI-Checkout
`6e24148af25eee764f2291632124a6c0005d77a6` sind baumgleich
(`6acd5bb5aa3481d4ec3987811dd8b5b033d035ce`). Der Protokollhead bleibt die
unveränderliche Laufzeitbindung; Alternativen 72/288 sind nicht gewählt.

Der auf `codex/noise-pilot-series` entwickelte
[Serienlaufweg mit Manjaro-Befehlen](noise_pilot.md) ist übernommen. Getrennte Module binden
sämtliche Eingaben vor Fits/Suchen, führen die bestehende Schema-4-Paketroute
in fester Reihenfolge aus und ergänzen die bestehenden Bewertungsverträge.
Zwölf Dreiervergleiche liefern 36 Paketausgaben aus 144 geplanten Suchen.
Kovarianz-/Datenfehler erhalten explizite `not_run`-Mitglieder; bekannte
numerische Referenzfit-Ausfälle verhindern keine gültigen SR-Arme.
Ein technischer N128-Modus mit drei einzelnen Zehnerworkern besitzt ein eigenes
Format; alte Ein-Iterations- und wissenschaftliche Tausenderaufrufe bleiben erhalten.

Methodik, alle wissenschaftlichen und technischen Seeds, Raster, Auswahl,
Ausfälle, Kosten und Anschlussregel sind bereits beschlossen. Die Eingaben
werden einschließlich hochpräziser Signalreferenzen vorab geprüft. Verifikation
führt weder neue Suchen noch Nachfits aus. Vollständige Aufrufkosten und
späte Widerrufsprüfungen gehören zur technischen Abnahme. Zum damaligen
Implementierungsabschluss war noch keine wissenschaftliche Serie gestartet;
der inzwischen bestätigte Lauf ist oben getrennt zugeordnet.

Implementierungs-PR: [PR #92](https://github.com/craexxn/ringdown-sr/pull/92),
als Draft entwickelt und am 15.11.2026 nach vollständiger
[Ready-CI 43630369106](https://github.com/craexxn/ringdown-sr/actions/runs/43630369106)
als `eb663a0bf008f7c8697ef7ec5386b3e11545a19f` übernommen. Alle drei Jobs
bestanden: 4.119 Pythonfälle, sämtliche nativen Prüfblöcke einschließlich
des neuen N128-Vorlaufs und Abschlussprüfung. Die Joblogs bestätigen
CI-Checkout `0d6c3515dab305e2511d3751c6e3a822f30a5ba4`; dessen Baum
`9798aa38745b356655f1fc1dc2a6a9a826f9a393` entspricht PR-Head `297e3df`
und tatsächlichem Merge. Die Mergeeltern sind Basis `899bf09` und der
geprüfte Head; der komplette CI-Nachweis wurde vor Übernahme abgeglichen.
Tatsächlicher lokaler technischer Prüfstand ist der saubere
Checkout `451352ef0921fd767e41a4f139cdc1424865a4ff`; spätere Änderungen der
Manjaro-Setupanleitung verändern dessen Paket-/Skriptquellen nicht. Alle zwölf
wissenschaftlichen Eingaben wurden ohne Fits/Suchen vorbereitet und lesend
nachgerechnet; 173 Quellen sind gebunden. Die Vorbereitung dauerte lokal
2,575 Sekunden; dies ist eine technische Ressourcenbeobachtung dieses Rechners.

Der echte technische N128-Vorlauf bestand: drei Zehnerworker mit gewöhnlicher,
bekannter und geschätzter voller Kovarianz, lokal 300/5. Workerzeiten
63,145 / 60,637 / 64,526 Sekunden; vollständiger Aufruf 192,006 Sekunden.
Der zusätzliche CLI-Verifikationsaufruf bestätigte alle 103 Originaldateien
bytegleich. Keine dieser Zeiten ist eine Manjaro- oder Tausenderlaufprognose;
keine wissenschaftliche Signalqualität wurde als Abnahmekriterium verwendet.
Die CI-Jobfrist bleibt bei 120 Minuten: der zusätzliche gemessene Vorlauf
benötigte hier rund 3,2 Minuten, ohne Änderung wissenschaftlicher Betriebsfristen.

Gezieltes KI-basiertes Nachreview gegen Basis `899bf09` und PR92-Head
`334052e69b9486dec657db1c94c81ae28a18a4ce`: keine korrekturbedürftigen Befunde
im geprüften Umfang. 189 gezielte Repositorytests und elf zusätzliche
Gegenprüfungen bestanden, einschließlich unabhängiger Kovarianznachrechnung,
Ausfallgrenzen und manipulierter Gesamtzeiten. Diese Tests ersetzen keine
wissenschaftliche Serie. Der gebündelte vollständige Pythonlauf auf dem
sauberen technischen Prüfstand bestand mit **4.119 Fällen in 428,86 Sekunden**.
Ruff, Formatprüfung, Dokumentationsprüfung aller 110 Markdown-Dateien,
Diffprüfung und die Shellsyntax der sechs dokumentierten Befehlsblöcke sind
bestanden. Nach dem technischen Prüfstand änderten sich ausschließlich die
Manjaro-Anleitung und diese Statusangaben, keine Laufzeitquellen oder Tests.
Die vollständige CI und Übernahme sind inzwischen oben belegt. Auch der
zusätzliche Manjaro-N128-Vorlauf ist inzwischen am Original lesend bestätigt;
der folgende Abschnitt hält seine getrennten Gerätebelege fest.

### Technischer Manjaro-N128-Nachweis vom 15.11.2026

Original `noise-pilot-technical-manjaro-001.tar.gz` am 15.11.2026 empfangen:
**1.429.764 Bytes**, SHA-256
`f56e6b1f87d8971a7d7c3a6c6f08d05ea23f495f20ba2f93a30f9575a0898f40`.
103 reguläre Dateien, 13 Verzeichnisse, 4.112.593 entpackte Dateibytes;
keine Links, doppelten Namen oder Pfadüberschreitungen. Archivhash, Manifest-
prüfsummen, Quellen und Originaldateien wurden selbst geprüft. Ausführungs-
und neuer lesender Prüfcommit sind beide
`eb663a0bf008f7c8697ef7ec5386b3e11545a19f`; sämtliche 173 gebundenen Quellen
einschließlich aller 63 Python-Paketquellen stimmen mit Git überein.

Die tatsächliche Eltern-/Workerherkunft ist sauber und konsistent.
Python 3.12.14, Julia 1.13.1, PySR 2.6.0 und SymbolicRegression 2.5.1;
Manjaro auf Intel i7-1165G7, Affinität `[0]`, Julia-/GC-/BLAS-Threads jeweils
1, interaktive Threads 0 und Haswell-BLAS vor/nach der Suche belegt.
Der technische Aufruf lief am 15.11.2026 ungefähr 07:26:26–07:29:08 Uhr
Europe/Vienna; die Originalmetadaten behalten ihre UTC-Zeitstempel.

Alle drei getrennten Worker verwendeten dieselben 128 Zeit-/Beobachtungswerte
und Suchseed `2026111413`, jeweils zehn **tatsächlich abgeschlossene** äußere
Runden und 20 verarbeitete Populationszyklen. Lokales Profil 300/5,
Häufigkeitsschalter an, `should_simplify=false`; je genau ein frischer
`equation_search`-Aufruf, Returncode 0, kein Timeout. Die bekannten und
unabhängig geschätzten Kovarianzen sind unterschiedliche volle symmetrische
128×128-Matrizen mit jeweils 16.256 nichtnull Nebendiagonaleinträgen.
Hintergrund 64/128/256, gewähltes Alpha 0,5; kein Refit oder Auswahl anhand
technischer Signalqualität. Alle 14 HOF-CSV-Zeilen stimmen mit den gespeicherten
Endfronten überein. Bekannte AR(1)-Matrix, empirische Hintergrundmatrix und
Shrinkage wurden zusätzlich unabhängig nachgerechnet.

| Arm | Endfrontkandidaten | Workerzeit / s | Fitzeit / s | Native Schleife / s | Verlustcallbacks im Fit |
| --- | ---: | ---: | ---: | ---: | ---: |
| ordinary | 6 | 71,168 | 33,066 | 1,886 | 383.195 |
| known_covariance | 3 | 43,354 | 29,100 | 2,295 | 261.835 |
| estimated_covariance | 5 | 44,559 | 30,812 | 5,715 | 500.669 |
| Summe | 14 | 159,082 | 92,978 | — | 1.145.699 |

Vollständiger gespeicherter Aufruf **161,847171981 s**; CPU user 142,216728 s,
system 3,696123 s. Darin enthalten: 1,148646 s Inputvorbereitung und die
Workerzeiten. Fit-/Schleifenzeiten sind wiederum darin enthalten; nicht
addieren. Der gewöhnliche Worker enthält den belegten Julia-Installationsstart.
Der Messumfang endet nach Veröffentlichung und Wiederherstellung der
Signalhandler; Schreiben der Zeitdatei und letzte Wächter sind ausgenommen.
Ein separates ursprüngliches CLI-Verifikationsprotokoll und dessen Laufzeit
liegen nicht im Archiv; diese historische Prüfzeit bleibt unbekannt.

Eigener lesender Aufruf am Original auf dem sauberen Ausführungscommit:
`uv run --locked python scripts/check_noise_pilot.py --verify <Originalordner>`.
Ergebnis: `Noise-pilot preflight passed: three N=128 ten-iteration workers and read-only replay.`
Alle 103 Laufdateien und das Originalarchiv blieben bytegleich. Der Nachweis
verlangte keine neuen Fits oder Suchen; native Worker wurden nicht wiederholt.
Eine zusätzliche getrennte KI-basierte Archivgegenprüfung bestätigte
Manifeste, tatsächliche Quellen, volle Kovarianzen, Iterationen und Kosten.

**Ressourcenentscheidung vor wissenschaftlicher Ausführung, 15.11.2026:**
Die technische Startvoraussetzung ist erfüllt. Alle Worker bleiben deutlich
unter 600 s; kein konkreter Anlass zur Änderung der beschlossenen
1.800/7.800/25.200-s-Betriebsfristen. Drei Zehnerworker beweisen weder Laufzeit
noch Erfolgsrate der 144 Tausenderläufe; keine lineare Hochrechnung als Garantie.
Nächster Schritt ist ausschließlich die bereits beschlossene 144er-Serie
mit unverändertem Protokoll auf demselben sauberen `eb663a0` und in derselben
numerischen Umgebung. Ein neuer Dokumentationscommit darf diesen
Ausführungscheckout nicht ersetzen. Alle zwölf wissenschaftlichen Eingaben
werden vor den Fits/Suchen neu vorbereitet; technische Seeds werden nicht
als wissenschaftliche Wiederholungen gezählt. Zum Zeitpunkt dieser technischen
Abnahme war ihr Start noch nicht belegt; der spätere wissenschaftliche Befund
steht oben und im Ergebnisbericht. Gemeinsame Archivablage und unabhängige hashgeprüfte Zweitkopie
bleiben im [Ergebnisindex](results_index.md#technischer-rauschpilot-vorlauf-vom-15112026) offen.

### Übernommene Profilroute und ihr technischer Nachweis

Stand 14.11.2026, [Leitfadenphase 5](ringdown_recovery_roadmap.md): Die
Bestätigungsergebnisse sind mit [PR #88](https://github.com/craexxn/ringdown-sr/pull/88)
nach gezieltem KI-basiertem Review und erfolgreicher
[Dokumentations-CI 43574313216](https://github.com/craexxn/ringdown-sr/actions/runs/43574313216)
als `1f2cb1e2b1e1c3442f0372ec17f0aad129c91428` übernommen. Mergebaum und
geprüfter Head `8d0cb40974fba1070256a5f1ac0fd9d09381c744` sind bytegleich.
Wissenschaftlicher Ausführungsstand bleibt `6bc0282`.

Die auf `codex/confirmed-weighted-profile` entwickelte ausdrückliche
[Schema-4-Profilübernahme](symbolic_pilot.md#bestätigtes-r-profil-im-allgemeinen-laufweg-schema-4)
ist mit [PR #89](https://github.com/craexxn/ringdown-sr/pull/89) als
`8b9c6ef3a17fed03958a24ff36698bd47622eca5` übernommen. Die vollständige
[Ready-CI 43601849555](https://github.com/craexxn/ringdown-sr/actions/runs/43601849555)
bestand mit 3.896 Pythonfällen und sämtlichen nativen Prüfblöcken einschließlich
sechs neuer kleiner Suchworker. Alle drei Joblogs bestätigen Checkout
`0f69de60ed8c14cd1d778a485472aec67b5af26f` und Baum
`33b401bbf9ebef3e7149b94c1823c91a6938dab0`; PR-Head `aa5bc15` und tatsächlicher
Merge sind baumgleich. Implementierungs- und lokaler technischer Prüfstand bleibt
`609bc29745a354b212a8015a378b36800c2979c7`.
Beschlossen sind vier vollständig frische 1.000er-Suchen je
Gewichtungsarm, lokal 300/5, beide Häufigkeitsschalter und unveränderte
Originalauswahl. Native Gewichtung, Paketwahl, Herkunft, Kosten, Fehlergrenzen
und lesende Prüfung gehören gemeinsam zur technischen Abnahme. Schema 1–3
behalten ihre bisherigen Defaults und Formate.

Die neue Route bindet die feste volle Kovarianz in Struktur- und
Konstantensuche. Die native Endfront wird vollständig mit Verlusten,
Komplexität und exakten ursprünglichen Float64-Formelbäumen geprüft. Zulässige
numerische Ausfälle behalten ihren Platz und sämtliche bekannten Kosten;
fehlende Messwerte bleiben unbekannt. Herkunftswidersprüche und Unterbrechungen
sperren die Freigabe, einschließlich Änderungen nach dem äußeren Abschluss.
Der gewichtete Replay prüft getrennte Vorhersage- und Rückwärtsfehlernachweise;
eine Aussage über Vorwärtsgenauigkeit bei beliebiger Konditionierung folgt
daraus nicht. Seine Prüfprodukte verwenden ein festes Speicherlayout.

- **Gezielte Prüfung:** 238 gebündelte Profil-, Paket-, historische Adapter-
  und gewichtete Replayfälle bestanden; die Schema-4-Routingprüfungen verwenden
  echte Datengenerierung, Kovarianzschätzung und Referenzfits und ersetzen
  ausschließlich die native Suche. Ruff, Formatprüfung von 331 Dateien sowie
  Dokumentationsprüfung für 108 Markdown-Dateien samt lokalen Linkzielen bestehen.
- **Numerische Gegenprüfung:** AR(1)-Fenster mit 2.049 Punkten, `rho=0.7` und
  `sigma=0.1` ohne Suche nachgerechnet; Faktor-/Whiteningnachweise bestehen auch
  mit subnormal kleinen entfernten Faktoreinträgen. Kein Verändern der Kovarianz.
  Unabhängige Prüfung von 21.162 gerichteten Hilfsfällen und 5.760 Produktfällen;
  alle 2.822 akzeptierten Zertifikate gegen exakte Bruchrechnung bestätigt.
  Die technische Zweipunktkontrolle deckte zusätzlich eine zu enge skalare
  Reduktionsschranke auf. Die neue versionsgebundene Hülle berücksichtigt
  Quadrat-/Summenphase, beide Quadratwurzeln, Division und Quadrieren exakt;
  681 unabhängige Grenzprüfungen bestanden. Historische Verlustverträge,
  native Verluste, Suchbudgets und Seeds bleiben unverändert.
- **KI-basiertes Implementierungsreview:** vollständiger Vergleich gegen
  `1f2cb1e` und gezieltes Nachreview auf `00db3c6` abgeschlossen; das abschließende
  numerische Delta ist auf `609bc29` anhand identischer Modul-/Testhashes
  zugeordnet und separat ohne Befund geprüft. Alle vier
  ursprünglichen P2-Gruppen behoben, keine verbleibenden korrekturbedürftigen
  Befunde im geprüften Umfang. Zehn zusätzliche Fehlerbelegfälle, drei
  Endfront-/Formelmanipulationen und zwölf späte Abschlussgegenfälle geprüft.
  Tatsächliche Quellenbindung: 166 Dateien einschließlich aller 58 Python-
  Paketquellen und des eingefrorenen MPFR-Plans.
- **Lokale technische Abnahme:** vollständige Python-Suite mit **3.896 Fällen
  in 378,31 s** auf dem sauberen `609bc29` bestanden. Technischer Vorlauf 003:
  alle sechs kleinen nativen Worker und neun analytischen Kontrollen bestanden,
  34 exportierte Endfrontkandidaten geprüft. Vollständiges Viererpaket mit
  voller Kovarianz sowie diagonale und gewöhnliche Einzelkontrolle; keine
  wissenschaftlichen 1.000er-Suchen. Der separate lesende CLI-Aufruf besteht
  ebenfalls. Die anschließende vollständige Ready-CI ist oben dem tatsächlich
  geprüften Mergebaum zugeordnet.
- **Technisches Nachweispaket:** `confirmed-profile-technical-003.tar.gz`,
  545.347 Bytes, SHA-256
  `a940ca819cef12ba1c23f5d9ecf57e5d7fcd678ef4fc4693ec7ba7f26479fd08`.
  Vollständiger Cloud-Vorlauf samt lesendem Prüfprotokoll; TAR und SHA-256
  geprüft. Arbeitskopie vorhanden; gemeinsame Archivablage und unabhängige
  Zweitkopie sind im [Index](results_index.md) weiterhin offen.
- **Bedienung:** drei neue Bash-Blöcke für einen isolierten Manjaro-Checkout,
  sechs technische Suchen sowie lesende Verifikation und anschließende
  Archivierung syntaxgeprüft; konkrete Befehle im bestehenden Pilotdokument.

### Technischer Manjaro-Nachweis vom 14.11.2026

`confirmed-profile-technical-manjaro-001` wurde auf dem sauberen PR89-Merge
`8b9c6ef3a17fed03958a24ff36698bd47622eca5` ausgeführt. Das unveränderte
Originalarchiv umfasst 195 reguläre Dateien mit 2.984.681 entpackten Bytes:
194 Dateien im Laufordner und das separate lesende Prüfprotokoll.
Archivname, SHA-256 und Sicherungsstand stehen im
[Ergebnisindex](results_index.md#technische-profilübernahme-vom-14112026).

Die eigene lesende Prüfung erfolgte in einem separaten sauberen Checkout
desselben Ausführungscommits mit dem unveränderten
`scripts/check_confirmed_profile.py --verify`: sechs technische Suchworker,
vollständiges Viererpaket mit voller Kovarianz, diagonale und gewöhnliche
Einzelkontrolle sowie neun analytische Rang-/Optimiererfälle bestanden.
Jeder Suchworker verwendet eine äußere Iteration bei lokal unverändertem 300/5.
Dies prüft die technische Anbindung, nicht die wissenschaftliche Erfolgsquote
des vollständigen 4 × 1.000-Profils.

Alle sechs Worker sind ohne Ausfall abgeschlossen. Die 34 nativen Endfrontzeilen
stimmen mit den gespeicherten Kandidaten hinsichtlich Gleichung, Komplexität
und exaktem Float64-Verlust überein. Die verlustbasierte Paketwahl bestätigt
unverändert `member-03`. Die vollständige Paket-Softwarebindung umfasst
166 Dateien einschließlich aller 58 Python-Paketquellen; ihre Hashes stimmen
mit dem Ausführungscheckout überein. Eltern- und Workerherkunft belegen denselben
sauberen Commit, Julia 1.13.1 und Haswell-BLAS mit einem Thread vor und nach
der Suche. Eine zusätzliche exakte rationale Nachrechnung bestätigt die neun
analytischen Referenzen innerhalb ihrer unveränderten Prüfgrenzen.

Gemessene Kosten aller sechs Suchworker: **239,136208 s Workerzeit**, 158,259584 s
Fitzeit einschließlich der darin liegenden JIT-/Exportschritte und
**165.468 Verlustcallbacks**. Die analytischen Kontrollen weisen separat
875 Callbacks aus. Eine vollständige Aufrufmessung einschließlich Einrichtung,
analytischer Kontrollen und lesender Verifikation fehlt; die Summe der
Workerzeiten wird nicht als Gesamtaufwand ausgegeben.

Die CLI-Ausgabe ist bytegleich zum übermittelten Verifikationsprotokoll.
SHA-256-Inventare vor und nach der Prüfung bestätigen alle 194 Dateien des
Laufordners unverändert; auch der Originalarchivhash stimmt mit der übermittelten
Prüfsumme überein. Keine Suche, kein Fit und keine Änderung der Originalauswahl
wurden für diese Nachprüfung ausgeführt.

Der Nachtrag entsteht auf `codex/weighted-manjaro-evidence` ab `8b9c6ef` und
ändert ausschließlich bestehende Dokumentation; der Ausführungsstand bleibt
unverändert. Es wurde keine neue wissenschaftliche Suche oder Rauschserie gestartet.
Der nächste Schritt ist das vorab festgelegte Protokoll für einen begrenzten
Rauschpilot mit getrennten Rausch-, Hintergrund- und Suchzufallsquellen.
Offene Archivkopien und Sicherungsnachweise im
[Ergebnisindex](results_index.md) bleiben unverändert offen.

## Bestätigung 001 vom 14.11.2026: vollständig geprüft, praktische R-Grenze erreicht

Stand 14.11.2026, [Leitfadenphase 6](ringdown_recovery_roadmap.md):
[PR #87](https://github.com/craexxn/ringdown-sr/pull/87) ist nach vollständiger
[Ready-CI 43394100165](https://github.com/craexxn/ringdown-sr/actions/runs/43394100165)
als `6bc028204ff651ee883eeac4d38bff7c07fb3ded` übernommen. 3.656 Pythonfälle,
sämtliche nativen Prüfblöcke einschließlich zwölf neuer kleiner Worker und
Abschlussprüfung bestanden. Alle drei Jobs prüften `93d6b3a`; tatsächlicher
Merge und geprüfter Head `b17a741` haben denselben Baum
`8ddae5be67afd26fa3615a9bb54883d6609d70e7`. Die frühere 90-Minuten-Unterbrechung
ist durch diese neue vollständige Abnahme nach der Fristanpassung aufgelöst.

Auf diesem sauberen Merge wurde die [wissenschaftliche Bestätigung 001](restart_budget_confirmation_results_manjaro_001.md)
am 13./14.11.2026 auf Manjaro ausgeführt. Die Ergebnisdokumentation entsteht
auf `codex/restart-budget-confirmation-results` ab `6bc0282`; sie ersetzt den
Ausführungscommit nicht. Eingefrorener Plan, Seeds, Eingaben, Auswahl-,
Bewertungs- und Kostenverträge bleiben unverändert.

- **Original:** vier übermittelte Teile ergeben bytegenau
  `restart-budget-confirmation-manjaro-001.tar.gz`, 98.344.207 Bytes,
  SHA-256 `4217baf42ceece7c451f01d388c0f1b9d76bfb58a2e205d0ac6d67aea2a574b2`.
  11.006 reguläre Dateien, 806.168.742 entpackte Bytes; alle drei Abschnitte,
  ihre Aufrufmessungen, Gesamtverifikation und vollständiger technischer Vorlauf
  mit zwölf Workern, zwei Aufrufmessungen und Einzel-/Gesamtprüfungen enthalten.
- **Ausführung und Befund:** 180 abgeschlossene wissenschaftliche Suchen,
  60 unverändert verlustbasiert gewählte Paketausgaben, keine Mitglieds- oder
  Paketausfälle. R: 4 × 1.000 erreicht auf low/mid/high 10/10 A-Kurven und
  **10/10, 10/10, 9/10** gemeinsame Originalfamilienerfolge; L: 2 × 2.000
  erreicht 9/10, 9/10, 8/10 A-Kurven und **9/10, 7/10, 7/10** gemeinsame Erfolge.
  R erfüllt die vorab festgelegte praktische Grenze, L verfehlt sie getrennt.
- **Unabhängige Nachzählung:** 180 native Originalwahlen, 60 Paketwahlen,
  alle Kosten und zwölf marginale Clopper–Pearson-Intervalle über direkte
  Binomialinversion bestätigt. Die gemeinsame Paarung ergibt für R je Signal
  1/3/2 Gewinne und keine Verluste. Drei A-Paketausgaben haben ungeklärte
  Familiennachweise, eine besitzt nachgewiesene Definitionslücken und eine
  gültige Fortsetzung; keine davon ersetzt einen Originalfamilienerfolg.
- **Tatsächliche Verifikation:** unveränderter vollständiger wissenschaftlicher
  CLI-Gesamtverifikator am sauberen Ausführungscommit bestätigt alle 180 Zellen
  und 60 Paketausgaben. Technischer Vorlauf mit zwölf Workern ebenfalls
  bestätigt: beide Einzel-CLIs und gemeinsame öffentliche Verify-Funktion.
  Alle zwölf Exportdateien sind bytegleich zum Original; Archiv und alle
  11.006 Originaldateien unverändert. Keine neuen Suchen, Fits oder Optimierungen.
- **Herkunft und begrenzte Diagnose:** fünf Vorbereitungen binden 104 Quellen
  einschließlich aller 54 Python-Paketdateien gegen Git und Disk; tatsächliche
  Herkunft und Adapter aller 192 Worker mit jeweils 117 Quellen bestätigt.
  Bestand: 2.053 wissenschaftliche Endfrontkandidaten, 35 technische. Zusätzlich
  60 Paketoriginale und 226 Kandidaten aus den 18 Mitgliedsfronten der acht
  Pakete ohne gemeinsamen Erfolg mit unveränderten Bewertungsverträgen geprüft:
  278 getrennt gebundene Kandidateneinträge nach Abzug der Überschneidungen.
  Unabhängiger numerischer Replay bestätigt die kontinuierlichen Fehler.
  Keine A-Alternative in den vier Nicht-A-Paketen; Originalauswahlen erhalten.
- **Kosten:** vollständige wissenschaftliche Abschnittsaufrufe zusammen
  68.750,956 s, **19 h 5 min 51 s**, ohne Pausen, technischen Vorlauf und
  spätere Verifikation. R benötigt je Signal 8,66 %, 5,93 % und 7,50 % mehr
  Workerzeit als L. Kosten sind kein zusätzlicher Erfolgsentscheid.
- **Aussagegrenzen und Sicherung:** drei feste neue Innenbereichsfälle,
  keine allgemeine Erfolgswahrscheinlichkeit oder statistische Überlegenheit.
  Frühere negative Bestätigung und gemischte Entwicklungsbefunde erhalten;
  neue Parameterübereinstimmung bleibt `not_assessed`. Original und Audit sind
  Arbeitskopien; gemeinsame Ablage und unabhängig SHA-256-geprüfte Zweitkopien
  gemäß [Index](results_index.md) weiterhin unbestätigt.
- **Ergebnisdokumentation:** ausschließlich README und bestehende Dokumentations-
  struktur samt neuem Ergebnisbericht geändert; eingefrorene Pläne, Quellen und
  Originalbewertungen unverändert. Dokumentationsprüfung für 108 Markdown-Dateien
  samt lokalen Linkzielen und Diffprüfung bestanden. Gezieltes KI-basiertes
  Ergebnis-/Dokumentationsreview ohne verbleibende korrekturbedürftige Befunde;
  keine erneute Python-/Native-Testsuite für diese reine Dokumentationsänderung.

**Nächster abgegrenzter Schritt:** auf Grundlage der abgeschlossenen Quellenprüfung die
bewusste Profilübernahme nach Phase 5 in den allgemeinen tatsächlichen Laufweg
vorbereiten und dort rauschfrei prüfen. Ursprüngliches t, vier globale
1.000er-Suchen, lokal 300 Optimiereriterationen plus fünf zusätzliche lokale
Neustarts, beide Häufigkeitsschalter und Originalauswahl gelten gemeinsam.
Die Gewichtung muss sowohl Struktursuche als auch Konstantenoptimierung bestimmen.
Kein unmittelbarer Rauschpilot, keine weitere Budgetstaffel, Hybridwahl oder
Nachoptimierung auf den jetzt bekannten Bestätigungsfällen.

## Historischer Vorbereitungsstand vom 13.11.2026: Laufweg lokal geprüft

Die folgenden damaligen Angaben zu offener CI, Übernahme und Ausführung sind
durch den aktuellen Stand oben abgelöst; ursprüngliche Prüfbezüge bleiben erhalten.

Stand 13.11.2026, [Leitfadenphase 6](ringdown_recovery_roadmap.md): Die
Ergebnisdokumentation aus [PR #86](https://github.com/craexxn/ringdown-sr/pull/86)
ist nach abgeglichenem Head, Basis, Review und grüner Dokumentations-CI als
`11c844d05703ba200f2d0333ce5a422cfe7d5791` übernommen. Der Mergebaum
`6e938e81e4ed6c590fcd2b05c6887353d096d352` entspricht dem geprüften Head-/CI-Baum.
Der wissenschaftliche Budget-Ausführungsstand bleibt `680af98`; sein gemischter
Befund und die frühere negative Bestätigung bleiben unverändert.

Auf `codex/restart-budget-confirmation-pr` liegt der begrenzte neue Laufweg
als [PR #87](https://github.com/craexxn/ringdown-sr/pull/87).
[Plan](restart_budget_confirmation_plan.md), Konfiguration,
120 neue Seeds, Eingaben und Erzeuger sind **vor Implementierung** in
`6673d6e2108312a2f3e39d1a2fb98d94b3690887` eingefroren. Ihre später angelegte,
byteidentische öffentliche Commitbindung ist
`352b7b5145ad8c8e735eea887a29744c97825c20`. Der Quellenstand
für die historischen Eingaben-/Seed-Ausschlüsse bleibt der im Plan gebundene
Ergebniscommit `16f2e4533583ca7cced88799ffc3abb8d0052904`; der spätere Merge
ersetzt diesen Bezug nicht.

Die erste lokale Commitfolge blieb wegen des GitHub-Schutzes für private
Commit-E-Mail-Adressen unveröffentlicht. Für die Veröffentlichung wurde eine
neue Folge auf einem eigenen Branch angelegt; die lokalen Originalcommits
bleiben erhalten. Diese spätere Veröffentlichungsfassung ändert weder den
vorher festgelegten Planinhalt noch dessen ursprünglichen Zeitpunkt;
im Laufzeitcode änderte sich ausschließlich die gebundene `PLAN_COMMIT`-Referenz.
Prüfungen der alten Fassung bleiben ihrem tatsächlichen Commit zugeordnet;
die vollständige Python-Suite wurde auf der Veröffentlichungsfassung erneut geprüft.

- **Beschlossener Umfang:** `confirm_low`, `confirm_mid`, `confirm_high`, jeweils
  zehn gepaarte Blöcke für R: 4 × 1.000 und L: 2 × 2.000. 180 frische Suchen,
  60 Paketausgaben, ursprüngliches t und lokal 300/5 unverändert. R ist der
  vorläufige Kandidat, L die aktive Kontrolle. Hauptentscheidung: mindestens
  8/10 A-Ausgaben mit nachgewiesener Originalfamilie auf jedem Signal für R;
  L separat anhand derselben Grenze. Kein Pooling, kein automatischer Armwechsel,
  keine kombinierte beste Auswahl und kein inferenzieller Überlegenheitsentscheid.
- **Tatsächliche Vorabprüfung:** alle 6.123 Signalwerte gegen mpmath mit
  100 Dezimalstellen und unabhängig MPFR mit 384 Bit geprüft; maximaler
  amplitudennormierter MPFR-Fehler rund `1,21 × 10⁻¹⁵`. Alle 120 Seeds sind
  verschieden und disjunkt zu den 1.569 dokumentierten Ausschlusswerten;
  keine der drei neuen Signaldefinitionen gleicht einer der acht alten.
  Generator bytegleich reproduziert und unveränderter globaler RNG-Zustand geprüft.
- **Umsetzung:** Laufzeitcode in `150ff6d87e4ed27c0c1e6df2a51b090abd8ebefa`,
  gezielte Tests in `6e211657481a10eb36801cd2d48de1c05af33baa` implementiert;
  vorhandene Adapter, Auswahl-, Bewertungs-, Kosten- und
  Veröffentlichungsverträge werden verwendet. Der
  [Manjaro-Laufweg](restart_budget_confirmation.md) beschreibt den getrennten
  technischen Vorlauf, drei feste Abschnitte automatisch hintereinander,
  Fortschritt alle zehn Sekunden, lesende Gesamtverifikation und vollständige
  Archivierung einschließlich Aufrufmessungen und technischem Vorlauf.
- **Bisherige technische Prüfung:** 129 neue gezielte Fälle, davon 25 Profil-
  und 104 Laufzeitfälle, sowie 213 CI-Vertragsfälle bestanden. Die vollständige
  Python-Suite auf `6e211657481a10eb36801cd2d48de1c05af33baa` besteht mit
  **3.656 Fällen in 348,48 s**; die ursprüngliche lokale Prüfung auf
  `7ee0e5e` bestand zuvor mit 3.656 Fällen in 349,31 s.
  Ruff, Formatprüfung von 319 Dateien,
  107 Markdown-Dateien einschließlich neuer Bedienung samt lokalen Linkzielen
  und Diffprüfung bestanden. Ein separates lesendes Bedienungsreview prüfte
  alle sieben Bash-Blöcke und neun Stub-/Dummyarchiv-Prüfgruppen; die
  Setupfolge stoppt nach Korrektur zuverlässig bei Fehler oder schmutzigem
  Checkout. Keine echte Manjaro-Serie für diese Bedienungsprüfung.
- **Nativer technischer Vorlauf:** 002 auf dem sauberen lokalen Implementierungscommit
  `c6b699e5325097ec15f1ffa48992b26147eaa808` erfolgreich abgeschlossen:
  zwölf kleine Worker, vier Paketausgaben, beide Einzelverifikationen und
  gemeinsame lesende Gesamtverifikation. Alle Worker erreichten ihre eine
  beziehungsweise zwei Iterationen, keine Ausfälle. Die Verifikation startete
  keine weiteren Suchen; beide wissenschaftlichen Entscheidungsschlüssel bleiben
  für diese Fixtures `null`. 104 gebundene Quellen einschließlich sämtlicher
  54 Python-Paketdateien geprüft. `fixture_a`/`fixture_b`: 85.038/62.355
  Verlustcallbacks und 578,758/578,002 s für die vollständigen Abschnittsaufrufe.
  Gegenüber diesem tatsächlich geprüften Code ändert die öffentliche Umsetzung
  `150ff6d` ausschließlich die `PLAN_COMMIT`-Bindung an den bytegleichen Plan;
  die vollständige Ready-CI muss den öffentlichen Head selbst prüfen.
  Vorlauf 001 scheiterte vor der ersten Suche bei einer gesperrten Julia-
  Versionsnetzabfrage. Für 002 wurde das bereits installierte gepinnte Julia
  über `PYTHON_JULIAPKG_EXE` gewählt; keine Codekorrektur dafür, beide
  Prüfstände bleiben erhalten.
- **Gezieltes KI-Code-/Methoden-/Dokumentationsreview:** PR #87 auf
  `796605d1fca034b0dabe91c916fd3b8b1a1f53b9` gegen Basis
  `11c844d05703ba200f2d0333ce5a422cfe7d5791`, keine korrekturbedürftigen Befunde
  im geprüften Umfang. Sieben zusätzliche Gegenprüfungen bestanden,
  darunter 5.324 Zählkombinationen; Quellenbindung der öffentlichen Fassung
  mit 104 Dateien einschließlich aller 54 Python-Paketquellen bestätigt.
  Die abschließende reine Dokumentationsergänzung ist ebenfalls gegengeprüft;
  neue Prüfzahlen direkt an Logs und nativen Original-JSON abgeglichen.
- **Noch offen:** vollständige Ready-CI auf dem veröffentlichten Head und
  Übernahme des neuen Laufwegs. Lokale Prüfungen
  und Review ersetzen diese vollständige CI-Abnahme nicht.
- **CI-Abbruch und Zeitreserve vom 13.11.2026:** Ready-Lauf
  [43380454967](https://github.com/craexxn/ringdown-sr/actions/runs/43380454967)
  auf `d69b46fe98ff565439273392a90dab6a443448db` bestätigt alle 3.656 Pythonfälle.
  Der native Job wurde nach rund 90 Minuten im bisherigen Budgetblock
  abgebrochen; der neue Bestätigungsblock blieb ungestartet. Alle vorherigen
  nativen Blöcke bestanden. Damit fehlt weiterhin die vollständige CI-Abnahme.
  Nach [Laufzeitabgleich](ci.md) wird ausschließlich die native Jobfrist von
  90 auf 120 Minuten erhöht, der zugehörige CI-Vertrag angepasst und eine
  neue vollständige Ready-CI vorbereitet. Wissenschaftliche Budgets,
  Auswertungsregeln, eingefrorene Dateien und sämtliche Prüfblöcke unverändert.
  Die Anpassung besteht lokal 213 CI-Vertragsfälle, Ruff/Format,
  Dokumentationsprüfung für 107 Dateien samt Linkzielen und Diffprüfung;
  gezielter Nachcheck des engen Diffs ohne Befund.
- **Wissenschaftliche Ausführung:** nicht gestartet. Drei feste neue
  Innenbereichskombinationen prüfen begrenzte Übertragung; keine zufällige
  Signalpopulation und keine erneute Bestätigung der schwierigen alten
  Randkombination. Keine neuen wissenschaftlichen Originalarchive,
  Ausführungscommits oder Sicherungsnachweise vorhanden.

**Nächster abgegrenzter Schritt:** PR #87 nach abgeschlossener lokaler Prüfung
auf Ready stellen und die vollständige CI am veröffentlichten Head abschließen.
Erst nach geprüfter Übernahme die geplante wissenschaftliche Manjaro-Serie separat
ausführen und alle drei Abschnitte gemeinsam lesend verifizieren. Die grobe
Orientierung von 18–20 Stunden stammt aus alten Laufkosten, nicht aus bereits
gemessenen neuen Suchen. Profilübernahme in den allgemeinen gewichteten Laufweg
nach Phase 5 bleibt vor dem Rauschpilot offen; Gewichtung muss dort Struktursuche
und Konstantenoptimierung bestimmen. Gemeinsame Archivablage und unabhängig
geprüfte Zweitkopien gemäß [Index](results_index.md) bleiben separat nachzuweisen.

## Vorheriger Stand: Budgetserie vollständig geprüft, Befund gemischt

Stand 13.11.2026, Leitfadenphase 4: [PR #85](https://github.com/craexxn/ringdown-sr/pull/85)
ist nach vollständiger [Ready-CI 43213172104](https://github.com/craexxn/ringdown-sr/actions/runs/43213172104)
mit 3.525 Pythonfällen und sämtlichen nativen Prüfblöcken einschließlich zwölf
neuer kleiner Worker als `680af98e4342dc831a6dcc995fe658d4fcbe942f` übernommen.
Dies ist der tatsächliche wissenschaftliche Ausführungsstand des
[Budgetlaufs 001](restart_budget_results_manjaro_001.md). Die Ergebnisdokumentation
entsteht auf `codex/restart-budget-results` ab diesem main; sie ersetzt den
Ausführungscommit nicht. Historische Pläne und die negative Bestätigung bleiben erhalten.

- **Original:** `restart-budget-manjaro-001.tar.gz`, 27.824.763 Bytes,
  SHA-256 `fbddd9b45061c3668c089217c7194ca01942655de5608bdc2df649f1c87614e6`
  bestätigt. 3.482 reguläre Dateien mit 235.902.915 entpackten Dateibytes:
  drei wissenschaftliche Abschnitte samt Aufrufmessungen und Gesamtverifikation
  sowie der getrennte technische Manjaro-Vorlauf mit zwölf kleinen Workern.
- **Ausführung:** alle 48 geplanten wissenschaftlichen Suchen abgeschlossen,
  keine Ausfälle; 16 verlustbasiert ausgewählte Paketausgaben. R: 4 × 1.000,
  L: 2 × 2.000, zwei/zwei/vier gepaarte Blöcke auf den bekannten Signalen,
  ursprüngliche Zeit t und lokales Profil 300/5 unverändert. Die vollständigen
  Abschnittsaufrufe dauern zusammen 17.612,447 s, rund 4 h 53 min 32 s.
- **Tatsächliche Prüfung:** unveränderter vollständiger CLI-Gesamtverifikator
  auf sauberem `680af98` bestätigt alle 48 wissenschaftlichen Zellen und
  16 Paketausgaben; alle drei Exportdateien bytegleich. Zwölf technische
  Vorlaufworker ebenfalls bestätigt: beide Einzel-CLIs und Gesamtprüfung per
  unveränderter öffentlicher Verify-Funktion, neun Exportdateien bytegleich.
  Die wissenschaftliche Serien-CLI ist auf drei Abschnitte festgelegt, technische
  Fixtures sind zwei; kein neuer Suchaufruf. Quellenbindung aller 102 Dateien
  einschließlich aller 52 Python-Paketquellen gegen Git und Disk geprüft.
  Archiv und alle 3.482 Originaldateien unverändert. Erster lokaler Versuch
  wegen Julia-Logcache-Schreibschutz gesperrt; nach eng begrenzter Cachefreigabe
  vollständig bestanden, beide Versuche im Audit erhalten.
- **Unabhängige Frontdiagnose:** 538 Kandidaten in 48 Endfronten mit unveränderten
  Verträgen nachgerechnet; keine andere A-Kurve in den 19 Fronten mit
  Nicht-A-Originalauswahl. Dies ist kein vollständiges Evolutionsprotokoll;
  Originalauswahlen bleiben unverändert. Keine neuen Fits oder Suchen.

| Signal | R / L: A-Ausgaben | R / L: A mit Originalfamilie |
| --- | --- | --- |
| anchor | 2/2 · 2/2 | 2/2 · 2/2 |
| variant_low | 2/2 · 1/2 | 2/2 · 1/2 |
| variant_high | 4/4 · 4/4 | 2/4 · 3/4 |

Der vollständig lesend bestätigte Befund ist **`mixed`**: R gewinnt einen
gemeinsamen Erfolg auf der niedrigen Variante, L einen auf der hohen. Bei der
hohen Variante sind alle Paketausgaben A; zwei Originalausgaben besitzen
Definitionslücken mit gültiger Fortsetzung (L/Block 1 und R/Block 3), eine
weitere einen ungeklärten Zusatzterm (R/Block 1). Fortsetzungen ersetzen keine
gültigen Originalmitglieder. Bestehende Beweisgrenzen bleiben erhalten;
neue Parameterübereinstimmungen bleiben `not_assessed`.

R benötigt auf anchor/variant_low/variant_high 25,30 % / 6,73 % / 4,94 % mehr
Workerzeit als L. Kosten ändern die eingefrorene Richtungsregel nicht.
Neue Seeds, andere Budgets und Paketwahl erlauben keinen ursächlichen
Verbesserungsnachweis gegenüber früheren Serien. Die frühere verfehlte
8/10-Grenze bleibt unverändert; bekannte Entwicklungssignale sind keine
unabhängige Bestätigung. U wurde hier nicht getestet und bleibt offen.

**Nächster Schritt:** den vollständigen Befund gemäß
[Leitfaden](ringdown_recovery_roadmap.md) mit der
Betreuung einordnen. Danach begründete Methodenentscheidung über unabhängige
Bestätigung auf unberührten Fällen oder Begrenzung der erreichbaren Aussage;
keine automatische weitere Iterationsstaffel, dritte Suchintervention oder
Freigabe des Rauschpiloten. Bewusste Profilübernahme in den allgemeinen
gewichteten Laufweg bleibt gesondert zu prüfen. Gemeinsame Original-/Auditablage
und unabhängig SHA-256-geprüfte Zweitkopien gemäß [Index](results_index.md)
weiter offen; GitHub-Uploads optional.

## Historisch: begrenzten Vergleich zweier Neustartpakete vorbereiten

Stand 12.11.2026, Leitfadenphase 4: PR #84 ist nach erneutem Abgleich von Head,
Basis, gezieltem KI-Review und erfolgreicher Dokumentations-CI `43206335353`
als `fbdb45003c777c878f833e08a2287b70daa00485` übernommen. Tatsächlicher
Mergebaum `ac24e3812079dd97b58e190cbbb47cb3a7aba220` entspricht dem geprüften
Head-/CI-Baum. Der Zeitkoordinaten-Ausführungsstand bleibt `91d461c`, die
frühere unabhängige Bestätigung bleibt negativ.

Auf diesem main wird `codex/restart-budget-comparison` bearbeitet; andere
Worktrees bleiben erhalten. [Plan](restart_budget_plan.md), Konfiguration,
32 neue Seeds, Eingaben und Erzeuger sind **vor Implementierung** in
`2cb96a7fef73a05e6c45564292dbce2c3d7f1583` eingefroren. Der ganze NPZ-Bytestrom
ist identisch zur bisherigen physikalischen Eingabe: zwölf Arrayrollen,
8.164 Werte, einschließlich des vorher gebundenen Zusatzrasters.

- **Beschlossener Umfang:** 4 × 1.000 gegen 2 × 2.000 auf denselben drei bekannten
  Entwicklungssignalen, zwei/zwei/vier Blöcke, 48 frische Suchen und 16 Paketausgaben.
  Gemeinsame ursprüngliche Zeit t, lokal 300/5 und übrige Optionen unverändert.
  Erste zwei Seeds eines Blocks in beiden Armen, jeweils eigenständige frische
  Aufrufe. Keine historische Übernahme oder Checkpointfortsetzung.
- **Vorabprüfung:** Generator bytegleich reproduziert, 32 verschiedene Seeds
  gegen 1.498 vorhandene positive 31-Bit-Tokens disjunkt; alle Input-/Rasterbits
  und unveränderter globaler RNG-Zustand geprüft. KI-Methodencheck ohne
  korrekturbedürftige Befunde; Richtungsregel zusätzlich über alle 291.600
  zulässigen Zählwertkombinationen vollständig und widerspruchsfrei abgeglichen.
- **Umsetzung:** begrenzter neuer Runner mit unverändertem nativen Worker,
  vorhandener Paketwahl, Bewertung, Herkunfts-/Fehler-/Kosten-/Archivverträgen.
  Jedes Paket liefert genau eine Ausgabe; sämtliche Mitglieder, Ausfälle und
  Kosten bleiben erhalten. Gemeinsame Entwicklungsentscheidung erst nach
  vollständiger lesender Gesamtverifikation. Keine 8/10-Grenze und kein Pooling.
- **Eigene Prüfung auf `75065edb656736fef27273755f33a9b785416d42`:** vollständige
  Python-Suite **3.525 Fälle bestanden** in 317,80 s, darunter 165 neue gezielte
  Plan-/Paket-/Bridge-/Veröffentlichungsgegenfälle. Ruff, Formatprüfung von
  306 Dateien, 104 Markdown-Dateien samt lokalen Linkzielen und Diffprüfung
  bestanden. **Zwölf kleine native Worker** auf zwei künstlichen Signalen
  regulär mit je einer beziehungsweise zwei Iterationen abgeschlossen;
  vier Paketausgaben, beide Einzelverifikationen und gemeinsame lesende
  Verifikation bestanden. 102 gebundene Quellen einschließlich sämtlicher
  52 Python-Paketdateien am sauberen Head geprüft. Verlustcallbacks 85.038
  und 62.355; gemessene Abschnittsaufrufe 612,968 s und 602,772 s.
  Keine wissenschaftliche Serie ausgeführt.
- **Gezieltes KI-Code-/Methodenreview:** Head `75065ed` gegen Basis `fbdb450`,
  keine korrekturbedürftigen Befunde im geprüften Umfang. Sieben zusätzliche
  Gegenprüfungen bestanden, darunter sämtliche 291.600 zulässigen Zählwert-
  kombinationen gegen die tatsächliche Richtungsregel, benachbarte Binary64-
  Verluste bei allen Mitgliedsreihenfolgen, L-Teilausfälle und späte Quellenänderung
  nach Rückkehr der Veröffentlichung. Ergänzend 60 gültige Requests, 240
  abgelehnte Mutationen und fünf geladene Bridge-Kontexte geprüft; keine Fits dafür.
- **CI-Frist:** nur der native Job erhält 90 statt 75 Minuten. Der bisherige
  Job benötigte zuletzt knapp 56 Minuten, der neue lokale technische Vorlauf
  zusätzlich gut 20 Minuten ohne seine separaten Verifikationsaufrufe.
  Die eingefrorenen wissenschaftlichen Fristen und sämtliche alten Prüfblöcke
  bleiben unverändert. Nach dieser Friständerung zusätzlich alle 211 CI-Fälle,
  Ruff/Format, Dokumentations- und Diffprüfung bestanden.
- **Nächster Schritt:** vollständige Ready-CI vor einer Übernahme abschließen.
  [Manjaro-Befehle](restart_budget.md) für Vorlauf, drei Abschnitte, Fortschritt
  alle zehn Sekunden, lesende Gesamtverifikation und Archivierung sind
  dokumentiert. Wissenschaftliche Serie separat nach geprüfter Übernahme;
  grobe Orientierung 5–6 Stunden, keine Garantie aus gleichen Iterationssummen.
- **Weiter offen:** unabhängige Bestätigung auf unberührten Fällen, bewusste
  Profilübernahme in den allgemeinen gewichteten Laufweg und spätere Entscheidung
  zum Rauschpilot. Original-/Auditarchivablage und unabhängig geprüfte Zweitkopien
  gemäß [Index](results_index.md); aus dieser Vorbereitung entstehen keine
  wissenschaftlichen Archive oder Sicherungsnachweise.

## Historisch: Zeitkoordinatenserie geprüft, Befund gemischt

Abgleich vom 12.11.2026, Leitfadenphase 4: [PR #83](https://github.com/craexxn/ringdown-sr/pull/83)
ist nach vollständiger [Ready-CI 43168577591](https://github.com/craexxn/ringdown-sr/actions/runs/43168577591)
mit 3.359 Pythonfällen und sämtlichen nativen Prüfblöcken als
`91d461cf9c08c07b7fdb8ddae5ad4b207135bc67` übernommen. Dies ist zugleich der
tatsächliche saubere wissenschaftliche Ausführungs- und lesende Prüfstand.
Die Ergebnisdokumentation entsteht auf `codex/time-coordinate-results` ab dieser
Basis; sie ersetzt den Ausführungscommit nicht. Der
[Originalbefund 001](time_coordinate_results_manjaro_001.md) ist vollständig
lesend bestätigt; der eingefrorene Plan und die negative frühere Bestätigung
bleiben unverändert.

- **Original:** `time-coordinate-manjaro-001.tar.gz`, 9.658.389 Bytes,
  SHA-256 `0d4a662010ad90ae3119a20154b7a39e839b1fbe61cb0adffdbedf51ee6ab4b9`
  bestätigt. 1.212 reguläre Dateien mit 72.035.452 entpackten Dateibytes:
  drei wissenschaftliche Abschnitte, Aufrufmessungen, Gesamtverifikation und
  technischer Manjaro-Vorlauf einschließlich Einzel-/Gesamtprüfungen.
- **Tatsächliche Prüfung:** unveränderter vollständiger CLI-Verifikator am
  exakten sauberen Ausführungscommit bestanden: 16 wissenschaftliche Zellen,
  null neue Suchaufrufe; alle drei wissenschaftlichen Exportdateien bytegleich
  zum gelieferten Export. Vier technische Worker sowie beide Einzelprüfungen
  und die gemeinsame Verifikation ebenfalls bestätigt, ihre neun Exportdateien
  bytegleich. 100 gebundene Quellen einschließlich aller 50 Python-Paketdateien
  geprüft; abschließende Dateihashes und Originalarchiv unverändert.
  Keine neuen Fits oder wissenschaftlichen Suchläufe für diese Auswertung.
- **Ergebnisdokumentation:** 102 Markdown-Dateien samt lokalen Linkzielen und
  Diffprüfung bestanden. Nur README und Markdown-Dokumentation geändert;
  eingefrorenes Protokoll, Eingaben, Implementierung und historische Berichte
  unverändert. Die frühere vollständige technische Abnahme bleibt ihrem
  PR83-Baum zugeordnet; keine erneuten nativen Suchen für die Statuspflege.
- **Befund:** auf anchor/variant_low/variant_high erreicht T 2/2, 2/2, 1/4 A,
  davon 0/2, 2/2, 1/4 mit gültiger Originalfamilie. U erreicht 2/2, 1/2, 3/4 A,
  davon 0/2, 0/2, 2/4 gemeinsam. Alle 16 geplanten Suchen abgeschlossen,
  keine Ausfälle. Die eingefrorene Richtungsregel ergibt `mixed`: Gewinn auf
  der hohen und Verlust auf der niedrigen Variante, auch beim reinen Kurvenendpunkt.
  Keine gepoolte Erfolgsquote und keine allgemeine Übernahme einer Koordinate.
- **Beweis- und Frontgrenzen:** sechs ausgewählte U-Kompositionen überschreiten
  die unveränderte 20-Knoten-Prüfgrenze, darunter vier A- und zwei B-Ausgaben.
  Ihre Familiennachweise sind ungeklärt, weder widerlegt noch als zusätzliche
  Erfolge zu zählen. 188 gespeicherte Endfrontkandidaten lesend nachgerechnet;
  in keiner der fünf Fronten mit Nicht-A-Auswahl eine alternative A-Kurve.
  Dies ist kein vollständiges Evolutionsprotokoll. Bewertungsregeln und
  Ressourcen unverändert; neue Parameterübereinstimmungen `not_assessed`.
- **Kosten:** alle vorgesehenen Kostenfelder bekannt; separate JIT-Kosten und
  ein nativer Gesamt-Evaluationszähler nicht beobachtet. U benötigt je Signal rund 10–15 % weniger
  Workerzeit und 12,51–15,45 % weniger native Verlustcallback-Aufrufe.
  Gemessene vollständige Abschnittsaufrufe zusammen 8.734,817 s, rund 2 h 26 min,
  ohne Abschnittspausen, technischen Vorlauf und spätere Gesamtverifikation.
  Überlappende Fit-/Worker-/Aufrufzeiten nicht addieren; keine Laufzeitgarantie
  und kein Ausgleich des verlorenen Kurvenerfolgs durch geringere Kosten.
- **Nächster abgegrenzter Schritt:** den gesonderten Vergleich 4 × 1.000 gegen
  2 × 2.000 vor Implementierung einfrieren. Für seine Vorbereitung bleibt T
  die gemeinsame Referenzkoordinate beider Arme auf allen Signalen. Das isoliert
  die Budgetaufteilung; es behauptet keine Überlegenheit von T und verwirft U
  nicht endgültig. Neue Seeds, Paketwahl, Kosten-/Ausfallregeln und Umfang
  gesondert festlegen, keine automatische Ausführung. Kein unmittelbarer
  Rauschpilot; spätere Bestätigung braucht unberührte Fälle, der allgemeine
  gewichtete Laufweg bleibt vor dem Pilot gesondert abzugleichen.
- **Offen:** Dokumentations-CI und separate Übernahme des Ergebnisberichts. Originalarchiv
  und Audit dauerhaft im gemeinsamen Archivordner plus unabhängiger Zweitkopie
  erhalten, beide SHA-256 prüfen und tatsächliche Ablage-/Sicherungsangaben im
  [Ergebnisindex](results_index.md) bestätigen. Vorliegendes Uploadarchiv und
  lesende Verifikation belegen noch keine unabhängige Sicherung.

## Historisch: Zeitkoordinatenvergleich lokal geprüft, vollständige CI ausstehend

Stand 12.11.2026, Leitfadenphase 4: PR #82 ist einschließlich retrospektiver
Kombinationsdiagnose als `94e15c5bb782028e3ac3d89252185e2d2e03d655` übernommen.
Head `13271fa`, Basis `c3da991` und Dokumentations-CI `43165368707` vor Übernahme
abgeglichen; Mergebaum `357371dc0dece717ddb2a1014df379ad6b99d24f` entspricht dem
geprüften CI-Baum. Die zusätzliche KI-Gegenprüfung bestätigt 9/10, 10/10, 7/10
gemeinsame Erfolge der nachträglichen Vereinigung, keine neue Auswahlstrategie.
Die negative ursprüngliche Bestätigung bleibt erhalten.

Auf diesem main entsteht `codex/time-coordinate-comparison`, andere Worktrees
bleiben erhalten. [Plan](time_coordinate_plan.md), acht disjunkte Seeds,
unveränderte physische Eingaben und exakt gedehnte Zeitachsen sind vor der
Implementierung in `a77ee404d5d226544c6643d8500a9415631d9e16` eingefroren.
Generator und erneuter Bytevergleich bestehen; alle zwölf Originalarrayrollen
bleiben unverändert, 2.041 Koordinatenwerte exakt-rational geprüft und bitgleich
zurückgerechnet. Gezielter KI-Methodencheck fand im Entwurf einen Einheitenwiderspruch:
Der unveränderte Worker setzt `X_units=["s"]`. Vor Einfrieren korrigiert auf
dimensionslosen Faktor 32 und gedehnte Zeit weiterhin in Sekunden; endgültige
Passagen gegengeprüft. Kein zusätzlicher Eingriff in den nativen Suchpfad.

- **Umfang:** 16 frische Suchen, 2/2/4 gepaarte Blöcke auf anchor/variant_low/variant_high,
  jeweils 1 × 2.000 in T und U, lokal 300/5. Die drei Signale gelten künftig als
  Entwicklungswissen, keine erneute unabhängige Bestätigung durch neue Seeds.
- **Umsetzung:** eigener begrenzter Runner mit vorhandenen Worker-, Quellen-,
  Fehler-, Kosten- und Veröffentlichungsverträgen; physische Modelle getrennt
  von ursprünglichem Baum und nativer Auswahl. Beide Suchdateien vor erstem Fit
  gebunden. Kein Tuning historischer Erkenner; zu große Kompositionen bleiben
  ausdrücklich ungeklärt und werden gesondert gezählt.
- **Eigene Prüfung auf `0af8c83edb3ef1af2d7f3b8793d44517f69cbaa5`:**
  3.359 Repository-Pythonfälle bestanden, darunter 137 gezielte neue Gegenfälle;
  Ruff, Format, 101 Markdown-Dateien samt lokalen Linkzielen und Diffprüfung
  bestanden. Vier kleine native Worker auf zwei künstlichen Signalen regulär
  mit je zwei Iterationen abgeschlossen; beide Einzelverifikationen und
  gemeinsame lesende Verifikation bestanden. Keine wissenschaftliche Serie.
  Der erste Gesamttest vor dem Implementierungscommit erkannte die noch nicht
  in Git gebundenen neuen Paketquellen und wurde abgebrochen; nach Commit
  vollständiger Erfolg ohne gelockerten Vertrag.
- **Separates KI-Review:** vollständiger neuer Laufweg gegen main `94e15c5`,
  keine korrekturbedürftigen Befunde im geprüften Umfang. 137 gezielte Tests
  separat bestanden; zusätzlich T-Auswertung für 110 historische Kandidaten
  aus neun Originalfronten mit unverändertem Bewertungsweg abgeglichen:
  Identität, Kurven-/Zusatzrasterfehler sowie Struktur-/Restbefunde gleich,
  ausschließlich neue ausdrückliche Modellbindungen ergänzt. Keine Fits dafür.
- **Nächster Schritt:** vollständige Ready-CI von
  [PR #83](https://github.com/craexxn/ringdown-sr/pull/83) vor Übernahme abschließen;
  [Manjaro-Laufweg](time_coordinate.md) mit konkreten Befehlen vorbereitet. Wissenschaftliche Ausführung
  separat nach Übernahme; erst danach eigener eingefrorener Vergleich 4 × 1.000
  gegen 2 × 2.000, dessen Koordinate anhand des Entwicklungsbefunds festzulegen ist.
  Keine neuen Archive oder Sicherungskopien allein durch diese Vorbereitung.

## Historisch: Bestätigungsserie geprüft, praktische Grenze verfehlt

Abgleich vom 12.11.2026, Leitfadenphase 6: Remote-main und tatsächlicher sauberer
Ausführungsstand sind `c3da991f389a4ec55206539ebe02a9648d4474b8` nach PR81,
mit unverändert übernommener PR80-Implementierung. Ergebnisdokumentation auf
`codex/restart-confirmation-results-pr` ab diesem Stand; andere Worktrees erhalten.
Die [Serie 001](restart_confirmation_results_manjaro_001.md) ist wissenschaftlich
ausgeführt und vollständig lesend geprüft. Die Dokumentationsübernahme bleibt
ein eigener Schritt; eingefrorene Protokolle und bisherige Berichte bleiben erhalten.

- **Original:** Drei Teile in der ursprünglichen Reihenfolge zusammengesetzt;
  81.098.904 Bytes, SHA-256
  `cc5eec6e2fd0a0407f2371c7d6b7591e84e9c2e2cc850b509ed201ba59003468`
  selbst bestätigt. 8.954 Originaldateien einschließlich aller drei Abschnitte,
  Aufrufmessungen, Gesamtverifikation und technischem Manjaro-Vorlauf erhalten.
- **Eigene Prüfung:** unveränderter CLI-Gesamtverifikator am exakten sauberen
  Ausführungscommit bestanden: 150 Zellen, 1.755 Frontkandidaten, null Suchaufrufe.
  Original-/Paketwahl, Kurven-/Familien-/Restbefunde, Domains, Quellen, tatsächliche
  Herkunft/Threads, Kosten und gemeinsame Umgebung bestätigt. Drei wissenschaftliche
  Verify-Dateien bytegleich zum gelieferten Export. Technischer Vorlauf mit sechs
  kleinen Workern und beiden Einzel-/Gesamtprüfungen ebenfalls bestätigt;
  seine neun Verify-Dateien bytegleich. Ein eigener früher technischer Leseversuch
  scheiterte am falsch geschriebenen lokalen Julia-Pfad, neuer Audit-Versuch
  erfolgreich; kein wissenschaftlicher Wiederholungslauf. Keine neuen Fits oder
  nativen Formelauswertungen; Python-/MPFR-Nachrechnung gespeicherter Ergebnisse.
- **Zusätzliche Gegenrechnung:** Paketwahl, Kostenaddition und beide Erfolgszahlen
  direkt aus Zellen; zwölf marginale Intervalle unabhängig über Binomialsummen
  bestätigt. Abschlussvergleich aller 8.954 Dateihashes und des Originalarchivs
  unverändert. Getrenntes [Auditpaket](results_index.md#lesende-verifikation-der-neustartbestätigung-001)
  mit Skripten, Exporten und Belegen erhalten.
- **Befund:** R erreicht auf anchor/variant_low/variant_high 10/10, 10/10, 4/10 A,
  davon 8/10, 10/10, 4/10 mit gültiger Originalfamilie. I erreicht 5/10, 7/10,
  7/10 A, davon 4/10, 5/10, 7/10 gemeinsam. Keine Ausfälle; alle 150 geplanten
  Suchen abgeschlossen. Die vorab beschlossene praktische Grenze ist beim dritten
  Signal verfehlt. Je Signal 22–26 % mehr Workerzeit für R, geringfügig weniger
  Verlustaufrufe; insgesamt rund 11 h 16 min gemessene Abschnittsaufrufe ohne Pausen.
  Keine allgemeine Überlegenheit oder gepoolte Erfolgsquote.
- **Nachträgliche Kombination, 12.11.2026:** Die lesend nachgerechnete
  [Vereinigung der beiden Originalausgaben je Block](restart_confirmation_results_manjaro_001.md#nachträgliche-kombination-beider-arme)
  ergibt 9/10, 10/10 und 7/10 A-/Originalfamilienerfolge; reine A-Zahlen
  10/10, 10/10 und 7/10. Bei variant_high sind alle vier R-Erfolge auch
  I-Erfolge, beide verfehlen A in Block 1, 5 und 7. Diagnose mit nachträglichem
  Wissen, keine neue verlustbasierte Auswahlmethode oder Übergangsfreigabe.
  Originalauswahlen, Protokoll und negative R-Entscheidung bleiben erhalten.
- **Beweisgrenzen:** Fünf A-Ausgaben bleiben bezüglich Originalfamilie ungeklärt;
  ihre Domains sind vollständig nachgewiesen. Drei andere, nicht A-bewertete
  Ausgaben haben offene gesamte Domainnachweise; bei zwei ist bereits eine
  Originaldefinitionslücke belegt. Keine alternative A-Kurve in den 80 Nicht-A-
  Endfronten, auch nicht innerhalb der sechs erfolglosen R-Pakete von variant_high.
  Endfronten erklären nicht den gesamten Suchverlauf. Parameter bleiben
  `not_assessed`, keine Erkenner- oder Grenzwertänderung.
- **Nächster abgegrenzter Schritt:** negative Bestätigung und Forschungsanspruch
  gemäß Leitfaden mit der Betreuung einordnen. Kein unmittelbarer Rauschpilot,
  kein nachträgliches Armwechseln oder automatischer Auftrag für zusätzliche Seeds.
  Zeitnormalisierung bleibt eine nur begründet zu entscheidende zweite Intervention.
  Allgemeines Profil und Gewichtung von Struktur- und Konstantensuche vor einem
  späteren Rauschpilot bewusst abgleichen.
- **Dokumentationsprüfung:** 99 Markdown-Dateien samt lokalen Linkzielen und
  Diffprüfung bestanden. Gezielt KI-basiert selbst geprüft: Zählungen/Paarungen,
  Domain- und Restgrenzen, Kostenbereiche, unveränderte 8/10-Regel und Zuordnung
  von Ausführung, Prüfung und Sicherung. Die ergänzende Kombinationsdiagnose
  wurde zusätzlich separat KI-basiert gegen die drei Originalberichte geprüft:
  keine korrekturbedürftigen Befunde im begrenzten Ergänzungsumfang.
  Nur sechs Markdown-Dateien geändert, kein Code, keine Konfiguration, keine
  eingefrorenen Pläne oder historischen Ergebnisberichte. Allgemeiner Default
  auf `c3da991` erneut lesend geprüft: weiterhin 20/2, Häufigkeitsschalter aus.
  Keine erneute Python-/Native-Testsuite für diese reine Ergebnisdokumentation;
  Head, Basis und passende Dokumentations-CI werden im PR zugeordnet.
- **Offen:** Dokumentations-PR separat prüfen und übernehmen; Original und Audit
  dauerhaft im gemeinsamen Archivordner sowie unabhängig gesichert erhalten,
  beide Kopien am SHA-256 prüfen und Ablagehinweise im [Index](results_index.md)
  bestätigen. Ältere technische Vorlaufbelege bleiben getrennte Lücken; für diese
  Bestätigungsserie ist der technische Manjaro-Vorlauf jetzt belegt.

## Historischer Implementierungs- und Übernahmeabgleich aus PR80/81

Abgleich vom 09.11.2026, Leitfadenphasen 5/6: [PR #80](https://github.com/craexxn/ringdown-sr/pull/80)
nach vollständiger Ready-CI, separatem übermitteltem KI-Review und ausdrücklicher
Freigabe unverändert als `f933b40e49ba70d53453b55a286d261fd403d05c` übernommen.
Mergebaum `7efb6c9b0b5b27138854a0f877c6f71cd5eb3a86` entspricht dem geprüften
Head und CI-Checkout. Die reine Statusnachführung auf
`codex/confirmation-merge-status` baut auf diesem main auf.

Entwicklungsbasis war PR79, am 09.11.2026 nach erneuter Prüfung von Head
`11e5605`, Basis `4df7eca` und grüner Ready-CI `42242152399` ausdrücklich
freigegeben und als `294f4ab79ee2e9588f9e5021b996bad726187d41` übernommen.
Sein Mergebaum `3caab0701f4a079ba9ab7a687c156aee0b738179`
entspricht dem damaligen CI-Checkout. Die Implementierung erfolgte auf
`codex/restart-confirmation`; andere Worktrees und frühere Berichte bleiben erhalten.

- **Beschlossen und eingefroren:** [Protokoll](restart_confirmation_plan.md),
  120 neue überschneidungsfreie Seeds, drei Signale, je zehn gepaarte Blöcke,
  150 Suchaufrufe in drei Abschnitten. Praktische Grenze: mindestens 8/10 A plus
  gültige Originalfamilie je Signal für R, getrennt vom direkten Methodenvergleich.
  Vor Implementierung in `2536d4e` versioniert; reine Stilkorrektur des
  Eingabegenerators in `a1f498a`, wissenschaftlicher Plan und Eingabebits unverändert.
  6.123 Eingabe-/Diagnosewerte unabhängig bei 100 Dezimalstellen geprüft,
  normierter Maximalfehler 9,48e-16 unterschritten.
- **Umsetzung:** eigener Abschnitts- und Gesamtverifikator mit dem bestehenden
  PR77-Iterationsworker für beide Arme. Herkunft, tatsächliche Threads,
  Originalauswahl, Ausfälle und Kosten bleiben gebunden. Keine Kontrollübernahme
  und keine Änderung historischer Bewertungsregeln. Gemeinsame Freigabe nur bei
  allen drei vollständig verifizierten Abschnitten; späte Änderungen widerrufen sie.
- **Lokale Prüfung:** vollständige Python-Suite auf `5761f657613bc6acddf4b93a37a07560c5ef8650`:
  3.220 Fälle bestanden. Auf demselben Stand sechs kleine native Suchen
  (je Signal zwei Zweier- und ein Dreierbudget), beide Einzelverifikationen und
  gemeinsame lesende Verifikation bestanden: `restart-confirmation-technical-local-002`,
  sechs verifizierte Zellen, null Suchaufrufe in der Verifikation, keine
  wissenschaftliche Übergangsentscheidung. Tatsächliches Profil 300/5,
  Häufigkeitsschalter, Iterationsende und Herkunft geprüft. Der erste technische
  Versuch `restart-confirmation-technical-local-001` wurde für die Korrektur der
  Abbruchgrund-Zuordnung gezielt unterbrochen: Zelle 1 fertig, Zelle 2 abgebrochen,
  Zelle 3 nicht ausgeführt; gesperrter Abschluss und Teilbelege bleiben erhalten.
- **Gezieltes KI-Eigenreview:** gegen Basis `294f4ab`; Paarung, unveränderte
  Verlustauswahl, Ausfallnenner, gemeinsame Grenze, Optionen, Quellenbindung,
  Abbruchgründe und späte Widerrufe geprüft. Reguläres Iterationsende für R und
  Bindung der erstmals gelesenen Manifestbytes korrigiert, Gegenfälle erhalten.
  Letzte Korrektur in `f23bf6db20b1c5f4570b32acbff70cd1ea3f7535`: 32 eigene
  Bestätigungsfälle plus 17 bestehende Zeitbudgetfälle bestanden. Keine weitere
  lokale Wiederholung der nativen Suchen nach dieser reinen Lesebindungskorrektur;
  die anschließende vollständige Ready-CI hat den abschließenden PR-Stand erneut
  geprüft. Ruff, Format-, Dokumentationsprüfung (98 Markdown-Dateien) und
  Diffprüfung bestanden.
  Vorbereitung bindet 97 Dateien einschließlich aller 47 Python-Paketquellen;
  44 bisherige Berichte, Pläne und Bewertungsverträge sowie historische Worker
  unverändert. Keine wissenschaftliche Bestätigungsserie gestartet.
- **Separates übermitteltes KI-Review:** Head
  `71cf6c2bc0fc3e23fb0ccddf1f3cdaca55d8a1b3` gegen Basis
  `294f4ab79ee2e9588f9e5021b996bad726187d41`; keine korrekturbedürftigen Befunde
  im geprüften Umfang. Übermittelt, bei der Übernahme nicht erneut ausgeführt:
  382 gezielte Repository-Tests und 23 zusätzliche Gegenprüfungen bestanden;
  unabhängige MPFR-Nachrechnung aller 6.123 Signalwerte mit maximalem
  amplitudennormiertem Fehler etwa 9,47 × 10⁻¹⁶, direkte Binomial-Nachrechnung
  der Intervalle, Seedabgleich und Herkunfts-/Widerrufsgegenfälle. Native Tests
  im separaten Review anhand der CI geprüft; synthetische Verifikationsartefakte
  ersetzen keine wissenschaftliche Bestätigungsserie.
- **CI und eigener Mergeabgleich:** [Ready-Lauf 42571488371](https://github.com/craexxn/ringdown-sr/actions/runs/42571488371)
  vollständig erfolgreich im Modus `full`: 3.221 Pythonfälle, sämtliche bisherigen
  nativen Prüfblöcke, sechs neue abgeschlossene Worker und Einzel-/Gesamtverifikation.
  Alle drei Joblogs selbst geprüft: Checkout
  `4e703d0260e9a8841522f26b32c35dd64a8e7fd6`, Baum
  `7efb6c9b0b5b27138854a0f877c6f71cd5eb3a86`, lokal identisch zum Review-Head.
  CI-Mergeeltern, endgültiger Merge, Head und Basis abgeglichen; keine erneute
  lokale Testausführung für die Übernahme. Repositoryseitiger Merge-Schutz war
  über den verfügbaren API-Zugriff nicht erneut bestätigbar; sämtliche
  erforderlichen Checks wurden selbst abgeglichen.
- **Nächster Schritt:** technische Vorprüfung auf Manjaro nach dem
  [Laufweg](restart_confirmation.md), dann getrennte wissenschaftliche Ausführung
  der drei vorgesehenen Abschnitte mit demselben sauberen Ausführungscommit und
  derselben numerischen Umgebung, lesende Gesamtverifikation und Archivierung.
  Für Vorlauf und wissenschaftliche Bestätigung liegen noch keine Manjaro-Belege vor.
- **Weiterhin offen:** allgemeiner späterer gewichteter Laufweg vor Rauschpilot
  ausdrücklich mit 300/5 abgleichen; Struktursuche und Konstantenoptimierung
  müssen dieselbe Gewichtung verwenden. Historische technische Vorlaufbelege,
  dauerhafte Archivablage und unabhängige Zweitkopien gemäß [Index](results_index.md).

## Historischer Ergebnisabgleich aus PR79

Abgleich vom 06.11.2026, Leitfadenphase 3: Remote-main ist nach ausdrücklich
freigegebenem PR78-Merge `4df7ecaaaed0a6d235f7db104c6982bdfcabf048`.
Eigener Dokumentationsbranch `codex/global-restart-results-002`; bestehende
Worktrees erhalten. PR #79 bündelt beide Ergebnisdokumentationen und wurde vor
der Ergänzung des Zeitbefunds wieder auf Draft gesetzt. Implementierung,
wissenschaftliche Ausführung, Quellenprüfung und Profilentscheidung bleiben getrennt.

- **Primärbeleg:** [Lauf 002](global_restart_results_manjaro_002.md) ist mit allen
  20 Zellen abgeschlossen. Empfangener Archivhash entspricht der separat
  übermittelten SHA-256. 972 Dateien einschließlich getrenntem Verify-Export,
  965 Rohmanifest-Einträge, 363 Vorbereitungsbindungen, 66 Orchestrierungsquellen
  und 154 verschiedene Git-Commit-/Dateibindungen geprüft. Tatsächlicher
  Ausführungsstand `b547bb3`, unveränderter historischer Worker `5215c5e`.
- **Eigene Nachrechnung:** Alle 20 Zellen und 190 Kandidaten mit historischen
  Python-/MPFR-Regeln bestätigt; Originalauswahl, Paketwahl, Kurven-/Familien-/
  Restbefunde, Kosten und Kontraste unverändert. Die drei neu erzeugten
  Verify-Dateien sind bytegleich zum mitgelieferten Export. Kein Fit, keine neue
  Suche und kein nativer Replay. Der ursprüngliche CLI-Versuch scheiterte an
  der fehlenden Julia-Installation vor der Zellprüfung und bleibt gesperrt.
  Der erfolgreiche Audit ersetzt nur deren Launcher durch reine Python-
  Verify-Aufrufe; unveränderte Prüffunktionen und Quellenbindungen bleiben aktiv.
- **Befund:** Referenz 1/4 A, lange Suchen 4/4 A, Pakete 4/4 A. A plus gültige
  Originalfamilie: 1/4, 3/4, 4/4; der vierte lange A-Fall bleibt formal ungeklärt.
  Die eingefrorene Anschlussregel bevorzugt Pakete wegen 8,24 % weniger
  Verlustaufrufen als lange Suchen bei gleicher A-Zahl. Workerzeit zugleich
  14,14 % höher; keine allgemeine Überlegenheit oder Beschleunigung behaupten.
  Lauf 001 und seine Abbruchkosten bleiben separat erhalten.
- **Zeitbudgetbefund:** [Lauf 001](iteration_time_results_manjaro_001.md) im vorab
  begründeten Modus `fresh_all` auf `4df7eca` abgeschlossen: acht frische Suchen,
  76 Kandidaten. 469 Dateien, 461 Rohmanifest-Einträge, 163 Vorbereitungsbindungen,
  88 Orchestrierungsquellen und 128 Git-Commit-/Dateibindungen geprüft. Eigene
  Python-/MPFR-Verifikation mit ausschließlich angepasstem Verify-Start bestanden;
  drei Verify-Dateien bytegleich. Timer, tatsächliche Threadbindung und benachbarte
  Aufrufmessung bestätigt; keine Suche und kein nativer Replay. I 4/4 A, Z 3/4 A,
  beide 3/4 A plus Familie. Z verliert einen A-Erfolg; 12,51 % weniger Workerzeit
  begründen deshalb keine Empfehlung für 400 Sekunden. Rund 66,5 Minuten
  gemessener Aufrufaufwand, genaue Messgrenzen im Bericht.
- **Nächster Schritt:** Viererpakete bleiben der Kandidat für bewusste
  Profilübernahme und vorab festgelegte unabhängige Bestätigung, anschließend
  Rauschpilot. Profil im allgemeinen Laufweg sowie unberührte Bestätigungsfälle,
  Ausfall-/Kostenregeln und praktische Grenze vor neuer Ausführung festlegen.
  Keine Wiederholung von Zeitbudgetlauf 001 und keine offene Budgetoptimierung.
  Technische Manjaro-Vorprüfungen bleiben separat noch nicht belegt.
- **Dokumentation und Prüfung:** Ergebnisbericht, README, Leitfaden, beide
  Laufwege und Index abgeglichen. 96 Markdown-Dateien mit lokalen Linkzielen
  und Diffprüfung bestanden. KI-basiertes Eigenreview der Quellenzuordnung,
  Kostenbereiche und Anschlussregel; kein zusätzlicher Agent. Code, Tests,
  Konfigurationen, eingefrorene Protokolle und frühere Ergebnisberichte bleiben
  bytegleich. Der PR führt Head, Basis und die zugehörige Dokumentations-CI.
- **Offen:** Dokumentationsänderung noch separat zu übernehmen; technische
  Manjaro-Abschlussbelege, ältere nachrangige Quellenlücken sowie gemeinsame
  Archivablage und unabhängig geprüfte Zweitkopien gemäß [Index](results_index.md).
  Beide neuen Originale und ihre gesonderten Audits liegen als Arbeitskopien vor. Keine
  wissenschaftliche Ausführung oder eigenständige Übernahme durch diesen Audit.

## Historischer Dokumentationsstand aus PR78

Abgleich vom 06.11.2026, Leitfadenphase 1 mit Durchführungspflege zu Phase 3:
Remote-main ist nach ausdrücklich freigegebenem PR77-Merge
`823732fbdc734ad11477f91074c3386a411e19de`. Dokumentationsbranch
`codex/experiment-evidence-docs` baut darauf auf; bestehende Worktrees erhalten.
PR77 blieb während seines Reviews unverändert. Bei der abschließenden
Statuspflege Implementierung, Übernahme und wissenschaftliche Ausführung trennen.

- **Bereits ausreichend zugeordnet:** die vier großen Originalserien,
  deren unveränderte ursprüngliche Bewertungen, die drei getrennten
  retrospektiven R1–R3-Anwendungen und die begrenzte Endfrontdiagnose. Die
  Berichte nennen Quellen, Methoden, negative Befunde und Aussagegrenzen;
  kein erneuter Gesamtaudit dieser Bestände in diesem Dokumentationsauftrag.
- **Neu geschlossen:** Der [Kreuzvergleichsbericht](seed_driver_crosscheck_results_manjaro_001.md)
  bindet das nachgereichte Originalarchiv an den tatsächlichen
  Orchestrierungscommit `8096ddb`, seine historischen Worker und das Protokoll.
  1.142 Dateien, 1.141 Abschlussmanifest-Einträge, 280 Commit-/Quelldateibindungen
  und beide frischen Kreuzzellen mit 18 Kandidaten lesend geprüft. Historische
  Python-Elternverifikation bestanden, Fronten/Suchmerkmale gleich, Bericht
  und Zusammenfassung bytegleich regeneriert. Keine Suche, kein Fit, kein neuer
  nativer Replay. Ursprüngliche Resultate unverändert.
- **Nachlieferungen geprüft:** [Frühe rauschfreie Serien](early_control_archive_audit_001.md)
  mit 9/6 Zellen und 28/50 Frontkandidaten; vollständige Manifeste, tatsächliche
  Herkunft und historische Python-Elternverifikation bestanden. Beide Berichte
  und Zusammenfassungen bytegleich regeneriert; negative Kurvenbefunde bestätigt.
- **Abbruch jetzt primärbelegt:** [Neustartlauf 001](global_restart_results_manjaro_001.md)
  hat 19 fertige Zellen, Zelle 20 unterbrochen, 363 Vorbereitungsbindungen und
  gesperrte Freigabe. 179 Kandidaten der fertigen Zellen mit historischem
  Python-Verifikator bestätigt; kein Serienaggregat. Teilkosten bekannt,
  Gesamtkosten und Kosten der abgebrochenen Zelle unbekannt. Lauf 002 mit eigenem Start-/Fortschrittsbeleg
  (1–2 fertig, 3 läuft, 4–20 geplant), ohne Abschluss. Technischer
  Manjaro-Vorlauf ebenfalls separat, Erfolg noch nicht übermittelt.
- **Pflege:** Leitfaden, README, Laufweg und Index auf tatsächliche Merge-/CI-
  und Ausführungsstände abgestimmt. Historische Berichte, R1–R3, eingefrorene
  Pläne, Implementierung und Konfigurationen bleiben bytegleich. Die ergänzte
  Pflegekette verwendet bestehende Detailquellen statt einer zweiten Chronik.
- **Verbleibend:** priorisierte [fehlende Belege](results_index.md#priorisierte-fehlende-belege)
  aus 002, technischem Vorlauf sowie älterer Wiederholbarkeit/Portabilität.
  Gemeinsame Archivablage und unabhängig geprüfte zweite Kopien bleiben
  unbestätigt; sechs historische TAR-Archive, zwei empfangene ZIP-Pakete und
  die gesonderten Auditpakete sind hier Arbeitskopien. Historische Quellen außerhalb dauerhafter Refs weiter sichern.
- **Prüfung dieser Dokumentation:** 94 Markdown-Dateien einschließlich lokaler
  Linkziele und Diffprüfung bestanden. Ausschließlich Dokumentationsumfang;
  bestehende wissenschaftliche Pläne und historische Ergebnisberichte
  unverändert. Keine zusätzliche Python-/Native-Gesamtsuite für reine Prosa.
  KI-basiertes Eigenreview der Quellenzuordnung, Statusaussagen und Grenzen;
  kein zusätzlicher Agent. Der PR führt Head/Basis und Dokumentations-CI.
- **Nächster Schritt:** Nach Einspielen der Nachlieferungen und grüner
  Dokumentations-CI den ausdrücklich zur Übernahme freigegebenen PR78 abschließen;
  weitere eingehende Originalbelege gezielt lesend prüfen. Lauf 002 separat abschließen
  lassen und danach seinen tatsächlichen Abschluss/Abbruch prüfen. Kein neuer
  Suchlauf und keine Versuchsplanänderung durch den Dokumentationsauftrag
  freigegeben. Die separate Mergefreigabe gilt nach vollständiger Aktualisierung
  und abschließender Prüfung.

Die folgenden Abschnitte halten konkrete frühere Implementierungs- und
Prüfstände fest. Ihre damaligen Ausblicke und offenen Punkte sind historisch;
der aktuelle nächste Arbeitsschritt steht oben. Insbesondere ist ein damals
fehlendes Archiv nicht weiterhin fehlend, wenn seine Nachlieferung oben belegt ist.

## Historischer Abgleich vor Übernahme von PR #75

Abgleich am 06.11.2026: main `16d2f40506e6dae6534f02d76f1cf2f0dfde5dd2`
enthält die ausdrücklich freigegebenen PRs #73 und #74. PR #74 wurde nach
normaler Basiseinbindung auf Head `75823a33f63fdcaac9a3afaa1f76113e88429d2f`
geprüft; sein Dateibaum `c3b24e575cd45a869004b7900a1fb4038820492d` entspricht
dem Merge und tatsächlichen CI-Checkout `a7bb10b086e15cc54a0a6c5ba70c06e503e97b89`.
[Dokumentations-CI 42178841264](https://github.com/craexxn/ringdown-sr/actions/runs/42178841264)
erfolgreich: 85 Markdown-Dateien, `mode=docs`, beide erforderlichen Jobs grün,
native Prüfungen planmäßig übersprungen. Index und Archivregel blieben bei der
Konfliktauflösung bytegleich; Code/Verträge entsprachen main nach PR #73.

## Übernommen: Zeitbudgetvergleich und PR76

- **Entwicklungsbranch/Basis:** `codex/iteration-time-budget`, eigener Worktree; main nach
  ausdrücklich freigegebenem PR76-Merge `b547bb3b1753235960cc0654f8cebd747fc1b2f3`
  normal eingebunden. PR #77 nach separatem KI-Review und vollständiger CI
  ausdrücklich freigegeben und als `823732fbdc734ad11477f91074c3386a411e19de`
  übernommen; gebündelte Veröffentlichungsvorbereitung ebenfalls enthalten.
- **PR77-Abnahme:** Head `a5bde840a8834cdb05b8cca4ee37e7fb13aceeaa`, Basis
  `b547bb3b1753235960cc0654f8cebd747fc1b2f3` vor Merge erneut abgeglichen.
  [CI 42208699044](https://github.com/craexxn/ringdown-sr/actions/runs/42208699044)
  vollständig erfolgreich: 3.188 Pythonfälle, alle nativen Blöcke und Abschluss.
  Logs aller drei Jobs selbst geprüft: Checkout
  `c42a168406a1b797a2ecddb901f73153ca8b7a23`, Baum
  `0db89e0a9c5a4a81035289aff3cbb12521db0213`, identisch zum Head und Merge.
  Das separate übermittelte KI-Review meldet keine korrekturbedürftigen Befunde
  im geprüften Umfang, 349 gezielte Repositoryfälle und 13 zusätzliche
  Gegenprüfungen. Diese Tests bleiben übermittelte Nachweise; native Prüfungen
  dort anhand CI geprüft, Veröffentlichungs-/Historienaudit nicht reproduziert.
- **PR76-Abnahme:** Head `66ec4238f39edbbc2a71bb4e984571e41531e7ab`, Basis `2f9fff0`.
  [CI 42196112043](https://github.com/craexxn/ringdown-sr/actions/runs/42196112043)
  vollständig erfolgreich: 3.137 Pythonfälle, alle nativen Blöcke und Abschluss.
  Joblogs aller drei Jobs selbst geprüft: Checkout
  `4dad7d828d2593e027681db7d2f672660ef9673f`, Dateibaum
  `d472aff4ca67c6696865a1575366a57fc1085297`, identisch zum Head und Merge.
  Das übermittelte gezielte KI-Nachreview bestätigt beide P2-Korrekturen mit
  154 Repositoryfällen und 21 zusätzlichen Gegenprüfungen; diese Prüfungen
  bleiben übermittelte Nachweise, keine hier erneut ausgeführte Nachreviewserie.
- **Vorabfestlegung:** [Zeitbudgetprotokoll](iteration_time_budget_plan.md) und
  [Konfiguration](../data/iteration_time_protocol.json) vor Implementierung und
  vor Sichtung wissenschaftlicher PR76-Ergebnisse; solche Ergebnisse liegen
  hier weiterhin nicht vor. Alle vier I wiederverwenden oder alle vier frisch,
  keine qualitätsabhängige Teilübernahme. Kontrollarm mangels Originalarchiv
  unbestätigt. PR76 bleibt eine separat auszuführende Serie; ihr inzwischen
  übermittelter Ausführungsstand steht im aktuellen Abschnitt oben.
- **Selbst geprüft:** Timerquellen von PySR 2.6.0/SymbolicRegression 2.5.1:
  Uhrstart nach Aufwärmzyklen, kooperative Prüfung am Schleifenende, Überschreitung
  möglich. Historische Fitzeit 2.001,72272/5 = 400,344544 Sekunden;
  keine Gleichsetzung mit interner Suchzeit oder Gesamtkosten. Bei effektivem
  `warmup_maxsize_by=0.0` entfällt die iterationsabhängige Größenaufwärmung;
  native Präfixgegenprüfung mit ausdrücklich gebundenen Julia-/GC-Threads
  und CPU-Modell-/Affinitätsbelegen bestanden.
- **Implementiert:** Eigener Zeitworker und native Profil-/Timerprüfung,
  vollständiger 8-/4-Aufrufplan, konservativer Kontrollimport, getrennte reale
  Kosten und Stopgründe, unveränderte Bewertungen und lesende Verifikation.
  [Manjaro-Laufweg](iteration_time_budget.md) mit konkreten Befehlen und Artefakten.
  Historische Worker, Bewertungsverträge und beide eingefrorenen Protokolle bleiben
  unverändert. Keine wissenschaftlichen PR76-Ergebnisse zur Bewertung geöffnet.
- **Selbst geprüft:** Implementierungsstand
  `71118e7a9a6c5972ef0a5467af5dd2c936eb4239` gegen main
  `b547bb3b1753235960cc0654f8cebd747fc1b2f3`: vollständige Python-Suite mit
  **3.188 Fällen** in 307,14 s bestanden; darin 317 gezielte Fälle für Budget,
  Kontrollimport, Ausfälle, Kosten, späten Widerruf und CI. Ruff, Format
  (265 Dateien), Dokumentationsprüfung (91 Markdown-Dateien) und Diffprüfung
  bestanden. Die Hashes sämtlicher bisherigen CI-Prüfkommandos bleiben erhalten.
  Drei frische native Präfixe stimmen über vier Populationsschritte einschließlich
  Populationen, Hall of Fame und Callbackzählern überein. Neun native
  Ein-Prüfpunkt-Gegenfälle bestehen: je Profil unveränderte Uhr akzeptiert,
  Vorwärts-/Rückwärtssprung abgelehnt. Vier weitere technische Worker auf acht
  Punkten `y=1+t` bestehen: Iterationsende, reguläres Zeitende, Reserveende,
  identische wiederholte Iterationsfront. Gesamtaufrufmessung und anschließende
  lesende Verifikation aller vier Zellen mit `search_calls=0` bestanden.
- **Gezieltes KI-Eigenreview:** Vorbereitung, Herkunft, Ausfallgrenzen,
  Kontrollübernahme, Timersemantik, Kosten, Auswahl und Veröffentlichungsabschluss
  am genannten Implementierungsstand geprüft. Es fand zunächst eine Lücke in der
  Uhrsprungprüfung vor der ersten nativen Zeitprüfung. Beide Zeitrichtungen wurden
  als Gegenfälle reproduziert und durch einen gemeinsamen Messbeginn vor Eintritt
  in die Hauptschleife korrigiert; lesende Verifikation rechnet die Differenz nach.
  Nach Korrektur und den genannten Gegenprüfungen keine weiteren
  korrekturbedürftigen Befunde im geprüften Umfang. Kein zusätzlicher Agent;
  dies ist keine unabhängige wissenschaftliche Bestätigung.
- **Offene Quellenlücke:** Wissenschaftliches PR76-Archiv liegt hier noch nicht vor.
  Das vorhandene Format belegt tatsächliche native CPU-/Julia-/GC-Threadbindung
  nicht vollständig. Ohne Originalbelege keine Wiederverwendungsfreigabe und
  keine nachträgliche Ergänzung vermeintlicher historischer Messungen.
- **Technischer Abschluss erreicht:** Ready-CI und Checkout/Dateibaum von
  [PR #77](https://github.com/craexxn/ringdown-sr/pull/77) sind geprüft, Merge
  ausdrücklich freigegeben und erfolgt. Wissenschaftlicher Zeitbudgetlauf bleibt
  ein separater Schritt nach ausdrücklicher Moduswahl auf Manjaro; keine solche
  Serie in Cloud/CI. Keine Kontrollwiederverwendung ohne geeignete Originalbelege.

## Ergänzung in PR #77: Veröffentlichung vorbereiten

Stand: 06.11.2026; die Veröffentlichungsvorbereitung wird auf ausdrücklichen
Bündelungsauftrag in `codex/iteration-time-budget` ergänzt. Integrationsbasis
ist `1aeedcce6a0f6c5683b2c4176161e14ed83ffa6d`; das dort eingefrorene
Zeitbudgetprotokoll und seine Konfiguration bleiben bytegleich.

- Organisatorischer Folgeauftrag zur Quellen-/Archivpflege in Leitfadenphase 1:
  Git-Historie und GitHub-Oberflächen lesend auf Veröffentlichungsbedarf prüfen,
  kleine Dokumentationskorrekturen und die ausdrücklich gewählte MIT-Lizenz
  mit Copyright 2026 Gregor Hubmann vorbereiten.
- Konkrete Fundstellen, Snapshot, Grenzen und offene Einstellungen stehen im
  [Veröffentlichungsbefund](publication_review.md). Rohdaten der Prüfung liegen
  außerhalb des Repositories; keine vertraulichen Fundwerte werden kopiert.
- Diese Ergänzung ändert keinen wissenschaftlichen Code, keine Eingabedaten,
  eingefrorenen Pläne, Bewertungsverträge oder Originalergebnisse. Keine Suche,
  Historienbereinigung, Sichtbarkeitsänderung oder eigenständige Übernahme.
- Die neue Root-Datei `LICENSE` verlangt nach unveränderter CI-Klassifikation
  die vollständige Abschlussprüfung. Sie wird mit der Zeitbudgetimplementierung
  in PR #77 gebündelt; Draft-Prüfungen allein sind keine technische Freigabe.
  Prüfnachweise mit Bezugsstand und tatsächlichem Checkout werden im PR geführt.

## Historischer Entwicklungsstand: globale Neustarts, Leitfadenphase 3

Die folgenden Angaben dokumentieren die Entwicklung vor der PR76-Abnahme.
Die abgeschlossene CI, das Nachreview und die Übernahme stehen im aktuellen
Abschnitt oben; frühere nächste Schritte sind damit erledigt.

PR #75 ist nach ausdrücklichem Mergeauftrag als
`2f9fff00c24a72f644dc42816b6a05aa87e392f0` übernommen. Head
`6815625d55f3e1285e24ec41798521fca9226f0d`, Basis `16d2f40`, tatsächlicher
CI-Checkout `cd3fb28a8297865a5707aeb0c2eba3b706baeff8`: Dateibaum jeweils
`b2e18c5a45f7e9c57084c1f2f23bce305851f7f9`.
[Dokumentations-CI 42181071072](https://github.com/craexxn/ringdown-sr/actions/runs/42181071072)
bestand vollständig im Dokumentationsmodus mit 86 Markdown-Dateien.

- **Branch/Basis:** `codex/global-restart-comparison`, neuer main `2f9fff0`
  normal eingebunden. [PR #76](https://github.com/craexxn/ringdown-sr/pull/76)
  auf main; nach externem KI-basiertem Review erneut in Draft korrigiert,
  aktueller Ready-CI-/Reviewstand im verlinkten PR. Keine wissenschaftliche Serie
  ausgeführt.
- **Vorab festgeschrieben:** [Protokoll](global_restart_comparison_plan.md) und
  Seed-/Rasterkonfiguration in `b00fc4a0a5a5a90e7d72f45d2b27788d1fd1585a`, vor
  Implementierung. 20 frische Aufrufe; 16-Aufruf-Wiederverwendung nicht gewählt,
  weil die konkrete künftige Ausführungsumgebung noch nicht abgeglichen ist.
  Alle Seeds, 1.024 unabhängige Punkte, Auswahl-/Ausfall-/Kosten- und
  Anschlussregeln sind gebunden. Frische 2.000 sind keine Fortsetzung.
- **Umsetzung:** vorhandener unveränderter Staffelworker und Einzelzellenadapter,
  Vorbereitung aller Zellen vor dem ersten Fit, getrennte Originalausgaben und
  eine verlustbasierte Paketauswahl, lesende Prüfung nativer Nachweise mit
  Python-/MPFR-Nachrechnung und bestehende
  widerrufbare Bewertungsveröffentlichung. Laufweg und erwartete Artefakte unter
  [Bedienung](global_restart_comparison.md). Historische Verträge unverändert.
- **Prüfstand während Entwicklung:** auf `85cf9de87bb4f4269a8924d62bff419e0c016112`
  3.089 Pythonfälle in 325,71 s bestanden; drei echte technische Worker mit
  2/3/2 und identischer Wiederholungsfront sowie lesende Verifikation aller drei
  Zellen bestanden. Keine wissenschaftliche Suche. Technischer Umgebungscheck
  erfolgreich. Die Cloud-Pythonbibliothek erforderte
  einen expliziten vorhandenen `JULIA_PYTHONCALL_LIB`-Pfad; keine Änderung der
  Projektpins oder des Launchers. Ein gezieltes KI-basiertes Eigenreview von
  PR #76 auf diesem Head gegen main `2f9fff00c24a72f644dc42816b6a05aa87e392f0`
  prüfte Vorbereitung, Auswahl, Ausfälle, Kosten und Veröffentlichungsgrenzen.
  Befunde: Vollständigkeit der Vorbereitungsliste und Bindung fehlgeschlagener
  Zellen im Verifikator nachschärfen; Beschreibung gespeicherter nativer
  Nachweise präzisieren. Entsprechende Korrekturen und Gegenfälle ergänzt.
  Kein separates unabhängiges Review und keine zusätzlichen Agenten.
- **Korrekturprüfung:** auf `804c012475b878b0b3bccdadf453daffadb1d003` alle
  20 gezielten Gegenfälle bestanden; Ruff, Format und 88 Markdown-Dateien
  bestanden. Technischer Lauf `global-restarts-technical-002`: drei native
  Worker 2/3/2, identische Wiederholungsfront, lesende Verifikation aller drei
  Zellen mit `search_calls=0` bestanden. Wiederholung wegen geänderter
  Fehler-/Verifikationspfade; keine wissenschaftliche Ausführung. Eingefrorene
  Plan-/Konfigurationshashes unverändert. Aktuelle vollständige Ready-CI und
  deren tatsächlicher Checkout/Dateibaum werden im PR nachgewiesen.
- **Externer Reviewbefund und Korrektur, 06.11.2026:** übermitteltes KI-basiertes
  Review von Head `875f2bea95a917dbd3694ac6f7a738edbae38c74` gegen Basis
  `2f9fff00c24a72f644dc42816b6a05aa87e392f0`: zwei P2-Befunde zur Einstufung von
  Wächterfehlern/Unterbrechungen als Fitfehler und zur fehlenden Bindung der
  tatsächlichen Worker-Herkunft bei Ausfällen. Beide selbst reproduziert;
  neue Gegenfälle scheiterten vor der Korrektur. Nun explizit begrenzte
  numerische/Ressourcenfehler, bestätigter Fehlerrückgabecode, phasenabhängig
  erforderliche Worker-Herkunft und Adapterhashes; auch ein Timeout darf einen
  aufgezeichneten Integritätsfehler oder Interrupt nicht verdecken.
  Lesende Verifikation verwendet dieselben Schutzprüfungen. Historische Worker,
  eingefrorenes Protokoll und Auswahl-/Bewertungsregeln bleiben unverändert.
  Selbst ausgeführt: 341 gezielte Pythonfälle bestanden; nach zusätzlichen
  Gesamtabschluss-Gegenfällen alle 59 Neustarttests bestanden, einschließlich
  gesperrter Freigabe bei allen vier Reviewgegenfällen. Ruff, Format und
  Dokumentationsprüfung bestanden. Gezieltes KI-basiertes Eigenreview der
  Korrektur ohne weitere korrekturbedürftige Befunde; kein zusätzlicher Agent.
  Die frühere vollständige CI `42185348695` gilt ausschließlich für den alten
  Head; die korrigierte Fassung benötigt eine neue vollständige Ready-CI.
- **Nächster Schritt:** nach vollständiger Ready-CI und Review eine ausdrückliche
  Mergefreigabe für PR #76; danach ist der dokumentierte Manjaro-Aufruf der
  separate wissenschaftliche Ausführungsschritt. Kein automatischer Merge/Lauf.
- **Sicherung:** alle vier bereitgestellten Originalarchive geprüft, dauerhaft
  dokumentierte Ablage und geprüfte Zweitkopien weiterhin offen. Der separate
  historische Kreuzversuch bleibt ohne hier bestätigtes Originalarchiv.

## Abgeschlossen: Leitfaden und begrenzte Endfrontdiagnose

- **Branch und Basis:** `codex/recovery-roadmap-front-diagnosis`, aktueller main
  `16d2f40` normal eingebunden. Bestehende Worktrees und Arbeiten bleiben erhalten.
- **Umfang:** Leitfadenphase 2; [Diagnoseumfang](endfront_diagnostic_001.md) vor
  Anwendung in `41e730d` festgeschrieben. Vier Originalserien, keine Suchen/Fits,
  keine neue Erkennerentwicklung. Historische Berichte, Verträge und Protokolle
  bleiben unverändert; künftige Planung im zentralen Leitfaden auf Version 2
  vom 06.11.2026 gebracht.
- **Bereits geprüft:** alle 78 Einzelauswahlen/18 Gruppen der drei Berichte,
  Zell-/Seed-/Budgetzuordnung, Klassengrenzen anhand der gespeicherten Kennzahlen,
  vier historische Planhashes und Verfügbarkeit von 50 Laufzeitdateiverweisen.
  Anschließend alle vier bereitgestellten Originalarchive an Kataloghashes,
  Manifesten und Quellenbindungen geprüft; 738 Kandidaten aus 78 Endfronten
  lesend diagnostiziert. Kein anderer A-Kandidat in den 15 erfolglosen
  Staffel-/Transferfronten, ebenso in allen 35 Nicht-A-Fronten des Bestands.
  Sieben gültige Familienmitglieder mit Klasse D in fünf bereits erfolgreichen
  Fronten; Originalauswahlen unverändert. Keine neue Suche/Fits oder native
  Julia-Replays. Befunde und Grenzen im verlinkten Diagnosebericht.
- **Nachweispaket:** `endfront-diagnostic-003-review.tar.gz`, SHA-256
  `808da23defbbb2bfe7a58e6fe15783a96725d67f306e00e89fa8e8869bb8902a`.
  Enthält Originalarchive, Scope, Diagnoseprogramm und vollständige Beweisspuren;
  Ausgabemanifest unabhängig nachgehasht. Zwei vorherige Auditansätze blieben
  gesperrt; anschließend vorhandene baumabhängige Replay-Regel korrekt angewandt.
- **Vorbereitung Phase 3:** 1 × 500, frische 1 × 2.000 und 4 × 500;
  festes 300/5, eingeschaltete Häufigkeitsschalter, allgemeine Grammatik,
  `should_simplify=false`. Zusatzraster bereits in Entwicklung, rein diagnostisch.
  Globaler Neustartvorteil bleibt Hypothese; vollständige Entscheidung aller
  ungeklärten Formeln ist keine Voraussetzung. Ausführung separat.
- **Nächster Schritt:** Diagnose-/Leitfadenpaket als Dokumentations-PR prüfen;
  konkretes Vergleichsprotokoll einfrieren und den Manjaro-Laufweg als
  überschaubaren Draft-PR implementieren. Weitere PRs nicht eigenständig mergen.
- **Sicherung:** Bereitgestellte Arbeitskopien ersetzen keine bestätigte
  Archivablage oder zweite Kopie; [Index](results_index.md) weiterführen.

Historische Übernahmen und jeweilige damalige Prüfstände:

Stand: 06.11.2026. PR #67 ist als
`8096ddb8bb6fd065eb1079c7902a2016334a6e6b` übernommen; sein Dateibaum entspricht
dem korrigierten Head `dc7f4a29a7a26516e5ea0b65bd8bc819e4f6cd71`.
Die vollständige [CI 41996715772](https://github.com/craexxn/ringdown-sr/actions/runs/41996715772)
bestand mit 2.458 Pythonfällen und allen nativen Prüfungen; tatsächlicher
Checkout `5adc2ea179aa69bec876b74a36043eb5da0d5b05` war baumgleich.
Ergebnis-PR #66 ist als
`b9636ad92ecd57b24b142f39548a7a713d0934a0` übernommen; sein Dateibaum entspricht
dem Dokumentationshead `f7070889f9ace44d0359d9e9921fb655dea4cbac`.
Transfer-PR #65 ist als
`bc4025d13b4954dee779341026d282430521686a` übernommen; sein Dateibaum entspricht
exakt dem geprüften Head `92b96ecea46191fa879244fb9497db900340afd5`.
Der Transfercheck ist mit 18 Zellen abgeschlossen und unabhängig nachgerechnet.
Ergebnis-PR #64 ist als
`d9f445f02fb147ab8d13db68bed159de68375983` übernommen; sein Dateibaum entspricht
dem geprüften Ergebnis-Head `5ae2a2cdd48193dee6303fb109d6a7698c980845`.
Implementierungs-PR #63 ist als
`5215c5e1c93f220a3f7ea59b1c37580d2f2b5ea4` übernommen; sein Dateibaum entspricht
dem vollständig technisch geprüften Head `a47a273b6531ab4600633390e1b5ece1b4f0dfe2`.
Die äußere Iterationsstaffel ist vollständig ausgeführt und unabhängig nachgerechnet.
Ergebnis-PR #62 ist als
`6d1501443f6385517c7acc19b4def869d59bd3a8` übernommen; sein Dateibaum entspricht
dem geprüften Ergebnis-Head `1037b01b4bff428fd99d08190d500258281348f8`.
PR #61 ist als
`cf04476057b95c1517e1a303f4b48fbd30545a47` übernommen; sein Dateibaum entspricht
dem abschließend geprüften Head `3fe7e7a181ba5b8d00ecbc81fe00bf62e49c2ce7`.
Der lokale Optimiererbudgetlauf ist vollständig abgeschlossen und unabhängig
nachgerechnet. PR #59 ist als
`79ff670b825efd8ba0e999edb983aec6f7e804ae` übernommen; der Dateibaum entspricht
dem geprüften Head `401ca5d79eff5a96b98bc99b89ecabd982c429e7`.
[Suchbudgetlauf 004](search_duration_results_manjaro_004.md) ist vollständig
abgeschlossen und unabhängig nachgerechnet. Wissenschaftliche Ausführung
bleibt auf Manjaro. Keine zusätzlichen Agenten.

Der Ergebnisnachtrag #60 ist inzwischen als
`f9f4bae06b8102992dc86fbfce9564ed3eed3db2` in main übernommen. Sein Dateibaum
entspricht exakt fa5758d. Die Basis wurde ohne Änderung des Implementierungs-
Dateibaums in #61 aufgenommen; dessen Zielbranch ist main.

## Übernommen: Laufzeitoptimierung nach Abschluss der drei Bewertungsstufen

Abschluss am 06.11.2026: PR #73 ist nach ausdrücklicher Freigabe als
`e28889c4013d6d4eb1725ad44f3f2a1ef844cfdf` übernommen. Sein Dateibaum
`97bdf1acb036fee76741725559149112b7c1805c` entspricht Head
`7168ae02e5e58a72f27675f8b9bd4d110528ad8f` und tatsächlichem CI-Checkout
`bd22ff0a233ec0bf76cbd5ea830fc1cdbcddb508`.
Die [Ready-CI 42166537694](https://github.com/craexxn/ringdown-sr/actions/runs/42166537694)
bestand vollständig: 3.076 Pythonfälle und sämtliche nativen Prüfblöcke.
Das übermittelte separate KI-Review meldet keine korrekturbedürftigen Befunde,
337 Repository-Tests und fünf zusätzliche Gegenprüfungen bestanden.
Geprüft wurden insbesondere synthetische Importgleichheit, reale Bindung aller
57 Quellen und späte Unterbrechungen. Das Nachweispaket fehlte dort; die
78 historischen Auswahlen und ursprünglichen Laufzeitmessungen bleiben im
separaten Review übermittelte Implementierungsnachweise. Keine Wiederholung
dieser Tests bei der Statuspflege. Der folgende Abschnitt hält die Entwicklung
und den damaligen Übergabestand fest; seine CI-/Review-Warteangaben sind erledigt.

- **Auftrag und Basis:** Nach ausdrücklicher Freigabe PR #72 als
  `de33d52aede3903a9745305b52f35c467e0d3b9f` übernommen. Dateibaum
  `90b565904b5d06c8b4df296b1308f9d333029e12` entspricht dem Review-Head
  `9d4268e162444c141f89cc2b855f8bae56021400` und tatsächlichen CI-Checkout
  `9b4bad005477d6c3a7e0bb661a6b5a14c5fbab3a`.
- **Abschluss Stufe 3:** Alle drei Jobs der
  [CI 42101166272](https://github.com/craexxn/ringdown-sr/actions/runs/42101166272)
  erfolgreich: 3.062 Pythonfälle in 325,43 s und sämtliche nativen Prüfblöcke.
  Logs und Dateibaum hier abgeglichen. Das übermittelte separate KI-Review
  meldet keine korrekturbedürftigen Befunde, 330 Repository-Tests und 23
  zusätzliche Gegenprüfungen bestanden. Diese Reviewtests wurden hier nicht
  erneut ausgeführt; die historische Anwendung wurde im separaten Review
  ohne Originalarchive nur anhand des Ergebnisberichts geprüft.
- **Branch, PR und Phase:** `codex/assessment-performance`,
  [PR #73](https://github.com/craexxn/ringdown-sr/pull/73), eigener Worktree ab
  genanntem main. Technischer Folgeauftrag zu Leitfadenphase 1, keine vierte
  Bewertungsstufe. Keine zusätzlichen Agenten und keine wissenschaftliche Suche.
- **Implementierung:** Archivbytes je Prüfzeitpunkt gemeinsam lesen; die spätere
  strikte Archivprüfung bleibt hinter den bisherigen Quellenprüfungen.
  Unveränderliche Git-Dateien ausdrücklich pro `Consumption` cachen, keine
  beweglichen Refs oder Fehler speichern. Gemeinsame kanonische Bindungen,
  geprüfte Fingerprints und Trainingsvorhersagen wiederverwenden. Reine
  Fehlerfixtures erhalten private Kopien einer vollständig erzeugten Vorlage.
  Automatische Ausführung und vollständige Integration bleiben separat geprüft.
- **Messung und Aussagegrenze:** Gleiche 77 Tests 33,79 statt 77,90 s (rund 57 %
  kürzer). Historische Archivlesevorgänge 72 → 38, Git-Dateiprozesse 413 → 388.
  Die profilierten Exporte belegen keinen Zeitgewinn; der letzte historische
  Export benötigte 11,633 statt 10,274 s, der Schema-3-Export 0,472 statt
  0,386 s. Einzelmessungen erlauben keine garantierte Laufzeit-/CI-Einsparung.
  [Vollständiger Messnachweis und Abnahme](assessment_performance.md).
- **Ergebnisgleichheit:** Code `dde3b07f3a59df78f9baeb449811ca3af5ba08dc`
  gegen Basis `de33d52`: alle vier Originalarchive erneut verifiziert,
  78 Einzelsätze/18 Gruppen und drei Schema-3-Einzelsätze/3 Gruppen unverändert.
  Einzelsätze, Zusammenfassungen und Originalberichte bytegleich; vollständige
  Berichte nur mit erwartetem Exportcommit/Quellhash-Unterschied. Beide
  Ausgabemanifeste unabhängig nachgehasht. Nachweispaket mit Originalarchiven,
  Vorher-/Nachher-Ausgaben, Profilen, Vergleichsprogrammen und Testlogs zur
  Reviewübergabe vorbereitet.
- **Prüfnachweise:** 337 gezielte Fälle bestanden, darunter 14 neue Fälle für
  Cachegrenzen, Symlinks, Größenänderungen, sämtliche Freigabezeitpunkte,
  letzte Archivprüfung nach HEAD und identische Vorhersagen. Gesamtsuite:
  3.076 Pythonfälle in 291,25 s am genannten Codestand. Ruff, Format-,
  Dokumentations- und Diffprüfung bestanden.
  KI-basierte Eigenprüfung von Quellenbindung, Cachelebensdauer, letzter
  Archivprüfung, Vorhersagewiederverwendung und Fixture-Isolation ohne offenen
  Befund. Separates Review und vollständige native Ready-CI stehen noch aus;
  die Eigenprüfung ersetzt beide nicht.
- **Grenzen und offene Entscheidungen:** Sämtliche Prüfzeitpunkte,
  Bewertungsregeln, Versionen, Beweisgrenzen und Widerrufspfade erhalten.
  Keine offene fachliche Methodenentscheidung für diesen technischen Auftrag.
  Die drei Bewertungsstufen sind abgeschlossen; keine weitere Bewertungsstufe
  ausstehend. Suchversuche bleiben ein gesonderter, noch nicht beauftragter Schritt.
- **Nächster konkreter Schritt:** Vollständige Ready-CI für den gebündelten
  PR-Head abwarten und tatsächlichen Checkout/Dateibaum prüfen; danach
  separates KI-basiertes Review. Kein eigenständiger Merge.

## Übernommen: Zusatzbewertung, Stufe 3 von 3

Die folgenden Angaben dokumentieren Entwicklung und damalige Übergabe;
Abschluss und aktuelle Fortsetzung stehen oben.

- **Übernahme und Basis:** Stufe 2 / [PR #70](https://github.com/craexxn/ringdown-sr/pull/70)
  ist als `7b7b9dfb9117b4202522cd620c90d0ec861ccc65` übernommen. Der Dateibaum
  entspricht exakt dem geprüften Head `da05b9e36a27cb5f60f0e5ff6aa8644e61b232ee`.
  Vollständige CI 42081241726 mit fünf Jobs und 2.928 Pythonfällen bestanden;
  übermitteltes gezieltes KI-Nachreview ohne neue Befunde, 83 dort bestandene Tests.
- **Übernommener technischer Auftrag:** [PR #71](https://github.com/craexxn/ringdown-sr/pull/71)
  ist nach erfolgreicher vollständiger CI und übermitteltem KI-Review ohne
  Befund ausdrücklich zum Merge freigegeben und als
  `168e27617a4145d948a47588c4ed2118437260f1` übernommen. Der Baum entspricht
  dem geprüften Head `8058647a5d3888c54251805415554682f5f2bdcb`.
  Abschlussnachweise und erste Laufzeitmessung stehen im folgenden Abschnitt.
- **Branch und Phase:** `codex/assessment-additional-terms`, eigener Worktree ab
  dem Stufe-2-main, danach normale Einbindung des übernommenen PR #71;
  Leitfadenphase 1, letzter eigener Bewertungs-PR.
  [PR #72](https://github.com/craexxn/ringdown-sr/pull/72) als Draft angelegt.
  Der Umfang ergänzt historischen Import und zukünftige Schema-3-Ausgaben.
- **Methodenbeschluss:** Alle regelbasiert erkannten Grundterme getrennt
  diagnostizieren, ohne bevorzugte Komponente. Adaptive exakte Halbierung bei
  nicht bewiesener endlicher Schranke, links zuerst, höchstens Tiefe 8 und
  256 Teilintervalle pro Grundterm; insgesamt 10.000 Analyseschritte je
  Originalformel. Bestehende Ressourcen-/Präzisionsgrenzen und getrennte
  Normierung `B/RMS(y)` bzw. `B/max|y|` übernehmen. Kein Vernachlässigbarkeits-
  schwellwert. Am 05.11.2026 ausdrücklich festgelegt; Details und Alternativen
  im [Resttermvertrag](supplemental_remainder.md) und
  [maschinenlesbaren Vertrag](../data/remainder_assessment_v1.json).
- **Vorbereitung:** Alle 17 Nutzdateien des Vorbereitungspakets gegen dessen
  vollständiges Inventar und SHA-256-Werte geprüft. Paketprogramme wurden
  nicht ausgeführt. Bestehende Algebra, Originaldomainprüfung, Exportbindung
  und vorbereitete Gegenfälle T118–T126 gelesen. Vertrag vor Implementierung
  in `9c771f4` gesichert; Kern und Exportanbindung in `92308ae` implementiert.
- **Implementierung und gezielte Prüfung:** Eigenständiger Diagnosekern,
  Quellen-/Referenzbindung und Ausgabeversion 3 ergänzen beide Exportwege.
  Vorherige Snapshots werden ausdrücklich retrospektiv ergänzt. Synthetische
  Gegenprüfungen decken unabhängige symbolische Zerlegungen, adaptive Schranken,
  verschiedene Referenznormen, Originaldomain, Budgets, MPFR-Kontext, beide
  Exportwege, fehlende Quellenbindungen und späte Resttermänderungen ab.
  Die alten Quellenfixtures wurden um die zusätzlichen Vertragsdateien
  ergänzt; Implementierung und Herkunftsprüfungen wurden dafür nicht gelockert.
- **Lokaler Gesamtnachweis vor CI-Einbindung:** Auf
  `97e02afca0591ba731fdb95f76eea4d8223cea99` bestanden 2.997 Pythonfälle
  in 359,89 s, Ruff, Format (236 Dateien), Dokumentations- und Diffprüfung.
  Reale Bindung aller 57 Vorbereitungsdateien bestanden, ohne Fit oder Suche.
- **Anwendung und separate Nachrechnung:** Vier gebundene Originalarchive,
  78 Auswahlen, 18 ursprüngliche Gruppen, Korpus `complete`. 41 bewiesene
  Restschranken, davon 40 exakt null, ein nicht verschwindender begrenzter
  Rest; 37 ungeklärte Fälle. Keine gepoolte Erfolgsquote. Originalkennzahlen,
  Kurvenklassen und die vier Stufe-2-Statusentscheidungen unverändert.
  Separate SymPy-Nachrechnung bestätigt 41 Zerlegungen; mpmath-Intervalle
  bei 640 Bit bestätigen 41 Schranken, exakte Referenzrechnungen 82 getrennte
  Normierungen. Belege, Einzelfälle und Artefakthashes im
  [Ergebnisbericht](supplemental_remainder_results_001.md).
- **Kombinierter Abschlussstand:** Auf Mergecommit
  `7a3729610673bb1aaa0e78c22b6fe698a041d923` bestanden **3.061 Pythonfälle
  in 355,37 s**, Exitstatus 0, sowie Ruff, Format (238 Dateien),
  Dokumentation (82 Markdown-Dateien) und reale Bindung aller 57 Quellen.
  Die eigene gezielte KI-basierte Implementierungsprüfung deckte die
  Herleitung aller Komponenten ohne Referenzauswahl, Originaldomain,
  vollständige Intervallabdeckung, gemeinsame Budgets, gerichtete Normen,
  ältere Snapshots und Veröffentlichung ab; kein korrekturbedürftiger Befund.
  Eine ergänzte Gegenprüfung bestätigt zusätzlich die erhaltene erste
  Schranke bei Budgetende während der zweiten Komponente: separat bestanden,
  1 Test in 1,16 s. Suchworker, Stufe-2-Beweiser, Daten, Abhängigkeiten und
  native Suchbudgets gegenüber main unverändert. Kein separater Zweitreview.
- **Offen / nächster konkreter Schritt:** Finalen Draft-Stand bündeln,
  einmalig auf Ready setzen und die vollständige serielle CI auswerten;
  danach PR #72 mit gebundenem Head/Basis/Checkout zum Review übergeben.
  Aktuelle CI-Nachweise werden im PR ergänzt, damit reine Statuspflege keine
  weitere Vollprüfung auslöst. Für die beschlossene
  Stufe 3 sind keine Methodenentscheidungen mehr offen. Ihre CI-/Review-Abnahme
  und Übernahme stehen aus. Keine vierte Bewertungsstufe beauftragt;
  spätere Suchversuche benötigen ihren eigenen Laufauftrag.

## Parallelauftrag: Ergebnisindex und dauerhafte Archivierung

Stand: 06.11.2026; technisch zu Leitfadenphase 1. PR #72 ist inzwischen als
`de33d52aede3903a9745305b52f35c467e0d3b9f` übernommen; damit sind alle drei
Bewertungsstufen abgeschlossen. Der oben stehende Stufe-3-Abschnitt dokumentiert
seine damalige Übergabe. Die Optimierung in
[PR #73](https://github.com/craexxn/ringdown-sr/pull/73) ist inzwischen
übernommen; Abschlussnachweise stehen oben.

- **Branch und Basis:** `codex/results-archive-index`, eigener Worktree ab
  `de33d52aede3903a9745305b52f35c467e0d3b9f`, nun mit main `e28889c` vereinigt.
  Reiner Dokumentationsauftrag;
  [PR #74](https://github.com/craexxn/ringdown-sr/pull/74) ist zur Prüfung offen;
  die erste geprüfte Indexfassung liegt in
  `e8694cb18418d27612dfa6fd486d5e5e2eccf192`. Die aktuelle Nachbesserung
  vereinfacht die Ablage auf Grundlage des ausdrücklichen Beschlusses vom
  06.11.2026: vorhandenen Archivordner und Backup nutzen, manuellen
  Release-Aufwand vermeiden. GitHub wird zur optionalen zusätzlichen Ablage.
- **Umgesetzt:** [Archivierungsrichtlinie](results_archiving.md) und
  [Ergebnisindex](results_index.md), verlinkt aus README, Arbeitsregeln,
  Reproduzierbarkeitsvermerk und Leitfaden. 21 Entwicklungs-/Kontrollserien,
  12 frühere Portabilitätsläufe und fünf getrennte Bewertungsartefakte erfasst.
  Tatsächliche, nur vorgesehene und fehlende Ausführungsstände bleiben getrennt.
  Auch Abbrüche und negative Ergebnisse bleiben sichtbar. Vorhandene
  Metadaten und der Serienkatalog bleiben die Detailquellen.
- **Ablage beschlossen, Sicherung offen:** Gemeinsamer Archivordner plus zweite
  gesicherte Kopie auf unabhängigem Datenträger oder im bestehenden Backup.
  GitHub-Releases und Downloadlinks sind optional. Große Archive bleiben
  außerhalb von Git, `results/` weiter lokal und ignoriert. Unveränderliche
  Originaldateien/Hashes, getrennte Fassungen sowie Code- und Bewertungsbindung
  bleiben erforderlich. Ablageorte und beide dauerhaften Kopien sind noch zu
  bestätigen; diese Dokumentationsänderung behauptet keine ausgeführte Sicherung.
- **Prüfnachweise:** Vier Originalarchive mit dem bestehenden Quellenkatalog
  abgeglichen: tatsächliche Datei-SHA-256, gespeicherter sauberer Commit,
  Berichtsformat und Laufstatus. Fünf Bewertungsarchive einschließlich
  Ausgabemanifest, Bewertungscommit und Freigabe lesend geprüft. Historische
  Berichte/Methodenquellen auf Commitrollen und Hashzuordnung geprüft;
  weitere Originalarchivaudits oder neue SR-Versuche wurden nicht ausgeführt.
  Dokumentations-/Linkprüfung für 84 Markdown-Dateien, zwölf zusätzliche
  interne Anker, Konsistenz- und Diffprüfung bestanden auf dem ersten Stand.
  Alle 25 verlinkten Commits waren dort über GitHub erreichbar. Für die
  vereinfachte Ablage bestanden erneut die Dokumentationsprüfung für
  84 Markdown-Dateien und 40 interne Anker. Die ursprünglichen
  Archiv-, Hash-, Commit- und Bewertungszuordnungen sind unverändert;
  59 Indexzeilen und sämtliche Inline-Kennungen wurden gegen den vorigen
  PR-Head `cff8da4dec3faf0348ea38429b52d086de16a3b1` abgeglichen.
  Der Diff bleibt reine Dokumentation; keine neue wissenschaftliche Auswertung.
- **Offene Angaben:** Für 19 namentlich mit Hash belegte Originalarchive sind
  dauerhafte Ablage und zweite Kopie unbestätigt; beim Kreuzversuch sind
  Hash/Originalarchiv und tatsächlicher Orchestrierungscommit offen. Frühere Läufe teils nur über Terminalnachweise
  belegt. Das ist kein abgeschlossener Archivierungsnachweis.
- **Nächster konkreter Schritt:** Dokumentations-PR prüfen. Anschließend den
  gemeinsamen Archivordner und die zweite Kopie benennen, Archive dort unverändert
  sichern, beide Kopien gegen die SHA-256 prüfen und den Sicherungsstand im
  Index bestätigen. Ein Release oder Downloadlink ist dafür nicht erforderlich.

## Übernommen: CI-Sparplan, Draft-Steuerung und serielle native Prüfung

Der folgende Abschnitt hält den Entwicklungs- und damaligen Übergabestand fest.
Abschluss am 05.11.2026: PR #71 nach ausdrücklicher Freigabe als
`168e27617a4145d948a47588c4ed2118437260f1` übernommen. Dateibaum
`3987cc46a1d219ae00d09b957386e9ba2a5f9e1f` entspricht exakt dem geprüften
Head `8058647a5d3888c54251805415554682f5f2bdcb` und CI-Checkout
`aa57d3ba413c08e61b87e0ee9e14e7080edbf016`.

Alle drei Jobs der [CI 42090756118](https://github.com/craexxn/ringdown-sr/actions/runs/42090756118)
bestanden: 2.992 Pythonfälle, sämtliche seriellen nativen Kontrollen und
vollständige Erfolgsfreigabe. Logs und Dateibaum wurden hier abgeglichen.
Das übermittelte separate KI-basierte Review meldet keine korrekturbedürftigen
Befunde; dort bestanden 204 CI-Tests, 2.000 Gate-Kombinationen und der direkte
Befehlsvergleich. Diese zusätzlichen Reviewtests wurden hier nicht wiederholt.
Gemessen: 42:40 summierte Jobminuten gegenüber 57:32 im vorherigen Volltest,
42:46 statt 25:01 bis Abschluss. Etwa 26 % weniger summierte Jobzeit in diesem
Einzellaufvergleich; keine Abrechnung oder garantierte Einsparquote.

Der Auftrag wurde am 05.11.2026 nach einer Unterbrechung ausdrücklich wieder
aufgenommen, insbesondere um unnötige Vollprüfungen während der Entwicklung
zu vermeiden. Der zuvor angehaltene lokale Python-Gesamtlauf ist kein bestandener
Nachweis; eine neue vollständige lokale Suite ist unten separat belegt.
Die inzwischen bestätigte Übernahme von PR #70 wird jetzt in PR #71 eingebunden.

- **Auftrag und Phase:** Technische Unterstützung der Leitfadenphase 1 nach
  [Abschnitten 4 und 5 des Sparplans](github_actions_savings_plan.md).
  Main-Wiederverwendung, Caches, Runnerbetrieb und Repository-Einstellungen
  sind getrennte Folgeentscheidungen. SR-Implementierung und wissenschaftliche
  Budgets werden nicht verändert.
- **Basis und Branch:** `codex/ci-draft-serial` in eigenem Worktree ab main
  `e09ab286fc853fe2991f070c4d96d9f070b55d9d`. GitHub und Fetch bestätigen
  diese ursprüngliche Basis. Nach Übernahme von PR #70 wird
  `7b7b9dfb9117b4202522cd620c90d0ec861ccc65` ohne Historienänderung eingebunden.
  Konflikte betreffen README, Leitfaden und dieses Arbeitsdokument; der
  Stufe-2-Laufzeitvertrag und alle nativen Fachprüfungen bleiben erhalten. Die gelesene
  Branchantwort meldet `protected:false` und keine erforderlichen Checks;
  eine technische Merge-Sperre ist nicht belegt. Kein eigenständiger Merge.
- **PR und zwei Implementierungsschritte:**
  [PR #71](https://github.com/craexxn/ringdown-sr/pull/71) wurde als Draft eröffnet.
  Draft-Steuerung in `faf5339960c10760a726dd0908692c8e374be7c0`, danach
  Zusammenlegung von `native-a/b/c` zu `native` in unveränderter Blockfolge
  in `c48a7eb758e32d35944bc2c487467049c71fc65e` (bisheriger Remote-Head).
  `full` und `comparison_known` binden den Prüfbedarf, `mode` die Ausführung.
  Ein erfolgreicher Draft-Schnelltest bleibt ausdrücklich ohne vollständige
  Erfolgsfreigabe. Manueller Abschluss heißt `manual-technical-checks`.
- **Lokaler Prüfstand:** 232 Steuerungstests vor der Zusammenlegung, danach
  203 Tests mit dem seriellen Job. Die kleinere Zahl folgt den auf einen Job
  reduzierten Ergebnisparametrisierungen; die Gegenfallarten bleiben erhalten.
  Alle 30 ursprünglichen Inventarschritte, Befehlsbytes, Optionen und
  blockinternen Reihenfolgen stimmen. Explizite Ausgabepfade kollidieren nicht;
  die fünf Pilotverbraucher folgen ihrem Erzeuger. Frische Temp-Verzeichnisse,
  Prozessaufrufe und historische Worktrees wurden im Code abgeglichen.
  Die vollständige lokale Suite bestand mit **2.912 Pythonfällen** in 339,18 s
  (`uv run --locked pytest -q`, Python 3.12.14, Exitstatus 0). Ruff, Format,
  Dokumentationsprüfung (78 Markdown-Dateien) und Diffprüfung bestanden.
- **Prüfung nach Übernahme von PR #70:** Der normale Mergecommit
  `eb1ec1a1d6bdf654c1cd518d0744e49a24d0600e` bindet den aktuellen main ein.
  Auf diesem gesicherten Stand bestanden **2.992 Pythonfälle in 337,88 s**,
  Exitstatus 0. Ruff, Format (232 Dateien), Dokumentationsprüfung
  (80 Markdown-Dateien) und Diffprüfung bestanden. Gegen main sind sämtliche
  SR-Quellen, Daten, Abhängigkeiten und nativen Fachprüfskripte unverändert.
  Der kombinierte Diff wurde gezielt auf Ereignis-/Gate-Regeln, vollständiges
  Befehlsinventar, Ausgabeisolation und den Stufe-2-Laufzeitvertrag geprüft;
  kein neuer korrekturbedürftiger Befund in dieser eigenen KI-basierten Prüfung.
  Der erste Lauf vor dem Mergecommit wurde nach 35 Setupfehlern abgebrochen:
  Die Herkunftsfixtures lasen die Quellenmenge aus dem alten HEAD, dem die
  gerade eingebundenen Strukturmodule noch fehlten. Ein gezielter Einzeltest
  bestätigte diese Ursache. Der vollständige Wiederholungslauf auf dem
  Mergecommit bestand ohne Änderung an Implementierung oder Prüfregeln.
- **Gezielte KI-basierte Implementierungsprüfung:** Abschließender Diff gegen
  `e09ab286fc853fe2991f070c4d96d9f070b55d9d` auf fehlerhafte Sparfreigaben,
  ungültige Ereignisse, fehlende/abgebrochene Jobs, manuelle Abschlussnamen,
  Befehlsverlust, Pfadkollisionen und Prozessisolation geprüft. Kein weiterer
  korrekturbedürftiger Befund in dieser eigenen Prüfung; kein unabhängiger
  Zweitreview. Die gemeinsame native Umgebung bleibt bis zur vollständigen
  GitHub-Abnahme offen.
- **Tatsächlicher Draft-Nachweis:**
  [42083589204](https://github.com/craexxn/ringdown-sr/actions/runs/42083589204)
  bestätigt `mode=development`, erfolgreiches `prepare` mit 2.912 Pythonfällen,
  ausdrücklich übersprungenes `native` und den absichtlich fehlgeschlagenen
  Abschluss mit eindeutiger Meldung zur zurückgestellten Vollprüfung.
  Beide ausgeführten Jobs protokollieren Checkout
  `9b1d7bfe43790d8b5ad4330caf236d135b9a5cc8` und den zum Head gleichen Tree
  `dcc45b3106e726785bd226a7c4615439fb791f25`. Der erste, überholte Draft-Lauf
  42083525019 wurde automatisch abgebrochen.
- **Ready und ausdrückliche Rückkehr zu Draft:** Einmal Ready gewählt;
  [42085186899](https://github.com/craexxn/ringdown-sr/actions/runs/42085186899)
  begann die Vollprüfung. Nach bestätigter Reihenfolge zuerst #70, dann #71
  wurde #71 wieder auf Draft gesetzt. GitHub bestätigt den Abbruch der
  Vollprüfung und den neuen Draft-Lauf
  [42086542312](https://github.com/craexxn/ringdown-sr/actions/runs/42086542312).
  Auch dieser Draft-Lauf ist anhand der Jobs und Logs geprüft: `prepare=success`
  mit 2.912 Pythonfällen, `mode=development`, `native=skipped` und absichtliche
  Abschlusssperre ausschließlich wegen der zurückgestellten Vollprüfung.
  Der abgebrochene Lauf liefert keine native Gesamtabnahme oder belastbare
  Vollprüfungsdauer. Die Statuspflege wurde bis zum jetzigen Basisabgleich
  lokal gebündelt; kein zusätzlicher Push nur zur Statuspflege.
- **Abnahme und nächster Schritt:** PR #70 ist nach gezieltem Nachreview ohne
  neue Befunde übernommen. Nach dem Basisabgleich und den lokalen Prüfungen
  PR #71 erneut Ready wählen. Die
  abschließende Vollprüfung muss den kombinierten Stand vor dessen Übernahme
  bestätigen; zwei grüne Einzel-PRs auf der alten Basis ersetzen diesen
  Nachweis nicht. Laufzeitmessung am ohnehin nötigen vollständigen Lauf,
  kein zusätzlicher Messlauf und kein eigenständiger Merge. Der erste
  Main-Lauf bleibt vollständig; Wiederverwendung ist getrennte Folgearbeit.
- **Fortsetzung Zusatzbewertung:** PR #69 und Stufe 2 in
  [PR #70](https://github.com/craexxn/ringdown-sr/pull/70) sind übernommen.
  Geprüfter Head von PR #70:
  `da05b9e36a27cb5f60f0e5ff6aa8644e61b232ee`. Der dortige P2 ist in
  `0f3b9222d90b5995394bd36b5cef2bbe66937ce7` korrigiert; 385 gezielte Tests
  bestanden und die vier Strukturstatus aller 78 Originalauswahlen blieben
  unverändert. Die [CI 42081241726](https://github.com/craexxn/ringdown-sr/actions/runs/42081241726)
  bestand mit allen fünf Jobs, 2.928 Pythonfällen und allen nativen Kontrollen.
  Alle Joblogs bestätigen Checkout `1602f76f219d619ac76782ff293afe1effb23dcb`
  und den zum Head gleichen Tree `dd606e43264247f96a8210c973e2f0e28c80f19e`.
  Beide Stufe-2-Exporte und die historischen Miniworker bestanden; die reale
  lokale Bindung aller 53 Vorbereitungsdateien bestand am finalen Head.
  Das übermittelte gezielte KI-basierte Nachreview desselben finalen Heads
  gegen `15d8f13a269f1f1905ca10aebd59b134747682b7` bestätigt die Behebung
  ohne neue Befunde: **83 dort ausgeführte Tests**, einschließlich der vier
  ursprünglichen Gegenfälle. Innere und beide Randlücken bleiben bei ungeklärter
  Originaldomain ungeklärt; belegte Pole und beide Exportwege bleiben korrekt.
  Diese 83 Fälle sind ein übermittelter Nachweis, keine hier erneut ausgeführte
  Testsuite. Head, Basis und alle fünf erfolgreichen CI-Jobs wurden erneut mit
  GitHub abgeglichen. Kein weiterer Nachreview für diesen unveränderten Stand
  erforderlich. **Stufe 3, quantifizierte Zusatzterm-Diagnose, beginnt nach
  Start der vollständigen CI von PR #71; Methodenentscheidungen bleiben offen.**

## Übernommen: Zusatzbewertung, Stufe 2 von 3

Die folgenden Stufe-2-Angaben dokumentieren die damalige Übergabe;
der bestätigte Abschluss und die aktive Stufe stehen oben.

- **Phase und Umfang:** Leitfadenphase 1, Bewertungsstufe 2: exakte
  Familienerkennung, Originaldefinitionsbereich und stetige Fortsetzung als
  gemeinsames, getrenntes Bewertungsverfahren. Stufe 3 bleibt ausstehend.
- **Bestätigte Übernahme:** PR #69 ist als
  `e09ab286fc853fe2991f070c4d96d9f070b55d9d` übernommen. Sein Dateibaum
  `2e73cb834771e9cc803ff3a8093ebc6f1f7e2388` ist gleich dem geprüften Head
  `360458ec5b14ec9021d24810cdae1e6ab9544251`. GitHub-Status und gefetchter
  Hauptbranch wurden abgeglichen; keine offenen PRs beim Einstieg.
- **Abschluss Stufe 1:** Die übermittelte KI-basierte Gegenprüfung des genannten
  Heads gegen `0fea3a59f194f39e3286936d84d1a7f464cab31d` bei PR-Basis
  `46da82ec7bfe24614e0b3fc3203258535343d848` fand keine korrekturbedürftigen
  Befunde. Alle drei P2 sind behoben. Übermittelt wurden 92 bestandene
  Repository-Tests, elf bestandene Review-Gegenfälle und die reale Bindung
  aller 47 Vorbereitungsdateien. Diese externen Nachweise wurden hier nicht
  erneut ausgeführt. Die selbst abgeglichene
  [CI 42041386008](https://github.com/craexxn/ringdown-sr/actions/runs/42041386008)
  bestand mit allen fünf Jobs und 2.848 Pythonfällen; Checkout
  `bf100abc56ccd5e03af8a28bd106260c814faa92` war baumgleich. Beide nativen
  Schema-3-Kontrollen bestätigten den Bewertungsexport.
- **Branch und Arbeitsstand:** `codex/assessment-structure-domain`, eigener
  Worktree ab `e09ab286fc853fe2991f070c4d96d9f070b55d9d`; begrenzter Erkenner
  und Einbindung beider Bewertungswege in
  [PR #70](https://github.com/craexxn/ringdown-sr/pull/70) implementiert.
  Implementierungs-/Anwendungsstand:
  `3aceb638f9a648caab4019008cb5beeba336f1a2`. Finale Dokumentation ergänzt diese
  Implementierung am bisherigen PR-Head
  `15d8f13a269f1f1905ca10aebd59b134747682b7`. Die Nachbesserung des unten
  genannten P2 ist in `0f3b9222d90b5995394bd36b5cef2bbe66937ce7` gesichert.
  Finaler Übergabe-Head, CI-Checkout und Prüfergebnis werden in #70 geführt.
  Die übrigen Worktrees und Originalausgaben bleiben erhalten.
- **Vorbereitungsnachweise:** Alle 17 Nutzdatei-Hashes des Vorbereitungspakets
  stimmen; alle 36 synthetischen Struktur-Fixtures erfüllen die unveränderte
  Originalbaumvalidierung. Dies ist eine Integritäts-/Syntaxprüfung, keine
  Prüfung eines neuen Erkenners. Die gesperrte Python-Installation ist bereit:
  Python 3.12.14, gmpy2 2.2.2 und SymPy 1.14.0; vorhandene Julia-Binärdatei
  meldet 1.13.1. Kein neuer nativer Integrationstest oder wissenschaftlicher Fit.
- **Beschlossene Methoden:** Am 05.11.2026 sind Beweisregeln und Ressourcen
  ausdrücklich bestätigt worden, anschließend das geschlossene Intervall vom
  ersten bis zum letzten gespeicherten Trainingssample einschließlich beider
  Enden. Der [Vertrag](supplemental_structure.md) hält die konkreten Regeln,
  Zahlen, Alternativen und Aussagegrenzen fest. Für Stufe 2 ist keine dieser
  Entscheidungen mehr offen; neue Parametermatches bleiben ausgeschlossen.
- **Eigene technische Prüfnachweise vor der Nachbesserung:** Vollständige lokale
  Suite: **2.921 Pythonfälle bestanden** in 315,63 s. Zuvor 368 fokussierte Fälle, anschließend
  72 Kern-/Anbindungsfälle einschließlich 36 unveränderter vorbereiteter
  Strukturbeispiele, unabhängiger symbolischer Identitätskontrollen,
  Domain-/Rand-/Pol-/Ressourcengegenfälle und gerichteter Intervalle. Konsistent
  neu gehashte Intervall-/Methodenänderungen, Formatdowngrade und späte Änderung
  der Beweisrecords werden gesperrt. Alte gebundene Fassung-1-Snapshots werden
  nachweislich retrospektiv ergänzt. Die reale prospektive Bindung aller 53
  Vorbereitungsdateien bestand am sauberen Implementierungscommit. Ruff,
  Format, Dokumentations-/Diff-Prüfung und gepinnte Python-/Julia-Umgebung
  bestanden. Die [CI 42065464612](https://github.com/craexxn/ringdown-sr/actions/runs/42065464612)
  bestand mit fünf Jobs und 2.921 Pythonfällen für den bisherigen PR-Head
  `15d8f13a269f1f1905ca10aebd59b134747682b7`; dieser Nachweis gilt nicht für
  die anschließende lokale Korrektur.
- **Übermitteltes KI-basiertes Review:** Ein P2 am genannten PR-Head gegen
  Basis `e09ab286fc853fe2991f070c4d96d9f070b55d9d`: Ein Pol der Normalform
  konnte trotz ungeklärter Originaldomain einen negativen Fortsetzungsbefund
  liefern. Übermittelt wurden 314 bestandene gezielte Repository-Tests und
  vier reproduzierende Gegenfälle einschließlich beider Ränder und eines
  vollständigen Exports. Die externe Reproduktionsdatei lag lokal nicht vor.
- **Lokale Korrektur und eigene Nachweise:** Hebbarkeit und Nichthebbarkeit
  setzen nun beide die vollständige Domainprüfung voraus; auch die globale
  Fortsetzungsentscheidung prüft diese Voraussetzung ausdrücklich. Die
  vier neu formulierten Gegenfälle reproduzierten den Fehler vor der Korrektur.
  Danach bestanden alle **79 Struktur-/Anbindungsfälle**, darunter diese vier
  sowie drei Kontrollen mit belegten Polen im Inneren und an beiden Rändern.
  Weitere **306 bestehende Fälle** für Archivimport, prospektive Herkunftsprüfung,
  Veröffentlichung und Widerruf bestanden (insgesamt **385**). Ruff und Format
  der geänderten Python-Dateien sowie Dokumentations- und Diffprüfung bestanden.
  Die vollständige Suite und die
  nativen Kontrollen wurden für diese lokale Korrektur nicht erneut gestartet.
  Ohne Domainnachweis bleiben Lückenart und Fortsetzung `unresolved`, auch
  bei einem technisch erfolgreich abgeschlossenen Export.
- **Abgeschlossene lesende Anwendung:**
  [78 Originalauswahlen und 18 getrennte Gruppen](supplemental_structure_results_001.md)
  aus allen vier verankerten Archiven. Originalidentitäten, Kandidaten,
  historische Kennzahlen und Kurvennoten stimmen unverändert mit Stufe 1
  überein. Eine separate exakte SymPy-Nachrechnung bestätigte alle 40 positiven
  algebraischen Identitätsnachweise; dies ist keine eigenständige Domainprüfung
  durch CAS-Kürzung. Ungeklärte Befunde bleiben sichtbar, darunter ein Fall
  am Analyseschrittlimit. Kein Fit, keine neue wissenschaftliche Suche.
- **Gezielter Abgleich nach der Korrektur:** Die vier Statusfelder für Identität,
  Domain, Originalfamilie und Fortsetzung wurden lesend aus allen 78 gespeicherten
  Originalbäumen mit dem korrigierten Kern erneut bestimmt; kein Status änderte
  sich. Eingaberecords: SHA-256
  `da38b8d6ee08937cfca9400edcc6fd9e03bf97a4cc8489e05dd880bf3e58ca35`.
  Dies ist ein Statusabgleich, keine erneute Archivimportprüfung oder
  Veröffentlichung; Originalausgaben und damalige Quellenbindung bleiben erhalten.
- **Abschluss und Übernahme:** PR #70 ist als
  `7b7b9dfb9117b4202522cd620c90d0ec861ccc65` übernommen. Sein Dateibaum
  `dd606e43264247f96a8210c973e2f0e28c80f19e` entspricht exakt dem geprüften
  Head `da05b9e36a27cb5f60f0e5ff6aa8644e61b232ee`; GitHub und Fetch bestätigen
  die Übernahme. Die endgültige CI und das übermittelte Nachreview sind oben
  belegt. Der zwischenzeitlich angehaltene CI-Sparauftrag wurde ausdrücklich
  wieder aufgenommen und wird separat in PR #71 abgeschlossen.
- **Offen und nächster konkreter Schritt:** Nach Start der vollständigen CI
  von PR #71 beginnt Stufe 3 in einem eigenen Branch und PR. Zunächst sind
  Zerlegungsregeln, quantitative Normierung und Schranken zu klären; Vorschläge
  gelten weiterhin nicht als Methodenbeschluss. Kein eigenständiger Merge.

## Übernommen: Zusatzbewertung, Stufe 1 von 3

Die folgenden Angaben halten die damalige Umsetzung und Übergabe von PR #69
fest; der aktuelle Übernahme- und Fortsetzungsstand steht oben.

- **Leitfadenphase:** [Phase 1: Bewertung abschließen](ringdown_recovery_roadmap.md#1-bewertung-abschließen),
  darin Bewertungsstufe 1. Der versionierte Leitfaden wird als Dokumentation in
  PR #69 aufgenommen. Er führt die künftigen Phasen und offenen Festlegungen;
  dieser Abschnitt hält den tatsächlichen Arbeits- und Prüfstand fest.
- **Basis und Branch:** `codex/assessment-curve-import` in eigenem Worktree ab
  main `46da82ec7bfe24614e0b3fc3203258535343d848`; Übernahme von #68 über GitHub
  bestätigt, keine offenen PRs beim Einstieg. Bestehende Arbeiten und Originale
  bleiben erhalten. Die drei Stufen sind als aufeinanderfolgende eigene PRs
  beauftragt; jeweils nur eine Stufe, Übergabe zum Review, kein eigenständiger Merge.
- **Umfang Stufe 1:** [verifizierter Import und Kurvenskala](supplemental_assessment.md)
  für vier Originalserien mit 78 geplanten Auswahlen, getrennte historische und neue
  Felder, unveränderte Originalauswahl, sichere Veröffentlichung und Widerruf.
  PR #69 wird vor dem Merge um die zukünftige Schema-3-Pipeline ergänzt;
  der geprüfte Archivexport und seine Ergebnisse bleiben erhalten. Die Option
  `--assessment-output` speichert Raster/Referenzen vor dem ersten Fit und
  veröffentlicht die Bewertung der drei Originalauswahlen danach separat.
  Neue Struktur-, Domain-, Fortsetzungs-, Restterm- und Parameterfelder bleiben
  ausdrücklich `not_assessed`.
- **Abgeschlossene Umsetzung / PR:** Stufe 1 ist in
  [PR #69](https://github.com/craexxn/ringdown-sr/pull/69) implementiert; kein Merge.
  Vertrags-/Implementierungscommit vor Anwendung:
  `fee9418071834b1ea42692cb436ecdd8fb6d4fd3`; vollständiger Export mit
  `efb2accd4a31ebf4206b40acaf261a3bf04b31ad` einschließlich Inventarprüfung.
- **Methodenbeschluss:** inklusive bisherige Float64-Schwellen ohne Rundung oder
  zusätzliche Toleranz am 05.11.2026 ausdrücklich bestätigt. Versionsvertrag,
  Hexgrenzen, Statusschema und Korpus wurden vor Anwendung committed. Die
  Vorbereitung ist Referenz, keine Ersatzquelle für fehlende Primärdaten.
  Für zukünftige simulierte Läufe sind am 05.11.2026 ausdrücklich bestätigt:
  sauberes Signal als Referenz auf beiden Rastern sowie sieben vorab gespeicherte
  Zwischenpunkte pro Trainingsintervall, ohne Extrapolation. Die getrennte
  Fassung `ringdown-sr-future-assessment-1` lässt die Archivfassung unverändert.
- **Ergänzung nach KI-basiertem Review:** Der übermittelte Befund für
  `3a064d46e36c5897860f62634926f8d1910b2304` gegen
  `46da82ec7bfe24614e0b3fc3203258535343d848` meldete keine technischen Befunde in
  den drei geprüften Bereichen, benannte aber die fehlende Zukunftsanbindung.
  Seine 385 bestehenden und 21 zusätzlichen Prüffälle (einschließlich 2.401
  Grenzkombinationen) sind externe Nachweise, hier nicht erneut ausgeführt.
  Die Reviewumgebung hatte keine vollständigen Originalarchive; ihre Aussage
  bestätigt daher nicht unabhängig die Primärdatenanwendung. Der Reviewbefund
  gilt für den damaligen Head, nicht für die jetzt ergänzte Zukunftsanbindung.
- **Nachreview und Korrektur:** Für Head
  `0fea3a59f194f39e3286936d84d1a7f464cab31d`, Ergänzung gegenüber
  `3a064d46e36c5897860f62634926f8d1910b2304`, wurden drei P2-Befunde übermittelt:
  ungeprüfte tatsächliche Workerherkunft/Adapter, unvollständige Python-Quellenmenge
  sowie fehlender Abgleich von Worker-Seed und Auswahlregel. Übermittelt wurden
  159 bestandene bestehende Tests, sieben reproduzierende Gegenfälle und vier
  bestandene zusätzliche Spätänderungsfälle. Die Review-Reproduktionsdateien
  wurden nicht mitgeliefert; die Korrektur besitzt eigene Gegenprüfungen.
  Die Herkunftsprüfung bindet nun die vollständige Quellenmenge aus dem
  Vorbereitungscommit, tatsächliche Workerherkunft samt Projektdateien und
  Adapterhashes einschließlich gespeicherter Julia-Kopien. Worker-Seed und
  aufgezeichnete Auswahlregel werden ohne Rangbildung geprüft und erhalten.
  **Selbst ausgeführt:** 92 gezielte Fälle bestanden, darunter 28 neue Fälle
  für diese Befunde, beide Aufrufwege und ein unabhängiges Git-Inventarbeispiel.
  Anschließend vollständige lokale Suite: **2.848 Pythonfälle bestanden**;
  Ruff, Format, 77 Markdown-Dateien einschließlich lokaler Links,
  Diff-Prüfung sowie Python-/Julia-Umgebungscheck ebenfalls bestanden.
  Die [CI des früheren Heads](https://github.com/craexxn/ringdown-sr/actions/runs/42029784263)
  mit 2.820 Pythonfällen und allen nativen Jobs war grün, deckt diese Korrektur
  jedoch nicht ab. Der vollständige finale CI-Nachweis samt Head/Basis und
  tatsächlichem Checkout wird vor Übergabe in PR #69 aktualisiert.
- **Prüfung der bisherigen Ergänzung:** 32 neue Pythonfälle prüfen die vollständige
  CLI-/Pipeline-Anbindung mit synthetischen Suchworkern, unabhängige Vektornormen,
  unveränderte ursprüngliche Ergebnisse/Sucheingaben, vorab gespeicherte Daten,
  Originaldefinitionslücken, Git-/Manifest-/Auswahlbindungen, Abbruch und späte
  Quellenänderungen. Ruff, Format, lokale Dokumentationslinks und
  Python-/Julia-Umgebungscheck bestanden. Die vollständige Python-Suite bestand
  am Ergänzungscommit `6ac48b64e5f5b6e61519ed308fc11cc2609c1205` mit 2.818 Fällen.
  Zwei anschließende Gegenfälle sichern den Ausschluss eines ungeprüften
  Selbsthashs im Quellenmanifest und den CLI-Fehlerstatus bei Replayabweichung.
  Die bestehenden zwei nativen
  Schema-3-Kontrollläufe prüfen zusätzlich Snapshot, Originalauswahl und neue
  Kurvenklassen; keine zusätzlichen Suchläufe oder veränderten Budgets.
  Vollständiger finaler Head, Basis, Python-Gesamtergebnis, CI und tatsächlicher
  Checkout werden in [PR #69](https://github.com/craexxn/ringdown-sr/pull/69)
  als verbindlicher Übergabenachweis geführt. Der frühere
  [CI-Erfolg 42018644218](https://github.com/craexxn/ringdown-sr/actions/runs/42018644218)
  (2.788 Pythonfälle) gilt nur für den zuvor geprüften Archivstand.
- **Prüfnachweise:** 17 Vorbereitungshashes und 29 referenzierte Quellenbindungen
  geprüft. Lokal 2.787 Pythonfälle am Implementierungsstand bestanden, darunter
  245 neue Bewertungsfälle und eine zusätzliche CI-Scope-Prüfung. Nach Ergänzung
  des Inventargegenfalls nochmals alle 32 Veröffentlichungstests bestanden.
  Importgegenfälle, unabhängige Grenz-/Normfälle,
  späte Änderungen von Abschlussdateien, Signale und Widerrufsfehler bestanden;
  ebenso Ruff, Format, Dokumentations-/Diff-Prüfung und Python-/Julia-Umgebungscheck.
  Die vollständige externe technische CI wird in #69 mit vollständigem Head,
  Basis und tatsächlichem Checkout belegt; Übergabe erst nach ihrem Abschluss.
- **Abgeschlossene Anwendung:** [alle 78 Originalauswahlen](supplemental_assessment_results_001.md)
  verifiziert und bewertet; separate exakte rationale Gegenprüfung bestätigt alle
  Klassen. Originalarchive/-felder und historischer Serienbericht unverändert;
  neue Klasse A stimmt in jedem Fall mit dem alten Kurvenkriterium überein.
  Kein neuer Fit, keine Suche und keine pauschale native Gesamtnachrechnung.
- **Primärdaten:** Alle vier verankerten Originalarchive liegen vor:
  `duration-manjaro-004.tar.gz`, `local-optimizer-manjaro-001.tar.gz`,
  `outer-ladder-manjaro-001.tar.gz` und `transfer-manjaro-001.tar.gz`.
  Externe Hashes und vollständige Importe bestanden: 20/20/20/18 Auswahlen;
  Korpusstatus `complete`, getrennte Serienfreigaben und ursprüngliche Nenner.
  Keine Ersatzarchive, Tabellen als Bewertungsquelle oder neue Gesamterfolgsquote.
- **Offene Entscheidungen:** Für Stufe 1 sind Grenzsemantik, Referenz bei Rauschen
  und Zwischenpunktraster beschlossen; keine weitere offene Methodenentscheidung.
  Vor Stufe 2 Intervallkonvention und Beweis-/Ressourcengrenzen klären; das
  Intervall `[0,127/4096]` s bleibt ein Vorschlag. Vor Stufe 3 regelbasierte
  Zerlegung und zertifizierte Schranken festlegen; keine unbeschlossene
  Vernachlässigbarkeitsschwelle und kein neuer Fit.
- **Nächster konkreter Schritt:** [PR #69](https://github.com/craexxn/ringdown-sr/pull/69)
  mit vollständiger CI zur gezielten Gegenprüfung der drei korrigierten
  P2-Befunde übergeben. Workerherkunft/Adapter, vollständiges Git-Inventar,
  Worker-Seed und Auswahlregel sind die konkreten Schwerpunkte.
  Diese Gegenprüfung und die Übernahmeentscheidung bleiben ausstehend.
  Erst nach bestätigter Übernahme beginnt **Stufe 2: exakte Strukturprüfung,
  Originaldefinitionsbereich und stetige Fortsetzung**, als eigener PR. Danach
  folgt Stufe 3 mit quantifizierter Zusatzterm-Diagnose. Ein neuer fachlicher
  Implementierungsauftrag ist für diese Folgestufen nicht erforderlich.
  Keine zusätzlichen Agenten oder automatisch gestartete Reviewrunde.

## Abgeschlossen: parallele technische CI

[PR #68](https://github.com/craexxn/ringdown-sr/pull/68) ist als
`46da82ec7bfe24614e0b3fc3203258535343d848` übernommen; der Dateibaum entspricht
Head `99349bd719e5a72a03920bc5c413969181a3b8eb`.
[CI 42006542480](https://github.com/craexxn/ringdown-sr/actions/runs/42006542480)
bestand mit 2.541 Pythonfällen und sämtlichen nativen Prüfungen; tatsächlicher
Checkout `6e6b8694648d4d46406b3982b88b32e301b32f90` war baumgleich.
Alle 30 technischen Schritte und acht historische Commitbindungen bleiben
erhalten; isolierte Schedulergegenfälle sind im PR dokumentiert.
[Aufteilung und Grenzen](ci.md) bleiben unverändert gültig.
Für den wissenschaftlichen Kreuzvergleich auf Manjaro liegt inzwischen ein
übermittelter Nachrechnungsbefund vor, der beide Endfronten mit 7 beziehungsweise
11 Kandidaten sowie die Originalauswahlen A/D bestätigt. Der
[Leitfaden](ringdown_recovery_roadmap.md#ziel-und-ausgangspunkt) hält Herkunft,
Grenzen und die ausstehende Bindung an Originalarchiv und versionierten
Ergebnisbericht fest. Hier erfolgten keine zusätzliche wissenschaftliche Suche
und keine erneute Primärdaten- oder native Nachrechnung dieses Befunds.

## Grundlage: zwei Seed-/Treiber-Gegenrichtungen implementiert

- **Arbeitsbranch:** `codex/seed-driver-crosscheck`,
  [PR #67](https://github.com/craexxn/ringdown-sr/pull/67), ab main b9636ad;
  Implementierung in `96822dab20471423f8ba55b1761cf95110876949`, bestehende
  Ergebnisbranches erhalten. Vor Code eingefrorener
  [Plan](seed_driver_crosscheck_plan.md), Commit
  `be6fc1bd2339df5b429684dfce8e992073d88506`, SHA-256
  `e6e2df830dd2e4254d60bd73a5b9e34678377c9bc1e6a2f81830592e4f85b15e`.
- **Umfang:** Seed 20261201 über historischen Transferworker, Seed 20261210
  über historischen Staffelworker; jeweils 500/300/5, genau zwei frische
  Zellen auf Manjaro. Originalarchive, ganze Kandidatenfronten, effektive
  Optionen und Laufzeitumgebung gebunden; keine Änderung der Suchkerne.
  [Bedienung und Aussagegrenzen](seed_driver_crosscheck.md) dokumentieren
  den gemeinsamen Einzelzelladapter und den Abgleich der beiden Originale.
- **Prüfstand:** historische Miniworker auf eigenen acht Punkten bereits
  mit gleichen Fronten, Optionen und Callbackzahlen geprüft; 179 gezielte
  Pythonfälle bestanden. Die Transferreferenz mit elf Kandidaten besteht
  die neue historische Elternprüfung. 116 abschließende fokussierte Fälle
  decken auch weitere Fehler beim Widerruf ab. Vollständige Pythonprüfung und
  technische CI werden im Implementierungs-PR
  belegt. Keine wissenschaftliche Kreuzvergleichszelle in der Cloud.
- **KI-basierter Reviewbefund und Korrektur:** übermitteltes Review am Head
  `fe27c2e78d541f55ce60976c41a37b37f17dcaa4`, Basis b9636ad, mit einem P2
  zur späten Veränderung von Zusammenfassung oder Abschlussmanifest.
  Beide Gegenfälle selbst reproduziert; abschließender Bytevergleich direkt
  vor der Erfolgsfreigabe ergänzt. Nach der Korrektur bestehen 118 fokussierte
  Fälle, einschließlich beider gesperrter Veröffentlichungen. Vollständige CI
  für den korrigierten Head und Bezug zum übermittelten Review stehen in PR #67;
  der Nachweis 41988145093 gehört zum vorherigen Head.
- **Offen:** ursprüngliches Staffelarchiv liegt lokal nicht vor. Nach
  abgeschlossener technischer Prüfung genau den beschriebenen Manjaro-Aufruf
  ausführen und beide Gegenrichtungen unabhängig auswerten. Keine automatische
  Wiederholung oder Budgetanhebung. Danach begründeter nächster Schritt;
  Rauschpipeline, Pilotdesign und Hauptversuchsplan bleiben vorgemerkt.

## Grundlage: begrenzten Signaltransfer bei 500/300/5 ausgewertet

- **Einstieg:** sauberer Branch `codex/transfer-check-manjaro-handoff` bei
  bc4025d, ein Worktree, main unverändert und keine offenen PRs. Eigener
  Ergebnisbranch `codex/transfer-manjaro-001-audit` ab main; bestehende Branches
  und unversionierte Dateien erhalten.
- **Originalarchiv:** `transfer-manjaro-001.tar.gz`, übermittelter und selbst
  bestätigter SHA-256
  `e363fe1be629973a460fc6e2188bf680c21b2c5519d331bc7e257968dcaaa139`.
  493 Dateien, 492 Abschlussmanifest-Einträge, 490 Verbrauchsanker und
  94 Quellen geprüft. Sauberer Ausführungscommit bc4025d; Plan-/Datenbits,
  Zellreihenfolge, Seeds, Originalauswahl und Profil 500/300/5 unverändert.
- **Selbst nachgerechnet:** alle 198 Kandidaten im vorhandenen Elternprüfpfad,
  sämtliche CSV-Ausdrücke und 201.366 unabhängige skalare Punktwerte auf
  beiden Rastern. Alle nativen Vorhersagen und Verluste bitgleich, null
  Zielfunktionscallbacks. Alle MPFR-Referenzen bei 128 Bit; Gruppenwerte,
  fünf Kontraste, 15 Seedpaare, Kosten und vier positive Parameterbefunde
  unabhängig bestätigt. Bericht und Zusammenfassung bytegleich neu erzeugt.
  Keine neue Suche, kein Fit, keine Archivprogramme oder Suchzustände ausgeführt.
  Originaldateien unverändert; Nachweise unter
  `/workspace/audits/transfer-manjaro-001/`.
- **Befund:** anchor/frequency/decay/phase/amplitude/combined erreichen
  C = 0/3, 1/3, 1/3, 2/3, 1/3, 2/3 und S = 0/3, 1/3, 1/3, 1/3, 0/3, 1/3.
  Bereits der frische bekannte Referenzfall scheitert mit allen drei neuen
  Seeds. Die frühere 5/5-Beobachtung ist keine robuste Wiederfindungsgarantie;
  keine gepaarte Implementierungsverschlechterung daraus ableiten.
  Gesamtdauer 50 min 19,784 s, alle Grenzen 900/7200 Sekunden eingehalten.
  [Ergebnisbericht](transfer_check_results_manjaro_001.md) enthält alle
  Originalauswahlen, Parameterbefunde, Kontraste und Aussagegrenzen.
- **Getrennter Zusatzbefund:** die drei kurvengenauen, formal nicht unterstützten
  Originalauswahlen lassen sich reell auf Ringdown-Formen zurückführen;
  bei Zelle 5 nur auf dem Definitionsbereich des Originalquotienten mit
  hebbaren Lücken an Kosinusnullstellen. Explizite Ableitungen und 6.102
  Hochpräzisions-Punktvergleiche bei 80/120 Dezimalstellen bestätigen dies.
  Keine Umklassifikation, Erkenneränderung oder nachträgliche Parameterauswahl.
- **Arbeitsstand:** Ergebnisbericht, README, Bedienung und Fortsetzungsstand
  bilden einen reinen Dokumentationsnachtrag. Implementierung, eingefrorene
  Pläne und Daten unverändert; Dokumentationsprüfung und PR halten den Abschluss
  fest. Die vollständige CI 41893653816 und das übermittelte KI-basierte Review
  gehören zum unveränderten Implementierungsstand und wurden nicht wiederholt.
- **Nächster abgegrenzter Schritt:** vorhandene Rauschpipeline auf identischen
  verrauschten Daten prüfen: gewöhnliche MSE, bekannte Kovarianz und aus
  unabhängigen Hintergrundfenstern geschätzte Kovarianz; wenige Weißrausch-/AR(1)-Fälle.
  Vor wissenschaftlichem Piloten Datenrollen, Hintergrundmengen, Auswahl,
  Seedabhängigkeit und praktikable Strukturstabilitätsregel verbindlich festlegen.
  Diese Pipelineprüfung und ein neues Pilotdesign wurden hier nicht ausgeführt.
  500/1.000, 300/2, automatische Wiederholungen und Budgeterhöhungen bleiben
  zurückgestellt. Planungsziele 8./9. und etwa 15. November erhalten;
  keine Hauptstudie, WSL2-/Parallelisierungsarbeit, große Umstrukturierung
  oder zusätzliche Agenten.

## Grundlage: begrenzten Signaltransfer bei 500/300/5 vorbereiten

- **Auftrag:** Nach der ausgewerteten Iterationsstaffel 500/300/5 beibehalten
  und den kleinen Transfercheck vorbereiten. Weitere Budgetfeinabstimmung
  500/1.000 und optional 300/2 zurückgestellt; kein neues Staffelprogramm.
- **Einstieg:** sauberer Ergebnisbranch bei
  `5ae2a2cdd48193dee6303fb109d6a7698c980845`, ein Worktree; #64 offen,
  main bei 5215c5e. Eigener Branch `codex/transfer-check-preparation` auf
  Ergebnis-PR #64. Kein eigenständiger Merge von #64.
- **Vor Code gebunden:** [Plan](transfer_check_plan.md), Commit
  `446afbfea8958f409693c2253f8d9d4950f24e45`, SHA-256
  `f29561b8151a2a4e17cd881a8c4576f406f0efd340309ac54fcbbde2faabb6f3`.
  Sechs feste Signale und drei neue gepaarte Seeds 20261210–20261212;
  18 Zellen, überall 500/300/5. 900 Sekunden je Worker, 7.200 insgesamt.
  Neue gebundene Eingangsdaten im Repository; kein früheres Archiv nötig.
- **Datenprüfung selbst ausgeführt:** 6.102 Werte aus dem vorhandenen Generator
  gegen eine unabhängige analytische Hochpräzisionsrechnung bei 100 Dezimalstellen
  geprüft; größte absolute Abweichung/A etwa 1,14e-15. Keine Suche oder Optimierung.
- **Notwendige Anpassungen:** gemeinsamer Treiber erhält kleine Hooks für
  Signaldaten und Diagnose je Zelle; bisherige Standardpfade bleiben erhalten.
  Parametervergleich berücksichtigt die jeweilige Referenzamplitude und -phase.
  Neuer gebundener Adapter, Datenleser und Bericht mit sechs Gruppen und 15
  Paaren. Unveränderte Originalauswahl und sämtliche numerischen Prüfgates;
  kein erweiterter Strukturerkenner, keine neue Abhängigkeit.
- **Selbst geprüft:** 299 fachliche/Treibertests, 54 CI-Regeltests, statische und
  Formatprüfung, 71 Markdown-Dateien und beide Manjaro-Befehlsblöcke bestanden.
  Drei native Seedoptionen und feste Referenzen ohne Suche bestätigt; danach
  drei frische technische Miniworker mit geänderten Achtpunkt-Trainingsdaten
  und je zwei äußeren Iterationen bestanden, wiederholte Front identisch.
  Nachweis bei `0baef51712957586ee751b2ea15dd78d2e39bba2` unter
  `results/transfer-technical-001/`; danach nur Dokumentation und CI-Jobreserve
  geändert, gebundene Laufzeitquellen unverändert.
- **Abschlussprüfung der Vorbereitung:** vollständige CI 41893653816 am
  endgültigen Head `92b96ecea46191fa879244fb9497db900340afd5` erfolgreich;
  das übermittelte KI-basierte Review fand keine korrekturbedürftigen Befunde.
  [PR #65](https://github.com/craexxn/ringdown-sr/pull/65) dokumentiert Umfang
  und Herkunft der Nachweise. Der CI-Job erhielt mit der zusätzlichen nativen
  Integration 75 Minuten; wissenschaftliche Grenzen unverändert. #64 wurde
  dateigleich als d9f445f übernommen und seine Main-Abstammung nach explizitem
  Dateibaumvergleich ohne Implementierungsänderung aufgenommen. Nach der
  manuellen Übernahme von #65 als bc4025d folgte die oben ausgewertete
  Manjaro-Serie; [Bedienung](transfer_check.md).
- **Danach:** Transfer auswerten, begrenzten nächsten Schritt zur Rauschpipeline
  begründen. Pilotroute und Planungsziele 8./9. und etwa 15. November erhalten.
  Keine Hauptstudie, WSL2-/Parallelisierungsarbeit, größere Bereinigung,
  zusätzlichen Agenten oder automatische Reviewrunde.

## Grundlage: äußere Suchbudgets bei festem 300/5 ausgewertet

- **Einstieg:** sauberer Branch `codex/outer-search-ladder-preparation` bei
  a47a273, ein Worktree; #63 gemergt, main bei 5215c5e, keine offenen PRs.
  Neuer eigener Ergebnisbranch `codex/outer-ladder-manjaro-001-audit` ab main.
- **Originalarchiv:** berechneter SHA-256
  `ac7e841b79042e216d6aacae2961ffb8395f298bbcc7ecc11f1092c90b3deb40`.
  Die übermittelte 63-stellige Angabe ließ das führende `a` aus. Alle
  545 Dateien, 544 Manifest-Einträge, 542 Verbrauchsanker, 86 Quellen,
  eingefrorenen Plan-/Datenbits und 20 Zellidentitäten geprüft. Saubere
  Ausführung bei 5215c5e; vollständige Serie innerhalb 1.800/14.400 Sekunden.
- **Selbst nachgerechnet:** alle 164 Kandidaten durch den unveränderten
  Elternprüfpfad, CSV-Bäume, Originalauswahlen und skalare Kurvenmarker auf
  beiden Rastern. Alle nativen Vorhersagen und Verluste bitgleich bestätigt,
  null Zielfunktionscallbacks; keine Suche oder Optimierung. Alle Referenzen
  bei 128 Bit. Fünf Kontraste, 25 Paare, C-/S-Wechsel und Kosten zusätzlich
  unabhängig nachgerechnet. Originaldateien unverändert; Nachweise unter
  `/workspace/audits/outer-ladder-manjaro-001/`.
- **Befund:** 200/500/2.000/5.000 erreichen C = 1/5, 5/5, 5/5, 5/5 und
  S = 1/5, 4/5, 3/5, 2/5. Gesamtdauer 2 h 3 min 38,192 s. 2.000/5.000
  kosten rund 3,05-/6,24-mal die summierte Zellzeit von 500.
  [Ergebnisbericht](outer_search_ladder_results_manjaro_001.md) enthält alle
  Originalauswahlen und fünf festgelegten Kontraste.
- **Getrennter Zusatzbefund:** sechs kurvengenaue, formal nicht unterstützte
  Originalauswahlen sind reell Ringdown-Formen. Explizite algebraische
  Ableitungen und 12.204 Hochpräzisions-Punktvergleiche bei 80/120 Dezimalstellen
  bestätigen konstante Funktionsfaktoren beziehungsweise zusammenfassbare
  Exponentialprodukte. Keine Änderung des Erkenners, der Originalbäume, der
  Auswahl oder der planmäßigen S-Zählung; keine Behauptung bitgleicher
  Float64-Auswertung nach Umformung. Die Erkennungsabdeckung begrenzt die
  Interpretation von S als Strukturstabilität.
- **Fortsetzung:** 500 äußere Iterationen bei lokal 300/5 als begründete
  Arbeitsgrundlage für eine separat zu bindende Folgeprüfung; kein Optimum.
  300/2 bleibt optional und separat vor Ausführung zu planen, keine automatische
  Wiederholung der Staffel oder Erhöhung auf 10.000. Vor Nutzung als
  Strukturstabilitätsmaß die Erkennungsabdeckung gesondert festlegen.
  Pilotroute und Planungsziele 8./9. und etwa 15. November erhalten.
  Ergebnisnachtrag ausschließlich Dokumentation; keine Implementierung,
  Hauptstudie, größere Bereinigung, WSL2- oder Parallelisierungsarbeit.
  Keine zusätzlichen Agenten.

## Grundlage: äußere Suchbudgets bei festem 300/5 vorbereiten

- **Auftrag:** 20 frische Manjaro-Zellen mit 200, 500, 2.000 und 5.000 äußeren
  Iterationen, durchgehend lokale Optimierung 300/5, unrestricted und
  `should_simplify=false`. Grenzen: 1.800 Sekunden je Worker und 14.400 Sekunden
  insgesamt; Abbruchgrenzen, keine Laufzeitprognose.
- **Einstieg:** eigener Branch `codex/outer-search-ladder-preparation` ab
  Ergebnis-Head `1037b01b4bff428fd99d08190d500258281348f8`, ein Worktree;
  main beim Einstieg bei cf04476, Ergebnis-PR #62 damals noch offen.
  Inzwischen ist #62 dateigleich als 6d15014 übernommen. Diese Basis wurde
  nach ausdrücklichem Dateibaumvergleich ohne Implementierungsänderung
  aufgenommen; Implementierungs-PR #63 zielt auf main.
- **Vor Code eingefroren:** [Plan](outer_search_ladder_plan.md), Commit
  `e1ea601286042aadcc5b5291ae72d114c7846dbf`, SHA-256
  `95aca0069d6b8a6ad0305d5722c558e4bbea1c23e7f3b70630d2eb33e816fa35`.
  Fünf neue gepaarte Seeds 20261201–20261205; fünf eindeutige Kontraste,
  insgesamt 25 Seedpaare. Keine Wiederverwendung früherer Zellen.
- **Umsetzung:** eigener Adapter über den bestehenden Lebenszyklus und den
  unveränderten nativen 300/5-Wrapper. Alle Optionen und tatsächlichen
  Suchaufrufe werden absolut geprüft. Getrennte Kurvenzahl C und Zahl S
  vollständig unterstützter Originalauswahlen, beide Erfolgswechsel und
  Kostenunterschiede/-verhältnisse. Ein neuer unterstützter Seed bei Verlust
  eines anderen erhöht S nicht. Frühere Auswertungsregeln bleiben unverändert.
- **Prüfstand:** 190 gezielte Python-Tests bestanden, einschließlich aller
  162 geprüften vierstufigen Kurven-/Strukturmuster und Seedanordnungen,
  ungültiger Optionen, ungewählter Kandidaten, Zeitgrenzen und tatsächlicher
  Fehler nach positivem Berichtsrename. Fünf echte native Seedoptionen,
  20 Pythonprofile, drei Referenzen und 14 Syntaxfälle bestanden. Alle fünf
  kleinen Integrationsworker mit 2/3/4/5/2 äußeren Iterationen erfolgreich;
  wiederholte Originalfront identisch. Vollständiger CI-Abschluss wird am
  Implementierungs-PR dokumentiert. Keine wissenschaftliche Suche oder
  Optimierung in der Cloud.
- **Fortsetzung:** technische Prüfung und manueller Merge vor der einmaligen
  Manjaro-Serie. [Bedienung](outer_search_ladder.md) enthält Ausführung und
  Archivsicherung. Optional danach dieselbe Staffel mit **300/2**, denselben
  Seeds und frischen Läufen, um gezielt die zusätzlichen Neustarts zu prüfen;
  diese Vormerkung ersetzt 100/2. Noch kein Auftrag für diese Anschlussserie:
  Reihenfolge und eigenes Zeitbudget separat vorab festlegen. Kein automatischer
  10.000er-Lauf, keine Hauptstudie, WSL2-/Parallelisierungsarbeit oder große
  Umstrukturierung. Die Pilotroute und Planungsziele 8./9. sowie etwa
  15. November bleiben erhalten. Keine zusätzlichen Agenten.


## Grundlage: lokaler Optimiererbudgetlauf abgeschlossen

- **Einstieg:** sauberer Branch `codex/local-optimizer-comparison` bei 3fe7e7a,
  ein Worktree; #61 gemergt, main bei cf04476, keine offenen PRs. Neuer eigener
  Ergebnisbranch `codex/local-optimizer-manjaro-001-audit` ab main.
- **Originalarchiv:** `local-optimizer-manjaro-001.tar.gz`, SHA-256
  `1ab8c0aa91436c4b169c6c6efa8053e04c47ef57d07915f36ac476483276866d` bestätigt.
  545 Dateien, 544 Abschlussmanifest-Einträge, 542 Verbrauchsanker und
  80 Quellen geprüft; saubere Ausführung bei cf04476. Alle 20 Zellen vollständig.
- **Selbst nachgerechnet:** alle 183 Originalkandidaten durch den bestehenden
  Elternprüfpfad, alle CSV-Bäume, skalare Kurvenmarker auf beiden Rastern,
  ursprüngliche Auswahlen, Gruppenwerte und 25 Paare. Sämtliche nativen
  Vorhersagen/Verluste bitgleich reproduziert; null Zielfunktionscallbacks,
  keine neue Suche oder Optimierung. Referenzen durchgehend bei 128 Bit.
  Unabhängige Endpunkt-/Kontrast-/Kostenrechnung bestätigt alle fünf Kontraste.
  Nachweise unter `/workspace/audits/local-optimizer-manjaro-001/`.
- **Befund:** 100/2, 300/2, 100/5 und 300/5 erreichen 1/5, 2/5, 2/5 und
  3/5 Kurvenerfolge; vollständig unterstützte Rekonstruktionen jeweils 1/5.
  300/5 gewinnt drei und verliert einen Baseline-Kurvenerfolg, darunter ein
  neuer unterstützter Gewinn. Gemessene Zellzeit rund +32 %, Gesamtdauer
  21 min 55,952 s. [Ergebnis und Grenzen](local_optimizer_results_manjaro_001.md)
  enthalten sämtliche Originalauswahlen und die fünf festgelegten Kontraste.
- **Änderungsumfang:** ausschließlich Ergebnisdokument und Status/Bedienung;
  keine Implementierungsänderung, neue Fixtures, Pläne oder Archivänderungen.
  Dokumentationsprüfung und Ergebnis-PR bilden den Abschluss dieses Nachtrags.
- **Folgerung des Ergebnisnachtrags:** 300/5 ist ein begründeter
  Arbeitsprofil-Kandidat, 100/5 eine günstigere Alternative; kein automatisches
  Gewinnerprofil. Die anschließend angenommene äußere Staffel ist oben
  separat gebunden. 10.000 bleibt eine spätere Option bei positivem Trend.
  Danach die in #61
  festgehaltene Pilotroute mit neuen Signalparametern, Rauschpipeline, gebundenem
  Pilotdesign und Auswertung/Hauptversuchsplan. Zwischenbewertung 8./9. November,
  Pilotabschluss etwa 15. November bleiben Planungsziele. Keine Hauptstudie,
  breite zusätzliche lokale Budgetsuche oder große Umstrukturierung gestartet.
  Die kurze Bereinigungsbestandsaufnahme bleibt vorgemerkt; Codeänderungen nur
  bei konkretem Bedarf. Manjaro bleibt Ausführungsort; keine zusätzlichen Agenten.

## Vorheriger Stand: lokales Optimiererbudget vorbereiten

- **Auftrag:** 20 frische unrestricted-Zellen, 200 äußere Iterationen, lokale
  Profile 100/2, 300/2, 100/5 und 300/5, fünf neue gepaarte Seeds. Die äußere
  Iterationsstaffel und Übertragbarkeit folgen gegebenenfalls separat.
- **Einstieg:** sauberer Branch `codex/duration-manjaro-004-audit` bei fa5758d,
  ein Worktree, #60 als einziger offener PR. Neuer eigener Branch
  `codex/local-optimizer-comparison` darauf; #60 bleibt separat erhalten.
- **Planbindung vor Code:** [Methodenplan](local_optimizer_plan.md), Commit
  `e7b457bf8927cdd1b52c51bb3457b54d0c88f066`, SHA-256
  `793006863a739a973dd3ffcf82c6e665f1a77da7eefee4132555843230df7f47`.
  Seeds 20261120–20261124, ausgeglichene Reihenfolge der ersten vier Blöcke,
  vier einfache Faktorkontraste plus kombinierter Baselinevergleich. Alle
  drei Baselinekontraste sichtbar; kein automatisches Gewinnerprofil.
- **Umsetzung:** eigener versionierter Adapter und nativer Wrapper; bestehende
  Dauervergleich-Lebenszyklus-, Verlust- und Intervallprüfungen wiederverwendet.
  Alle nativen Felder einschließlich Neustarts, Iterationen, Seed, Plugins,
  unrestricted und `should_simplify=false` vorab, im Callback und im Elternprozess
  geprüft. Datenrollen und Originalauswahl erhalten; Grenzen 600/7200 Sekunden.
- **Prüfstand:** 272 native Assertions ohne Suche/Optimierung und 239 gezielte
  Python-Prüfungen bestanden. Am Implementierungsstand bd674f8 bestanden lokal
  sämtliche 2.185 Python-Tests und alle fünf neuen winzigen Integrationsworker
  mit identischen wiederholten Baselinefronten. 20 echte Optionsobjekte,
  zwölf Referenzfälle und 56 Syntaxfälle bestätigt. Der anschließende
  Kostenexport ergänzt jeden der 25 Paarvergleiche um beide ursprünglichen
  Kostenaufnahmen mit explizitem Umfang der Wandzeit. Gezielte Gegenprüfung
  und vollständige technische CI am endgültigen Head stehen in
  [PR #61](https://github.com/craexxn/ringdown-sr/pull/61).
- **Fortsetzung:** Implementierungs-PR #61 nach vollständiger Prüfung
  manuell übernehmen; konkreter Vorbereitungsblock im PR und
  [Manjaro-Bedienung](local_optimizer.md). Hier keine wissenschaftlichen Suchen,
  keine zusätzlichen Agenten, keine WSL2-/Parallelisierungsarbeit. Vorgemerkte
  kleine Bereinigungsbestandsaufnahme weiterhin offen, keine Bereinigung umgesetzt.

## Grundlage: vollständiger Suchbudgetvergleich 004

- **Einstieg:** sauberer eigener Branch `codex/duration-manjaro-004-audit`
  ab `79ff670`, ein Worktree, kein offener PR beim Einstieg. Andere Branches,
  einschließlich zurückgestellter WSL2-Arbeit, erhalten.
- **Originalarchiv:** SHA-256
  `c2d9e330770746030bab9467b682a6b595cac25aa132dbb4decd1c4b03472289` bestätigt;
  523 Dateien, 522 Abschlussmanifest-Einträge, 520 ursprüngliche Verbrauchsanker
  und 72 Quellen geprüft. Eingangsarchiv 001 nicht erneut vorhanden; alle
  eingefrorenen Datenkopien und Bindungen geprüft. Keine Archivquellen oder
  serialisierten Zustände ausgeführt, keine wissenschaftlichen Fits/Suchen.
- **Selbst nachgerechnet:** alle 20 Zellen und 193 Kandidaten durch den
  tatsächlichen Elternprüfpfad, sämtliche Diagnosen, Originalauswahlen,
  Gruppenwerte und 20 Paardifferenzen reproduziert. Alle neuen Referenznachweise
  bei 128 Bit. Unabhängige skalare Kurvenmarker identisch. Zusätzlich alle
  193 Originalbäume nativ nachgerechnet: Vorhersagen/Verluste bitgleich,
  Grammatik, Komplexität und Baumrundreise bestätigt; null Zielfunktionscallbacks.
  Originaldateien unverändert. Eigene Nachweise unter
  `/workspace/audits/duration-manjaro-004/` in `audit.json`, `native_replay.json`
  und `original_sha256.json` samt eigenen Skripten/Logs.
- **Befund:** K200 → K2000: 3/5 → 4/5, neuer unterstützter Erfolg bei Seed
  20261107; planmäßig `supported_structure_gain`. A200 → A2000: 2/5 → 3/5,
  neuer Kurvenerfolg bei Seed 20261106 ohne Erkennerunterstützung;
  `approximation_gain_only`. Unterstützte K-Auswahlen insgesamt weiter 2/5.
  Deutlicher Zwischenpunkt-Gegenfall bei K/20261106, deshalb kein pauschaler
  Schluss aus sinkender Trainings-MSE. Physikalische Identifikation und
  allgemeine Übertragbarkeit bleiben offen; adaptive Entwicklung.
- **Aufwand:** 2.576,5844 Sekunden aufgezeichnete Gesamtdauer; alle Worker unter
  600 Sekunden, Serie unter 7.200 Sekunden. K/A-Iterations-, Profil- und
  Auswahlregeln unverändert. Neue Referenzkontrolle beendet die drei früheren
  Teilserien nicht rückwirkend; erste vier frische Fronten identisch zu 003.
- **Arbeitsstand:** ausschließlich Ergebnis-/Statusdokumentation im neuen
  Ergebnis-PR. Maßgeblicher Head und Dokumentations-CI stehen dort; keine
  Codeänderung oder erneute volle technische Suite für diesen Textnachtrag.
  Die vollständige Implementierungs-CI 41785241800 und das übermittelte
  KI-basierte Review von #59 betreffen den unveränderten Ausführungsstand.
- **Nächster abgegrenzter Schritt:** gesonderten Übertragbarkeitsplan anhand
  dieses Befunds festlegen, keine automatische weitere Budget-/Seedserie.
  Die vereinbarte Erinnerung an eine kurze Bereinigungsbestandsaufnahme wird
  jetzt ausgelöst: funktionierenden Stand und Originalarchiv erhalten, danach
  kleine getrennte Änderungen für konkrete Wartungsprobleme. Noch keine
  Bereinigung implementiert; numerische Abläufe und historische Lesbarkeit
  bleiben erhalten. Der Schwerpunkt bleibt auf wissenschaftlichen Folgetests.

## Grundlage: Implementierung der Vorhersageprüfung


- **Grundlage:** übermitteltes KI-basiertes Methodenreview zu PR #58,
  Head `836f6c0d8e560a6c9900e1a38385cd7137822c96`, Basis
  `4c49723e08f6deb9eb086922c1be546819f3408f`, ohne korrekturbedürftige Befunde.
  Laut Review 61 numerische Assertions, sechs native und acht Python-
  Nachrechnungen bestanden; CI 41781938938 eingesehen. Die Originalarchive
  fehlten im separaten Review. Diese Prüfungen sind übermittelte Nachweise.
- **Planbindung:** SHA-256
  `2a215b6f178c085cad6611070124e09e929f35917eba66723f4522c1fe81393c`,
  zur Laufzeit an den tatsächlichen Merge-Commit `9bff8a2` gebunden.
  Ursprünglicher Plancommit vor Code `68cbe10`; frühere Planbytes unverändert.
- **Umsetzung:** Originalbaum mit rationalen Grundoperationen und RN64,
  gerichtete MPFR-Bereiche mit einem Nachbarschritt für exp/sin/cos,
  unveränderte Präzisionsleiter und rationale Breitenentscheidung. Neue
  gepinnte Abhängigkeit gmpy2 2.2.2. Referenzarbeit direkt in Worker und
  Elternprozess, ohne zusätzlichen Prozess, Suchzustand oder Cache.
  Tatsächliche Bibliotheksversionen werden protokolliert; lokale Kontexte
  ändern die Float64-Suchumgebung nicht. Vollständige unabhängige Nachrechnung
  aller Belege einschließlich ungewählter Kandidaten.
- **Erhalten:** native und tabellarische Verluste, eigene Reduktionsschranken,
  Originalauswahl, Datenrollen, Parameter-/Aliasreplays, Strukturerkenner,
  Optionen einschließlich `should_simplify=false` und Zeitgrenzen 600/7200.
  Keine wissenschaftliche Cloud-Suche, kein WSL2- oder Parallelisierungsschritt.
- **Originaldatenbezug:** Archiv 003 erneut gegen den bekannten SHA und alle
  143 ursprünglichen Dateihashes bestätigt. Fixture enthält 34 originale
  Kandidaten sowie zehn ausdrücklich nachträgliche CSV-Rekonstruktionen;
  kein Archivcode und keine serialisierten Suchzustände ausgeführt. Alle
  44 Vorhersagereferenzen bestehen hier bereits bei 128 Bit. Die vier alten
  Abweisungsfälle sind abgedeckt; das ist kein vollständiger Serienbefund.
- **Selbst ausgeführte technische Nachweise:** 183 gezielte Python-Tests
  bestanden. Der feste native Lauf
  `results/prediction-reference-development-003.json` bestätigt alle 44 Bäume,
  deren unveränderte nativen Vorhersagen/Verluste und die neue Kontrolle;
  zusätzlich 152 unabhängige gerichtete MPFR-/Knotenfolge-Assertions.
  Referenzarbeit für 44 Bäume hier 1,35 Sekunden, fester Gesamttest nach
  Runtime-Start 18,31 Sekunden; keine Laufzeitgarantie für neue Suchfronten.
  Referenz: gmpy2 2.2.2 / MPFR 4.2.1 / GMP 6.3.0; Gegenrechnung:
  Julia 1.13.1 / MPFR 4.2.2. Null Zielfunktionscallbacks, keine Suche/Fits.
  Ruff, Format, Dokumentation und unveränderte frühere Planbytes bestätigt.
- **Abgeschlossener Prüf-/Übergabestand:** vollständige technische CI
  41785241800 am Head `401ca5d` bestanden, einschließlich 2.075 Python-Tests,
  festem 44-Baum-Nachweis und allen Integrationen. Übermitteltes KI-basiertes
  Implementierungsreview desselben Heads ohne korrekturbedürftige Befunde:
  laut Review 104 fokussierte Python-Tests und 1.012 separat mit Decimal/Taylor
  geprüfte Modellwerte bestanden; Originalarchive fehlten dort. Befund und
  Aussagegrenzen stehen in [PR #59](https://github.com/craexxn/ringdown-sr/pull/59).
  Danach manueller Squash-Merge und frischer Manjaro-Lauf 004; Ergebnis oben.
- **Vormerkung nach vollständiger Manjaro-Verifikation:** bei der gemeinsamen
  Auswertung ausdrücklich an eine kurze Bestandsaufnahme für gezielte
  Bereinigungen erinnern. Zuerst funktionierenden Code und Originalergebnisse
  sichern; nur konkrete Wartungsprobleme, kleine getrennte Änderungen mit
  Regressionen. Numerische Reihenfolge, Suchverhalten, eingefrorene Pläne und
  historische Lesbarkeit erhalten. Kein großes Refactoring; reine technische
  Testerfolge lösen die Vormerkung noch nicht aus.

## Grundlage: Vorhersageabweichung in Lauf 003

- **Abgeglichener Einstieg:** sauberer eigener Branch
  `codex/duration-manjaro-003-audit` auf
  `e501e9d83315289cb4c59716495e93aa25154ecd`, ein Worktree, `origin/main`
  identisch, keine offenen PRs beim Einstieg. PR #56 ist tatsächlich gemergt;
  sein Codebaum entspricht dem geprüften Head `be887730d9f57c5fbede914240b57a3724e5eb6d`.
  Andere Branches einschließlich aufgeschobener WSL2-Arbeit bleiben erhalten.
- **Selbst ausgeführter Originalaudit:** SHA-256 bestätigt, 143 Dateien
  erfasst, 96 Verbrauchsanker und 69 Quellen geprüft. Alle vier abgeschlossenen
  Zellen mit 34 Kandidaten, Originalauswahlen und Diagnosen erneut verifiziert.
  Die zehn CSV-Bäume der fünften Zelle nativ ohne Suche/Fit nachgerechnet:
  sämtliche gespeicherten Verluste bitgenau, alle separat geprüften Verlust-
  und Reduktionsbedingungen bestanden; vier Vorhersagevergleiche scheitern.
- **Ursache des ersten Abbruchs:** CSV-Index 5, Messpunkt 18 exakt reproduziert.
  Benachbarte Float64-Ergebnisse der inneren `exp`-Operation werden durch
  Division mit einer großen Konstante im Sinusargument verstärkt. 81 Teilbäume
  nativ/NumPy/hochpräzise ausgewertet; erste verursachende Operation zusätzlich
  mit 100 und 200 Dezimalstellen geprüft. Kein Archivcode und keine
  serialisierten Zustände ausgeführt; Originaldateien unverändert.
- **Ergebnisgrenze:** alle vier abgeschlossenen Originalauswahlen bestehen die
  Kurvenkriterien, nur eine die bestehende Struktur-/Parameterdiagnose.
  Der vollständige Vergleich bleibt gesperrt; aus CSV-Replays der gescheiterten
  Zelle wird keine nachträgliche Originalauswahl oder positive Verifikation.
- **Arbeitsstand:** ausschließlich Audit-/Statusdokumentation; keine Änderung
  an Laufzeitcode, eingefrorenen Plänen, Toleranzen oder Suchkonfiguration.
  Lokale Auditbelege unter `/workspace/audits/duration-manjaro-003/`:
  `audit.json`, `native_replay.json`, `separate_loss_checks.json`, `trace.json`
  und `rounding_case.json`. Quellskripte dort sind eigene Auditwerkzeuge,
  kein ausgeführter Archivcode. Dokumentationsprüfung und PR-Stand stehen
  im zugehörigen PR; keine vollständige Testsuite für diese reine Textänderung.
- **Nächster abgegrenzter Schritt:** die im Befund vorgeschlagene baumabhängige
  Vorhersageprüfung methodisch präzisieren, unabhängig begründen und vor Code
  versionieren. Alle vier betroffenen CSV-Bäume und echte Fehlerfälle müssen
  abgedeckt werden. Keine pauschale Toleranzerhöhung und noch kein Neustart.
  Eine Erweiterung des Strukturerkenners bleibt eine getrennte Entscheidung.

## Historisch: inkonsistenter nativer Verlust in Lauf 002

- **Abgeglichener Einstieg:** sauberer Branch `codex/duration-manjaro-002-audit`
  auf `76a740018b4426bc1651a5fed3bf214659a083cf`, ein Worktree, `origin/main`
  identisch, keine offenen PRs. Andere Branches erhalten. Die aufgeschobene
  WSL2-Datenportabilität bleibt ausschließlich im lokalen Branch
  `codex/frozen-archive-inputs` bei `c5f1c5c`; nicht Teil dieser Änderung.
- **Originalaudit:** Archivhash bestätigt, 143 Dateien, 96 Verbrauchsanker,
  68 Quellen und alle vier abgeschlossenen Zellverifikationen geprüft.
  Die letzten zwei Originalauswahlen bestehen Kurven-/Parameterdiagnose;
  Gesamtvergleich weiter gesperrt. Sieben feste native CSV-Replays ohne
  Suche/Fit: sechs gespeicherte Verluste bitgenau, der siebte reproduziert
  exakt den gemeldeten Abstand `0.03399585286266448` zu
  `0.03399585394761332`. Keine serialisierten Zustände ausgeführt.
- **Begründung:** Ein unabhängiger Achtpunktfall beweist in beiden nativen
  Vereinfachungspfaden veraltete Verluste. Ohne Mutationshistorie bleibt die
  alleinige Ursachenzuordnung für den Archivfall offen. Die strenge
  Verlustprüfung ist korrekt und bleibt unverändert.
- **Plan vor Code:** [gemeinsames Profil ohne automatische Vereinfachung](search_duration_simplification_plan.md),
  Commit `f13d7687ddd06d5c68fbbf7ae5baa67639d74ca3`, SHA-256
  `46fb2510957a4ee37d3f61e59291b8a5081db9ff64e7bd36a62aad0073901a0d`.
  Format 3 setzt nur im Suchbudgetpfad `should_simplify=false`; alle früheren
  nativen Aufrufer behalten `true`. Optionen werden nativ und im Elternprozess
  absolut geprüft, einschließlich erster Zelle. Frühere Planbytes bleiben gebunden.
- **Selbst ausgeführte Prüfungen:** alle 1.929 Python-Tests, Ruff, Format und
  Dokumentationsprüfung bestanden. `results/duration-simplification-technical-003.json`
  bestätigt die drei festen nativen Replayfälle, 180 native Assertions und
  zusätzliche Callback-Guard-Prüfungen ohne Suche/Fit. Die vollständige lokale
  Integration `results/duration-simplification-integration-001` bestand:
  zehn native Profile, 20 Pythonprofile, feste Referenzen und fünf frische
  K2–A2–K3–A3–K2-Worker am Achtpunkt-Signal; wiederholte Front identisch.
  Maßgeblicher Head, vollständige CI und gezieltes KI-basiertes Review werden
  im PR festgehalten. Kein Merge und kein wissenschaftlicher Lauf hier.
- **Nächster Schritt:** nach Prüfung und manuellem Merge vollständige frische
  Serie `duration-manjaro-003`, unveränderte 20-Zellen-Anordnung, alle Seeds
  und Budgets, 600/7200 Sekunden. Keine Übernahme alter Teilzellen, kein
  Warmstart und keine rückwirkende Umwertung. [Startweg](search_duration.md).
- **Nachgetragener Reviewstand:** übermittelter KI-basierter Befund zu Head
  `be887730d9f57c5fbede914240b57a3724e5eb6d` gegen `76a740018b4426bc1651a5fed3bf214659a083cf`
  ohne korrekturbedürftige Befunde; im [PR #56](https://github.com/craexxn/ringdown-sr/pull/56)
  dokumentiert. Die separate Reviewprüfung hatte keinen Zugriff auf die
  Originalarchive. Der anschließende Manjaro-Lauf 003 ist oben eingeordnet.

## Historisch: Versionierte Verlust- und Strukturverifikation


- **Abgeglichener Einstieg:** eigener sauberer Branch `codex/duration-abort-audit`
  bei `6dccd469fdb9f1688f54755b3c6c48e4f105e14d`, ein Worktree, andere Branches
  erhalten. `main` weiterhin `d4899ba`; nur PR #55 offen und als Entwurf.
  Die Fortsetzung erweitert diesen PR um die begründete Korrektur; kein Merge.
- **Plan vor Implementierung:** [Verifikationsergänzung](search_duration_verification_plan.md),
  Commit `2a0b50926cd2983d0cd6cc1307ccc28d0a2822fa`, SHA-256
  `b6f7cef2227eeacccf8156d02e8899e6fc83b7bd1f29735c1a402922a9d83062`.
  Der ursprüngliche Suchbudgetplan wird zusätzlich weiter auf seine alten
  Bytes geprüft; frühere Pläne und Archive unverändert.
- **Implementierung:** Suchbudget-/Profilformat 2 aktiviert allein den neuen
  gewöhnlichen MSE-Nachweis. Exakte rationale Quadratsummen und hergeleitete
  Reduktionsschranken prüfen jeden Verlust gegen eigene Residuen; nativer
  Verlustvergleich und Vorhersageprüfung bleiben bestehen. Der Elternprozess
  berechnet alle Kandidatennachweise neu. Auswahl bleibt nach nativer MSE.
- **Strukturdiagnose:** optionaler Erkenner für genau einen Sinus/Kosinus im
  Zähler und einen Exponentialfaktor im Zähler oder Nenner. Exakte rationale
  Radiant-/Pi-Anteile, begrenzte Pi-Konversion, rohe und Alias-Replays bleiben
  getrennte Gates. Ältere Aufrufer behalten den bisherigen Standard.
- **Prüfungen am ersten Implementierungsstand ab32fcf:** alle 1.907 Python-Tests,
  Ruff und Formatprüfung bestanden lokal; darunter 53 neue numerische/strukturelle Gegenprüfungen und alle 31
  Suchbudget-Treibertests. Die beiden CSV-Formeln
  erfüllen Kurven- und Parameterdiagnose ohne Nachfit oder Baumänderung.
  Vollständige Python-/Julia-CI und neue feste native Regressionstests sind
  erforderlich; aktueller Head und abgeschlossene Prüfnachweise stehen in
  [PR #55](https://github.com/craexxn/ringdown-sr/pull/55). Ein erster lokaler
  nativer Prüflauf bestand die fachlichen Assertions, brach aber wegen während
  des Laufs geänderter Quellen an der abschließenden Quellenbindung ab;
  er ist kein vollständiger Prüfnachweis. Die vollständige Wiederholung mit
  unveränderten Quellen bestand: `results/duration-replay-technical-002.json`,
  beide nativen Verluste und Vorhersagen bitgenau bestätigt, beide neue
  Verlust- und Parameterdiagnosen bestanden, null Such-/Fitaufrufe.
- **Technische Tabellenpräzisierung:** Die anschließende vollständige lokale
  Integration bestand K2/A2, scheiterte aber in K3 an einem zusätzlichen
  CSV-Rundungseffekt. Gepinntes Pandas liest `0.008261169598036541` als
  `0.0082611695980365`. [Befund und Präzisierung](search_duration_table_loss_note.md)
  wurden vor der Korrektur als `fee62058992c84a9930aa765233ebdc095c54cb1`
  eingefroren; der Hash ist zusätzlich im Laufzeitpfad gebunden. Die Tabellen-
  kontrolle bleibt beim alten relativen Vertrag; echte native und Python-
  Verluste müssen unverändert die strengere Residuenprüfung bestehen.
  Der konkrete CSV-Fall und ein falscher Tabellenwert sind eigene Tests.
  Der fehlgeschlagene technische Lauf bleibt erhalten. Vollständige Integration
  und CI müssen am korrigierten Head erneut bestehen; aktuelle Nachweise in #55.
- **Regressionsdaten korrigiert:** CI 41682098788 am Head `78f3e94` fand sechs
  fehlgeschlagene Skalierungsfälle unter sonst 1.902 bestandenen Python-Tests.
  Die neuen Tests kombinierten gespeicherte native Vorhersagen/Verluste mit
  erneut generierten Beobachtungen. Die CI-Referenz-MSE dieser Kombination
  unterscheidet sich nachweislich von jener der Original-Eingabebits.
  Die Fixture bindet deshalb nun Trainingszeiten, Beobachtungen und beide
  Replays als zusammengehörige Float64-Vektoren. Der feste native Test nutzt
  dieselben ursprünglichen Eingaben; Laufzeitprüfung und Toleranzen unverändert.
  Die parallel laufende lokale Integration 002 wurde für diese Testkorrektur
  unterbrochen und liefert keinen vollständigen Abschlussnachweis.
- **Gezieltes KI-basiertes Review und P3-Korrektur:** Übermittelter Befund zu
  `70791db19755a31e4f6d689c5bc8882930138705` gegen
  `d4899ba3a858576758b055c3b36bffb010d5c305`: Verlustprüfung und Phasen-/Alias-
  umrechnung grundsätzlich methodentreu; ein Randfall der Normalbereichssperre.
  Der Gegenfall wurde selbst reproduziert: 128 Residuen `2**-511`, normale
  Referenz-MSE `2**-1022`, aber ein akzeptierter subnormaler nativer Verlust
  `nextafter(2**-1022, 0)`. `_reduction` prüft nun auch jeden zu bestätigenden
  Verlust selbst auf null oder Normalbereich. Die getrennte CSV-Regel und
  die eingefrorenen Pläne bleiben unverändert. Acht zusätzliche Grenzfälle
  decken gemeldete und neu berechnete Verluste sowie die erlaubte Grenze
  und CSV-Ausnahme ab; sechs davon scheiterten am alten Code. Nach Korrektur
  bestanden alle 116 gezielten Verlust-, Struktur-, Plan- und Treibertests
  sowie Ruff/Format. Der bisherige vollständige CI-Nachweis mit 1.908 Tests
  gehört zu `70791db`; neuer Head und seine vollständige CI stehen in
  [PR #55](https://github.com/craexxn/ringdown-sr/pull/55). Eine erneute
  Methodenreviewrunde ist für diesen begrenzten Befund nicht erforderlich.
- **Nächster wissenschaftlicher Schritt vorbereitet:** nach vollständiger
  technischer Prüfung und Merge `duration-manjaro-002`, alle 20 Prozesse neu,
  gleiche vorab festgelegte Seeds, Reihenfolge, Budgets und Abbruchgrenzen.
  Keine Übernahme der ersten zwei Zellen; bereits gesehene Seeds ausdrücklich
  als adaptive Entwicklungsprüfung einordnen. Befehle in der
  [Bedienung](search_duration.md). Hier keine wissenschaftliche Ausführung.

## Historisch: Audit des abgebrochenen Suchbudgetvergleichs

- **Arbeitsstand:** sauberer Einstieg auf `codex/search-duration-preparation`
  bei `4a9286bfe1aa49db3eda174a3aa14c69f1160e74`, ein Worktree, andere Branches
  erhalten. Remote geprüft, keine offenen PRs beim Einstieg. Neuer
  Dokumentationsbranch `codex/duration-abort-audit` auf `main`
  `d4899ba3a858576758b055c3b36bffb010d5c305`; keine Laufzeitänderungen.
- **Befund:** [Originalarchiv-Audit und numerische Nachrechnung](search_duration_results_manjaro_001.md).
  Archivhash `d73e990cf0c8092f841bc402aa247eca0311c963421249b5e60ae2e73c55074a`;
  im übermittelten Text fehlte das erste Zeichen. Zwei Zellen vollständig,
  dritte bei `no_nested_trig`, Seed 20261103, 2000 Iterationen nach beendetem
  Fit gescheitert. 17 Zellen nicht gestartet; alle Aggregate gesperrt.
- **Eigener Nachweis:** 93 Dateien, 58 ursprüngliche Dateianker und 65 Quellen
  geprüft; beide abgeschlossenen Zellverifikationen exakt reproduziert.
  Alle acht CSV-Bäume von Zelle 3 nativ ohne Suche/Fit nachgerechnet, sämtliche
  gespeicherten Verluste bitgenau reproduziert. Python-/Julia-Vorhersagen der
  zwei guten Formeln unterscheiden sich höchstens um `1,11e-16`; der rein
  relative Vergleich ihrer nahezu verschwindenden MSE löst den Abbruch aus.
  Beide Formeln liegen auf beiden Rastern klar innerhalb der Kurvengrenzen.
- **Zweite Grenze:** Der Erkenner unterstützt bisher `exp * cos`, nicht
  `sin / exp`; damit weiterhin `not_supported / not_assessed`. Algebraische
  Parameter und Kurvenbefund sind dokumentiert, keine rückwirkende Änderung
  der Originalmarker oder nachträglich veröffentlichte Auswahl.
- **Nächster Schritt:** mathematisch begründete, separat gebundene
  Verifikationsergänzung und eng begrenzte Strukturdiagnose vor weiteren
  wissenschaftlichen Suchen. Umgang mit bereits gesehenen Seeds vor Ausführung
  festlegen. Keine automatische Wiederaufnahme, keine Ersatzwahl und kein
  abgeschlossener Budget-/Grammatikvergleich. Originale und Pläne unverändert.
- **Dokumentationskorrektur:** versehentlich beim Konfliktlösen in #54
  eingefügten URL-Text im historischen Nachweis entfernt. Passende Prüfung:
  schlanke Dokumentations-CI; keine neue Suche, Optimierung oder Voll-CI
  für diesen reinen Dokumentationsnachtrag.

## Historisch: Vorbereitung des Suchbudgetvergleichs

- **Beschluss:** 200/2.000 äußere Suchiterationen, beide Grammatiken, fünf neue
  Seeds und 20 frische Prozesse. Zwei Stunden Gesamtgrenze ausdrücklich
  gewählt; 600 Sekunden je Worker. Lokale Konstantenoptimierung bleibt 100/2.
  Die [Literaturauswertung](search_duration_literature.md) liefert Gründe und
  Ressourcenbeispiele, keine optimale Ringdown-Laufzeit.
- **Plan vor Code eingefroren:** [Methodenplan](search_duration_plan.md),
  Commit `194cfb499e8c53b8243d19c4d11d58a006baff95`, SHA-256
  `8906a66930848d733e5b2744d40c5fa9c4051db2b876e200908d74ae9ac0b75d`.
  Alle sieben bisherigen Pläne und Originalbefunde bleiben erhalten.
- **Arbeitsbasis:** Branch `codex/search-duration-preparation` auf dem
  Ergebnis-Head `e6472bba72b672642987d3ffd55c3bd59694ac05` von PR #53.
  Dieser Ergebnisnachtrag ist enthalten; `main` blieb beim Einstieg `23a2113`.
- **Umsetzung:** isolierter neuer Treiber verwendet die bestehende strenge
  Prüfung und Abbruchsicherung. Zusätzlich Prüfung des tatsächlichen
  `equation_search`-Budgets; keine Änderung der numerischen Zielfunktion.
  Vier Gruppen und sämtliche Seedpaare; Freigabe erst nach allen 20 Zellen.
  Ein positiver Strukturbefund muss zu einem neuen 0→1-Erfolg derselben hohen
  Originalauswahl gehören. Bedienung: [Suchbudgetvergleich](search_duration.md).
- **Vorhandener technischer Nachweis:** Am Implementierungs-Head
  `98f60210f19ec344ba1724a51f399f6581791cf8` bestand die vollständige
  [CI 41616411175](https://github.com/craexxn/ringdown-sr/actions/runs/41616411175):
  1.846 Python-Tests und sämtliche nativen Integrationen. Run, Schritte und
  Logs wurden selbst geprüft; der temporäre Mergebaum war exakt dateigleich.
  Lokal bestanden 46 gezielte Tests und die neue native Integration mit zehn
  Optionsprofilen, 20 Pythonprofilen, sechs Referenzen, 28 Grammatikfällen und
  fünf kleinen Suchworkern. Die wiederholte K2-Front war identisch.
- **Übermitteltes KI-basiertes Review zu PR #54:** Head
  `98f60210f19ec344ba1724a51f399f6581791cf8`, Vergleichsbasis
  `23a21131e6fafcdc748e47098c018a1158f1629b`; alle 18 geänderten Dateien,
  einschließlich Ergebnisnachtrag #53, und relevante Aufrufer geprüft.
  Im geprüften Umfang methodentreu, kein gefundener Laufzeitfehler; ein P2
  im Test der Abschlussveröffentlichung. Dessen Injektion griff schon beim
  gesperrten Startbericht. Eigene Reproduktion bestätigt: Der alte Test bestand
  mit null Workern, obwohl jeder Aufruf von `finalize()` zum Testfehler geführt
  hätte. Die im Review genannten weiteren acht Gegenprüfungen und 30 skalaren
  Formelmetriken sind übermittelte Nachweise und wurden hier nicht wiederholt.
- **Gezielte P2-Korrektur:** Nur der Test und Statusdokumentation geändert.
  Die Injektion greift erst nach dem positiven Rename mit `completed / passed`.
  Sie verlangt 20 durchlaufene Mock-Worker, 20 abgeschlossene Zellen,
  freigegebene Aggregate und ein vorhandenes Abschlussmanifest vor dem Fehler.
  Danach müssen die Aggregate gesperrt und das Manifest entfernt sein.
  Alle drei Fälle bestehen: `OSError`, `KeyboardInterrupt` und eine simuliert
  überschrittene Zeitgrenze, die das echte `clock.check()` nach dem Rename
  abfängt. Zusätzliche reine Testmutationen ohne Widerruf beziehungsweise mit
  zurückbleibendem Manifest werden jeweils in allen drei Fällen erkannt.
  Keine Änderung an Laufzeitcode, Daten, Pins oder eingefrorenen Plänen.
- **Aktueller Prüfstatus:** Die gezielte Gegenprüfung erledigt den P2-Befund;
  eine weitere Methodenreviewrunde ist laut übermitteltem Review nicht nötig.
  Der genaue Korrektur-Head und die automatisch für Teständerungen gestartete
  vollständige CI stehen in [PR #54](https://github.com/craexxn/ringdown-sr/pull/54).
  Die frühere erfolgreiche CI ist kein Nachweis für den neuen Head.
  Keine wissenschaftlichen 200-/2.000-Suchen hier.
- **Nächster Schritt:** vollständige CI des Korrekturstands vor Merge und
  einmaliger Manjaro-Serie abschließen. Weitere Tests erst aus den
  wissenschaftlichen Ergebnissen begründen, keine automatische Budgetleiter.

## Historisch: Abgeschlossener Grammatikvergleich und Ergebnisnachtrag

- **Einstieg selbst abgeglichen:** sauberer Branch
  `codex/trigonometric-grammar-preparation` bei
  `b4c363ada9d3c35f46ec0eec36687dda82c5fe0e`, ein Worktree, weitere lokale
  Branches erhalten. Remote-Fetch erfolgreich, keine offenen PRs beim Einstieg.
  `main` steht bei `23a21131e6fafcdc748e47098c018a1158f1629b`; gleicher
  Dateibaum wie der geprüfte Implementierungs-Head. Kein eigenständiger Merge.
  Neuer Ergebnisbranch `codex/grammar-results-manjaro-001` auf dieser Basis.
- **Ausführung:** `grammar-manjaro-001` am sauberen Commit `23a2113`,
  sechs frische Zellen in festgelegter Reihenfolge. Aufgezeichnet am 03.11.2026
  von 09:10:15 bis 09:16:26 UTC; insgesamt 371,287 Sekunden.
  Originalarchiv-SHA-256 selbst bestätigt:
  `8d7fc8b09ed9c5091acef5237f5512ddb9fb014598e72ee3d9d4e435f33e3915`.
- **Eigener lesender Audit:** 165 Dateien, 164 Gesamtmanifesthashes,
  sämtliche Zellprüfsummen, 162 eingefrorene Dateianker und 59 Quellen gegen
  den Ausführungscommit geprüft. Planbytes, Eingabebits und Trainingsrollen
  stimmen. Alle sechs vorhandenen Zellverifikatoren, gespeicherten nativen
  Options-/Syntax-/BLAS-Nachweise, Referenzdiagnosen und Aggregate bestehen.
  Unabhängiger skalarer Replay aller 51 Bäume bestätigt beide Raster,
  Vorhersagen, Residuen, MSE, Originalauswahl und Grammatikregel. Keine neue
  Julia-Ausführung; serialisierte Zustände/Pickles nicht geladen.
- **Ergebnis:** beide Arme 0/3 erfolgreiche Originalauswahlen, kein
  kurvenguter ungewählter Kandidat. Alle 51 Strukturdiagnosen `not_supported`,
  Parameter und physikalische Identifikation `not_assessed`. A verbessert
  den ersten Seed, erhöht aber MSE/RMS beim zweiten und dritten. Die
  [Detailauswertung](trigonometric_grammar_results_manjaro_001.md) enthält
  Originalformeln, vollständige Fehler, Nenner, Unterschiede und Aufwand.
  Kein Wechsel zur eingeschränkten Grammatik, keine weitere Restriktionsstufe.
- **Prüfgrenzen:** das frühere Eingangsarchiv wurde hier nicht erneut gehasht;
  die im neuen Archiv gespeicherten Arrays wurden direkt gegen die
  eingefrorenen Bits geprüft. 15 veröffentlichte historische 100/2-Metriken
  stimmen exakt mit den frischen K-Auswahlen überein; der vollständige frühere
  Budgetarchiv-Audit bleibt offen. Der Alias-Blindfleck bei `8*fs` bleibt
  bestehen, `trajectory-manjaro-001` bleibt `incomplete / failed`.
- **Arbeitsstand:** ausschließlich neuer Ergebnisbericht, README und dieses
  bestehende Arbeitsdokument. Code, Pins, Auswahl und alle sieben
  eingefrorenen Laufzeitpläne unverändert. Die erfolgreiche vollständige
  [Implementierungs-CI](https://github.com/craexxn/ringdown-sr/actions/runs/41600969196)
  und das übermittelte KI-basierte Review aus #52 bleiben vorhandene
  Nachweise; keine routinemäßige Wiederholung. Der Ergebnis-PR hält den
  vollständigen Dokumentations-Head und dessen schlanke Prüfungen fest.
  Lokale Audithilfen und Nachrechnungen:
  `/workspace/audits/grammar-manjaro-001/`; Originale unverändert erhalten.
- **Nächster abgegrenzter Schritt:** das weitere methodische Vorgehen anhand
  der abgeschlossenen Befunde ausdrücklich neu abwägen. Keine Wiederholung,
  zusätzlichen Seeds, Budgets, Nachfits oder automatische Methodenänderung.
  Freie Formelfindung bleibt Forschungsziel; Auswahlverfahren,
  Übertragbarkeit und Hauptversuche zur Hintergrundlänge/Kovarianzgewichtung
  bleiben eigenständige offene Entscheidungen.

## Historisch: Angenommener Grammatikvergleich vor Manjaro-Ausführung

- Erneuter Einstieg: sauberer Checkout `codex/free-form-methods-literature`
  bei `114bb24dd983c0316c89379bc9477bed5835655a`, ein Worktree; weitere lokale
  Branches erhalten. Remote-Branches vollständig abgefragt, einzig PR #51
  offen und als Entwurf konfliktfrei. `main` unverändert bei
  `2d9ed90043628f0c3b2f948634b1bdcd769bc886`. Kein Merge ausgeführt.
- Veröffentlichungsbranch `codex/trigonometric-grammar-preparation` auf dem Literatur-Head.
  Die neue Arbeit baut auf PR #51 auf; solange dieser offen bleibt, enthält ein
  Vergleich gegen `main` auch die Literaturdokumentation. Keine Umschreibung
  vorhandener Commits oder fremder Arbeit.
  Der erste Push wurde wegen der Commit-E-Mail-Privatsphäre abgewiesen.
  Der lokale Vorbereitungsbranch `codex/trigonometric-grammar-control` bleibt
  erhalten; die Veröffentlichung verwendet eine öffentliche GitHub-Noreply-
  Identität und einen neuen Plancommit bei identischen Planbytes.
- **Angenommen:** Der zuvor bedingte Vergleich ist ausdrücklich beauftragt;
  die wissenschaftliche Ausführung bleibt auf Manjaro. Hier vollständig
  vorbereiten. [Verbindlicher Plan](trigonometric_grammar_plan.md), Commit
  `5de1a4a0bbb8282ac77f06e21f0314acaa99eade`, SHA-256
  `e8fe21344cedc93196d77e83918eb989907fe75e7cfa7219ee17d22661be70b5`.
  Genau sechs Zellen, bekannte Seeds mit wechselnder Paarreihenfolge, 100/2,
  beide Häufigkeitsschalter und ein zusätzlicher Syntaxprior im A-Arm.
- **Implementiert:** Eigener Profil-/Worker-/Treiberpfad mit nativer absoluter
  Optionsprüfung, vier vollständigen Verschachtelungspaaren, Kontrolle aller
  exportierten A-Bäume und bisherigen Verlust-/Auswahl-/Replaygates.
  Quellen und Datenrollen sind manifestiert; Abbruch- und Berichtssperren
  einschließlich Widerruf unvollständiger Abschlüsse bleiben erhalten.
  Allgemeine Suchdefaults, Pins und die sechs bisherigen Laufzeitpläne
  bleiben unverändert. Der neue Plan ist zusätzlich der vollen CI zugeordnet.
- **Prüfumfang:** Python-Gegenfälle für Profile, manipulierte Artefakte,
  Auswahl-/Strukturgates, Zeitgrenzen und Abbrüche; native Options-/Syntax-/
  Aliasreferenzen und eine technische K–A–K-Folge auf `y=1+t`. Die sechs
  wissenschaftlichen Zellen sind keine Tests. Konkrete Ergebnisse und
  Abschlusszustand werden am vollständigen Head im Implementierungs-PR gesichert.
  Keine zusätzlichen Agenten oder routinemäßige Reviewrunde.
- **Umgebung selbst abgeglichen:** Cloud läuft, Richtlinien aktuell und
  durchgesetzt, keine konfigurierten Geheimnisse/VPN-Verbindungen. Vorhandene
  Python-/Julia-Umgebung und beschreibbare Cachepfade verwendet. Git-Fetch mit
  Netzwerkfreigabe funktioniert über den bestehenden Proxy; keine Änderung
  von Pins, Proxy oder TLS. Haswell/Threadlimit 1 nur für den Kontrollpfad.
- **Nächster Schritt:** Nach vollständiger technischer Prüfung genau eine
  Manjaro-Serie am dokumentierten sauberen Commit gemäß
  [Bedienung](trigonometric_grammar.md), anschließend Originalarchiv sichern
  und Ergebnisse gegen die eingefrorenen Regeln auswerten. Keine automatische
  Wiederholung, Ersatzwahl, Budgeterhöhung oder Hauptversuchsfreigabe.
  Der frühere Budgetarchiv-Audit bleibt offen; frühere numerische Nachweise
  wurden hier nicht wiederholt. `trajectory-manjaro-001` bleibt `incomplete / failed`.

## Historisch: Literaturabwägung nach abgeschlossenen Pilotkontrollen

- Einstieg in dieser Cloudinstanz: sauberer Branch `work` bei
  `f3c0cb49ff9213b651ad4cb4ce766958f0b1e2d1`, ein Worktree. Der weitere
  lokale Branch `codex/cloud-environment-setup` blieb erhalten. Remote-Branches
  vollständig über die GitHub-Schnittstelle abgefragt; keine offenen PRs.
- PR #50 ist laut selbst gelesenen GitHub-Metadaten am 03.11.2026 um
  08:21 Uhr Europe/Vienna als `2d9ed90043628f0c3b2f948634b1bdcd769bc886`
  übernommen. Der Remotevergleich dieses Commits gegen `main` ist identisch.
  Geprüfter Ergebnis-Head bleibt `1c3f65f0d625c24d2cefe7c9c105c3e85ca7c56a`,
  damalige Basis `d97c95ddff7facf9d5fc766834855697478c49b6`.
  Kein Merge durch diesen Arbeitsschritt.
- Neuer Dokumentationsbranch `codex/free-form-methods-literature` ab `2d9ed90`.
  Der Shell-Aufruf `git fetch origin` scheiterte an der Verbindung zum
  konfigurierten Proxy; der Remoteabgleich erfolgte über den verfügbaren
  GitHub-Konnektor. Keine Umgehung von Proxy oder TLS.
- **Selbst gelesen/geprüft:** Arbeitsregeln, README, aktuelle Befund- und
  Methodenpläne; Original-Exposé, insbesondere PDF-Seiten 2–3; die in der
  [Literaturabwägung](free_form_method_assessment.md) benannten Primärtextabschnitte
  und versionsgebundenen Backendquellen. Persönliche PDF-Angaben werden nicht
  ins Repository übernommen. Kein vollständiger Zugriff auf andere Chats
  und keine Reproduktion der Literaturimplementierungen behauptet.
- **Übernommen geprüft:** Die dokumentierten früheren Archivnachrechnungen
  und CI-Ergebnisse bleiben Nachweise ihrer jeweiligen Arbeitsschritte.
  Hier keine erneute unabhängige numerische Nachrechnung. Das frühere lokale
  Auditverzeichnis `/workspace/audits/trajectory-manjaro-002/` ist in dieser
  Instanz nicht vorhanden; sein Fortbestand wird nicht vorausgesetzt.
- **Ausgearbeitet, nicht angenommen:** Vorwissensbilanz, neun Literaturquellen
  mit Zugriffsgrenzen, vier Optionen und ein bedingter Vorschlag für genau eine
  Grammatikablation. Das Verbot trigonometrischer Nachfahren erzwingt keine
  Ringdown-Form, ist aber ein zusätzlicher Prior; auch Verschlechterung ist
  durch verwandte GP-Befunde plausibel. Pause bleibt die begründete Alternative.
- **Arbeitsumfang:** Neues fachliches Abwägungsdokument; README und dieses
  bestehende Fortsetzungsdokument nachgeführt. Keine neue Projektchronik,
  keine zusätzlichen Agenten oder routinemäßige Reviewrunde. Kein Code,
  Test, Pin, Konfiguration oder eingefrorener Laufzeitplan verändert.
  Die vorhandene `.venv` und beschreibbare UV-Cacheumgebung sind für die
  schlanke Dokumentationsprüfung geprüft; Julia wurde nicht gestartet.
- **Selbst ausgeführte Prüfungen:** `uv run --locked python scripts/check_ci.py
  docs` erfolgreich für 49 Markdown-Dateien einschließlich des neuen
  Abwägungsdokuments; geprüft werden Format und lokale Dateiziele, keine
  externen HTTP-Ziele. `git diff --cached --check` ohne Befund. Der Diff
  umfasst ausschließlich die drei genannten Dokumente; die sechs zur Laufzeit
  gebundenen Pläne bleiben unverändert. Keine technische Testsuite wiederholt.
  Der gesicherte Head und der entfernte CI-Status werden im zugehörigen
  Literatur-PR festgehalten.
- **Nächster abgegrenzter Schritt:** Über den Vorschlag entscheiden; erst bei
  Annahme einen eigenen verbindlichen Methodenplan und danach einen technisch
  geprüften Pfad erarbeiten. Keine automatische Implementierung, zusätzliche
  Budgetstufe, Instrumentierung, Ersatzwahl oder Suchserie. Hauptversuche,
  wissenschaftliche Formelauswahl und früherer Budgetarchiv-Audit bleiben offen.

## Historisch: Originalarchiv der zweiten Suchbeobachtung geprüft

- Einstieg: ein sauberer Worktree auf `codex/trajectory-manjaro-handoff` bei
  `ff25de891b4266bcdf419ad6a7cba3ebe1808dfc`. Remote-Branches, Worktrees und
  offene PRs geprüft; PR #49 inzwischen als
  `d97c95ddff7facf9d5fc766834855697478c49b6` übernommen, keine offenen PRs.
  Neuer Ergebnisbranch `codex/trajectory-results-manjaro-002` auf dieser Basis.
- Originalarchiv `trajectory-manjaro-002.tar.gz`, SHA-256 selbst bestätigt:
  `99999285f6d7a8c50c54280cc36b526e704af01b07a1ccf95f2227e5e8597f55`.
  Ausführung auf Manjaro am festgelegten sauberen Commit
  `f3c0cb49ff9213b651ad4cb4ce766958f0b1e2d1`, Gesamtzeit 426,986 Sekunden.
  Sechs Zellen, drei bitgenaue Originalpaarvergleiche und Abschlussprüfung
  bestanden. Format 2, beide gebundenen Pläne und alle Budgets unverändert.
- **Selbst geprüft:** 175 Gesamtprüfsummen, 173 eingefrorene Dateianker,
  alle Zellmanifeste, 58 Quellen gegen Git, Originaleingaben, sechs native
  Options-/Pluginberichte, zwölf gespeicherte native Vorprüfungsfälle sowie
  Seeds und Haswell-/Threadnachweise. Alle sechs Zellen mit bestehenden
  Python-Verifikatoren erneut ausgewertet; sämtliche Diagnosen und
  Klassifikationen exakt reproduziert. Abschließend alle Dateien erneut geprüft.
- **Unabhängig nachgerechnet:** 54 exportierte Frontkandidaten auf beiden
  Rastern, 12.450 gespeicherte native Vorhersage-/MSE-Paare und sämtliche
  62.384 Rohpositionen. Eine erkannte Produktform zusätzlich analytisch
  geprüft. Keine neue Julia-Ausführung, Optimierung oder Suche im Audit.
  Originalartefakte blieben unverändert. Vollständige Implementierungs-CI
  als vorhandener Nachweis übernommen, nicht wiederholt.
- **Befund:** Kein erfolgreicher Frontkandidat und kein erfolgreiches
  verifiziertes beobachtetes Vorkommen. 58.629 Positionen verifiziert,
  157 numerisch ungeklärt, 3.598 nicht beurteilt. Eine erkannte
  Exponential-Kosinus-Form bei Seed 20261021 wächst und passt schlecht;
  Parameterstatus `not_assessed / not_decaying`. Keine Kausalaussage über
  Strukturentstehung, Verlust oder isolierte Optimiererprobleme.
- Der [Ergebnisbericht](search_trajectory_results_manjaro_002.md) hält
  Nenner, Quellen, Ereignisposition, Fehler, Aufwand und Aussagegrenzen fest.
  Die 15 früher dokumentierten Fehlerwerte der historischen 100/2-Auswahlen
  stimmen exakt überein; der vollständige freie Budgetarchiv-Audit bleibt offen.
- **Arbeitsstand:** Ergebnisbericht, README, dieses Arbeitsdokument und
  Bedienungsstatus werden gemeinsam dokumentiert. Kein wissenschaftlicher
  Code, Test, Pin, Konfiguration oder Laufzeitplan geändert. Head, sauberer
  Abschlusszustand und Dokumentations-CI werden im Ergebnis-PR festgehalten.
  Lokale Auditwerkzeuge und Auswertungen liegen unter
  `/workspace/audits/trajectory-manjaro-002/`; sie gehören nicht zum
  wissenschaftlichen Ausführungsstand.
- **Nächster abgegrenzter Schritt:** Literatur zu freier struktureller Suche,
  Konstantenanpassung und Komplexitäts-/Auswahlkriterien gegen diesen Befund
  und das Exposé abwägen. Recherche und neue Methodenentscheidung stehen aus.
  Keine Wiederholung der Serie oder zusätzliche Instrumentierung beschlossen.

## Historisch: Abgeglichener Stand und Manjaro-Übergabe vor Ausführung

- Beim Einstieg am 03.11.2026 Remote-Branches, offene PRs, lokalen Checkout und
  Worktrees geprüft: keine offenen PRs, ein sauberer Worktree auf
  `codex/trajectory-replay-verification` bei
  `27d10fe0148b18e76483ede9d5979c3afac40d89`. `origin/main` steht auf
  `f3c0cb49ff9213b651ad4cb4ce766958f0b1e2d1`, dem Merge von PR #48 am
  02.11.2026 um 21:22 Uhr Europe/Vienna. Beide besitzen denselben Git-Tree
  `2fb41c6a24731cc65ca1a231db6e26204314d87b`; der Dateivergleich ist ohne
  Unterschiede. Kein zweiter Implementierungsstand wurde begonnen.
- Die Übergabe zwischen den Unterhaltungen ist nachvollzogen:
  „2_Implementierungspipeline“ enthält die fünf zuletzt auslesbaren Austausche
  zum Originalteilarchiv, nativen Manjaro-Replay und zur Erstellung von PR #48.
  „3_Implementierungspipeline“ enthält die anschließende CI-Korrektur,
  den erfolgreichen Abschluss und den Exposé-Abgleich und wird fortgeführt.
  Die ältere ChatGPT-Gesamthistorie ließ sich aus der Cloud nicht vollständig
  durchblättern. Der aktuelle Übergang wurde zusätzlich gegen PR #47, PR #48
  und das Repository geprüft; kein vollständiger Audit aller früheren Chats.
- **Vollständige CI bestanden:**
  [Lauf 41437880627](https://github.com/craexxn/ringdown-sr/actions/runs/41437880627)
  am PR-Head `27d10fe`; 1.646 Python-Tests, 295 Julia-Prüfungen und sämtliche
  nativen und technischen Integrationen einschließlich Aus/an/aus sowie beider
  abschließenden Haswell-Suchen. Status, Schritte und Logs wurden am 02.11.
  selbst kontrolliert, Workflow- und Jobstatus am 03.11. erneut lesend bestätigt.
  Keine Testwiederholung beim Standabgleich. Der CI-Mergecommit
  `0e08b5c0b1fd2fcba056753f094ebbebc172f72c`, PR-Head und tatsächlicher Merge
  besitzen denselben Dateibaum. Das technische Joblimit von 45 Minuten ändert
  weder Suchbudgets noch wissenschaftliche Zeitgrenzen.
- **KI-basiertes Review übernommen:** Keine korrekturbedürftigen Befunde im
  beauftragten Umfang am Implementierungshead
  `2d9b028ac33ea7c9433eacf8140844cacdb206d0` gegen
  `41ccdd27aaa4ade56b509493089241d6695b9757`; 14 zusätzliche Prüfungen im
  übermittelten Review. Diese wurden hier nicht wiederholt. Der Nachtrag
  `27d10fe` änderte ausschließlich CI-Zeitlimit und Dokumentation.
  Kein weiteres Code-Nachreview ohne relevante Änderungen oder Fehlerhinweise.
- **Festgelegter Ausführungsstand:**
  `f3c0cb49ff9213b651ad4cb4ce766958f0b1e2d1`, neuer Ausgabeordner
  `results/trajectory-manjaro-002`. Die Fortsetzungsvereinbarung nach Merge und
  Standabgleich umfasst genau den bisherigen Sechszellenplan mit Format 2,
  keine Zusatzarme, Ersatzseeds oder automatische Wiederholung. Das alte
  `trajectory-manjaro-001` und sein Teilarchiv bleiben unverändert. Der
  [Startweg](search_trajectory.md) bindet den Commit und schützt bestehende
  Ergebnisse. Der Dokumentationsnachtrag muss für diesen Lauf nicht erst
  übernommen werden; er ändert den Ausführungsstand nicht.
- **Planbindung unverändert:**
  `search_trajectory_plan.md` hat SHA-256
  `fcc52e4099f197df676adc10c3163fc78e87d2a2d4661488b9ce929512da37f3`,
  `search_trajectory_replay_policy.md` hat SHA-256
  `e65a52ffd7292599e3d70957414977ede792bad6a64cebbe0e59c080ef241842`.
- **Aktuelle Dokumentationsarbeit:** Branch `codex/trajectory-manjaro-handoff`
  auf Basis `f3c0cb4`. README, dieses bestehende Arbeitsdokument und
  Bedienungsanleitung sind gemeinsam nachgeführt. Wissenschaftlicher Code,
  Tests, Konfigurationen, Pins und Laufzeitpläne bleiben unverändert.
  Lokal bestanden: Dokumentations-/Linkprüfung für 47 Markdown-Dateien,
  `git diff --check` und Syntaxprüfung aller drei Befehlsblöcke mit Bash und zsh.
  Ausschließlich die drei vorgesehenen Dokumente geändert; alle sechs
  Laufzeitpläne bytegleich zum Ausführungscommit. Keine wissenschaftlichen
  Befehle ausgeführt. Veröffentlichten Dokumentationshead, abschließenden
  Checkoutzustand und schlanken CI-Nachweis im zugehörigen PR bestimmen.
  Ältere Nachweise unten
  bleiben historisch erhalten; dortige Aussagen zu fehlender Julia-Umgebung,
  offenem Review oder ausstehender CI beschreiben ihren damaligen Stand.

### Exposé und nächste abgegrenzte Schritte

Dieser Abschnitt hält den damaligen Abgleich fest. Ergänzung vom 23.11.2026:
Die Budgetfrage ist inzwischen zugunsten eines festen Suchprofils mit
zusätzlicher Kostenmessung entschieden. Signal-/Rasterabgleich, relativer
L2-Endpunkt und konkrete Hauptmatrix stehen im
[Hauptversuchsprotokoll](main_study_protocol.md); dessen technische Umsetzung
und endgültige Bindung sind der nächste Schritt. Das ursprüngliche Exposé-PDF
war bei diesem aktuellen Abgleich nicht erneut verfügbar.

Das bereitgestellte Exposé vom 29.09.2026 wurde gelesen, insbesondere Seiten
2–3. Verbindlicher Forschungsanspruch bleibt eine freie Formelsuche und der
Einfluss der Länge separater Hintergrunddaten zur Kovarianzschätzung auf
Genauigkeit und Strukturstabilität. Die eigene Verlustfunktion hält die Matrix
während Suche und Konstantenanpassung fest; der klassische Fit mit bekannter
Ringdown-Form bleibt eine Referenz mit stärkerem Vorwissen. Ein zuvor diskutierter
Wechsel zu bekannten Formeln als Hauptpfad wurde nicht beschlossen oder umgesetzt.

Die Pilotkontrollen ersetzen die Hauptversuchsplanung nicht. Noch abzugleichen
sind die Exposé-Signalfälle 200 Hz/4 ms und 250 Hz/6 ms bei 25 ms Fensterdauer
gegenüber dem bisherigen Entwicklungsfall 250 Hz/8 ms bei 31,25 ms sowie
Hintergrundlängen und Datenabhängigkeiten, der Übergang vom allgemeinen
Matrixschätzer aus unabhängigen Fenstern zur vorgesehenen Hintergrundauswertung,
gleiche Rechenzeitbudgets und die endgültige Formelauswahl. Der relative L2-Fehler
ist im Exposé Hauptkriterium; Strukturstabilität wird zusätzlich ausgewertet.
Die strengeren Kurvengrenzen der eingefrorenen Entwicklungsdiagnosen bleiben
für diese Diagnosen unverändert. Hauptversuche und LIGO-Hanford-Auswertung
sind damit nicht freigegeben.

Reihenfolge: den vereinbarten Manjaro-Lauf am geprüften Stand einmal ausführen,
danach Originalartefakte einschließlich eines eventuellen Abbruchs archivieren,
Prüfsumme sichern und Ergebnisse prüfen. Erst anschließend gezielte
Weiterentwicklung und verwandte Literatur gegen Exposé und Befund abwägen;
kein automatischer Wechsel zu einem anderen SR-Verfahren. Der vollständige
Originalarchiv-Audit des früheren freien Budgetvergleichs bleibt gesondert offen.

## Historisch: Getrennte Beobachtungsreplays vor CI-Abschluss

- Nachtrag vom 02.11.2026 im vorhandenen Cloud-Checkout: Arbeitsstand sauber,
  ein Worktree; bestehenden Remote-Branch `codex/trajectory-replay-verification`
  auf `2d9b028ac33ea7c9433eacf8140844cacdb206d0` geladen. PR #48 ist der einzige
  offene PR; Basis unverändert `41ccdd27aaa4ade56b509493089241d6695b9757`.
  Der zuvor lokale Stand von PR #45 bleibt als eigener Branch erhalten.
- Übermitteltes KI-basiertes Review dieses Heads gegen diese Basis: keine
  korrekturbedürftigen Code- oder Methodenbefunde in allen 18 geänderten Dateien
  und relevanten Aufrufern. Vierzehn zusätzliche Gegenprüfungen berichtet,
  einschließlich rationaler MSE-Nachrechnung der fünf Fälle. Kein neuer
  Originalarchivaudit; Fallauszüge ersetzen den Herkunftsnachweis nicht.
- CI [41425713993](https://github.com/craexxn/ringdown-sr/actions/runs/41425713993)
  hier anhand Status, Schritten und Logs kontrolliert: sämtliche Schritte vor
  der letzten Haswell-Prüfung erfolgreich, insgesamt aber `cancelled`.
  Jobstart 10:04:05 UTC, Abbruch 10:35:15 UTC bei 30 Minuten Joblimit;
  die erste Haswell-Wiederholung war verifiziert, die zweite bereits gestartet.
  Ein vollständiger erfolgreicher Pflichtnachweis fehlt damit weiterhin.
- Begrenzte CI-Korrektur: ausschließlich Joblimit von 30 auf 45 Minuten erhöhen
  und den Status dokumentieren. Kein Prüfschritt, Suchbudget, wissenschaftliches
  Zeitlimit, Versionspin oder Laufzeitplan wird geändert. Der neue Head benötigt
  einen vollständig erfolgreichen CI-Lauf; das Review der Implementierung bleibt
  ausdrücklich an `2d9b028` gebunden. Kein weiterer Code-Review ohne relevante
  Änderung oder neuen Fehlerhinweis erforderlich.
- Nächster Schritt: gebündelten CI-Korrekturcommit im bestehenden PR sichern
  und den vollständigen Lauf einschließlich zweier letzter Haswell-Suchen
  kontrollieren. Aktuellen Head und CI-Nachweis im PR bestimmen. Nicht mergen;
  ein frischer wissenschaftlicher Sechszellenlauf bleibt gesondert zu entscheiden.
- Lokal für diesen CI-Nachtrag geprüft: 45 CI-Auswahltests, Dokumentations-
  und Linkprüfung für 47 Markdown-Dateien sowie `git diff --check` bestanden.
  Die beiden Planprüfsummen stimmen unverändert. Der wissenschaftliche Code,
  Tests, Julia-Dateien und Pins bleiben gegenüber dem Reviewhead unverändert.

Die folgenden Implementierungsnachweise beschreiben den zuvor geprüften Stand:

- Basis: `41ccdd27aaa4ade56b509493089241d6695b9757`, Dateibaum
  `04ade5ae24d3823d92ffaf7a595d58671203f8d6`; beim Einstieg keine offenen PRs.
  Arbeitsbranch: `codex/trajectory-replay-verification`.
  Eigener baumgleicher lokaler Checkout; ältere Arbeitsstände bleiben erhalten.
  Die lokale Snapshotgeschichte wird nicht auf die Remote-Geschichte gepusht.
- PR #47 bestand am Head `4798315586b873e6c9e5d561cc8a8b5f532a8e09`
  die [vollständige CI](https://github.com/craexxn/ringdown-sr/actions/runs/41410153617):
  1.572 Python-Tests und 295 Julia-Prüfungen einschließlich nativer
  Beobachterintegration. Der Mergebaum stimmt überein. Das übermittelte
  KI-basierte Implementierungsreview fand im geprüften Umfang keine Befunde.
- Originalteilarchiv `trajectory-manjaro-001-incomplete.tar.gz`, SHA-256
  `08676ddc21c1820110ae425a68de3c5b954c8bef2022b816ca274c307041c873`,
  unabhängig geprüft: 67 Workerprüfsummen, 57 Quellhashes, 56 eingefrorene
  Artefakthashes; alle 97 extrahierten Dateien unverändert.
  Zellen 1/2 und ihr Originalpaarvergleich bestehen; Zelle 3 scheitert
  bei fünf Zwischenmitgliedern, Zellen 4–6 bleiben nicht ausgeführt
  (`planned`). Die acht Endfrontkandidaten von Zelle 3 bestehen die
  bisherigen strengen Replays.
- Der übermittelte native Bericht `trajectory-loss-replay-001.json`
  bindet das korrigierte separate Skript
  `fa6eaa23de632fd4fa0e1fb84159e7996af52ed69cec93d2ee4ca156c3b99a61`.
  Alle fünf Datensätze, 14 konsumierte Hashes und die MSE aus jeweils
  128 nativen Vorhersagebits sind unabhängig nachgerechnet.
  Zwei Fälle zeigen Julia-/NumPy-Abweichungen (auf Manjaro maximal 2,2315 %);
  drei gespeicherte Verluste passen zu keinem aktuellen Replay.
  Die Ursache dieser drei Unterschiede bleibt offen; keine konkrete
  Vereinfachung ist anhand der Aufnahmen belegt. Details in
  [PR #47](https://github.com/craexxn/ringdown-sr/pull/47).
- Die [gebundene Ergänzung](search_trajectory_replay_policy.md) konkretisiert
  harte Fehler, numerisch ungeklärte Mitglieder, positive Gates und
  Serienvollständigkeit. Der ursprüngliche Plan bleibt unverändert.
  Die Umsetzung ergänzt getrennte native Replays nach dem Fit, genaue
  Dateibindungen und sichtbare Nenner; Suche und Originalauswahl bleiben gleich.
- Die fünf Originalfälle werden als kompakte Testdaten mit Herkunft und
  Float64-Bits aufgenommen. Analytische Kontrollen und Manipulationsfälle
  prüfen positive Gates und die weiterhin harten Integritätsfehler.
  Vollständige technische CI und gezieltes KI-basiertes Review der
  Status-/Abschlussregeln sind am fertigen PR-Head nachzuweisen.
- Kein neuer wissenschaftlicher Suchlauf und keine Wiederaufnahme.
  Der ursprüngliche Teilstand bleibt `incomplete / failed`.
  Ein frischer Sechszellenlauf ist erst nach bestandenem Prüfstand, Merge
  und gesonderter Freigabe vorgesehen.
- Lokal Python 3.12.14 verfügbar; Julia hier nicht vorhanden. Native
  Nachweise der Korrektur werden über die technische CI geführt.
- Gebündelte lokale Prüfung: 226 Tests bestanden (89 Kern-, 28 Worker-,
  43 Treiber-, 21 Originalfall- und 45 CI-Auswahltests), Ruff und Formatprüfung
  bestanden; alle 47 Markdown-Dateien mit gültigen lokalen Dateizielen.
  Die gezielte KI-basierte Codeprüfung der Status- und Abschlussregeln fand
  bisher keine korrekturbedürftigen Befunde; Bindung an den veröffentlichten
  Head und native CI-Nachweise folgen im PR. Die Gesamtsuite wird in der
  Linux-CI ausgeführt; keine wiederholte vollständige Windows-Suite.

Die freie Budgetserie bleibt als abgeschlossen übermittelt; ihr
[Befund](free_optimizer_budget_results_manjaro_001.md) und die Grenzen des
fehlenden Originalarchivaudits bleiben erhalten. Die folgenden Abschnitte
sind historische Arbeits- und Prüfnachweise.

## Historisch: Umsetzung der ursprünglichen Suchbeobachtung


- PR #46 ist übernommen. Remote-`main` beim Einstieg:
  `930e3d064d68233368a8c3decfc3115fe62a42c5`, Dateibaum
  `393acb29553c33b0b2a41588ac78f27bba7a5612`; keine offenen PRs.
  Lokaler sauberer Snapshot ist vollständig baumgleich. Seine lokale
  Commitgeschichte ist weiterhin keine Nachbildung der Remote-Geschichte.
- Arbeitsbranch: `codex/search-trajectory-control`.
  Vorherige Checkouts und Arbeitsstände bleiben erhalten.
- Angenommen am 02.11.2026: sechs Zellen, maximal 60 Minuten insgesamt,
  600 Sekunden je Worker und 256 MiB je beobachteter Zelle.
  Der [eingefrorene Plan](search_trajectory_plan.md) liegt unter
  `fbfbc3781f80968f978b388e32bfc8375d6f8725`, SHA-256
  `fcc52e4099f197df676adc10c3163fc78e87d2a2d4661488b9ce929512da37f3`.
  Er übernimmt die korrigierte Interpretationsregel aus PR #46.
- Implementiert: passiver nativer Beobachter, getrennter Worker und Serientreiber,
  Prüfung und nachgelagerte Auswertung der Aufnahmen sowie gezielte technische
  Gegenfälle. Die bisherigen Suchpfade und vier eingefrorenen Pläne bleiben
  unverändert. Die neue Planbindung ist in der vollen CI erfasst.
  [Bedienung und Artefakte](search_trajectory.md) beschreiben die spätere
  Manjaro-Ausführung und die getrennten Aufwands-/Beobachtungsnachweise.
- Gezielt lokal bestanden: 68 Auswertungstests, 29 Treibertests,
  elf Worker-Grenztests und 44 Tests der CI-Zuordnung. Ruff und
  Formatprüfung über den gesamten Stand und Dokumentationsprüfung für
  46 Markdown-Dateien bestanden.
- Vollständiger erster Windows-Lauf (`a460701`): 1.451 bestanden, 105 fehlgeschlagen,
  einer übersprungen. Sämtliche Fehler betreffen unveränderte Prüfpfade:
  100 fehlende Unix-Signal-/Timerfunktionen, fünf fehlende Symlink-Rechte.
  Alle 105 Fehler im unveränderten Ausgangsbaum separat reproduziert
  (7 bestanden, dieselben 105 fehlgeschlagen). Den verbindlichen Linux-CI-Nachweis
  hält [PR #47](https://github.com/craexxn/ringdown-sr/pull/47) mit exaktem Bezugsstand fest. Die Windows-Suite ist damit
  ausdrücklich nicht als vollständig bestanden ausgewiesen.
- Lokale Python-Ausführung mit 3.12.14 ist verfügbar. Julia ist lokal derzeit
  nicht auffindbar; native Options-, Zustands- und aus/an/aus-Prüfungen müssen
  deshalb über die vollständige technische CI nachgewiesen werden.
- Die erste CI zu `a460701` bestand 1.557 Python-Tests und die Julia-Umgebungs-/Startprüfungen.
  Die neue Optionsprüfung wies die vom Backend vorangestellte Beobachterposition
  zurück. Die korrigierte Übergabe liefert nun die drei unveränderten Basisplugins
  ausdrücklich vor dem Beobachter; die absolute Reihenfolgeprüfung bleibt bestehen.
  Außerdem ist der native Modulpfad einer technischen Fixture korrigiert und die
  getrennte Verlaufsauswertung auch für Baumformen ergänzt. Der abschließende
  native Nachweis ist im PR zu prüfen.
- Keine wissenschaftliche Beobachtungsserie ausgeführt. Implementierung,
  Prüfnachweise und verbleibende Punkte werden im zugehörigen PR mit exaktem
  Head dokumentiert; erst danach einmalige Manjaro-Ausführung.

Die folgenden Abschnitte halten die vorherigen Beschluss- und Prüfnachweise fest.

## Historisch: Budgetergebnis und begrenzter Beobachtungsentwurf

- Remote-`main` beim Einstieg:
  `8bdc8dbc498be6e8527fa2a857293bf74b42f81f`, PR #45 übernommen;
  keine offenen PRs vor diesem Dokumentationsauftrag.
- Geprüfter PR-Head `4e29ae44d8e481eb96af128f06e8db7666fff934` und Merge
  haben denselben Git-Tree `ab0e06f36d4cdb2ccf5c27ec53e9bc8b5ebbe099`.
  Die [vollständige CI](https://github.com/craexxn/ringdown-sr/actions/runs/41190324974)
  ist erfolgreich; Run- und Jobstatus mit sämtlichen technischen Schritten
  hier lesend bestätigt. Der PR dokumentiert 1463 Python-Tests und den
  Abschluss des übermittelten gezielten KI-basierten Nachreviews ohne
  verbleibende Befunde zur Widerrufs-/Abbruchsicherung.
  Keine neue Wiederholung dieser Tests oder dieses Reviews.
- Auf Manjaro sind sechs Zellen `completed` und Abschlussverifikation
  `passed` übermittelt. Archivname `free-budget-manjaro-001.tar.gz`,
  übermittelte SHA-256
  `77fb34ff6ee139c1f2e0fbbb6acd81d7c1623cd6e8090056f641961e887ad33f`.
  Das Originalarchiv lag diesem Auswertungsschritt nicht vor:
  keine unabhängig bestätigte Archivprüfsumme, Manifestprüfung oder
  archivierte Git-/Backendherkunft behaupten.
- Eigene Nachrechnung der sechs geposteten Anzeigeformeln:
  128 Trainings- und 889 Diagnosepunkte, alle 30 MSE/RMS/Max-Werte bis
  auf Float64-Rundung reproduziert. Vollständige Zahlen, Formeln,
  Aufwandsangaben und Prüfgrenzen stehen ausschließlich im Ergebnisdokument.
- Ergebnis: kleinere MSE/RMS unter 100/2 bei 3/3 Seeds, aber
  `C20=C100=0`, auch keine kurvenguten ungewählten Kandidaten.
  Der größere Maximalfehler bei Seed 20261021 bleibt sichtbar.
  Keine allgemeine Überlegenheit, keine nachträgliche Auswahl und kein
  Nachweis eines einzelnen Struktur-/Optimiererengpasses.
- Arbeitsbranch: `codex/free-budget-results-and-trajectory-plan`,
  Basis der oben genannte Merge. Genau vier Dokumentationsdateien:
  Ergebnis, neuer Entwurf, README und dieses Fortsetzungsdokument.
  Den veröffentlichten Head über den zugehörigen PR bestimmen.
- Lokaler Einstieg: ältere Windows-Checkouts und Worktrees geprüft;
  ein älterer Arbeitsbranch enthält noch unvollständige Änderungen.
  Diese bleiben unangetastet. Für diesen Auftrag separater Dateibaum
  mit allen 144 Repositorydateien aufgebaut und gegen den tatsächlichen
  Git-Tree des aktuellen `main` vollständig abgeglichen.
  Die lokale Snapshot-Historie ist keine Nachbildung der Remote-Historie;
  der veröffentlichte Dokumentationscommit basiert direkt auf `8bdc8db`.
- Beim ersten Dokumentationsabschluss war die lokale Ausführungsumgebung
  nicht mehr verfügbar. Die [schlanke CI am Head `aa04a9c`](https://github.com/craexxn/ringdown-sr/actions/runs/41399099106)
  bestand mit 44 Markdown-Dateien und korrekt ausgelassenen technischen
  Schritten; der getestete Mergebaum entspricht dem Head.
  Beim Einstieg zur Reviewkorrektur ist die Windows-Ausführungsumgebung
  wieder verfügbar. Frühere lokale Arbeitsstände bleiben erhalten.
- Neuer Methodenentwurf: sechs frische 100/2-Läufe aus/an gepaart,
  nur feste zurückgegebene Populationen und globale Hall of Fame beobachten.
  Backend-Hook quellengeprüft; keine vollständige Vorschlags-/Verwerfungshistorie.
  Das übermittelte Methodenreview bestätigt auch die Plugin-Durchleitung
  im PySR-2.6.0-Quellcode. Die tatsächliche technische Nichtbeeinflussung
  muss vor Ausführung nachgewiesen werden; alle vorgeschlagenen Grenzen
  sind weiterhin ausdrücklich anzunehmen.
- Übermitteltes KI-basiertes Methodenreview zu PR #46:
  Head `aa04a9c49de331c878669907b1bc6a246918d704`,
  Basis `8bdc8dbc498be6e8527fa2a857293bf74b42f81f`.
  Vier Dokumentationsänderungen, Arbeitsregeln und relevante Backendquellen
  geprüft; ein P2 zur Interpretation fehlender Frontzugehörigkeit, keine
  weiteren korrekturbedürftigen Befunde berichtet. Unabhängige Nachrechnung
  der sechs Anzeigeformeln, 30 Fehlerwerte und des Filtergegenfalls sowie
  CI-/Quellenprüfungen sind als Reviewnachweise übermittelt.
  Kein Audit des weiterhin fehlenden neuen Originalarchivs.
- Korrektur: Frontzugehörigkeit und zeitliches Auftreten werden getrennt.
  Späteres Fehlen verlangt entsprechende vergleichbare Populations- oder
  Hall-of-Fame-Aufnahmen. Backend-Filterregel selbst quellengeprüft und
  synthetischen Gegenfall gezielt nachgerechnet; keine neue Suche, kein
  Fit oder nativer Beobachtertest. Details stehen in Abschnitt 7 des Entwurfs.
  Der vollständige Korrekturcommit und seine Prüfnachweise werden im PR
  festgehalten. Keine erneute vollständige Methodenrunde.

Nächster abgegrenzter Schritt: über den korrigierten Entwurf entscheiden,
einschließlich sechs Zellen und der Grenzen von 60 Minuten insgesamt,
600 Sekunden je Worker und 256 MiB Beobachtungsdateien je beobachteter Zelle.
Annahme und anschließende Umsetzung oder Eingrenzung/Pause bleiben offen.
Noch keine Beobachterimplementierung oder neue wissenschaftliche Serie;
kein eigenständiger Merge.

Die vier eingefrorenen Laufzeitpläne, Quellen, Pins und Originalergebnisse
bleiben unverändert. Der neue Entwurf wird von keinem Laufzeitpfad konsumiert
und benötigt derzeit nur den schlanken Dokumentations-CI-Pfad.
Die Prüfungen dieses Dokumentationsheads werden im PR mit exaktem Commit
festgehalten; kein zusätzlicher Statuscommit nur für den CI-Abschluss.

## Historisch: Budgetvergleich vor abschließendem CI-/Reviewabschluss


### Widerrufssicherung nach gezieltem Nachreview zu PR #45 (31.10.2026)

Erneuter Einstieg am 31.10.2026: sauberer Checkout und Remote-Head
`b16ab10a216804500728a18bd913a5c243db2036`, weiterhin
`codex/free-optimizer-budget`, ein Worktree. PR #45 ist offen und der einzige
offene PR; aktuelles `main` und PR-Basis unverändert
`722437ea4e3662bed4ef61bd363503777e44d2fe`. Keine parallelen Änderungen
übernommen. Gepinnter Python 3.12.14 und die tatsächlich vorhandene
Python-Bibliothek erneut bestätigt; gespeicherter Cloud-Startweg beibehalten.

- **Übermitteltes KI-basiertes Nachreview:** Head `b16ab10` wie oben,
  gezielte Basis `592a5fbca6ca0f3e8414183c227c7585ca7ea943`, PR-Basis wie oben.
  Alle fünf Korrekturdateien, Regeln und relevante unveränderte Aufrufer geprüft;
  31 gezielte Tests und zwei zusätzliche Fehlergegenprüfungen berichtet.
  P2 im geprüften Umfang behoben; verbleibender P1: Ein Fehler bereits beim
  Entfernen von `report.json` verhindert weitere Widerrufe und den gesperrten
  Ersatzbericht. Dann kann das vollständig positive Paket zurückbleiben.
  Kein neuer nativer Fachtest, Archivaudit oder wissenschaftlicher Suchlauf.
- **Vorherigen CI-Nachweis hier selbst verifiziert:** Jobstatus und Logs der
  vollständigen [CI 41122598284](https://github.com/craexxn/ringdown-sr/actions/runs/41122598284)
  erfolgreich; 1.451 Python-Tests in 113,41 Sekunden, native Umgebung/Starttests
  und sämtliche Integrationen einschließlich dreier technischer 20–100–20-Worker.
  Dieser Nachweis gehört zu `b16ab10`, nicht zur nachfolgenden Korrektur.
  Zusätzlich bestanden am damaligen Head lokal alle 1.451 Python-Tests in
  94,98 Sekunden; im PR dokumentiert, hier keine erneute Ausführung dieses Stands.
- **Selbst reproduziert:** beide Reviewfälle am unveränderten Head mit
  simulierten Workern: Fehler direkt nach positivem Berichtsrename und danach
  einmaliger `OSError` beziehungsweise `KeyboardInterrupt` beim Entfernen des
  Berichts. Beide Gegenfälle lassen dort erwartungswidrig das positive Paket
  zurück. Die Reproduktionen wurden vor der Korrektur ausgeführt.
- **Implementiert:** jeden Widerruf getrennt absichern, Fehler mit Operation
  im Abbruchbericht erhalten und sämtliche übrigen Schritte weiter versuchen.
  Gesamtmanifest zuerst entfernen; nur fehlgeschlagene Löschungen einmal
  zusätzlich versuchen. Danach gesperrte Berichtsausgabe und bei deren Fehler
  separater JSON-Versuch; auch dessen letzter Löschfallback ist abgesichert.
  Temporäre Handler und eine vorübergehende Signalmaske stellen weitere SIGINT-/SIGTERM-
  Unterbrechungen während der Sicherung zurück und werden danach wiederhergestellt.
  Dies wiederholt keine Suche oder Verifikation. Zeitlimit, Abschlussanker und
  eingefrorener Methodenplan unverändert.
- **Lokal geprüft:** 175 gezielte Tests bestanden (132 Kontroll- und 43
  CI-Auswahlfälle), darunter zwölf neue Fälle: sechs einmalige Löschfehler nach
  Veröffentlichung, vier wiederholte Lösch-/Persistenz-/Fallbackfehler sowie
  echte Prozesssignale und Python-Signalauslieferung bei wiederholtem Abbruch.
  Sperren, Erhalt der Zellartefakte und Wiederherstellung des Signalzustands
  geprüft. Zusätzlich bestanden alle 1.463 Python-Tests in 92,91 Sekunden;
  dieser vollständige Lauf prüft die Wechselwirkungen mit anderen Tests.
  Ruff, Formatprüfung für 122 Pythondateien, Dokumentations-/Linkprüfung
  für 42 Markdown-Dateien und Diffprüfung bestanden; alle vier Planprüfsummen
  unverändert.
- **Fortsetzbarer Stand:** neuer zusammenhängender Korrekturcommit im bestehenden
  Branch mit Treiber, Gegenfällen, Bedienung, README und dieser Datei. Head nach
  Commit/Push über `git rev-parse HEAD` und PR #45 bestimmen; lokale Änderungen
  vor Fortsetzung erneut prüfen. Der aktuelle CI-Nachweis gehört zum jeweiligen
  Head im PR; ein bestandenes Nachreview dieser Korrektur wird nicht behauptet.

Damals nächster abgegrenzter Schritt: vollständige technische CI des neuen Korrekturheads
prüfen und gezieltes KI-basiertes Nachreview ausschließlich der Widerrufs- und
Abbruchsicherung. Nicht eigenständig mergen; keine wissenschaftliche Cloud-Serie.

### Historisch: Korrektur nach erstem Implementierungsreview zu PR #45

Erneuter Einstieg am 30.10.2026: sauberer Checkout auf
`592a5fbca6ca0f3e8414183c227c7585ca7ea943`, Branch
`codex/free-optimizer-budget`, ein Worktree, lokaler/Remote-Head identisch.
PR #45 ist der einzige offene PR; Basis und aktuelles `main` weiterhin
`722437ea4e3662bed4ef61bd363503777e44d2fe`. Keine parallele Fortsetzung
übernommen. Der folgende übermittelte Befund bezieht sich auf diesen Head
und diese Basis, nicht auf den nun geänderten Stand.

- **Übermitteltes KI-basiertes Review:** alle 18 PR-Dateien und relevante
  unveränderte Abhängigkeiten geprüft; 135 gezielte Tests und vier separate
  Fehlergegenprüfungen ausgeführt. CI [41109750849](https://github.com/craexxn/ringdown-sr/actions/runs/41109750849)
  mit 1.423 Python-Tests und nativen Integrationen über GitHub verifiziert.
  Temporärer CI-Mergecommit `a3ff9cf29d9a2049f108b96f6d374958ce9ae423`
  hat denselben Dateibaum wie der geprüfte PR-Head. Keine neuen nativen Tests,
  wissenschaftlichen Suchen/Fits oder Archivaudits im Review berichtet.
- **P1:** Positive Berichte konnten nach einer unterbrochenen Zusammenfassung,
  fehlgeschlagenem Gesamtmanifest oder spät konsistent neugehashten Zellartefakten
  zurückbleiben. **P2:** Während letzter Prüfoperationen überschrittene
  Gesamtwandzeit konnte trotzdem zur Freigabe führen. Die übrige Methodentreue
  wurde im geprüften Umfang bestätigt. Gezieltes Nachreview dieser zwei
  Korrekturen erforderlich; keine vollständige zusätzliche Reviewrunde.
- **Hier selbst reproduziert:** vier neue Gegenfälle am tatsächlichen Treiber
  mit simulierten Workern schlagen am unveränderten Reviewstand erwartungsgemäß
  fehl: Tastaturabbruch der letzten Zusammenfassung, Schreibfehler des
  Gesamtmanifests, späte Änderung samt Zellneuhashung und Zeitüberschreitung
  während des letzten Verzeichnisdurchlaufs. Keine Suche oder Optimierung.
- **Korrektur implementiert:** gesamte Abschlussphase im Fehlerpfad; Berichte
  und Manifest zunächst vorbereiten, alle konsumierten Bytes auch bei der
  Manifestbildung gegen die ursprünglichen Anker prüfen. Weitere Paketdateien
  beim ersten Abschlusslesen einfrieren; Zellmanifeste im Gesamtmanifest erhalten.
  Positiver `report.json` als letzter atomarer Veröffentlichungsschritt nach
  erneuter Integritäts-/Zeitprüfung. Bei Fehler oder Unterbrechung werden
  positive Abschlussdateien entfernt, Aggregate gesperrt und Einzelartefakte
  erhalten; fehlgeschlagene Abbruchsicherung erzeugt keinen Ersatz-Erfolg.
- **Zeitbegrenzung implementiert:** unverändert 3.600 Sekunden; Prüfungen
  vor/nach Dateioperationen und während blockweiser Hashbildung, zusätzlich
  POSIX-Wandzeittimer für blockierende Elternprozessarbeit. Abschließende
  Zeitprüfung auch nach dem Berichtsrename; Zeitüberschreitung widerruft die
  Freigabe. Fremden aktiven Timer ablehnen, eigenen Timer/Signalzustand
  anschließend wiederherstellen. Nach einem Abbruch nur Teilstandssicherung.
- **Lokal geprüft:** 163 gezielte Tests bestanden (120 Kontroll- und 43
  CI-Auswahlfälle), darunter 28 neue Gegenfälle: die vier Reproduktionen,
  Fehler vor/nach allen drei Veröffentlichungen, Zeitüberschreitungen in acht
  Abschlussphasen, echter Timerabbruch blockierender Elternprozessarbeit und
  Erhalt eines fremden Timers. Zusätzliche Fälle prüfen spätere Zelländerung
  samt konsistenter Zell-/Gesamtneuhashung und wiederholtes Scheitern der
  Abbruchzusammenfassung. Ruff, Formatprüfung für 122 Pythondateien,
  Dokumentations-/Linkprüfung für 42 Markdown-Dateien und Diffprüfung bestanden.
  Alle vier eingefrorenen
  Planprüfsummen unverändert; keine Pins, Budgets, Seeds oder Kriterien geändert.
- **Fortsetzbarer Stand:** Treiber, Gegenfälle, Bedienungsdokumentation, README
  und dieses Dokument bilden einen zusammenhängenden Korrekturcommit im
  bestehenden Branch. Den gesicherten Head nach Commit/Push mit
  `git rev-parse HEAD` und PR #45 bestimmen;
  vor Fortsetzung lokale Änderungen erneut prüfen. Der grüne CI-Nachweis
  `41109750849` gehört ausschließlich zum vorherigen Head, nicht zur Korrektur.

Damals nächster abgegrenzter Schritt: vollständige technische CI am Korrekturhead im
bestehenden PR #45 prüfen und ein gezieltes
Nachreview der Finalisierung/Zeitbegrenzung durchführen lassen. Nicht mergen;
keine wissenschaftliche Cloud-Serie. Erst nach diesen Prüfungen folgt der
gesonderte Manjaro-Start am freigegebenen Stand.

### Historischer Implementierungs- und Prüfnachweis vor dem Review

Der korrigierte Beschluss aus PR #44 ist ausdrücklich angenommen. PR #44 wurde
nach Prüfung des Heads `8fe947cfad5787609962955b4ce2d2fbbf113c39` und der grünen
Dokumentations-CI [41105409445](https://github.com/craexxn/ringdown-sr/actions/runs/41105409445)
als `722437ea4e3662bed4ef61bd363503777e44d2fe` gemergt. Sauberer Einstieg, ein
Worktree und keine parallele Fortsetzung; eigener Implementierungsbranch
`codex/free-optimizer-budget` ab diesem Merge.

- **Beschlossen und eingefroren:** [Methodenplan](free_optimizer_budget_plan.md),
  Commit `bb4862034b49b89dcc37d8341814e42aa02989c5`, SHA-256
  `b63e66461e3a380f9e8ca5c127e8c5f99cd2a0d574be7be1603f18f56292907b`.
  Sechs freie Suchen, beide Schalter an, 20/2 gegen 100/2, drei bekannte Seeds,
  feste Reihenfolge, je 200 Suchiterationen und 60 Minuten einschließlich
  Vorprüfungen/Abschlussverifikation. Originalauswahl, Grenzen, korrigierte
  Entscheidungsregeln und vollständige Berichtssperre sind verbindlich.
- **Implementiert:** `free_optimizer_budget.py`, eigener nativer Guard
  `FreeOptimizerBudget.jl`, isolierter Worker, Treiber und Options-/Referenzprüfer.
  Bestehender numerischer Callback und allgemeine Suchdefaults erhalten.
  Sämtliche Optionen/Plugins/Seeds einschließlich erster Zelle werden absolut
  geprüft, dann gegen echte Prototypen verglichen. Optimierertoleranzen und
  Callback bleiben unverändert; Newton- und BFGS-Pfade werden nicht ersetzt.
- Alle Kandidaten, Reihenfolge und Originalindex bleiben erhalten; Vorhersagen,
  Residuen und MSE jedes Kandidaten werden geprüft. Getrennte Such-/physikalische
  Diagnosen und bestehende Replaygates; gleiche erfolgreiche Originalauswahl
  für unterstützte Rekonstruktion erforderlich. `physical_identification` bleibt
  `not_assessed`; der Achtelraster-Blindfleck bleibt dokumentiert.
- Quellen, Pins, Plan, Daten und konsumierte Kopien werden vor Verbrauch und
  abschließend gegen eingefrorene Bytes geprüft. SIGTERM, Tastaturabbruch,
  Zeitlimit und Workerfehler erhalten Teilstände und stoppen die Prozessgruppe.
  Gruppen, Paardifferenzen und Erfolgswechsel bleiben bis zu sechs vollständigen
  Zellen und bestandener Abschlussprüfung gesperrt.
- **Hier ausgeführt:** Python-/Julia-Umgebungscheck einschließlich PythonCall-
  Bindung bestanden: Python 3.12.14, Julia 1.13.1, PySR 2.6.0,
  SymbolicRegression 2.5.1. Pythonbibliothek aus dem Projektinterpreter ermittelt
  und vorhanden; Cachepfade beschreibbar. Gespeicherte lokale Startdatei genutzt,
  Proxy/TLS unverändert, Haswell nur für die Kontrollbefehle.
- Sechs echte native Optionsobjekte ohne Fit/Suche geprüft; sechs feste
  250-/4346-/33018-Hz-Referenzbäume, Einheiten- und falsche Seed-/Budgetfälle
  unter beiden Budgets bestanden. Quellenabgleich der gepinnten Backendaufrufer
  bestätigt dieselben Optimierereinstellungen auch im Ein-Konstanten-Newtonpfad.
- **Technische Integration bestanden:** drei frische Worker auf einem separaten
  Achtpunkt-Signal `y=1+t`, je zwei Suchiterationen, 20–100–20; ursprüngliche
  20er-Fronten exakt identisch. Tatsächlich geladene BLAS-Pools vor/nach jedem
  Fit mit Haswell und Limit 1 geprüft. Lokale Artefakte:
  `results/free-budget-technical-dev-002/`. Dies ist kein wissenschaftlicher
  Kontrolllauf und keine Leistungsvalidierung.
- Erster technischer Anlauf unter `results/free-budget-technical-dev-001/`
  bleibt erhalten: nach erfolgreich exportiertem ersten Worker lehnte der
  neue Python-Verifier das zusätzliche bestehende RNG-Statusfeld fälschlich ab.
  Vergleich auf die beiden absolut geprüften Seedfelder korrigiert; vollständige
  RNG-Aufnahme bleibt erhalten, kein vollständiger RNG-Checkpoint behauptet.
- Am Implementierungscheckpoint `a92c77d8e1c74d1bafd5232490c712378d7f0acc`
  bestanden alle 1.419 Python-Tests in 90,61 Sekunden; zuvor 88 neue fokussierte
  Fälle und zusammen mit CI-Auswahlfällen 131 Tests. Ruff, Format- und
  Dokumentationsprüfung bestanden.
- Anschließend den Abgleich der Laufzeitkopien vor dem ersten Vorprüfungsstart
  ergänzt: bereits beim Kopieren an ursprüngliche Quellhashes binden und vor
  jedem Verbrauch alle Laufzeitdateien erneut gegen diese Anker prüfen.
  Vier neue Gegenfälle weisen die Ablehnung veränderter Kopien vor jedem
  Codeaufruf nach. Danach 135 gezielte Tests bestanden (92 neue Kontrollfälle
  und 43 CI-Auswahlfälle); die vollständige CI prüft den abschließenden Stand. Gegenfälle umfassen die
  Reviewregel, erste/spätere Zellfehler, Profile/Plugins/Optionen, Originalindex,
  Residuen/MSE, späte konsistent neugehashte Manipulation, Abbruch und Prozess-
  gruppenstopp. Alle vier Laufzeitpläne sind der vollständigen CI zugeordnet.
- Zusätzliche Quellprüfung gesichert in
  `9c64051201ab5b1cd80c70cee55be58012a3a590`. [PR #45](https://github.com/craexxn/ringdown-sr/pull/45)
  ist geöffnet, Vergleichsbasis `722437ea4e3662bed4ef61bd363503777e44d2fe`.
  Aktuellen vollständigen CI-Nachweis samt Head im PR prüfen; der PR-Text hält
  das abschließende Prüfergebnis fest. [Bedienung](free_optimizer_budget.md)
  ergänzt. Nach Push des Dokumentationsabschlusses ist der Checkout sauber;
  vor Fortsetzung Commit und lokale Änderungen mit `git status --short --branch`
  und `git rev-parse HEAD` erneut bestimmen.

Damals nächster abgegrenzter Schritt: vollständige Integrations-CI am finalen PR-Head
prüfen und den Nachweis im PR ergänzen; anschließend kann PR #45 übernommen
werden. Nicht selbstständig mergen. Die sechs wissenschaftlichen Suchen werden im Rahmen
aller technischen Prüfungen nicht in der Cloud gestartet; einmalige Manjaro-
Ausführung erst am technisch geprüften Stand. Kein Produktionsprofil und keine
Übertragbarkeits-/Gewichtungsstudie freigegeben.

## Historisch: freier Budgetvergleich nach übermitteltem Methodenreview

Der [überarbeitete Entwurf](free_optimizer_budget_plan_draft.md) liegt weiterhin
im bestehenden Ergebnisbranch `codex/constant-diagnostic-results` und
[PR #44](https://github.com/craexxn/ringdown-sr/pull/44). Das gemeinsame KI-basierte
Methodenreview ist übermittelt, sein Beschlussvorschlag noch nicht angenommen.

- Einstieg erneut geprüft: sauberer Checkout, ein Worktree, lokaler und aktueller
  Remote-Head `7ee5f38067ba0b2161ab3ddaf9775d6aa4fc1fbd`; PR #44 weiterhin
  offen, keine weiteren offenen PRs. `main` unverändert auf
  `0a70f19e16e173aedf2e071a5f5b09d045ecbf69`. Ergebnisanker `ad32d4b`;
  den nach dieser Korrektur aktuellen Head mit `git rev-parse HEAD` oder im PR
  bestimmen. Historische Remote-Branches wurden geladen, nicht übernommen.
- Übermitteltes Review: geprüfter Head `7ee5f38`, vollständige Vergleichsbasis
  und Ergebnisanker wie oben; beide PR-Commits mit allen fünf Dokumentations-
  dateien, Grundlagen und relevanten unveränderten Aufrufern/Backendquellen.
  Quellen-/Dokumentprüfung und `git diff --check` berichtet; keine numerische
  Ausführung. Archive fehlten dort, daher keine erneute unabhängige Bestätigung
  der Archivhashes oder Zahlen. Details im Entwurf, Abschnitt 9.
- Ein Befund P2: Gute 100/2-Kurven allein belegen keinen Vergleichsvorteil.
  Die Entscheidungstabelle trennt nun vollständig `C100 > C20`, Gleichstand
  ohne/mit Erfolg und `C100 < C20`; unvollständige oder abschließend nicht
  verifizierte Serien bleiben davor gesperrt. Struktur-/Parameterbefunde folgen
  unabhängig und müssen dieselbe erfolgreiche Originalauswahl betreffen.
- Empfohlenes Profil im Entwurf übernommen: beide Häufigkeitsschalter in beiden
  Armen an, ursprüngliche Sekundenkoordinate; sechs frische Suchen, drei bekannte
  Entwicklungsseeds, je 200 Suchiterationen, Vergleich 20/2 gegen 100/2. Dies ist
  adaptive Methodenentwicklung am bekannten besseren Approximationsprofil,
  keine neue Validierung. Die feste Diagnose ohne Populationsauswahl privilegiert
  das ausgeschaltete Profil nicht. Dieses und ein 2×2 bleiben Alternativen.
- Unverändert vorgeschlagen: Reihenfolge 20–100 / 100–20 / 20–100, 60 Minuten
  Gesamtlimit einschließlich Vorprüfungen und Abschlussprüfung, Originalauswahl,
  Grenzen, sechs vollständig verifizierte Zellen vor Gruppen/Paardifferenzen.
  Eine Übersicht der Erfolgswechsel ergänzt die bestehenden drei Seed-Paare;
  kein neuer Endpunkt. Keine Behauptung gleicher freier Suchpfade oder Kosten.
- Gezielt gegen die neue Regel abgeglichen: `C20=3, C100=1` mit guter, aber
  nicht unterstützter 100/2-Kurve bleibt weniger Erfolg; `3=3` bleibt Gleichstand;
  `0=0` bleibt ohne erfolgreiche Auswahl, auch bei kleineren Fehlern. Gemischte
  Seed-Wechsel bei `1→2` erlauben einen Mehrerfolg mit sichtbarem Verlust;
  gegensinnige Wechsel bei `1→1` bleiben ohne Mehrerfolg. Gute ungewählte Bäume
  oder Parameter eines anderen Baums erzeugen keinen unterstützten Originalfall.
  Unvollständigkeit oder späte Verifikationsfehler sperren sämtliche Gruppen
  und Paardifferenzen unabhängig von guten Einzelresultaten.
- Keine neue Optimierung, freie Suche, Julia-Ausführung oder Archivaudit. Keine
  zweite vollständige Reviewrunde: die Gegenfälle betreffen gezielt den P2-Befund.
  Alle drei eingefrorenen Laufzeitpläne und konsumierten Quellen bleiben erhalten;
  der neue Entwurf wird noch nicht zur Laufzeit konsumiert.
- Prüfungen der Korrektur: Dokumentations-/Linkprüfung für 40 Markdown-Dateien,
  `git diff --check`, unveränderte drei Planprüfsummen und explizite Zuordnung
  zur Dokumentations-CI. Der frühere grüne Lauf
  [41075733824](https://github.com/craexxn/ringdown-sr/actions/runs/41075733824)
  gehört ausschließlich zu `7ee5f38`; den Nachweis der Korrektur am aktuellen
  PR-Head prüfen. Dieser Zwischenstand ändert ausschließlich README, Entwurf
  und Fortsetzungsdatei; keine weiteren lokalen Arbeiten beim Einstieg vorhanden.

Nächster abgegrenzter Schritt: den Beschlussentwurf in Abschnitt 9 ausdrücklich
annehmen oder ändern. Erst nach Annahme diesen Plan einfrieren und den getrennten
Kontrollpfad mit vollständiger CI implementieren; anschließend einmalige
Manjaro-Ausführung am geprüften Stand. Ein Dokumentationsmerge allein beschließt
oder startet keine Suchserie. Weitere Übertragbarkeits-/Gewichtungsstudien und
ein Produktionsprofil sind damit nicht freigegeben.

## Aktueller Stand nach der Konstantendiagnose

- Beim Einstieg sauberer Checkout auf Implementierungshead `9202d20`, ein
  Worktree, keine offenen PRs. Remote-Branches und aktuelles `main` geprüft:
  `0a70f19e16e173aedf2e071a5f5b09d045ecbf69`, Merge von PR #42. Gegenüber dem
  CI-geprüften Implementierungshead nur zusätzliche Sprachregeln in `AGENTS.md`.
- Neuer Ergebnisbranch `codex/constant-diagnostic-results` ab diesem Merge;
  den aktuellen Dokumentationshead mit `git rev-parse HEAD` bestimmen.
  Dieser Nachtrag ändert ausschließlich Dokumentation und keine Laufzeiteingabe.
- Übermitteltes Originalarchiv `constant-manjaro-001.tar.gz`, 2.418.382 Bytes,
  tatsächliche SHA-256 vor Entpacken bestätigt:
  `346459d953468c81975670577b92aa155a1eaec884cebd462fe61e1ab23d492b`.
- Archivierter Ausführungsstand `0a70f19`, Git sauber, alle 48 Aufrufe
  abgeschlossen, Abschlussprüfung bestanden; etwa 20 Minuten Gesamtwandzeit.
- Selbst ausgeführter lesender Audit: alle 259 Dateien mit 258 Manifesthashes,
  47 Quell-/Pin-/Planhashes gegen den Ausführungscommit, 50 Workermanifeste,
  68 Optionsfelder je Snapshot einschließlich konkreter Plugins, Seeds,
  Restartvektoren und gespeicherte BLAS-Aufnahmen geprüft. Daten und Original-
  auswahl erhalten; beide Fehlergitter und sämtliche Paardifferenzen nachgerechnet.
- Zusätzlich eigener Whitelist-Bauminterpreter, Residuen-MSE mit `math.fsum`,
  direkte Parameterfehler und 6.506 Zustandsreplays. Alle 72 Anfangsverläufe
  bis Schritt 20 exakt identisch; alle 48 Rückgaben entsprechen den ursprünglich
  gewählten beobachteten Schlussminima. Originaldateien abschließend unverändert.
- Ergebnis: 20/2 besteht 0/24 Kurven- und Parameterprüfungen, 100/2 besteht
  24/24. Größter Zwischenpunkte-RMS unter 100/2 etwa `2,46e-8`.
  Physikalische Identifikation bleibt `not_assessed`; kein Nachweis freier Suche.
- Keine Julia-Ausführung, Fits oder Optimierungen im Audit. Gespeicherte native
  Options-/RNG-/BLAS-Nachweise sind von den neuen Python-Nachrechnungen getrennt.
  Die anfangs nicht verfügbare Umgebung wurde wieder erreichbar; für diesen
  Audit nur der gesperrte Pythonweg verwendet. Keine neue Umgebungsvalidierung
  durch Julia und keine erneute numerische CI behauptet.
- Reproduktionshilfen lokal unter `results/constant-audit-001/`: `audit.py`,
  `audit.json`, Diagramm als PNG/SVG; separat gesichertes Originalarchiv.
  Vollständige Zahlen und Prüfgrenzen im verlinkten Befund. Reine Dokumentation
  erhält schlanke CI; der aktuelle Nachweis gehört zum Ergebnis-PR.
- Lokal bestanden: Dokumentations-/Linkprüfung für 39 Markdown-Dateien,
  `git diff --check`, explizite Dokumentations-CI-Zuordnung und erneute Prüfung
  unveränderter konsumierter Quellen sowie aller 259 Originaldateien.
  Auditpaket zusätzlich unter `results/constant-audit-001.tar.gz` gesichert.

Der darauf aufbauende, weiterhin nicht beschlossene Planentwurf ist oben
verlinkt. Die folgenden historischen Implementierungsstände und Prüfnachweise
bleiben davon getrennt; ein neuer Lauf ist nicht freigegeben.

## Vorheriger Fortsetzungsstand nach der freien Kontrollserie

### Angenommene Diagnose A: implementierter Kontrollpfad

Der Nutzer hat den Reviewvorschlag am 30.10.2026 ausdrücklich angenommen und
seine Umsetzung beauftragt. PR #41 ist inzwischen als `978738c38e36e7bcb82c83acb5ba85db6df078f0`
gemergt; Remote-Branches, offene PRs, sauberer Checkout und ein Worktree geprüft.
Neuer Branch `codex/ringdown-constant-diagnostic` ab diesem Merge, kein weiterer
Implementierungsbranch oder offener PR beim Einstieg.

Der [neue eingefrorene Plan](constant_diagnostic_plan.md) übernimmt Option A:
48 Backendaufrufe, acht Starts, drei Seeds, 20/2 gegen 100/2, 60 Minuten.
Die wissenschaftliche Serie bleibt für den geprüften Manjaro-Stand vorgesehen.
Plan und erster Diagnoseentwurf sind in `f568902` remote gesichert;
den aktuellen Head mit `git rev-parse HEAD` bestimmen. Python-/Julia-Umgebung erneut
erfolgreich geprüft: Python 3.12.14, Julia 1.13.1, PySR 2.6.0,
SymbolicRegression 2.5.1 und PythonCall 0.9.36, Interpreter und Erweiterung.
Beschreibbare Cachepfade und tatsächlich vorhandene Python-Bibliothek bestätigt.

Implementiert: isolierter Launcher, absolute Options-/Plugin-/Seed- und
Xoshiro-Prüfung, zehn vorgeschaltete Kontrollen, 48 feste Aufrufe, binäre
Eingabeherkunft aus dem fest gehashten Archiv, beobachtender Callback, getrennte
Fit-/Gesamtzähler und vollständiger Export. Paarunterschiede erhalten beide
Parameterstatus; nicht beurteilbare Parameter werden nicht differenziert.
Abschlussabweichungen sperren sämtliche Gruppen-/Paaraussagen; Teilstände bleiben
erhalten. [Bedienung und Manjaro-Befehl](constant_diagnostic.md).

Lokale Prüfnachweise:

- Vollständiger Pythonlauf: 1.328 Tests bestanden. Danach ausschließlich
  Paarbericht und Prozesswandzeit ergänzt und fokussierte Tests erneut geprüft.
- `results/constant-technical-003.json`: zehn reine Kontrollen, vier direkte
  Optimierungen am eigenen Achtpunkt-Fixture und zwei echte isolierte technische
  Worker bestanden. Unabhängiger Export-/Residuen-/MSE-Replay und alle 68
  effektiven Felder pro Worker geprüft. Mit/ohne Beobachtung gleiche Parameter,
  Verluste, Callbackzahlen und RNG-Zustände für beide Budgets.
- Nach diesem nativen Lauf nur Paarbericht/Prozesswandzeit und Dokumentation
  ergänzt; der native Pfad blieb gleich. Der vollständige CI-Lauf am endgültigen
  PR-Head prüft auch den aktuellen Quellenstand dieses technischen Checks.
- Ruff, Formatierung, Dokumentations-/Link- und Diffprüfung bestanden.
  Alter und neuer eingefrorener Kontrollplan unverändert; der neue Diagnoseplan
  ist ausdrücklich als Laufzeitdokument mit voller CI erfasst.
- Originalarchiv mit dem neuen Leser identitätsgeprüft und ohne Extraktion
  gelesen: 128 Trainings- und 889 Diagnosedaten, 48 geplante Anfragen.
- Abschließende Codeprüfung: auch `SIGTERM` in die kontrollierte Beendigung
  der eigenen Prozessgruppe und Teilstandssicherung einbezogen; eigener
  Gegenfall einschließlich gesperrter Zusammenfassungen im Abbruchbericht.
  Danach 83 fokussierte Tests, Ruff, Format-, Dokumentations- und Diffprüfung
  bestanden. Diese notwendige Abbruchkorrektur erfordert volle CI am neuen Head.
- Die [erste vollständige CI](https://github.com/craexxn/ringdown-sr/actions/runs/41060066819)
  bestand am Vorhead `32feb9d5174fed4e5c86ea3ba519256d6de48cb4`, einschließlich
  des neuen nativen Diagnosechecks und aller bestehenden Integrationen.
  Sie ist kein Nachweis für die nachträgliche SIGTERM-Korrektur; der aktuelle
  CI-Nachweis wird in [PR #42](https://github.com/craexxn/ringdown-sr/pull/42) geführt.

Keine der 48 wissenschaftlichen Zellen oder freie Suchen im Rahmen dieser
Diagnoseimplementierung ausgeführt. Die vollständige technische CI kann die
bisherigen kleinen freien CI-Kontrollen ausführen; diese sind keine neue
wissenschaftliche Serie. Nächster Schritt: Implementierungs-PR mit voller CI
abschließen, danach auf geprüftem Stand die Manjaro-Diagnose ausführen.

### Gesicherter vorheriger Ergebnisstand

- Beim Einstieg `main` auf `97672ed` (übernommener Dokumentationsnachtrag
  aus PR #40), keine offenen PRs und sauberer lokaler Checkout. Neuer
  Ergebnisbranch `codex/representation-control-results`, Basis `97672ed`.
  Der genaue Dokumentationshead ergibt sich aus `git rev-parse HEAD`.
- Ausführungscommit weiterhin `4057caaffd9c4de5791ded14431c6e289db75b73`;
  im Originalarchiv mit sauberem Git-Zustand protokolliert. Keine Änderung
  der wissenschaftlichen Vorgaben oder der 41 konsumierten Quelldateien.
- Vom Nutzer übermitteltes Originalarchiv `representation-manjaro-001.tar.gz`,
  SHA-256 selbst bestätigt:
  `a5b0cdae4262a7f759c72fbe1e7e9c142d817fbffa088107953250da861050db`.
- Archiv vollständig gelesen: 219 Dateien, davon 218 im Artefaktmanifest;
  sämtliche Datei-, Quell-, Worker-, Eingabe- und Planprüfsummen bestätigt.
  Alle neun Zellen `completed`, Abschlussprüfung `passed`.
- 57 Kandidaten mit sämtlichen Originalindizes, Vorhersagen, Residuen und
  MSE nachgerechnet; beide Raster zusätzlich mit unabhängig geschriebenem
  Bauminterpreter und `math.fsum` ausgewertet. Vorprüfungsobjekte, konkrete
  Pluginfelder, Seeds und Haswell-Aufnahmen erneut abgeglichen. Gruppen-
  statistiken und sechs Seed-Paare reproduziert. Keine Originaldatei verändert.
- Ergebnis: Häufigkeitsschalter verbessern die Trainings-MSE bei 3/3 Seeds
  um rund 90–97 %; Zeitstreckung hilft beim Training bei 2/3 Seeds und kann
  auf Zwischenpunkten deutliche Spitzenfehler erzeugen. Alle 57 Kandidaten
  verfehlen die Kurvengrenzen; alle Strukturen `not_supported`, Parameter
  `not_assessed`. Der komplette Auditumfang und alle Zahlen stehen im Befund.
- In diesem Auswertungsschritt keine neue Suche, kein Fit und kein Julia-Lauf.
  Die hier abgeglichenen nativen Backendnachweise sind archivierte Aufnahmen.
  Ergebnisnachtrag ausschließlich als Dokumentation; vollständige CI und
  Review werden ohne Codeänderung nicht erneut ausgeführt.


## Historischer Entscheidungsstand nach übermitteltem Review

Auf Nutzerauftrag ist die [Entscheidungsgrundlage samt vollständigem
Review-Prompt](representation_next_step_review.md) im bestehenden Ergebnisbranch
und PR #41 ergänzt. Gesicherter Ergebnisstand vor dieser Ergänzung:
`73e1c6748fb6683b99336d81271f332e60034d9f`; Vergleichsbasis
`97672ed9b14b81ca90663dc178072b515ee252bc`.

Der Nutzer hat das KI-basierte Methodenreview zu PR #41 übermittelt:
gelesener Head `1c816e5e40b16a0fd03b268df24cf869d6a33a57`, Vergleichsbasis
`97672ed9b14b81ca90663dc178072b515ee252bc`. Der vollständige Befund steht
mit Herkunft und Prüfgrenzen in der bestehenden
[Entscheidungsgrundlage](representation_next_step_review.md#übermittelter-ki-basierter-reviewbefund).
Er empfiehlt Option A und berichtet keine entscheidungsblockierende
Unstimmigkeit in der beschriebenen Optimiererlücke.

Vorgeschlagen sind eine feste Vierkonstantenstruktur, acht Starts, drei
RNG-Initialisierungen, 20/2 und 100/2 sowie 60 Minuten Gesamtwandzeit:
48 Backendaufrufe, höchstens 144 lokale Optimierungen, freies Suchbudget null.
Die konkreten Starts, Kontrollen, Auswertung und Weiterentscheidungen stehen im
übermittelten Entwurf. Diese Zahlen und Diagnoseprivilegien sind noch nicht
vom Nutzer beschlossen; es gibt weder eine neue Implementierung noch Ergebnisse.

Prüfgrenze des übermittelten Reviews: Quellen und dokumentierte Zahlen gelesen;
kein eigener Originalarchiv-Audit, keine Tests, Fits, Optimierungen oder Suchen.
Diese Aussagen sind übermittelte Nachweise und wurden bei der Übernahme nicht
neu ausgeführt. Der vorherige eigene Archivaudit bleibt davon getrennt.

Beim Einstieg zu diesem Nachtrag: sauberer Checkout und ein Worktree auf
`codex/representation-control-results` am gelesenen Head; Remote-Branches und
PRs abgeglichen, PR #41 weiterhin offen, `main` unverändert auf `97672ed`.
Die [Dokumentations-CI des gelesenen Heads](https://github.com/craexxn/ringdown-sr/actions/runs/41054721398)
bestand. Dieser Nachtrag aktualisiert ausschließlich README, Entscheidungs-
und Fortsetzungsdokument; seinen genauen Head mit `git rev-parse HEAD` bestimmen.
Lokal bestanden: Dokumentations-/Linkprüfung für 36 Markdown-Dateien und
`git diff --check`; Wortlaut des Zitats gegen die Eingabe abgeglichen,
schlanken CI-Umfang und beide unveränderten Planprüfsummen bestätigt.
Der neue CI-Status gehört zum neuen Head in PR #41.

Nächster abgegrenzter Schritt: Nutzerentscheidung über den konkreten Vorschlag.
Bei Annahme einen eigenen eingefrorenen Methodenplan und einen technisch
geprüften Diagnosepfad erarbeiten. Keine automatische weitere Reviewrunde,
keine neuen numerischen Läufe und kein eigenständiger Merge.

## Vorheriger Fortsetzungsstand nach Merge und Review

- PR #39 ist auf `main` übernommen, Mergecommit und fester Ausführungsstand:
  `4057caaffd9c4de5791ded14431c6e289db75b73`.
- Geprüfter PR-Head: `cfe44bfb84baef9238f52609ba1030eaa4416ed7`;
  Vergleichsbasis: `909942d3f3910ea20df1703dd12421abe4867a4e`.
  PR-Metadaten und Remote-Branches erneut gelesen. Beim Einstieg keine
  offenen PRs, sauberer lokaler Checkout und ein Worktree.
- Dateibaum des Mergecommits und des geprüften Heads identisch:
  Git-Tree `c85720ff579f75ee6af3849b593ad0dfdf371f7d`.
  Die [vollständige CI](https://github.com/craexxn/ringdown-sr/actions/runs/41038219843)
  ist am PR-Head erfolgreich abgeschlossen; GitHub-Status erneut abgefragt.
  1.288 Python-Tests, 295 Julia-Prüfungen, Residuen-/Optimierer-Replays,
  native Profil-/Koordinaten-/Aliasprüfung und bestehende Integrationen
  bestanden. Keine vollständige Wiederholung zur Statuspflege.
- Dokumentationsnachtrag auf `codex/representation-manjaro-handoff`, Basis
  der oben genannte Mergecommit. Exakten Dokumentationshead beim Fortsetzen
  mit `git rev-parse HEAD` bestimmen. Dieser Nachtrag verändert keinen Code,
  Laufzeitplan oder konsumierten Suchinput. Die wissenschaftliche Ausführung
  verwendet weiterhin den festgelegten Mergecommit.

### Übermittelter KI-basierter Reviewbefund

Der Nutzer hat ein gezieltes KI-basiertes Review zu PR #39 am oben genannten
Head gegen die oben genannte Basis übermittelt. Ergebnis: **keine
korrekturbedürftigen Befunde zur beauftragten Methodentreue**; keine zusätzliche
gezielte Gegenprüfung erforderlich. Geprüft wurden alle 19 geänderten Dateien
und relevante unveränderte Aufrufer/Abhängigkeiten nach Repositoryregeln:
Zeitumrechnung und vollständige Baumauswertung, Originalauswahl, absolute
Seed-/Pluginprüfung ab der ersten Zelle sowie die Auswertungssperre.

Als selbst ausgeführte Prüfungen des Reviews wurden übermittelt:

- 210 gezielte Python-Tests und der gepinnte Python-/Julia-Umgebungscheck.
- Neun echte Optionsobjekte mit je 68 Feldern und neun native Referenzfälle
  einschließlich Einheiten-, Alias- und falscher-Seed-Gegenprüfung.
- 18 unabhängige Frequenz-/Vorzeichen-/Phasenfälle sowie zwei zusätzliche
  Gegenprüfungen zu Originalindex und später Manipulation.
- Ruff, Format-, Dokumentations- und Diffprüfungen sowie Planprüfsummen.

Diese Reviewprüfungen wurden in diesem Fortsetzungsschritt übernommen und
nicht erneut ausgeführt. Der Reviewbefund ist kein Ergebnis wissenschaftlicher
Kontrollsuchen. Insbesondere entspricht die Auswertbarkeit vollständig
geprüfter anderer Gruppen/Paare nach einem zelllokalen Abbruch bei bestandener
Abschlussprüfung dem eingefrorenen Plan.


## Historischer Implementierungseinstieg und verbindliche Grundlage

- Repository `craexxn/ringdown-sr`, Branch `codex/representation-control`.
- Einstieg dieses Cloudauftrags auf geprüftem Remote-Head
  `9c18af2ca6b761eb0ed2e0d8375aaab1dfe484e4`; keine offenen PRs,
  sauberer Checkout, ein Worktree. Gegenüber `0cf7ff1` nur Statusnachtrag.
- `main` auf `909942d3f3910ea20df1703dd12421abe4867a4e` geprüft und
  integriert: ausschließlich organisatorische Änderungen aus PR #38.
  Die volle CI-Ausnahme für beide Laufzeitpläne bleibt erhalten.
- Basis des Methodenplans: `311f87d2df9e47d3e326f24709b8085569f7b5f3`
  (PR #37). [Plan](search_representation_plan.md), unveränderter SHA-256:
  `16cfe818c312fb5bb0a6c594505ad76ba41e41bd7f4a37decc245677c6b8ad86`.
  Auch der alte Plan und seine Prüfsumme bleiben unverändert.
- Veröffentlichter fachlicher Head vor diesem abschließenden
  Dokumentationscheckpoint: `b4db89d6baa8c8c0e914f82f9b46727cc49b2b4f`.
  Arbeitsverzeichnis sauber; Code und Zwischenstände sind remote gesichert.
- Die ursprünglichen lokalen Commits bleiben unter
  `codex/representation-control-local-checkpoints-20261030` erhalten.
  GitHub hatte ihre Pushes wegen der voreingestellten privaten Commit-E-Mail
  abgelehnt. Inhaltsgleiche eigene Commits wurden mit der bereits im Repository
  verwendeten GitHub-Noreply-Adresse veröffentlicht: `2345cb2` entspricht
  `cbc95ca`, `27bc91a` entspricht `d9c3c62`, `b4d60fd` entspricht `b4db89d`.
  Identische Git-Bäume geprüft. Remote-Update von `9c18af2` erfolgte als
  Fast-forward; kein Force-Push und keine Änderung bestehender Remotecommits.


## Implementiert

- Diagnosekern `representation_control.py`: neun feste Zellen,
  schreibgeschützte Koordinaten, getrennte Such-/physikalische Diagnose,
  Replays, Bedingungsstatistik und Differenzen zur frischen Baseline je Seed.
- Begrenzte Profile, absolute Pluginfeldprüfung und native Guard um den
  bestehenden numerischen Callback; allgemeine Suchpfade unverändert.
- `run_representation_control.py`: isolierter Launcher, Options- und
  Referenzvorprüfung, Manifest-/Quell-/Daten-/Workerverifikation, alle
  Kandidaten/Originalauswahl, sichere Teilberichte und abschließende Sperre
  sämtlicher Zusammenfassungen/Differenzen bei Verifikationsfehlern.
- Manifest prüft auch Profil-/Verifikationsdateien, native Quellen und
  Laufzeitkopien. `_candidate` erhält Suchzeiten und `FS/alpha`.
  Fit-Callbackzahlen bleiben vom Gesamtzähler einschließlich der zusätzlichen
  Nullkurvenauswertung getrennt.
- 75 neue Treiberfälle mit konsistent neu gehashten Fälschungen bereits in
  der ersten Zelle, Abbruch-/Teilständen und späten Dateimanipulationen.
- Echte Backend-Referenzprüfung für 250, 4346 und 33018 Hz in allen drei
  Bedingungen; Einheiten und native Seed-Guard. Keine Fit-/Suchaufrufe.
- Technischer Integrationseinstieg: drei frische Profilworker an `y=1+t`,
  je zwei Iterationen. Dieses gesonderte Prüfprogramm ändert nicht das
  wissenschaftliche Budget. In vollständige CI eingebunden.
- [Bedienungsdokumentation](representation_control.md) einschließlich
  späterer Manjaro-Befehle und lokalem Cloud-Startprofil.

## In dieser Cloudinstanz selbst ausgeführt

- Gesperrte Installation und Umgebungscheck: Python 3.12.14, PySR 2.6.0,
  Julia 1.13.1, SymbolicRegression 2.5.1, PythonCall 0.9.36;
  Interpreterbindung und geladene Erweiterung bestätigt.
- Beschreibbare Cache-/Depotpfade geprüft. Nicht versionierte lokale Startdatei
  `/workspace/ringdown-cloud-env.sh` setzt die vorgegebenen sechs Variablen
  und `JULIA_PYTHONCALL_LIB`, ermittelt aus dem tatsächlichen gepinnten
  Projektinterpreter mit Existenzprüfung. Jeder Projektbefehl lädt sie.
  Haswell/Threadlimit 1 nur für die vorgesehenen Kontrollen.
- 86 ursprüngliche fokussierte Tests bestanden; danach 48 Pluginfälle
  ergänzt, insgesamt 134 fokussierte Fälle bestanden am Checkpoint `2345cb2`.
- Optionsvorprüfung: neun echte Objekte, null Callbackaufrufe, kein Fit.
  Callbackdarstellung und konkrete Plugins sowie 29 gemeinsame absolute
  Verträge bestätigt. Geladene NumPy-/SciPy-/Julia-Pools: Haswell, Limit 1.
  Lokales Artefakt `results/representation-options-001.json`.
- Neun echte feste Referenzfälle bestanden: native Verlustauswertung,
  unabhängige Residuen-MSE, 11 Knoten, Parameter-/Aliasrückrechnung und
  Einheiten. Lokales Artefakt `results/representation-references-001.json`.
- Erster vollständiger Python-Lauf des Treiberentwurfs: **1287 Tests bestanden**
  in 85,59 s. Davon 75 neue Treiberfälle. Keine Julia-Tests in dieser Zahl.
- Technischer Integrationsversuch `results/representation-integration-001`:
  Vorprüfungen bestanden, erster Profilworker ausgeführt und exportiert;
  anschließender vollständiger Optionsvergleich hat korrekt gestoppt.
  Die nackten Julia-Optionsprototypen hatten drei andere Defaults als PySR:
  `input_stream`, `should_simplify`, `define_helper_functions`.
  Gepinnte Quelle PySR 2.6.0 `sr.py`, Konstruktor und Optionsübergabe, geprüft.
  Nur die Prototypen wurden an die unveränderte PySR-Suche angepasst:
  `devnull`, `true`, `false`. Kein Feld wurde aus der Prüfung entfernt.
  Der begründete Folgelauf
  `results/representation-integration-002` am sauberen lokalen Commit
  `27bc91a` ist **vollständig bestanden**: neun Optionsobjekte, neun native
  Referenzfälle und alle drei frischen technischen Profilworker; sämtliche
  68 Optionsfelder entsprechen der Vorprüfung (Ausgabepfad separat).
- Zwei gleichzeitige Starts mit fremder aktiver CondaPkg-Sperre bestanden;
  die Sperre blieb unverändert, keine Conda-Umgebung entstand.
- Abschließend Einzelstatus für beide Seiten jeder Fehlerdifferenz ergänzt.
  Ein endlicher Wert mit unbestimmter Diagnose bleibt unauswertbar;
  zugehöriger Gegenfall ergänzt. 210 fokussierte Tests bestanden.
  Ruff, Formatierung, lokale Links und `git diff --check` bestanden.

## Historisch: nächste Schritte vor Annahme des freien Budgetplans

1. Den unabhängig nachgerechneten [Diagnosebefund](constant_diagnostic_results_manjaro_001.md)
   als abgeschlossenen Entwicklungsbefund sichern und beurteilen.
2. Den neuen [Entwurf](free_optimizer_budget_plan_draft.md) gemeinsam mit diesem
   Befund einmalig methodisch prüfen; Reviewhead, Basis und Umfang nennen.
3. Erst danach genau ein Design und alle Zahlen/Gates beschließen und einfrieren.
   Keine automatische Implementierung, Budgeterhöhung oder weitere Suchserie;
   kein eigenständiger Merge.

Der Plan und beide Laufzeitplanprüfsummen sind unverändert. Keine zusätzlichen
wissenschaftlichen Suchen in der Cloud und keine automatische Wiederholung.
Der Alias-Blindfleck bei `8*fs` bleibt ausdrücklich bestehen.

## Historische Nachweise

Der gesonderte Diagnose-/CI-Kern `91f95e2` war mit 64 Tests geprüft.
Vor dem früheren Umgebungsausfall bestanden 86 fokussierte Pythonfälle,
aber nicht für den exakten wiederhergestellten Head `0cf7ff1`.
Die damaligen Aussagen zur nicht erreichbaren Umgebung in `0cf7ff1` und
`9c18af2` beschrieben die jeweiligen Sicherungszeitpunkte; die aktuelle
Cloudbereitschaft wurde oben neu geprüft. Die früher übermittelten
Cloudnachweise am fremden Stand `60798c8` sind keine Prüfnachweise für
diesen Implementierungsbranch und werden nicht übernommen.
