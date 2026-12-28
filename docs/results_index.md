# Ergebnisindex und Archivierungsstand

Stand 28.12.2026. Zentraler Wegweiser zu den belegten Versuchen und ihren
nachträglichen Bewertungen. [Ablagerichtlinie](results_archiving.md)
Serien sind die Indexeinheit, ihre Zellen/Wiederholungen bleiben im Originalbericht.
Die Aufstellung ist keine Behauptung, dass alle jemals lokal erzeugten Ergebnisse
bereits erfasst oder gesichert seien.

Der [Pilotabschluss](pilot_closeout.md) vom 23.11.2026 verbindet den
abgeschlossenen [White-Skalierungspiloten](white_loss_scaling.md), die
[Auswahlprüfung](#gezielte-auswahlprüfung-vom-23112026) und die jetzt ebenfalls
abgeschlossene [lesende Strukturprüfung](#lesende-strukturprüfung-und-pilotabschluss-vom-23112026).
Alle 468 ausgewählten Ausgaben sind strukturell geprüft und im separaten Replay
bestätigt; der unabhängige Evidenz-/Zensusaudit ist abgeschlossen. Es gab keine
neuen Suchen oder Anpassungen. Originale, Prüfkopien, erhaltener erster
Replayabbruch und Darstellungen haben getrennte Archivrollen.
Der daraus entstandene [verbindliche Hauptplan](main_study_plan.md) und die
Seedtabelle sind vor Beobachtungen in `126b39e311eceeb12102cf09e6da57deb735025b`
gebunden. Der [technische Laufweg](main_study.md) ist in PR107 lokal geprüft:
4.955 Python-Tests, acht kurze N103-Worker, separater Replay und Originalplots.
Die [Entwicklungsnachweise](#technische-hauptserienabnahme-vom-23112026) trennen
den erhaltenen Umgebungsabbruch 001 vom bestandenen Vorlauf 002.
Die vollständige Ready-CI ist bestanden und PR107 übernommen. In der
[Hauptserie Manjaro 001](#hauptserie-manjaro-001) folgten der technische
Vorlauf, die Bindung der 80 Fälle und der später abgebrochene erste
Signalabschnitt. Für die Hauptserie Manjaro 002 dokumentiert der
Abschlussbericht 80 Fälle einschließlich Fortsetzung. Die separate lesende
Prüfung auf Manjaro bestätigt beide Originalarchive.
[Hauptserie Manjaro 002](#hauptserie-manjaro-002) · [Abgeschlossene Ergänzungsserie](#synthetische-ergänzungsserie-manjaro-001) ·
[Fenstervergleich](#synthetischer-fenstervergleich-manjaro-001) ·
[Hanford-Fallstudie](#hanford-o3b-fallstudie-manjaro-001)

Die [Gesamtauswertung](study_synthesis.md) führt die vier Befunde und
die Rechenkosten ohne doppelte Zählung der Übernahmen zusammen.
Sie verwendet die vorhandenen Auswertungstransfers und erzeugt kein neues
Versuchsarchiv.

Der [Export für die Masterarbeit](thesis_export.md) verwendet dieselben
vier Transfers, die Messdaten und verfügbare Zusatzbelege. Der
Zellabgleich der Fassung vom 21.12.2026 zeigt bei Tabelle 14 eine
Abweichung der Zuordnung zu den Methoden. Der Export weist sie getrennt
von Rundungen und fehlenden Pilotbelegen aus. Er verändert die
Originalberichte nicht. Die Prüfung weiterer Fassungen ab 28.12.2026
verwendet ein eigenes lokales Fundstellenverzeichnis. Historische
Druckabweichungen werden nicht auf spätere Fassungen übertragen.
Die lokalen Ausgaben sind kein Sicherungsnachweis.

**Archivierung offen:** Dauerhafte Ablage und eine geprüfte zweite Kopie sind
hier noch nicht bestätigt. Lokal verfügbare Arbeitskopien werden nicht als
bereits geprüfte Sicherung gezählt. GitHub-Releases sind optional; ein fehlender
Upload oder Downloadlink verhindert den Abschluss der lokalen Archivierung nicht.

Für den [globalen Neustartvergleich](global_restart_comparison.md) sind
[Abbruch 001](global_restart_results_manjaro_001.md) und der vollständig
abgeschlossene [Lauf 002](global_restart_results_manjaro_002.md) an den gelieferten
Paketen geprüft. Auch der [Iterations-/Zeitbudgetlauf 001](iteration_time_results_manjaro_001.md)
ist abgeschlossen und lesend bestätigt: acht frische Suchen auf `4df7eca`,
mitgelieferte `-call.json`-Aufrufmessung und separater Verify-Export geprüft.
Ausführungscommit und Archiv-SHA-256 sind unten zugeordnet. Für alle Archive
bleiben beide gesicherten Ablageorte und die Prüfung ihrer Kopien nachzutragen.
Technische Fixtures und ein implementierter Laufweg sind keine wissenschaftliche
Ausführung und kein Sicherungsnachweis.

Aktueller Ergebnisstand vom 22.11.2026: Die
[Auswertung und Nachprüfung der Folgestudie](noise_followup_results_manjaro_001.md)
bindet 624 erfolgreiche Einzelworker und 156 erfolgreiche Paketausgaben an
Ausführungscommit `8a1a4a1437f4b01daf1f070b56add248074c5907`.
Originalarchive für Dauer/Messraster und eine Shared-Prüfkopie sind empfangen;
39 lange Rauschdateien sind exakt aus ihren gebundenen Zuständen rekonstruiert.
Berichtsstatistik, Workerzensus, Eingaben, Schätzer und Originalplots sind geprüft;
beide offiziellen Serienreplays sind bestanden; die frischen Exporte sind bytegleich.
Beide primären Intervalle umfassen null; der mittlere Rastereffekt wird von
zwei Uniform-K-Fehlern getragen. Die 48 Schätzerdateien wiederholen bytegleich
dieselben Entwicklungsfälle. [Original- und Übersichtseintrag](#wissenschaftliche-folgestudie-manjaro-001)
trennen Originalarchive, rekonstruierte Nutzdaten, den nur berichteten Hash der
ursprünglichen komprimierten Shared-Bytes und die weiterhin offene Sicherung.

Historischer Planungs-/Implementierungsstand vom 19.11.2026: Die
[Folgestudie zu Hintergrunddauer und Messraster](noise_followup_plan.md)
ist in [PR #102](https://github.com/craexxn/ringdown-sr/pull/102)
implementiert, Planbindung `a37bf90fe439619fd263d6c06d868c6ff4ea00e8`.
Vorgesehen sind 26 frische Fälle und 624 neue Worker (A: 416, B: 208);
die 52 gemeinsamen Uniform-O/K-Pakete aus A erscheinen in B als
Kontrollreferenzen ohne neue Suchkosten. Die [Entwicklungsabnahme](noise_followup_development_001.md)
belegt 48 Kovarianz-/PSD-/ACF-Schätzungen und sechs kurze technische Worker,
jeweils mit separater lesender Prüfung. Noch kein wissenschaftlicher Suchlauf
oder zugehöriges Ergebnisarchiv nachgewiesen. Das separate Entwicklungsarchiv
ist unten eingeordnet; vollständige Ready-CI und Freigabestand stehen im PR.
[Prüfstand](representation_implementation_status.md) und
[Lauf-/Export-/Archivbefehle](noise_followup.md) führen die nächsten Schritte.
Künftige Originalformeln, Plots und vollständige Punkt-CSV sind separat
mit den jeweiligen Originalergebnissen und Kontrollreferenzen zu binden.

Die [unabhängige Bestätigung 001](restart_confirmation_results_manjaro_001.md)
ist auf `c3da991` ausgeführt und am Original vollständig lesend bestätigt:
`confirmation-anchor-manjaro-001`, `confirmation-low-manjaro-001` und
`confirmation-high-manjaro-001`, je 50 abgeschlossene Suchen mit eigener
Aufrufmessung, gemeinsame `restart-confirmation-manjaro-001-verification`.
Der technische Manjaro-Vorlauf mit sechs kleinen Workern und Einzel-/Gesamtprüfungen
ist im selben Originalarchiv enthalten und ebenfalls bestätigt. Keine Ausfälle;
die wissenschaftliche 8/10-Grenze ist beim dritten Signal verfehlt. Archivhash,
Ausführung, Prüfung und weiterhin offene Sicherung sind unten getrennt zugeordnet.

Der [Zeitkoordinatenvergleich 001](time_coordinate_results_manjaro_001.md) ist
auf `91d461c` nach PR83 ausgeführt und vollständig lesend bestätigt: 16
wissenschaftliche Suchen in drei Abschnitten sowie vier technische Vorlaufworker.
Die vorab festgelegte Einordnung ist gemischt; Original und separates Audit
sind unten zugeordnet. Keine neue unabhängige Bestätigung und keine
stillschweigende Übernahme der gedehnten Zeitkoordinate.

Der [Vergleich zweier Neustartpakete 001](restart_budget_results_manjaro_001.md)
ist auf `680af98` nach PR85 am 12.11.2026 ausgeführt und am 13.11.2026 als
Originalarchiv empfangen: 48 wissenschaftliche Suchen, 16 Paketausgaben,
zwölf technische Vorlaufworker. Die vorab festgelegte Einordnung ist gemischt;
Ausführung, lesender Prüfstand und offene Sicherung sind unten getrennt zugeordnet.

Die [erneute Bestätigung 001](restart_budget_confirmation_results_manjaro_001.md)
ist auf `6bc0282` nach vollständiger CI und Übernahme von PR87 am 13./14.11.2026
ausgeführt: drei neue Signaldefinitionen, 180 frische Suchen und 60 Paketausgaben.
Das am 14.11.2026 aus vier Teilen zusammengesetzte Originalarchiv umfasst alle
drei Abschnitte samt benachbarten `-call.json`, technischen Vorlauf und
Gesamtverifikation. R erfüllt mit 10/10, 10/10, 9/10 gemeinsamen Erfolgen die
praktische Grenze; L mit 9/10, 7/10, 7/10 nicht. Wissenschaftliche und technische
Verifikation sind vollständig lesend bestätigt; alle zwölf Verify-Exporte bytegleich. Eingefrorener Plan weiterhin `352b7b5`; keine
Umwidmung der belegten 001-IDs für neue Läufe und kein Sicherungsnachweis aus
der bloßen Verfügbarkeit der Arbeitskopie.

Der [144er-Rauschpilot](noise_pilot_plan.md) ist beschlossen und sein
[Serienlaufweg](noise_pilot.md) mit PR92 übernommen. Der technische
Manjaro-N128-Vorlauf ist am Originalarchiv lesend bestätigt; drei erfolgreiche
Zehnerworker. Auch der [wissenschaftliche Lauf 001](noise_pilot_results_manjaro_001.md)
ist nun vollständig lesend bestätigt: 144 abgeschlossene Suchen, 36 Paketausgaben,
keine Ausfälle. Die beiden [Archiveinträge unten](#wissenschaftlicher-rauschpilot-manjaro-001)
trennen technischen Vorlauf, wissenschaftlichen Befund und weiterhin offene Sicherung.

Die am 16.11.2026 beschlossene [520er-Hintergrundstudie](noise_background_plan.md)
ist mit PR94 als Protokoll übernommen; der [getrennte Laufweg](noise_background.md)
ist nach vollständiger Ready-CI mit PR95 als
`bd42634b888c2dbaa5a92726b9a1f9851c766a48` übernommen. Der neue
[technische Manjaro-Vorlauf](#technischer-hintergrundstudien-vorlauf-vom-16112026)
mit fünf N128-Zehnerworkern, separatem Replay und Plot-/Formelprüfung ist
am Originalarchiv lesend bestätigt. Prüfstände und Ressourcenentscheidung
stehen im [Fortsetzungsstand](representation_implementation_status.md).
Ein danach gemeldeter wissenschaftlicher Ausführungsversuch mit 26
vorbereiteten Eingaben ist nach einem belegten System-Suspend im Fit von
`ar1-01/estimated_64/member-04` durch den Uhrenintegritätswächter gesperrt.
Übermittelte monotone Fitzeit 368,390180243 s, Serienabbruchzeit
4.674,278524944 s; Suspend nicht enthalten, CPU-Messung unvollständig.
Das inzwischen hochgeladene Abbrucharchiv 001 ist wegen der Downloadgrenze
noch nicht selbst geprüft. Für den getrennten Versuch 002 liegt inzwischen
das hashgeprüfte vollständige Archiv mit erfolgreichem repariertem Plotexport
vor. Plot-, Statistik- und Herkunftsaudits sowie die eigene vollständige
Serienverifikation bestehen. Der [Ergebnisbericht](noise_background_results_manjaro_002.md)
ordnet alle 130 Originalausgaben und den begrenzten wissenschaftlichen Befund ein.
Die [wissenschaftlichen Archiveinträge](#wissenschaftliche-hintergrundstudie-manjaro-001-und-002)
trennen diese Belegstände. Kosten und Messgrenzen stehen im Fortsetzungsstand.
Originale unverändert bewahren und lesend prüfen; kein automatischer Neustart
oder Umbuchen als numerischer Fehler. Der Abbruch von 001 und seine Kosten
bleiben nach der getrennten Wiederholung erhalten.
Keine Umwidmung alter Pilotarchive. Spätere wissenschaftliche Plot-/Formel-
Exporte werden mit dem Original und seinen Prüfsummen verknüpft.

Lokales Implementierungsprüfpaket vom 16.11.2026:
`noise-background-local-preflight-002.tar.gz`, SHA-256
`278bebe181fc9bc9f6ed5916f4f82aa76ef4b8511414400ef2ce0ab697eaf3bc`.
Es enthält ausschließlich den technischen N128-Vorlauf auf
`cfa2ff54ae773f4c33a42c6f8847b592a6f568b1`, seine fünf Zehnerworker sowie
separate Plots, unveränderte Originalformeln, Punktdaten und Exportkosten.
Alle 165 Originaldateien blieben bei Replay und Plotexport unverändert;
keine wissenschaftliche Serie oder Manjaro-Abnahme. Das Paket wurde damals
nur im lokalen Arbeitsbereich unter `results/` abgelegt; gemeinsame Archivablage und
unabhängige Zweitkopie sind nicht bestätigt. Der zuvor gesperrte technische
Vorlauf 001 bleibt unverändert im Arbeitsbereich erhalten; sein Befund und
seine Abbruchkosten stehen im Fortsetzungsstand, er ist nicht Teil dieses Pakets.

## Archivablage

Die gemeinsamen Ablagehinweise werden einmal hier gepflegt. Die Dateinamen in
den Tabellen bezeichnen die einzelnen Archive innerhalb dieser Ablage.
Verweise auf diesen Abschnitt sind eine Zuordnung zur vorgesehenen Ablage,
keine Bestätigung, dass die jeweilige Datei dort bereits gesichert ist.

| Kopie | Ablagehinweis | Prüfstand |
| --- | --- | --- |
| Gemeinsamer Archivordner | Noch festzulegen; verständliche Bezeichnung genügt | Noch nicht bestätigt |
| Zweite Kopie auf unabhängigem Datenträger oder im bestehenden Backup | Noch zu benennen | Noch nicht bestätigt |

Nach Prüfung beider Kopien gegen den dokumentierten SHA-256 wird der
Sicherungsstand des jeweiligen Eintrags bestätigt. Optionale Downloadlinks
können nach geprüftem Rückdownload ergänzt werden; hierfür besteht keine Pflicht.

## Leseschlüssel und Quellen

- Laufstatus beschreibt Durchführung/Vollständigkeit; ein negativer
  wissenschaftlicher Befund ist kein technischer Abbruch.
- Ausführungscommit stammt aus den bezeichneten Herkunftsnachweisen. „Nur
  vorgegeben“ oder „nicht belegt“ darf nicht als tatsächlich ausgeführt gelesen
  werden. Bei externen Treibern werden beide Codeanteile genannt.
- Originalbewertung meint die im jeweiligen Ausführungsstand gebundenen Regeln.
  Die aufgeführten `ringdown-sr-*`-Bezeichner sind die Originalberichtformate,
  keine nachträglich vereinheitlichte Bewertungsfassung. Methodische Details
  und damalige Pläne stehen im verlinkten Bericht. **R1–R3** bezeichnen die
  getrennten retrospektiven Bewertungen im Abschnitt unten.
- Berichtscommits ergeben sich aus der Git-Historie der verlinkten Datei.
  Ausführungs-, Dokumentations- und Bewertungscommit werden nicht ausgetauscht.
  Ein baumgleicher Merge oder der heutige `main` ist kein Ersatz für die
  aufgezeichnete Commit-ID. Die bei Anlage des Index verlinkten 25 Commits waren am
  06.11.2026 über die GitHub-API erreichbar; das ersetzt keine dauerhafte
  Ref-Sicherung für Stände außerhalb der main-Historie.
- Die vier großen Ausgangsserien sind bereits maschinenlesbar in
  [supplemental_series.json](../data/supplemental_series.json) gebunden. Diese
  Werte wurden samt vier lokalen Originalarchiven erneut abgeglichen. Bei
  älteren Serien werden die Nachweise der vorhandenen Berichte übernommen;
  damit ist kein pauschaler erneuter Originalarchivaudit behauptet. Am
  06.11.2026 gezielt nachgeprüft wurden der
  [Seed-/Treiber-Kreuzvergleich](seed_driver_crosscheck_results_manjaro_001.md),
  die [beiden frühen rauschfreien Serien](early_control_archive_audit_001.md) und
  der [abgebrochene Neustartlauf 001](global_restart_results_manjaro_001.md).

## Entwicklungsversuche und numerische Kontrollserien

Die Lauf-ID verbindet diese Übersicht mit genau der gleichnamigen Zeile in
„Originalarchive“. WSL2 und Manjaro bleiben getrennte Beobachtungen.

| Lauf-ID / Fragestellung | Tatsächlicher Ausführungsstand | Laufstatus | Originalbewertung / Ergänzung | Ergebnisbeleg |
| --- | --- | --- | --- | --- |
| `noiseless-control-001` — Rauschfreie freie Suche bei drei äußeren Budgets | [`bc80b4f07773ffb6d57a927ef3daaee34f9a7817`](https://github.com/craexxn/ringdown-sr/commit/bc80b4f07773ffb6d57a927ef3daaee34f9a7817) | Abgeschlossen; 9 Zellen und 28 Kandidaten lesend bestätigt, kein Kurvenerfolg | `ringdown-sr-noiseless-control-1`; damalige Originalregeln | [Historischer Bericht](noiseless_control_results_manjaro_001.md), [Quellenaudit](early_control_archive_audit_001.md) |
| `representation-manjaro-001` — Zeitkoordinate und Komplexitätshäufigkeitsschalter | [`4057caaffd9c4de5791ded14431c6e289db75b73`](https://github.com/craexxn/ringdown-sr/commit/4057caaffd9c4de5791ded14431c6e289db75b73) | Abgeschlossen; 9 Zellen, kein Kurvenerfolg | `ringdown-sr-representation-control-1` | [Bericht](representation_control_results_manjaro_001.md) |
| `constant-manjaro-001` — Lokales Optimiererbudget bei festem Ringdown-Baum | [`0a70f19e16e173aedf2e071a5f5b09d045ecbf69`](https://github.com/craexxn/ringdown-sr/commit/0a70f19e16e173aedf2e071a5f5b09d045ecbf69) | Abgeschlossen; 48 Backendaufrufe | `ringdown-sr-constant-diagnostic-1` | [Bericht](constant_diagnostic_results_manjaro_001.md) |
| `free-budget-manjaro-001` — Freie Suche mit lokal 20/2 gegenüber 100/2 | [`8bdc8dbc498be6e8527fa2a857293bf74b42f81f`](https://github.com/craexxn/ringdown-sr/commit/8bdc8dbc498be6e8527fa2a857293bf74b42f81f) | Abgeschlossen; 6 Zellen und 50 Kandidaten lesend bestätigt, kein Kurvenerfolg | `ringdown-sr-free-optimizer-budget-1`; damalige Originalregeln | [Historischer Bericht](free_optimizer_budget_results_manjaro_001.md), [Quellenaudit](early_control_archive_audit_001.md) |
| `trajectory-manjaro-001` — Beobachtete Zwischenbäume und Verlustreplay | [`41ccdd27aaa4ade56b509493089241d6695b9757`](https://github.com/craexxn/ringdown-sr/commit/41ccdd27aaa4ade56b509493089241d6695b9757); [Herkunftsfixture](../tests/fixtures/search_trajectory_replay_cases.json) | Abgebrochen: 2 Zellen fertig, Zelle 3 fehlgeschlagen, 4–6 nicht ausgeführt | `ringdown-sr-search-trajectory-1` | [Bericht](representation_implementation_status.md) |
| `trajectory-manjaro-002` — Frische Suchbeobachtung mit getrennter Replayprüfung | [`f3c0cb49ff9213b651ad4cb4ce766958f0b1e2d1`](https://github.com/craexxn/ringdown-sr/commit/f3c0cb49ff9213b651ad4cb4ce766958f0b1e2d1) | Abgeschlossen; 6 Zellen, kein Kurvenerfolg | `ringdown-sr-search-trajectory-2` | [Bericht](search_trajectory_results_manjaro_002.md) |
| `grammar-manjaro-001` — Direkte und entfernte trigonometrische Verschachtelung | [`23a21131e6fafcdc748e47098c018a1158f1629b`](https://github.com/craexxn/ringdown-sr/commit/23a21131e6fafcdc748e47098c018a1158f1629b) | Abgeschlossen; 6 Zellen, beide Bedingungen 0/3 | `ringdown-sr-trigonometric-grammar-1` | [Bericht](trigonometric_grammar_results_manjaro_001.md) |
| `duration-manjaro-001` — Äußeres Suchbudget 200/2.000 bei zwei Grammatiken | [`4a9286bfe1aa49db3eda174a3aa14c69f1160e74`](https://github.com/craexxn/ringdown-sr/commit/4a9286bfe1aa49db3eda174a3aa14c69f1160e74) | Abgebrochen: 2 Zellen fertig, Zelle 3 fehlgeschlagen, 4–20 nicht ausgeführt | `ringdown-sr-search-duration-1` | [Bericht](search_duration_results_manjaro_001.md) |
| `duration-manjaro-002` — Äußeres Suchbudget 200/2.000 bei zwei Grammatiken | [`76a740018b4426bc1651a5fed3bf214659a083cf`](https://github.com/craexxn/ringdown-sr/commit/76a740018b4426bc1651a5fed3bf214659a083cf) | Abgebrochen: 4 Zellen fertig, Zelle 5 fehlgeschlagen, 6–20 nicht ausgeführt | `ringdown-sr-search-duration-2` | [Bericht](search_duration_results_manjaro_002.md) |
| `duration-manjaro-003` — Äußeres Suchbudget 200/2.000 bei zwei Grammatiken | [`e501e9d83315289cb4c59716495e93aa25154ecd`](https://github.com/craexxn/ringdown-sr/commit/e501e9d83315289cb4c59716495e93aa25154ecd) | Abgebrochen: 4 Zellen fertig, Zelle 5 fehlgeschlagen, 6–20 nicht ausgeführt | `ringdown-sr-search-duration-3` | [Bericht](search_duration_results_manjaro_003.md) |
| `duration-manjaro-004` — Äußeres Suchbudget 200/2.000 bei zwei Grammatiken | [`79ff670b825efd8ba0e999edb983aec6f7e804ae`](https://github.com/craexxn/ringdown-sr/commit/79ff670b825efd8ba0e999edb983aec6f7e804ae) | Abgeschlossen; 20 Zellen | `ringdown-sr-search-duration-4`; zusätzlich [R1–R3](#nachträgliche-bewertungen) | [Bericht](search_duration_results_manjaro_004.md) |
| `local-optimizer-manjaro-001` — Lokale Iterations- und Neustartbudgets | [`cf04476057b95c1517e1a303f4b48fbd30545a47`](https://github.com/craexxn/ringdown-sr/commit/cf04476057b95c1517e1a303f4b48fbd30545a47) | Abgeschlossen; 20 Zellen | `ringdown-sr-local-optimizer-1`; zusätzlich [R1–R3](#nachträgliche-bewertungen) | [Bericht](local_optimizer_results_manjaro_001.md) |
| `outer-ladder-manjaro-001` — Äußere Staffel 200/500/2.000/5.000 bei lokal 300/5 | [`5215c5e1c93f220a3f7ea59b1c37580d2f2b5ea4`](https://github.com/craexxn/ringdown-sr/commit/5215c5e1c93f220a3f7ea59b1c37580d2f2b5ea4) | Abgeschlossen; 20 Zellen | `ringdown-sr-outer-search-ladder-1`; zusätzlich [R1–R3](#nachträgliche-bewertungen) | [Bericht](outer_search_ladder_results_manjaro_001.md) |
| `transfer-manjaro-001` — Übertragung des Profils 500/300/5 auf sechs Signale | [`bc4025d13b4954dee779341026d282430521686a`](https://github.com/craexxn/ringdown-sr/commit/bc4025d13b4954dee779341026d282430521686a) | Abgeschlossen; 18 Zellen | `ringdown-sr-transfer-check-1`; zusätzlich [R1–R3](#nachträgliche-bewertungen) | [Bericht](transfer_check_results_manjaro_001.md) |
| `seed-driver-crosscheck-manjaro-001` — Folgt das Ergebnis dem Seed oder historischen Treiber? | Orchestrierung [`8096ddb8bb6fd065eb1079c7902a2016334a6e6b`](https://github.com/craexxn/ringdown-sr/commit/8096ddb8bb6fd065eb1079c7902a2016334a6e6b); historische Worker im Bericht | Abgeschlossen; zwei Zellen, 18 Kandidaten lesend bestätigt | `ringdown-sr-seed-driver-crosscheck-1`; getrennte A–D-Einordnung, kein Import in R1–R3 | [Bericht](seed_driver_crosscheck_results_manjaro_001.md) |
| `global-restarts-manjaro-001` — Globale Neustarts gegenüber längerer Einzelsuche | Orchestrierung [`b547bb3b1753235960cc0654f8cebd747fc1b2f3`](https://github.com/craexxn/ringdown-sr/commit/b547bb3b1753235960cc0654f8cebd747fc1b2f3); historischer Worker `5215c5e` | 19 Zellen fertig, Zelle 20 unterbrochen; Teilkosten und gesperrter Abschluss geprüft | Kein freigegebener Serienvergleich | [Abbruchbericht](global_restart_results_manjaro_001.md) |
| `global-restarts-manjaro-002` — Getrennte vollständige Wiederholung | Orchestrierung [`b547bb3b1753235960cc0654f8cebd747fc1b2f3`](https://github.com/craexxn/ringdown-sr/commit/b547bb3b1753235960cc0654f8cebd747fc1b2f3); historischer Worker `5215c5e` | Abgeschlossen; 20 Zellen, 190 Kandidaten, Original und Verify-Export lesend bestätigt | `ringdown-sr-global-restart-comparison-1`; A: Referenz 1/4, lang 4/4, Pakete 4/4; Familie und Kosten getrennt | [Ergebnisbericht](global_restart_results_manjaro_002.md) |
| `iteration-time-manjaro-001` — 2.000 Iterationen gegenüber 400 Sekunden | [`4df7ecaaaed0a6d235f7db104c6982bdfcabf048`](https://github.com/craexxn/ringdown-sr/commit/4df7ecaaaed0a6d235f7db104c6982bdfcabf048) | Abgeschlossen; 8 frische Zellen, 76 Kandidaten, Aufrufmessung und Verify-Export lesend bestätigt | `ringdown-sr-iteration-time-comparison-1`; I 4/4 A, Z 3/4 A; beide 3/4 A plus Familie | [Ergebnisbericht](iteration_time_results_manjaro_001.md) |
| `restart-confirmation-manjaro-001` — Unabhängige Bestätigung von 4 × 500 gegenüber 1 × 2.000 | [`c3da991f389a4ec55206539ebe02a9648d4474b8`](https://github.com/craexxn/ringdown-sr/commit/c3da991f389a4ec55206539ebe02a9648d4474b8) | Alle 150 wissenschaftlichen Zellen und 1.755 Kandidaten in drei Abschnitten lesend bestätigt; technischer Vorlauf mit 6 Workern separat bestätigt | R: 8/10, 10/10, 4/10 A plus Originalfamilie; I: 4/10, 5/10, 7/10; praktische Grenze verfehlt, keine Ausfälle | [Ergebnisbericht](restart_confirmation_results_manjaro_001.md) |
| `time-coordinate-manjaro-001` — Physische und gedehnte Zeit bei je 1 × 2.000 | [`91d461cf9c08c07b7fdb8ddae5ad4b207135bc67`](https://github.com/craexxn/ringdown-sr/commit/91d461cf9c08c07b7fdb8ddae5ad4b207135bc67) | Alle 16 wissenschaftlichen Zellen und 188 Kandidaten lesend bestätigt; technischer Vorlauf mit 4 Workern separat bestätigt | T/U A: 2/2–2/2, 2/2–1/2, 1/4–3/4; gemeinsame Familienerfolge: 0/2–0/2, 2/2–0/2, 1/4–2/4; gemischt, keine Ausfälle | [Ergebnisbericht](time_coordinate_results_manjaro_001.md) |
| `restart-budget-manjaro-001` — 4 × 1.000 gegen 2 × 2.000 bei lokal 300/5 | [`680af98e4342dc831a6dcc995fe658d4fcbe942f`](https://github.com/craexxn/ringdown-sr/commit/680af98e4342dc831a6dcc995fe658d4fcbe942f) | Alle 48 wissenschaftlichen Suchen abgeschlossen; 538 Kandidaten nachgerechnet, technischer Vorlauf mit 12 Workern und vollständige Verifikation bestätigt | R/L A: 2/2–2/2, 2/2–1/2, 4/4–4/4; gemeinsame Familienerfolge: 2/2–2/2, 2/2–1/2, 2/4–3/4; gemischt, keine Ausfälle | [Ergebnisbericht](restart_budget_results_manjaro_001.md) |
| `restart-budget-confirmation-manjaro-001` — Bestätigung von 4 × 1.000 gegen 2 × 2.000 auf drei neuen Signalen | [`6bc028204ff651ee883eeac4d38bff7c07fb3ded`](https://github.com/craexxn/ringdown-sr/commit/6bc028204ff651ee883eeac4d38bff7c07fb3ded) | Alle 180 wissenschaftlichen Suchen und 60 Paketwahlen vollständig lesend bestätigt; 2.053 Endfrontkandidaten gebunden, technischer Vorlauf mit 12 Workern separat bestätigt | R: 10/10, 10/10, 9/10 A plus Originalfamilie, praktische Grenze erfüllt; L: 9/10, 7/10, 7/10, getrennt verfehlt; keine Ausfälle | [Ergebnisbericht](restart_budget_confirmation_results_manjaro_001.md) |
| `sr-repeatability-wsl2-threads1-001` — Wiederholbarkeit freier Fronten bei Poollimit 1 | Vollständige Ausführungs-/Treiberzuordnung im Bericht nicht ausgewiesen | Vergleichsergebnisse dokumentiert; vollständige Abschlussmetadaten nachtragen | Frontvergleich gemäß Bericht; keine Zusatzbewertung | [Bericht](symbolic_core_results.md) |
| `sr-core-control-wsl2-001` — Feste numerische Kontrollen mit/ohne Haswell | [`6ed493d2e8fb3a845dd921bd99a620feb8b8850a`](https://github.com/craexxn/ringdown-sr/commit/6ed493d2e8fb3a845dd921bd99a620feb8b8850a); externer Treiber [`ac41251c180a9302aace512d8a100186a2636fe9`](https://github.com/craexxn/ringdown-sr/commit/ac41251c180a9302aace512d8a100186a2636fe9) | Abgeschlossen laut geprüftem Archivvergleich | Numerischer Vergleich gemäß [Befund](fixed_numerics_probe.md#übermittelter-haswell-vergleich-vom-26102026); keine Zusatzbewertung | [Bericht](fixed_numerics_probe.md) |
| `sr-free-haswell-wsl2-001` — Freie SR-Suche mit bestätigtem Haswell-Kern | [`6ed493d2e8fb3a845dd921bd99a620feb8b8850a`](https://github.com/craexxn/ringdown-sr/commit/6ed493d2e8fb3a845dd921bd99a620feb8b8850a); externer Treiber [`6b3d156a9daecabc4f42d5b940b065a8dda5bc19`](https://github.com/craexxn/ringdown-sr/commit/6b3d156a9daecabc4f42d5b940b065a8dda5bc19) | Abgeschlossen; zwei freie Wiederholungen je Gerät | Geordneter Front-/Bitvergleich gemäß Bericht; keine Zusatzbewertung | [Bericht](symbolic_core_results.md) |
| `sr-repeatability-manjaro-threads1-001` — Wiederholbarkeit freier Fronten bei Poollimit 1 | Vollständige Ausführungs-/Treiberzuordnung im Bericht nicht ausgewiesen | Vergleichsergebnisse dokumentiert; vollständige Abschlussmetadaten nachtragen | Frontvergleich gemäß Bericht; keine Zusatzbewertung | [Bericht](symbolic_core_results.md) |
| `sr-core-control-manjaro-001` — Feste numerische Kontrollen mit/ohne Haswell | [`6ed493d2e8fb3a845dd921bd99a620feb8b8850a`](https://github.com/craexxn/ringdown-sr/commit/6ed493d2e8fb3a845dd921bd99a620feb8b8850a); externer Treiber [`ac41251c180a9302aace512d8a100186a2636fe9`](https://github.com/craexxn/ringdown-sr/commit/ac41251c180a9302aace512d8a100186a2636fe9) | Abgeschlossen laut geprüftem Archivvergleich | Numerischer Vergleich gemäß [Befund](fixed_numerics_probe.md#übermittelter-haswell-vergleich-vom-26102026); keine Zusatzbewertung | [Bericht](fixed_numerics_probe.md) |
| `sr-free-haswell-manjaro-001` — Freie SR-Suche mit bestätigtem Haswell-Kern | [`6ed493d2e8fb3a845dd921bd99a620feb8b8850a`](https://github.com/craexxn/ringdown-sr/commit/6ed493d2e8fb3a845dd921bd99a620feb8b8850a); externer Treiber [`6b3d156a9daecabc4f42d5b940b065a8dda5bc19`](https://github.com/craexxn/ringdown-sr/commit/6b3d156a9daecabc4f42d5b940b065a8dda5bc19) | Abgeschlossen; zwei freie Wiederholungen je Gerät | Geordneter Front-/Bitvergleich gemäß Bericht; keine Zusatzbewertung | [Bericht](symbolic_core_results.md) |

Beim Kreuzvergleich sind ID, Dateiname und Orchestrierungsstand nun aus dem
Originalarchiv bestätigt. Bei `trajectory-manjaro-001` stammt der Ausführungscommit
zusätzlich aus der archivgebundenen Herkunftsfixture; der spätere Format-2-Commit
wird nicht rückwirkend zugeordnet.

## Originalarchive

Ablagehinweis und Sicherungsstand werden hier gepflegt. Bei einer optionalen
Onlinekopie kann ein geprüfter Downloadlink hinzukommen. Die Hashes bezeichnen
die jeweiligen komprimierten Dateien, nicht GitHubs Quellcodearchive oder
ein inneres Manifest. Sieben TAR-Archive und zwei nachgereichte
ZIP-Pakete wurden am 06.11.2026 selbst gehasht. Die ZIP-Hashes bezeichnen die
jetzt empfangenen Pakete, ohne eine frühere Verpackung zu behaupten; Herkunft
der übrigen Hashes steht je Zeile.

| Lauf-ID | Originalarchiv | SHA-256 / Belegstatus | Ablagehinweis / optionaler Download | Sicherungsstand |
| --- | --- | --- | --- | --- |
| `noiseless-control-001` | `noiseless-control-001.zip` | `03a759608c41913d3e18715dd344ef9e26860b75ebc3fae50191343dae92300b`; empfangenes Paket, Inhalt und Herkunft am 06.11.2026 selbst geprüft; früherer Verpackungshash nicht belegt | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `representation-manjaro-001` | `representation-manjaro-001.tar.gz` | `a5b0cdae4262a7f759c72fbe1e7e9c142d817fbffa088107953250da861050db`; Bericht: Originalarchiv geprüft | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `constant-manjaro-001` | `constant-manjaro-001.tar.gz` | `346459d953468c81975670577b92aa155a1eaec884cebd462fe61e1ab23d492b`; Bericht: Originalarchiv geprüft | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `free-budget-manjaro-001` | `free-budget-manjaro-001.tar.gz` | `77fb34ff6ee139c1f2e0fbbb6acd81d7c1623cd6e8090056f641961e887ad33f`; Originalhash, vollständige Manifeste, Herkunft und Fronten am 06.11.2026 selbst geprüft | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `trajectory-manjaro-001` | `trajectory-manjaro-001-incomplete.tar.gz` | `08676ddc21c1820110ae425a68de3c5b954c8bef2022b816ca274c307041c873`; Bericht: Originalarchiv geprüft | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `trajectory-manjaro-002` | `trajectory-manjaro-002.tar.gz` | `99999285f6d7a8c50c54280cc36b526e704af01b07a1ccf95f2227e5e8597f55`; Bericht: Originalarchiv geprüft | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `grammar-manjaro-001` | `grammar-manjaro-001.tar.gz` | `8d7fc8b09ed9c5091acef5237f5512ddb9fb014598e72ee3d9d4e435f33e3915`; Bericht: Originalarchiv geprüft | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `duration-manjaro-001` | `duration-manjaro-001.tar.gz` | `d73e990cf0c8092f841bc402aa247eca0311c963421249b5e60ae2e73c55074a`; Bericht: Originalarchiv geprüft | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `duration-manjaro-002` | `duration-manjaro-002.tar.gz` | `147d21ec13844f1500b41fa226c4f8d79a8da7558c65faea8f7a478540b70e14`; Bericht: Originalarchiv geprüft | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `duration-manjaro-003` | `duration-manjaro-003.tar.gz` | `c39fb68ba6d98729ae64df83dd50feb332117d2204e2b49e49044cd1ebed5147`; Bericht: Originalarchiv geprüft | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `duration-manjaro-004` | `duration-manjaro-004.tar.gz` | `c2d9e330770746030bab9467b682a6b595cac25aa132dbb4decd1c4b03472289`; Dateibytes und aufgezeichnete Herkunft am 06.11.2026 erneut gegen Quellenkatalog geprüft | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `local-optimizer-manjaro-001` | `local-optimizer-manjaro-001.tar.gz` | `1ab8c0aa91436c4b169c6c6efa8053e04c47ef57d07915f36ac476483276866d`; Dateibytes und aufgezeichnete Herkunft am 06.11.2026 erneut gegen Quellenkatalog geprüft | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `outer-ladder-manjaro-001` | `outer-ladder-manjaro-001.tar.gz` | `ac7e841b79042e216d6aacae2961ffb8395f298bbcc7ecc11f1092c90b3deb40`; Dateibytes und aufgezeichnete Herkunft am 06.11.2026 erneut gegen Quellenkatalog geprüft | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `transfer-manjaro-001` | `transfer-manjaro-001.tar.gz` | `e363fe1be629973a460fc6e2188bf680c21b2c5519d331bc7e257968dcaaa139`; Dateibytes und aufgezeichnete Herkunft am 06.11.2026 erneut gegen Quellenkatalog geprüft | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `seed-driver-crosscheck-manjaro-001` | `seed-driver-crosscheck-manjaro-001.tar.gz` | `c38f857ccee231ae647bbbcf5186cce275b494c6c54a1092773e7d7ccce11926`; Dateibytes, Manifeste, Herkunft und beide Kreuzzellen am 06.11.2026 selbst geprüft | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `global-restarts-manjaro-001` | `global-restarts-manjaro-001.zip` | `73f27a15af2c2102ab5e56d49ad13ece9bb13bbff700a6d6f26a808958a8ca14`; empfangenes Abbruchpaket, Bindungen, Einzelbelege und Sperre am 06.11.2026 selbst geprüft | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `global-restarts-manjaro-002` | `global-restarts-manjaro-002.tar.gz` | `115147b81234ab3abafcfe3de7f20ad2a7a31097eff8b455ec24d098fbc357d5`; separat übermittelte SHA-256 und alle Original-/Verify-Bindungen am 06.11.2026 selbst geprüft | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `iteration-time-manjaro-001` | `iteration-time-manjaro-001.tar.gz` | `b53f63ad9df07a1067d6909adf436ee9631b45b680ff274d5e7acafc4c9e81d9`; separat übermittelte SHA-256, Original-/Aufruf-/Verify-Bindungen am 06.11.2026 selbst geprüft | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `restart-confirmation-manjaro-001` einschließlich technischem Vorlauf | `restart-confirmation-manjaro-001.tar.gz` | `cc5eec6e2fd0a0407f2371c7d6b7591e84e9c2e2cc850b509ed201ba59003468`; am 12.11.2026 aus drei Teilen bytegenau zusammengesetzt, Hash, Original-/Aufruf-/Verify-Bindungen selbst geprüft | [Gemeinsame Ablage](#archivablage); Arbeitskopie vorhanden | Nicht bestätigt |
| `time-coordinate-manjaro-001` einschließlich technischem Vorlauf | `time-coordinate-manjaro-001.tar.gz` | `0d4a662010ad90ae3119a20154b7a39e839b1fbe61cb0adffdbedf51ee6ab4b9`; 9.658.389 Bytes, 1.212 Originaldateien, Herkunft und vollständige wissenschaftliche/technische Verifikation am 12.11.2026 selbst bestätigt | [Gemeinsame Ablage](#archivablage); geprüfte Arbeitskopie vorhanden | Nicht bestätigt |
| `restart-budget-manjaro-001` einschließlich technischem Vorlauf | `restart-budget-manjaro-001.tar.gz` | `fbddd9b45061c3668c089217c7194ca01942655de5608bdc2df649f1c87614e6`; 27.824.763 Bytes, 3.482 Originaldateien; SHA-256, Herkunft und vollständige Verifikation am 13.11.2026 selbst bestätigt | [Gemeinsame Ablage](#archivablage); geprüfte Arbeitskopie vorhanden | Nicht bestätigt |
| `restart-budget-confirmation-manjaro-001` einschließlich technischem Vorlauf | `restart-budget-confirmation-manjaro-001.tar.gz` | `4217baf42ceece7c451f01d388c0f1b9d76bfb58a2e205d0ac6d67aea2a574b2`; am 14.11.2026 aus vier Teilen bytegenau zusammengesetzt; 98.344.207 Bytes, 11.006 Originaldateien | [Gemeinsame Ablage](#archivablage); geprüfte Arbeitskopie vorhanden | Nicht bestätigt |
| `sr-repeatability-wsl2-threads1-001` | `sr-repeatability-wsl2-threads1-001.tar.gz` | `7f63a075c2a95226d320fa6a6a204481c6038fd3ca6c837f9bcbb7f371bf63d7`; Archivhash aus [gemeinsamem Primärnachweis](symbolic_core_results.md#separat-gesicherte-primärnachweise) | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `sr-core-control-wsl2-001` | `sr-core-control-wsl2-001.tar.gz` | `5826725c95499b498f9bc6c0a9935c4cbf7d97f2f63d14b81aad05c85813d114`; Archivhash aus [gemeinsamem Primärnachweis](symbolic_core_results.md#separat-gesicherte-primärnachweise) | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `sr-free-haswell-wsl2-001` | `sr-free-haswell-wsl2-001.tar.gz` | `1442cbea82b6b80c6de9533ceb5bc2a620e1fb3500ee1524529c36c1f5c98ee3`; Archivhash aus [gemeinsamem Primärnachweis](symbolic_core_results.md#separat-gesicherte-primärnachweise) | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `sr-repeatability-manjaro-threads1-001` | `sr-repeatability-manjaro-threads1-001.tar.gz` | `48ea1cd0efb6599378303ea1d77c42b3193e9361ef5799e2697b8c3fa841341b`; Archivhash aus [gemeinsamem Primärnachweis](symbolic_core_results.md#separat-gesicherte-primärnachweise) | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `sr-core-control-manjaro-001` | `sr-core-control-manjaro-001.tar.gz` | `bd2dff7fda69a4124ca8736eb101c32809e9a770cdfd7b02b2e514a745ba8b4d`; Archivhash aus [gemeinsamem Primärnachweis](symbolic_core_results.md#separat-gesicherte-primärnachweise) | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `sr-free-haswell-manjaro-001` | `sr-free-haswell-manjaro-001.tar.gz` | `37d8b1b4d1cc12c9dd7e487d1763a212283a9a3f92c62cdef70ff6be7bdfa94e`; Archivhash aus [gemeinsamem Primärnachweis](symbolic_core_results.md#separat-gesicherte-primärnachweise) | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |

Bei fehlenden Dateien zuerst die ursprünglichen Geräteablagen prüfen. Neu packen
oder einen Lauf wiederholen ersetzt kein verschwundenes Originalarchiv. Ein neu
erzeugtes Paket braucht einen unterscheidbaren Namen und einen eigenen Hash.

## Frühere Portabilitätsläufe mit offenen Archivangaben

Diese technischen Vorläufer sind im [Portabilitätsbericht](portability.md)
dokumentiert; sie sind keine zusätzliche wissenschaftliche Leistungsstudie.
Für **jeden** folgenden Eintrag fehlen ein belegter `.tar.gz`-Archivname,
Archiv-SHA-256 und ein bestätigter dauerhafter Ablagehinweis; auch die zweite
Kopie ist unbestätigt. Die [gemeinsame Ablage](#archivablage) gilt als vorgesehenes
Ziel. Ein Onlineupload ist optional.
Die Präfixe `manjaro:` und `wsl2:` sind nur Indexqualifizierungen der ursprünglichen
Ordnernamen. Es werden keine neuen Lauf-IDs im Originaldatenbestand erzeugt.

| Qualifizierte Lauf-ID | Fragestellung / Bewertungsfassung | Ausführungscommit laut übermitteltem Nachweis | Laufstatus | Ergebnisbericht |
| --- | --- | --- | --- | --- |
| `manjaro:portability-manjaro-001` | Weißrausch-Referenzfit / Schema 1 | [`3833a126102ce943c5c1ee82a4e5d5f935a06463`](https://github.com/craexxn/ringdown-sr/commit/3833a126102ce943c5c1ee82a4e5d5f935a06463) | Abgeschlossen laut übermittelten Nachweisen | [Portabilitätsbericht](portability.md) |
| `manjaro:ar1-known-manjaro-001` | AR(1)-Referenzfit gewichtet / Schema 1 | Nicht belegt; eigene Git-Metadaten nicht übermittelt | Abgeschlossen laut übermittelten Nachweisen | [Portabilitätsbericht](portability.md) |
| `manjaro:ar1-ordinary-manjaro-001` | AR(1)-Referenzfit gewöhnlich / Schema 1 | Nicht belegt; eigene Git-Metadaten nicht übermittelt | Abgeschlossen laut übermittelten Nachweisen | [Portabilitätsbericht](portability.md) |
| `manjaro:estimated-white-portability-001` | Geschätzte Kovarianz / Schema 2 | [`1fcf9fce5b999c2344b038c0a171b60ffaf7ae73`](https://github.com/craexxn/ringdown-sr/commit/1fcf9fce5b999c2344b038c0a171b60ffaf7ae73) | Abgeschlossen laut übermittelten Nachweisen | [Portabilitätsbericht](portability.md) |
| `manjaro:estimated-ar1-portability-001` | Geschätzte Kovarianz / Schema 2 | [`1fcf9fce5b999c2344b038c0a171b60ffaf7ae73`](https://github.com/craexxn/ringdown-sr/commit/1fcf9fce5b999c2344b038c0a171b60ffaf7ae73) | Abgeschlossen laut übermittelten Nachweisen | [Portabilitätsbericht](portability.md) |
| `manjaro:sr-portability-001` | Weiß/AR(1), je drei SR-Arme / Schema 3; keine R1–R3-Bindung | [`6ed493d2e8fb3a845dd921bd99a620feb8b8850a`](https://github.com/craexxn/ringdown-sr/commit/6ed493d2e8fb3a845dd921bd99a620feb8b8850a) | Abgeschlossen laut übermittelten Nachweisen | [Portabilitätsbericht](portability.md) |
| `wsl2:portability-manjaro-001` | Weißrausch-Referenzfit / Schema 1 | [`fbe9a605dc5d89a9beb1b46f19fece178be4a25f`](https://github.com/craexxn/ringdown-sr/commit/fbe9a605dc5d89a9beb1b46f19fece178be4a25f); `dirty: true`, Gründe im Bericht | Abgeschlossen laut übermittelten Nachweisen | [Portabilitätsbericht](portability.md) |
| `wsl2:ar1-known-wsl2-002` | AR(1)-Referenzfit gewichtet / Schema 1 | Nicht belegt; eigene Git-Metadaten nicht übermittelt | Abgeschlossen laut übermittelten Nachweisen | [Portabilitätsbericht](portability.md) |
| `wsl2:ar1-ordinary-wsl2-002` | AR(1)-Referenzfit gewöhnlich / Schema 1 | Nicht belegt; eigene Git-Metadaten nicht übermittelt | Abgeschlossen laut übermittelten Nachweisen | [Portabilitätsbericht](portability.md) |
| `wsl2:estimated-white-wsl2-001` | Geschätzte Kovarianz / Schema 2 | [`1fcf9fce5b999c2344b038c0a171b60ffaf7ae73`](https://github.com/craexxn/ringdown-sr/commit/1fcf9fce5b999c2344b038c0a171b60ffaf7ae73) | Abgeschlossen laut übermittelten Nachweisen | [Portabilitätsbericht](portability.md) |
| `wsl2:estimated-ar1-wsl2-001` | Geschätzte Kovarianz / Schema 2 | [`1fcf9fce5b999c2344b038c0a171b60ffaf7ae73`](https://github.com/craexxn/ringdown-sr/commit/1fcf9fce5b999c2344b038c0a171b60ffaf7ae73) | Abgeschlossen laut übermittelten Nachweisen | [Portabilitätsbericht](portability.md) |
| `wsl2:sr-portability-001` | Weiß/AR(1), je drei SR-Arme / Schema 3; keine R1–R3-Bindung | [`6ed493d2e8fb3a845dd921bd99a620feb8b8850a`](https://github.com/craexxn/ringdown-sr/commit/6ed493d2e8fb3a845dd921bd99a620feb8b8850a) | Abgeschlossen laut übermittelten Nachweisen | [Portabilitätsbericht](portability.md) |

Reine Installationsbeispiele, generische Befehlsbeispiele und CI-Fixtures werden
nicht allein wegen eines vorgeschlagenen Ausgabeordners als tatsächlich
wissenschaftlich ausgeführte Versuche eingetragen. Weitere belegte Läufe können
mit denselben wenigen Indexfeldern ergänzt werden.

## Nachträgliche Bewertungen

R1–R3 betreffen dieselben vier Originalserien `duration-manjaro-004`,
`local-optimizer-manjaro-001`, `outer-ladder-manjaro-001` und
`transfer-manjaro-001`: 78 Originalauswahlen in 18 ursprünglichen Gruppen.
Dies sind **keine neuen SR-Versuche**. Ihre Bewertungscommits ersetzen keine
Ausführungscommits in der oberen Tabelle. Die jeweilige Berichtshistorie
belegt spätere Dokumentationsänderungen.

| Kennung / Bewertungs-ID | Bewertungsfassung | Tatsächlicher Bewertungscommit | Status / Ausgangsdaten | Ergebnisbericht |
| --- | --- | --- | --- | --- |
| Vorstufe R1a: `supplemental-assessment-transfer-001` | `ringdown-sr-supplemental-assessment-1` | [`fee9418071834b1ea42692cb436ecdd8fb6d4fd3`](https://github.com/craexxn/ringdown-sr/commit/fee9418071834b1ea42692cb436ecdd8fb6d4fd3) | Export completed; 18 Transferauswahlen; 60 fehlende Fälle, Korpus incomplete | [Bericht](representation_implementation_status.md) |
| Vorstufe R1b: `supplemental-assessment-transfer-002` | `ringdown-sr-supplemental-assessment-1` | [`a7d615fda122ab59124987729527303090225a13`](https://github.com/craexxn/ringdown-sr/commit/a7d615fda122ab59124987729527303090225a13) | Export completed; 18 Transferauswahlen; 60 fehlende Fälle, Korpus incomplete | [Bericht](representation_implementation_status.md) |
| R1: `supplemental-assessment-all-001` | `ringdown-sr-supplemental-assessment-1` | [`efb2accd4a31ebf4206b40acaf261a3bf04b31ad`](https://github.com/craexxn/ringdown-sr/commit/efb2accd4a31ebf4206b40acaf261a3bf04b31ad) | Export completed; 78 Auswahlen, Korpus complete | [Bericht](supplemental_assessment_results_001.md) |
| R2: `supplemental-structure-all-001` | `ringdown-sr-supplemental-assessment-2` | [`3aceb638f9a648caab4019008cb5beeba336f1a2`](https://github.com/craexxn/ringdown-sr/commit/3aceb638f9a648caab4019008cb5beeba336f1a2) | Export completed; 78 Auswahlen, Korpus complete | [Bericht](supplemental_structure_results_001.md) |
| R3: `supplemental-remainder-all-001` | `ringdown-sr-supplemental-assessment-3` | [`97e02afca0591ba731fdb95f76eea4d8223cea99`](https://github.com/craexxn/ringdown-sr/commit/97e02afca0591ba731fdb95f76eea4d8223cea99) | Export completed; 78 Auswahlen, Korpus complete | [Bericht](supplemental_remainder_results_001.md) |

Die beiden Vorstufen bleiben trotz später vollständigem Korpus als getrennte
Artefakte erhalten. Ihre Angaben stammen aus den vorhandenen archivierten
Bewertungsberichten; technische Veröffentlichung `completed` bedeutete dort
nicht vollständige wissenschaftliche Datenabdeckung.

| Bewertungs-ID | Eigenständiges Bewertungsarchiv | Archiv-SHA-256 | Ablagehinweis / optionaler Download | Sicherungsstand |
| --- | --- | --- | --- | --- |
| `supplemental-assessment-transfer-001` | `supplemental-assessment-transfer-001.tar.gz` | `20a65f0cbbeb060b8c39570b4c9314781aaa554b8eea66cd63cd4d7133f73167` | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `supplemental-assessment-transfer-002` | `supplemental-assessment-transfer-002.tar.gz` | `ab14c720058f2af17a3266bd737e0f7c7a4b56180c7fa4fa8c150d6bf178e1d6` | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `supplemental-assessment-all-001` | `supplemental-assessment-all-001.tar.gz` | `3533d3ef163bdc18fa38f78687f87dfc1e485ecf0156a83ec2893c4656fe7466` | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `supplemental-structure-all-001` | `supplemental-structure-all-001.tar.gz` | `cc52de459a4c250b4e70f9290898f9c0b9011e1182dccfc16dd47f8a40c19356` | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |
| `supplemental-remainder-all-001` | `supplemental-remainder-all-001-review.tar.gz` | `a47e88b11934c5cc3df0b433a0e0d1fffe6be5fb175b1f92def277075fa87155` | [Gemeinsame Ablage](#archivablage) | Nicht bestätigt |

Diese fünf Paket-Hashes und die enthaltenen Ausgabemanifeste wurden am
06.11.2026 lesend geprüft; damit wird keine neue wissenschaftliche Bewertung
behauptet. Das R3-Paket ist ein Reviewpaket mit der vollständigen Bewertung und
weiteren Nachweisen, kein Ersatz für die vier Originalarchive. Zusätzliche
historische Audithilfen wie `constant-audit-001.tar.gz` sind im
[Arbeitsdokument](representation_implementation_status.md) erwähnt; ihr Hash
und ihre aktuelle Verfügbarkeit sind hier nicht belegt. Sie ersetzen ebenfalls
kein Originalarchiv.

## Zusatzdiagnosen und offene Sicherung

### Zusätzliche begrenzte Endfrontdiagnose

Am 06.11.2026 wurden die vier Originalarchive erneut bereitgestellt und anhand
ihrer unveränderten Katalog-SHA-256, Manifeste und Quellenbindungen geprüft.
Die [Endfrontdiagnose](endfront_diagnostic_001.md) bewertet getrennt 738 Kandidaten
aus 78 Fronten, ohne Originalauswahlen zu ersetzen. Softwarestand
`4e42ff74eda62a58202aa706fc42a840eea1226c`; das separate Diagnoseprogramm und
sein Hash sind im Paket enthalten. Keine neue Suche und kein neuer Fit.

| Diagnose-ID | Archiv | SHA-256 | Ablage / Sicherungsstand |
| --- | --- | --- | --- |
| `endfront-diagnostic-003` | `endfront-diagnostic-003-review.tar.gz` | `808da23defbbb2bfe7a58e6fe15783a96725d67f306e00e89fa8e8869bb8902a` | Lokale Arbeitskopie mit Originalen und Diagnose; dauerhafte Ablage und unabhängige zweite Kopie nicht bestätigt |

Die beiden vorherigen unvollständigen technischen Auditversuche blieben
gesperrt; sie sind keine zusätzliche Bewertung. Die erfolgreiche Diagnose
und das Reviewpaket sind getrennt von allen Originalen aufbewahrt.

### Quellenaudit der drei nachgereichten Pakete

Am 06.11.2026 wurden die [beiden frühen Serien](early_control_archive_audit_001.md)
und der [Neustart-Abbruch 001](global_restart_results_manjaro_001.md) lesend
geprüft. Das gesonderte Paket `received-evidence-audit-001.tar.gz`, SHA-256
`f8951618a08a1f9c5cc666981678b1e9f50dc3efd7586cb40e4d6c30806aacb6`, enthält
die drei unveränderten empfangenen Dateien, Auditskripte, Dateimanifeste,
Prüfergebnisse und regenerierte frühe Berichte. Sein eigenes Manifest und der
Rücklesevergleich bestehen. Es liegt nur als lokale Arbeitskopie vor; dauerhafte
Ablage und zweite Kopie bleiben offen. Es ersetzt weder die Originale noch eine
positive Abschlussfreigabe für den abgebrochenen Neustartvergleich.

### Lesende Verifikation von Neustartlauf 002

Der [Ergebnisbericht](global_restart_results_manjaro_002.md) bindet das vollständige
Original und seinen mitgelieferten Verify-Export. Getrennter Audit:
`global-restarts-manjaro-002-audit.tar.gz`, SHA-256
`e88404e068dcdba03798f4cc6fc1562a4a37e7c25847691004f7f0dbc14a5c3d`.
Enthalten sind das unveränderte Originalarchiv, Quellen-/Dateiabgleich,
Auditskripte, die dokumentierte reine Python-Startanpassung, der gesperrte erste
CLI-Versuch, erfolgreiche eigene Verifikation und technische Kontroll-Eignung.
Alle drei Verify-Dateien sind bytegleich zum mitgelieferten Export; Auditmanifest
und Rücklesevergleich bestanden. Der Audit ersetzt keine unabhängige
wissenschaftliche Bestätigung. Original und Audit liegen hier als Arbeitskopien;
gemeinsame Archivablage und unabhängig geprüfte zweite Kopien bleiben offen.

### Lesende Verifikation von Zeitbudgetlauf 001

Der [Ergebnisbericht](iteration_time_results_manjaro_001.md) bindet das vollständige
Original mit Aufrufmessung und mitgeliefertem Verify-Export. Getrennter Audit:
`iteration-time-manjaro-001-audit.tar.gz`, SHA-256
`f7196e562e316fbea3222d06d65f53ccf419865c5e52c9e1bb34abf2b4188f55`.
Originalarchiv, Dateimanifest, Quellenabgleich, Auditskripte, dokumentierte
Python-Startanpassung und erfolgreiche eigene Verifikation enthalten. Alle drei
Verify-Dateien sind bytegleich zum mitgelieferten Export. Eigenes Auditmanifest
und Rücklesevergleich bestanden. Keine neue Suche, kein Fit, kein nativer Replay;
keine unabhängige wissenschaftliche Bestätigung. Original und Audit sind hier
Arbeitskopien, gemeinsame Ablage und unabhängig geprüfte Zweitkopien offen.

### Lesende Verifikation der Neustartbestätigung 001

Prüfung vom 12.11.2026 am exakten sauberen Ausführungscommit `c3da991`:
Originalarchiv aus drei Teilen rekonstruiert, 81.098.904 Bytes und SHA-256
`cc5eec6e2fd0a0407f2371c7d6b7591e84e9c2e2cc850b509ed201ba59003468`
bestätigt. Alle 8.954 Originaldateien vor und nach dem Audit unverändert.
Unveränderter CLI-Gesamtverifikator bestätigt 150 wissenschaftliche Zellen und
1.755 Kandidaten; drei Verify-Dateien bytegleich. Technischer Manjaro-Vorlauf mit
sechs kleinen Workern ebenfalls bestätigt, neun technische Verify-Dateien bytegleich.
Keine neue Suche, kein Fit, keine neue native Formelauswertung.

Getrenntes Audit: `restart-confirmation-audit-001.tar.gz`, 23.338.599 Bytes,
SHA-256 `565ad634c734b2e67929382c067beec84152e211776a2908c9241c5e3511980c`.
29 Dateien: Empfangsmanifest, unabhängige Zusammenfassung, Prüfskripte, eigene
Verify-Exporte, Logs und Auditmanifest. Paket-Rücklesen gegen das eigene Manifest
bestanden. Der fehlgeschlagene erste technische Leseversuch wegen eines lokalen
Julia-Pfadtypos bleibt getrennt vom erfolgreichen zweiten Audit erhalten.
Paketwahl/Kostenaddition und beide Erfolgszahlen direkt nachgerechnet, zwölf
Clopper–Pearson-Intervalle unabhängig über Binomialsummen bestätigt. Das Original
bleibt separat erhalten und wird durch dieses Auditpaket nicht ersetzt.

[Ergebnisbericht](restart_confirmation_results_manjaro_001.md): gemeinsame
Übergangsgrenze verfehlt, keine technische Unvollständigkeit. Die ergänzende
[Kombinationsdiagnose vom 12.11.2026](restart_confirmation_results_manjaro_001.md#nachträgliche-kombination-beider-arme)
zählt aus denselben Originalausgaben 9/10, 10/10 und 7/10 gemeinsame Erfolge;
keine neue Serie und keine geprüfte kombinierte Auswahlmethode. Original und Audit
sind Arbeitskopien; gemeinsame Ablage und unabhängig SHA-256-geprüfte Zweitkopien
beider Pakete bleiben gemäß [Archivregel](results_archiving.md) offen.

### Lesende Verifikation des Zeitkoordinatenvergleichs 001

Prüfung vom 12.11.2026 am exakten sauberen Ausführungscommit `91d461c`,
main nach der vollständig CI-geprüften Übernahme von PR83. Originalarchiv
`time-coordinate-manjaro-001.tar.gz`: 9.658.389 Bytes, SHA-256
`0d4a662010ad90ae3119a20154b7a39e839b1fbe61cb0adffdbedf51ee6ab4b9`.
1.212 Originaldateien, 72.035.452 entpackte Bytes; Original und alle Dateien
vor/nach Audit unverändert. Drei wissenschaftliche Abschnitte anchor/low/high
mit Aufrufmessungen, gemeinsame Verifikation und technischer Manjaro-Vorlauf
mit beiden Fixtures, Aufrufmessungen und Einzel-/Gesamtprüfungen enthalten.

Unveränderter Gesamtverifikator bestätigt 16 wissenschaftliche Zellen;
188 Frontkandidaten zusätzlich lesend nachgerechnet. Die drei wissenschaftlichen
Exportdateien sind bytegleich. Vier technische Vorlaufworker samt beiden
Einzelprüfungen und Gesamtprüfung bestätigt; neun technische Exportdateien
bytegleich. 100 gebundene Quellen einschließlich aller 50 Python-Paketquellen
zusätzlich gegen Git geprüft; keine neuen Suchen/Fits oder Archivprogramme.
Originalauswahl, Paarungen und Pflichtkosten unabhängig aus Workerdateien
nachgezählt; gesonderter Baum-Replay und Fehlernormen bestätigen die Klassen.

[Ergebnisbericht](time_coordinate_results_manjaro_001.md): gemischte
Entwicklungseinordnung, sechs ausgewählte U-Beweise an der physischen
Kompositionsgrenze. Gesamtaufrufe rund 2 h 26 min ohne Abschnittspausen;
Ausfälle null. Vorbereitung des nächsten separat eingefrorenen Budgetvergleichs
mit gemeinsamer ursprünglicher Koordinate T; keine automatische Ausführung.

Getrenntes Auditpaket: `time-coordinate-audit-001.tar.gz`, **2.753.620 Bytes**,
SHA-256 `9a624763548da7331c947e5e2f6b80eff781af59d6fa6206acc9576e45e533e0`.
36 Dateien: Empfangsmanifest, Prüfskripte, unabhängige Zähl-/Front-/Modellnachweise,
eigene zwölf Verify-Exporte, Logs, Abschlussnachweis und Auditmanifest.
Paket-Rücklesen gegen das Manifest bestanden. Der erste lokale Leseversuch wegen
schreibgeschütztem Julia-Cache bleibt als gesperrter Audit erhalten; der zweite
bestand mit unverändertem Verifikator. Das Originalarchiv bleibt separat erhalten.

Original und Audit liegen als geprüfte Arbeitskopien vor. Gemeinsame dauerhafte
Ablage, unabhängige Zweitkopien und SHA-256-Prüfung beider Speicherziele bleiben
ausdrücklich offen. Keine verpflichtende GitHub-Upload-Aufgabe.

### Lesende Verifikation des Neustartpaketvergleichs 001

Original am 13.11.2026 empfangen; tatsächliche wissenschaftliche Ausführung
am 12.11.2026 auf sauberem main `680af98` nach PR85. Archiv
`restart-budget-manjaro-001.tar.gz`: **27.824.763 Bytes**, bestätigte SHA-256
`fbddd9b45061c3668c089217c7194ca01942655de5608bdc2df649f1c87614e6`.
3.482 reguläre Originaldateien, 235.902.915 entpackte Bytes; drei Abschnitte
anchor/low/high mit benachbarten Aufrufmessungen und gemeinsamer Verifikation,
technischer Manjaro-Vorlauf mit zwölf Workern, zwei Fixtures und eigenen
Aufrufmessungen sowie Einzel-/Gesamtprüfungen vollständig enthalten.

Alle fünf Vorbereitungen binden 102 Quellen einschließlich aller 52 Python-
Paketdateien an Git und den sauberen Ausführungsstand. Vollständige offizielle
wissenschaftliche und technische Verifikation bestanden: drei wissenschaftliche
und neun technische Exportdateien bytegleich. Beide technischen Einzelprüfungen
über CLI, Gesamtprüfung über die unveränderte öffentliche Verify-Funktion;
die wissenschaftliche Serien-CLI verlangt genau drei Abschnitte. Unabhängige
Nachzählung bestätigt 48 native Originalauswahlen, 16 Paketwahlen, Seeds,
Iterationstopps und sämtliche Pflichtkosten. Alle 538 Frontkandidaten zusätzlich
mit unveränderten Bewertungsverträgen nachgerechnet; eigener Baum-Replay und
Fehlernormen bestätigen die Kurvenklassen. Keine neuen Fits oder Suchen.

[Ergebnisbericht](restart_budget_results_manjaro_001.md): gemischte
Entwicklungseinordnung trotz vier A-Kurven beider Verfahren auf variant_high.
Zwei hohe Originalausgaben besitzen entfernbare Definitionslücken mit gültiger
Fortsetzung, eine einen winzigen zusätzlichen Modus mit offenem Familiennachweis.
Vollständige wissenschaftliche Abschnittsaufrufe zusammen 17.612,447 s,
4 h 53 min 32 s ohne Pausen, technischen Vorlauf und spätere Verifikation.

Getrenntes Auditpaket: `restart-budget-audit-001.tar.gz`, **8.259.028 Bytes**,
SHA-256 `16f7568f6ed2d56245945d6a24d66b80e02ce3e782e659df74df2ea110e338b2`.
137 Dateien: Empfangsmanifest, Zähl-/Front-/Bindungsskripte und Befunde,
offizielle Prüfkommandos, zwölf eigene Verify-Exporte, Logs beider lokalen
Verifikationsversuche, Abschlussnachweis und Auditmanifest. Paket-Rücklesen
gegen Dateien und Manifest bestanden. Der erste Versuch blieb wegen
schreibgeschütztem Julia-Logcache gesperrt; der zweite bestand mit unverändertem
Verifikator und eng begrenztem Cache-Schreibrecht. Originalarchiv und alle
3.482 Dateien vor/nach der Prüfung unverändert; Original bleibt separat erhalten.

Original und Audit bleiben Arbeitskopien; gemeinsame dauerhafte Ablage,
unabhängige Zweitkopien und SHA-256-Prüfung beider Speicherziele sind weiterhin
offen. Keine verpflichtende GitHub-Upload-Aufgabe.

### Lesende Verifikation der erneuten Bestätigung 001

Am 14.11.2026 aus vier übermittelten Teilen bytegenau zusammengesetzt:
`restart-budget-confirmation-manjaro-001.tar.gz`, **98.344.207 Bytes**,
bestätigte SHA-256
`4217baf42ceece7c451f01d388c0f1b9d76bfb58a2e205d0ac6d67aea2a574b2`.
11.006 reguläre Originaldateien, 806.168.742 entpackte Bytes und 14 Wurzeleinträge.
Tatsächlicher Ausführungsstand ist sauberer main `6bc0282` nach PR87.

Enthalten sind `restart-budget-confirmation-low-manjaro-001`,
`restart-budget-confirmation-mid-manjaro-001` und
`restart-budget-confirmation-high-manjaro-001`, alle drei Aufrufmessungen und
`restart-budget-confirmation-manjaro-001-verification`. Der vollständige
technische Vorlauf `restart-budget-confirmation-technical-001` mit `fixture_a`,
`fixture_b`, ihren beiden Aufrufmessungen und Einzel-/Gesamtverifikationen
bleibt getrennt von den wissenschaftlichen Nennern.

180 native Originalwahlen und 60 verlustbasierte Paketwahlen unabhängig
nachgezählt; alle zwölf marginalen Binomialintervalle und Kosten bestätigt.
Die vollständige eigene wissenschaftliche und technische lesende Verifikation
am unveränderten Ausführungscommit ist bestanden; drei wissenschaftliche und
neun technische Exportdateien sind bytegleich. Alle 11.006 Originaldateien
und der Archivhash sind vor/nach der Prüfung unverändert. Ergebnis und Grenzen stehen im
[Bericht](restart_budget_confirmation_results_manjaro_001.md); keine neuen Fits
oder Suchen.

Getrenntes Auditpaket: `restart-budget-confirmation-audit-001.tar.gz`,
**28.362.063 Bytes**, SHA-256
`87d5862be583c3cfe2b059397b072ed39744efadbd83157a36e7f9c33f2dd8e6`.
44 Dateien: Empfangs-/Originalinventar, Zähl-, Quellen- und begrenzte Formel-
prüfungen samt Skripten, tatsächlicher Verifikationskontext, alle zwölf eigenen
Verify-Exporte, Logs, Abschlussnachweis und Auditmanifest. Alle Paketdateien
nach dem Packen gegen das Manifest zurückgelesen und bestätigt. Das vollständige
Originalarchiv bleibt separat erhalten; es wird durch dieses Audit nicht ersetzt.

Original und separates Audit bleiben geprüfte Arbeitskopien, keine bestätigte
unabhängige Sicherung.
Gemeinsame dauerhafte Ablage, zweite Kopie und SHA-256-Prüfung beider Speicherziele
sind offen. GitHub-Uploads sind optional.

### Offene Sicherungsschritte

- Die namentlich und mit Hash belegten Archive und empfangenen ZIP-Pakete aus
  „Originalarchive“ im gemeinsamen Archivordner und einer zweiten gesicherten
  Kopie erhalten. Bei noch nicht selbst geprüften älteren Dateien die
  tatsächlichen Bytes zuerst mit dem dokumentierten Hash vergleichen.
- Für die noch fehlenden Primärbelege die Priorisierung unten verwenden.
  Das Kreuzversuchsarchiv muss nicht erneut bereitgestellt werden. Sein
  gesonderter lesender Audit `seed-driver-crosscheck-audit-002.tar.gz`, SHA-256
  `ba1339952222b650c9bbdfccafcc8a559f3dbe09b818d8bfd1ab9bdd79844c05`, liegt
  ebenfalls nur als Arbeitskopie vor; gemeinsame Ablage und zweite Kopie offen.
- Die fünf getrennten Bewertungsarchive ebenfalls mit zweiter Kopie erhalten.
  Fehlende Quellenrefs dauerhaft sichern, besonders ursprüngliche
  PR-Heads/Werkzeug- und Bewertungscommits außerhalb der main-Historie.
- Gemeinsame Ablagehinweise ergänzen und beide Archivkopien je Eintrag gegen
  SHA-256 prüfen. Bis zur Bestätigung bleibt der Sicherungsstand offen.
  GitHub-Uploads und Downloadlinks sind optionale Ergänzungen.

### Technische Profilübernahme vom 14.11.2026

`confirmed-profile-technical-003` wurde in der Cloud am sauberen
Ausführungscommit `609bc29745a354b212a8015a378b36800c2979c7` abgeschlossen:
sechs kleine native Worker, neun analytische Gewichtungs-/Optimiererreferenzen,
34 Endfrontkandidaten und separater lesender CLI-Aufruf geprüft. Dies ist die
technische Abnahme des [allgemeinen Profilwegs](symbolic_pilot.md#bestätigtes-r-profil-im-allgemeinen-laufweg-schema-4),
keine wissenschaftliche Ringdown- oder Rauschserie und kein Manjaro-Nachweis.
Implementierungs- und Prüfumfang stehen im
[Fortsetzungsstand](representation_implementation_status.md).

Archiv einschließlich lesendem Prüfprotokoll:
`confirmed-profile-technical-003.tar.gz`, **545.347 Bytes**, SHA-256
`a940ca819cef12ba1c23f5d9ecf57e5d7fcd678ef4fc4693ec7ba7f26479fd08`.
TAR und Prüfsumme sind geprüft. Eine Cloud-Arbeitskopie liegt vor;
gemeinsame dauerhafte Archivablage und unabhängige hashgeprüfte Zweitkopie
sind noch nicht bestätigt. Keine zusätzliche verpflichtende GitHub-Ablage.

Der zusätzliche **Manjaro-Vorlauf `confirmed-profile-technical-manjaro-001`**
wurde am sauberen Ausführungscommit
`8b9c6ef3a17fed03958a24ff36698bd47622eca5` nach Übernahme von PR89 abgeschlossen.
Originalarchiv am 14.11.2026 empfangen und auf demselben Commit selbst lesend
verifiziert: sechs kleine Suchworker und neun analytische Kontrollen bestanden.
194 Dateien des Laufordners bleiben bytegleich; die neue CLI-Ausgabe stimmt
mit dem mitgelieferten separaten Verifikationsprotokoll überein. Dies ist ein
technischer Gerätebeleg, keine wissenschaftliche Ringdown- oder Rauschserie.
Details und Aussagegrenzen im [Fortsetzungsstand](representation_implementation_status.md#technischer-manjaro-nachweis-vom-14112026).

Originalarchiv: `confirmed-profile-technical-manjaro-001.tar.gz`,
**572.274 Bytes**, SHA-256
`73b98b8d153a353a5b596cbffa34f9fa7699a0c6f177cd70aa190654fd1857a2`.
195 reguläre Dateien einschließlich des separaten lesenden Prüfprotokolls,
2.984.681 entpackte Bytes; TAR und SHA-256 selbst geprüft. Die übermittelte
Arbeitskopie liegt vor. Dauerhafte Ablage im gemeinsamen Archivordner sowie
unabhängige hashgeprüfte Zweitkopie sind weiterhin nicht bestätigt; keine
weiteren Laufdateien werden für diesen technischen Nachweis benötigt.

### Technischer Rauschpilot-Vorlauf vom 15.11.2026

`noise-pilot-technical-manjaro-001`, tatsächlich ausgeführt und selbst lesend
geprüft auf `eb663a0bf008f7c8697ef7ec5386b3e11545a19f`. Drei abgeschlossene
N128-Zehnerworker mit gewöhnlicher, bekannter und geschätzter Gewichtung;
keine wissenschaftliche Serie. Vollständiger Aufruf 161,847 s, 103 Originaldateien
nach lesender Verifikation bytegleich. Details und Ressourcenentscheidung im
[Fortsetzungsstand](representation_implementation_status.md#technischer-manjaro-n128-nachweis-vom-15112026).

Originalarchiv: `noise-pilot-technical-manjaro-001.tar.gz`, **1.429.764 Bytes**,
SHA-256 `f56e6b1f87d8971a7d7c3a6c6f08d05ea23f495f20ba2f93a30f9575a0898f40`.
Am 15.11.2026 empfangen; TAR, vollständige Manifeste und SHA-256 geprüft.
103 reguläre Dateien, 4.112.593 entpackte Dateibytes. Übermittelte Arbeitskopie
vorhanden; keine weiteren Laufdateien für die technische Abnahme benötigt.
Das separate historische CLI-Verifikationsprotokoll samt Prüfzeit fehlt;
diese Zeit bleibt unbekannt, die neue eigene lesende Prüfung ist belegt.
Ablage im gemeinsamen Archivordner und unabhängige hashgeprüfte Zweitkopie
weiterhin unbestätigt; [Ablagezuordnung](#archivablage). GitHub-Upload optional.

### Wissenschaftlicher Rauschpilot Manjaro 001

`noise-pilot-manjaro-001`, wissenschaftlich ausgeführt und vollständig lesend
geprüft auf `eb663a0bf008f7c8697ef7ec5386b3e11545a19f`. 144 abgeschlossene
Tausendersuchen, 36 Paketausgaben aus zwölf Dreiervergleichen, keine Ausfälle.
Vollständiger Serienaufruf 47.491,474 s; historische separate Verifikation
96,010 s. Wissenschaftliche Einzelwerte, Kosten und Einordnung im
[Ergebnisbericht](noise_pilot_results_manjaro_001.md).

Originalarchiv `noise-pilot-manjaro-001.tar.gz`: **92.167.501 Bytes**, SHA-256
`86a099ebe193669c945abbb918e8b18dd15b21b6341da44622bc1f6efdc69688`.
Am 16.11.2026 aus vier gelieferten Teilen in Reihenfolge 000–003 bytegetreu
zusammengesetzt; Original-SHA und TAR geprüft. 4.916 reguläre Dateien,
469.279.570 entpackte Dateibytes. Enthält wissenschaftliche Inputs, Serie,
separaten Verify-Export samt Aufrufmessungen sowie den technischen Originalordner;
dessen 103 Dateien sind bytegleich zum bereits geprüften technischen Original.
Alle 4.916 Dateien und Archivbytes nach eigener Prüfung unverändert; vier
neue Verify-Exportdateien bytegleich zum gelieferten Export.

Übermittelte Arbeitskopie vorhanden; für diese abgeschlossene Serie fehlen
keine Laufdateien. Dauerhafte gemeinsame Archivablage und unabhängige
hashgeprüfte Zweitkopie weiterhin unbestätigt; [Ablagezuordnung](#archivablage).
Die vier Transportteile ersetzen keinen Nachweis einer unabhängigen Sicherung.
GitHub-Upload bleibt optional.

### Technischer Hintergrundstudien-Vorlauf vom 16.11.2026

`noise-background-preflight-manjaro-001`, tatsächlich ausgeführt und selbst
lesend geprüft auf `bd42634b888c2dbaa5a92726b9a1f9851c766a48`.
Fünf abgeschlossene N128-Zehnerworker für O/K/E64/E256/E1024 bei lokal 300/5;
keine wissenschaftliche Serie. Gespeicherter vollständiger technischer Aufruf
245,763572306 s, eigener separater CLI-Replay 4,035072807 s. Das ursprüngliche
separate Verifikationslog belegt Erfolg ohne Dauer; diese historische Prüfzeit
bleibt unbekannt. Alle 206 Originaldateien blieben bei der eigenen Prüfung
bytegleich. Ressourcenentscheidung und Messgrenzen im
[Fortsetzungsstand](representation_implementation_status.md#technischer-manjaro-n128-nachweis-vom-16112026).

Originalarchiv: `noise-background-preflight-manjaro-001.tar.gz`,
**5.778.824 Bytes**, SHA-256
`c23b99472a27e3732234d56ba8e16ef8a89807d99c03a52ff14bcb1b26df8ae9`.
Am 16.11.2026 empfangen; SHA-256, TAR, vollständige Manifeste und
Quellenbindung geprüft. 206 reguläre Dateien, 15.596.675 entpackte Dateibytes.
Enthält Geräte-/Testprotokolle, technische Originale und einen separaten
Plotexport aller fünf Arme mit unveränderten vollständigen Originalformeln
und numerischen Punktdaten. Originalkosten des Plotexports 5,110615889 s;
eigene lesende Nachprüfung aller fünf Ausgaben 0,108375014 s. Alle Grafik-,
Formel- und Datenbindungen bestätigt; kein erneuter Fit oder Suchaufruf.

Übermittelte Arbeitskopie vorhanden; für diese technische Abnahme fehlen
keine weiteren Laufdateien. Dauerhafte gemeinsame Archivablage und unabhängige
hashgeprüfte Zweitkopie weiterhin unbestätigt; [Ablagezuordnung](#archivablage).
Die Ressourcenprüfung gibt keinen Anlass zur Änderung eingefrorener Fristen,
belegt aber keine Gesamtlaufzeit oder wissenschaftliche Qualität der 520er-Serie.
Die anschließenden wissenschaftlichen Versuche und ihre noch offenen
Originalprüfungen sind unten getrennt zugeordnet.
Ausführung, lesende Prüfung und Archivierung bleiben getrennt;
GitHub-Upload optional.

### Wissenschaftliche Hintergrundstudie Manjaro 001 und 002

Stand 19.11.2026; gebundener Manjaro-Ausführungsstand
`bd42634b888c2dbaa5a92726b9a1f9851c766a48`, technischer Vorlauf 001 wie oben.
Das Originalarchiv von 002 liegt zur eigenen Prüfung vor; Versuch 001 bleibt
davon getrennt. Lauf-, Fehler- und Kostenbelege stehen im
[Fortsetzungsstand](representation_implementation_status.md), der Fachbefund im
[Ergebnisbericht 002](noise_background_results_manjaro_002.md).

- `noise-background-manjaro-001`: Nach belegtem Suspend gesperrter Versuch,
  kein erfolgreicher wissenschaftlicher Abschluss. Das Originalarchiv
  `noise-background-manjaro-001-aborted.tar.gz` wurde hochgeladen, überschreitet
  aber die 32-MiB-Grenze des verfügbaren Downloads. Nur die zugehörige
  Prüfsummendatei wurde gelesen: erwarteter SHA-256
  `4c10460e4f90820f078c5aad5a9d1e33c8cfd9932a3f04471737287d91ba2f30`.
  Dieser Hash ist **nicht an den Archivbytes bestätigt**; TAR-Inhalt und
  vollständige Teilkosten sind noch ungeprüft. Eine Übertragung in kleineren
  Teilen kann dieselben Originalarchivbytes zugänglich machen.
- `noise-background-manjaro-002`: Das Originalarchiv
  `noise-background-manjaro-002-plots-recovered.tar.gz` ist am 19.11.2026 aus
  19 gelieferten Teilen 000–018 zusammengesetzt; sämtliche Teilprüfsummen und
  der vollständige SHA-256 sind selbst bestätigt:
  `b2a4ace2d9097099822ab524377537dae24d59c7ba59e137de11ae5ba3e4214d`.
  470.474.010 Archivbytes; 18.166 reguläre Dateien, 1.931 Verzeichnisse und
  2.027.757.507 entpackte Dateibytes, keine Links oder unsicheren Einträge.
  Beide vollständigen Elternordner sind enthalten: wissenschaftlicher Lauf 002
  und technischer Vorlauf 001, einschließlich Fehlversuchen und Kostensidecars.
  520 abgeschlossene Suchen, 130 erfolgreiche Pakete, keine Timeouts;
  vollständiger Serienaufruf 182.531,209977 s. Die eigene vollständige
  Serienverifikation besteht in 559,396 s; alle vier Exportdateien sind
  bytegleich zur Manjaro-Verifikation. Auch unabhängige Statistik-, Herkunfts-
  und Plotnachprüfung bestehen. Alle 18.166 Originaldateien bleiben bytegleich.
  Die erfolgreiche Manjaro-Verifikation `verification-002` und der reparierte
  Export `plots-002` sind erhalten, ebenso die fehlgeschlagenen Vorgänger.
  Alle 130 Originalformeln und 265.330 Punktwerte sind bestätigt. Renderercommit
  `7b0417db802eb8d97aea407b2a47f715c2a53bba` ist getrennt vom unveränderten
  Ausführungs-/Verifikationsstand `bd42634` gebunden.
  Der technische Originalordner bleibt in 165 Dateien bytegleich zum früheren
  Vorlaufarchiv; 205/206 Dateien seines Elternordners sind identisch. Nur die
  äußere Monitorzeile `progress.txt` wurde nach damaliger Archivierung auf
  den erfolgreichen Abschluss fortgeschrieben.
  Eine separate portable Galerie mit allen 130 Plots, vollständigen Formeln,
  Punktdaten und sechs Übersichten hat 75.143.741 Bytes und SHA-256
  `c5c367cfb6b0349ca69d129a254eb99d493b0ce2520da852ef2345cc3311ffab`.
  Sie ist eine abgeleitete Ansicht und ersetzt das vollständige Originalarchiv nicht.
  Das separate Nachweispaket `noise-background-manjaro-002-audit.zip` enthält
  die unabhängigen Audits, Skripte, CSV-Werte und den eigenen Verify-Export:
  2.949.645 Bytes, SHA-256
  `56fd715461ac8ab57e0121df2ae88a388f517dc0e749f79b7c665379e33ea860`;
  internes Manifest und ZIP-CRC geprüft.

Die anschließend beauftragte [Kandidatenprüfung](noise_background_candidates_manjaro_002.md)
vom 19.11.2026 ist eine getrennte lesende Diagnose desselben Originalarchivs:
636 gespeicherte Kandidaten aus 48 Workern, sechs auffällige Fall-Arme und
deren gewöhnlich gewichtete Vergleiche. Alle 1.298.076 Punkte, ursprünglichen
Auswahlen, Formeln und Quellen sind unabhängig geprüft; sämtliche 18.166
Originaldateien bleiben vor und nach der Diagnose bytegleich. Keine neuen
Fits, Suchen, Stützstellen oder wissenschaftlichen Auswahlen. Diagnoseumfang
vor neuer Auswertung gebunden in `scope.json`, SHA-256
`941f81c1709731deba065c543b8d6df27c68c47ce076bf369bf320657066b84b`.

- `noise-background-manjaro-002-candidates-gallery-v2.zip`:
  280.357.455 Bytes, SHA-256
  `2b031624e6ef6c764c63aa11621278bf08033169366780da98b03989c618780d`.
  Alle 636 Kandidatenplots, vollständige Originalformeln und Punktdaten,
  zwölf Frontübersichten und zwölf verkleinerte Kontaktbögen; 2.662 Dateien.
  Interne Hashes, ZIP-CRC und lokale Links geprüft. V2 behebt ausschließlich
  Achsenbeschnitt in Frontfiguren; V1 samt Archiv bleibt erhalten.
- `noise-background-manjaro-002-candidates-audit.zip`:
  1.092.966 Bytes, SHA-256
  `3a950150fc2470da8bd8df4f531ff0ee3dfd18d8cc7bbbed2988b2e77e400f0f`.
  Scope, reproduzierbare Auditskripte, Kandidatenmetriken/Formeln, Manifeste,
  unabhängige numerische/visuelle Prüfung und Gesamtintegritätsbelege;
  22 Nutzdateien plus internes Manifest, Hashes und ZIP-CRC geprüft.

Für beide Versuche sind gemeinsame dauerhafte Archivablage und unabhängige
hashgeprüfte Zweitkopie unbestätigt. Transportteile, lokale Arbeitskopien und
die Galerie belegen keine unabhängige Sicherung. Der Abbruch von 001 und seine
Teilkosten werden nicht in die abgeschlossene wissenschaftliche Serie 002 gepoolt.

#### Lesender Methodenvergleich auf Hintergrundserie 002

Der [Selektorpilot vom 19.11.2026](noise_background_selector_pilot_001.md)
ist eine weitere getrennte Entwicklungsauswertung desselben unveränderten
Originalarchivs: 6.985 Kandidaten aus 520 Workern, 130 gemeinsame Pools,
260 gewählte Ausgaben und 530.660 Punkte. Vorabplancommit
`2e538ec92142be4fd2f1d2fdf4883b7af7ce200f`, ursprüngliche wissenschaftliche
Ausführung weiterhin `bd42634b888c2dbaa5a92726b9a1f9851c766a48`;
Auswertungsprogramme sind im Bericht und Nachweispaket durch SHA-256 gebunden.
Die gepoolte PySR-`best`-Regel erhöht in allen zehn Modell-/Armgruppen den
mittleren unregelmäßigen RMSE. Keine neue Suchserie oder Methodenübernahme;
unabhängige numerische und visuelle Gegenprüfungen bestehen, alle 18.166
Originaldateien bleiben erhalten.

- `noise-background-manjaro-002-selector-pilot-audit.zip`:
  6.362.393 Bytes, SHA-256
  `91c729ff71ea6de13717d817dfd487660949f75c09d2e132f891de09bf6a6605`.
  540 Nutzdateien plus Manifest; Scope, Skripte, alle Fronten und gewählten
  Originalkandidaten, Statistiken, Originalmanifest und unabhängige Nachweise.
  Sämtliche Nutzdateihashes und ZIP-CRC geprüft.
- `noise-background-manjaro-002-selector-pilot-gallery.zip`:
  82.658.247 Bytes, SHA-256
  `f4c76a959fc9ead7447cfc31cd4db54a7992f6f1a5868f097de16a56c0d12c5f`.
  961 Dateien mit 130 Paarplots, zehn Gruppenübersichten und zehn Kontaktbögen,
  260 vollständigen Originalformeln und sämtlichen Punktdaten. ZIP-CRC,
  lokale Links, Bilder und Quellenkopien geprüft. Vier Transportteile von
  höchstens 24 MiB wurden mit dem bereitgestellten Helfer zum exakten
  Originalhash zusammengesetzt.

Dauerhafte Archivablage und unabhängige Zweitkopie dieser abgeleiteten Pakete
sind weiterhin unbestätigt. Der negative Befund bleibt Entwicklungsevidenz;
die neue Auswertung ersetzt keine ursprüngliche wissenschaftliche Auswahl.

#### Lesende Aliasdiagnose auf Hintergrundserie 002

Die [Aliasdiagnose vom 19.11.2026](noise_background_alias_diagnostic_001.md)
untersucht alle 260 bereits gewählten Originalbäume und drei vorab festgelegte
konstruierte Gegenbeispiele. Vorabplancommit
`3033bb957ed535f7039efbb18fb53e6d1abb44ad`, Basis
`bb14b5a29163c330f4ba38237ce55419b9fa944f`; ursprüngliche wissenschaftliche
Ausführung weiterhin `bd42634b888c2dbaa5a92726b9a1f9851c766a48`.
Die drei Konstruktionen zeigen nahezu gleiche Trainingswerte bei stark
verschiedenen Zwischenpunktwerten. Sie ersetzen keine Originalauswahl und
begründen keine automatische Normalisierung oder neue wissenschaftliche Serie.

`noise-background-manjaro-002-alias-diagnostic.zip`: **2.872.144 Bytes**,
SHA-256 `1a1e28657a9e4958ee0ba34edfe4934c7b01ce847ee4c5636f767f920e6ded24`.
36 Nutzdateien plus internes Manifest: Scope, getrennte Auditprogramme,
vollständiges Inventar, drei Formel-/Baumpaare, 6.123 Punktzeilen,
HTML-Ansicht, drei PNG-/SVG-Paare und unabhängige numerische/visuelle Nachweise.
ZIP-CRC, sämtliche Nutzdateihashes und unveränderte Quellen geprüft.
Der unabhängige Audit besteht 87.159 Prüfungen und bestätigt alle 18.166
Originaldateien sowie 1.048 vorherige Pilotdateien unverändert.
Keine Fits, Suchen oder neuen wissenschaftlichen Beobachtungen.

Das kompakte Paket ist getrennt vom Originalarchiv bereitgestellt und bleibt eine
retrospektive Mechanismusdiagnose. Gemeinsame dauerhafte Archivablage und
unabhängige hashgeprüfte Zweitkopie bleiben unbestätigt.

### Wissenschaftliche Folgestudie Manjaro 001

- Lauf-ID: `noise-followup-manjaro-001`, Dauer-/Messrasterstudie auf 26
  gemeinsamen Fällen. A 416/416, B 208/208 erfolgreiche Einzelworker;
  zusätzlich 6/6 erfolgreiche technische Worker. 156 erfolgreiche
  Paketausgaben, 52 exakt gebundene Kontrollreferenzen ohne neue Suchkosten.
- Ausführung laut gelieferten Quellenbindungen:
  `8a1a4a1437f4b01daf1f070b56add248074c5907`. Abschluss laut Statusdatei
  am 22.11.2026 um 01:07:08 CET; Einzelstatus jetzt vollständig geprüft,
  ohne Fehler oder Timeout. Gemessene Serienaufrufe zusammen 192.710,002 s.
- Empfangen und am SHA-256 geprüft:
  `noise-followup-manjaro-001-overview.tar.gz`, **11.177.133 Bytes**,
  `911bf9249783848b9ff9c0543c7419fd52e089f8c48190849a5f9eaef086a3f6`.
  Dies ist ein ausgewählter Berichtsexport, kein vollständiges Originalarchiv.
- Eigenständig geprüft: Publikationsmanifeste, Quellenhashes,
  bytegleiche Serien-/Verifikationsexporte, unabhängige Kontraststatistik,
  48 Schätzermatrizen und Rekonstruktion aller 156 gewählten Originalbäume
  auf fingerprintgleichen Rastern. Die Schätzerfälle sind identisch zu
  Cloud-Diagnose 002; keine neue unabhängige Entwicklungsstichprobe.
  Die Nachlieferung ergänzt alle Einzelworker, Eingaberegeneration,
  Originalplots, 26 tatsächliche wissenschaftliche Kovarianzpaare und eine
  begrenzte Diagnose von 333 Kandidaten aus 24 Workern in sechs Problemfällen.
- Nachgereichte **Originalarchive**, vollständig aus 13 bzw. sieben Teilen
  rekonstruiert und am ursprünglichen SHA-256 geprüft:
  `noise-followup-manjaro-001-duration.tar.gz`, **314.610.102 Bytes**, SHA-256
  `bc32f591f5d92418e53a68e6d6f120547f0661e3ab1ec0fb0014cbedcb09ed9a`;
  `noise-followup-manjaro-001-sampling.tar.gz`, **174.969.349 Bytes**, SHA-256
  `d1536eb4d1cce4ea3c812d777c45b796c2e4d7c9c2d41ca83423d02cc443dca7`.
- Nachgereichtes Transportderivat:
  `noise-followup-manjaro-001-shared-review.tar.gz`, **44.494.683 Bytes**, SHA-256
  `5df7a048cab2d59f3be65dc388c0fae68beb1413527ac5cc6ab92ad216c4db45`.
  Alle enthaltenen Originalnutzdateien und der unveränderte Archivbeleg sind
  geprüft. Die 39 ausgelassenen NPY wurden ausschließlich in einer separaten
  Arbeitskopie bitgenau ergänzt; insgesamt 22.152 Originalnutzdateien plus
  drei Archivbelege geprüft. `reconstruction-receipt.json` bindet diesen Vorgang.
- Nicht selbst als komprimierte Datei empfangen:
  `noise-followup-manjaro-001-shared.tar.gz`, berichteter SHA-256
  `897fb84605042cf070893028d9e7368ade47ae50c7f7f5ba6879eceaf9cf01d5`.
  Laut Transferbeleg prüfte der Upload-Helfer dieses Original auf Manjaro; die eigene
  Nutzdatenrekonstruktion bestätigt nicht dessen komprimierte Archivbytes.
- Bericht: [Auswertung, lesende Nachprüfung, Literatur und nächste Schritte](noise_followup_results_manjaro_001.md).
  Keine neuen Fits/Suchen und keine veränderte Originalauswahl.
- Separate Auswertungsexporte vom 22.11.2026, Berichtsfassung
  `1b55a7d1d6f36f3efafc802ae0325fecfcae3110`:
  `noise-followup-manjaro-001-analysis.zip`, **12.992.022 Bytes**, SHA-256
  `84d38ddabcef90d1c3a56a22cde8d58f4b2e74f01a12b0b6a33accfde3d1a7da`;
  Bericht, vier Übersichten, Einzelwerttabellen, Auditbelege/-skripte und
  unverändertes geliefertes Übersichtspaket. Keine vollständigen Roharchive.
  `noise-followup-manjaro-001-gallery.zip`, **53.067.688 Bytes**, SHA-256
  `df545c14b79eff959cc382c57fab6e93167f33a710ee8a239cae7ecda33c7d8c`;
  156 unveränderte Originalformeln/Bäume mit rekonstruierten PNG/SVG/CSV.
  ZIP-CRC, sämtliche Nutzdateihashes und lokale Links geprüft; Galerie auch
  in drei Teilen mit höchstens 24 MiB und geprüftem Zusammenfügehelfer.
  Beide früheren Pakete bleiben unverändert. Ihre Berichtsfassung dokumentiert
  den damaligen eingeschränkten Überblick; die Galerie lässt die damals
  fehlenden verrauschten Beobachtungen ausdrücklich leer.
- Ergänzendes Nachweispaket nach der vollständigen lesenden Prüfung,
  Berichtsfassung `3016c0b78e35cec3e246067b0f179af85c12ea80`:
  `noise-followup-manjaro-001-full-verification-v2.zip`, **18.537.844 Bytes**,
  SHA-256 `382801917976000ff8abcafd9f1c7bc2ebcbd226adacdf1031649f1eb9745ed9`.
  252 Nutzdateien und internes Prüfmanifest: aktualisierter Bericht,
  sieben grafische Übersichten, sechs detaillierte Kandidatenvergleiche,
  Originalformeln und Punktdaten, Auditprogramme/-belege sowie alle 62
  frischen bytegleichen Verifikationsdateien. ZIP-CRC, sämtliche Nutzdateihashes
  und 74 lokale HTML-Dateilinks geprüft; frühere Auswertungspakete bleiben
  unverändert. Keine großen Originalarchive oder langen Roh-NPY im Paket;
  deren Inhaltsnachweis ist separat dokumentiert.
- Ablage von Überblick, Originalarchiven, Transportderivat und Auswertungen:
  lokale Cloud-Arbeits-/Exportkopie. Die 39 großen NPY liegen zusätzlich in
  der getrennten rekonstruierten Prüfkopie, nicht im empfangenen Derivat.
  Dauerhafte gemeinsame Archivablage und unabhängige geprüfte Zweitkopie **offen**.

### Entwicklungsabnahme der Dauer-/Rasterstudie vom 19.11.2026

- Lauf-IDs: `noise-followup-estimators-cloud-001` und
  `noise-followup-preflight-cloud-001`; zwölf reine Rauschfälle/48 Schätzungen
  sowie sechs N128-Zehnerworker, jeweils vollständig lesend bestätigt.
- `noise-followup-estimators-cloud-002` ergänzt Ressourcenangaben an denselben
  zwölf Entwicklungsfällen; alle 37 Eingabedateien und 48 Schätzerdateien sind
  bytegleich zu 001, keine zusätzlichen unabhängigen Fälle oder Suchworker.
- Ausführungscommit: `34ef0094d7ae52cbf56f6b012a76451325348444`, sauber;
  für Schätzerdiagnose 002 `04d9a760fc1e3eb8808fdb0763032b526fc9c568`, sauber.
  Beide dauerhaft über `refs/pull/102/head` erreichbar.
- Originalarchiv: `noise-followup-development-cloud-001.tar.gz`,
  1.698.753.038 Bytes; SHA-256
  `1f15e7f4c0ab1af8b670d6edf21cf4937f7600b42bef67998de38f0bb9ed43f0`.
- Eigenes Originalarchiv der Ergänzung: `noise-followup-diagnostics-cloud-002.tar.gz`,
  1.565.250.615 Bytes; SHA-256
  `8206130fdfb58b34f430b4a99b9d90e76c2519fde7b141a96f684fff6f55d97e`.
  156 Original-/Verify-/Logdateien plus Manifest; Archiv und Quellen vollständig
  gegen die gebundenen Dateihashes geprüft.
- 390 Original-, Verify-, Plot- und Logdateien plus Manifest; fertiges Archiv
  gegen sämtliche Datei- und Quellenhashes geprüft. Vollständige Originalformeln,
  Punktdaten und sechs technische PNG-/SVG-Paare enthalten.
- Bericht, Kosten, Aussagegrenzen und spätere Ressourcen-Ergänzung:
  [Entwicklungsabnahme](noise_followup_development_001.md).
- Ablage: lokaler Cloud-Exportordner `ringdown-noise-followup`.
  Dauerhafte Archivablage und unabhängige Zweitkopie **offen**.

### White-Skalierungspilot vom 23.11.2026

Fragestellung, feste Budgets, Mechanismusdiagnose und Folgeschritt im
[Lauf-/Befunddokument](white_loss_scaling.md); Vorabplancommit
`222b4bc2263e6200bf29b2424c2a5e6bd318bdd2`. Zwei neue Rauschfenster,
72 feste lokale Diagnosen und 21 freie Kurzsuchen einschließlich drei
vorbestimmter Wiederholungen. Diese Wiederholungen sind keine weiteren
unabhängigen Datenfälle.

`white-scaling-technical-001` ist auf
`d72202e341a51df0d19a4f86c67dbb1eb900c7b2` erfolgreich ausgeführt und separat
lesend geprüft: 146 native Assertions, neun unabhängige arithmetische Referenzen,
vier kleine Suchworker und vier feste Starts. 508,629 s technische Aufrufzeit;
kein wissenschaftlicher Suchbefund.

`white-scaling-cloud-001` bleibt **abgebrochen**, ebenfalls auf `d72202e`:
72 feste Optimierungen und eine freie Suche erfolgreich, danach fehlerhafte
signierte Baselineprüfung im Elternverifier. Gesamte Serienzeit 1.037,583 s,
verschachtelte Workerzeiten nicht hinzuaddieren. Die gezielte spätere
Nachrechnung bestätigt den fertigen Teil; sie ersetzt keinen fehlenden
Serienabschluss. Der neue Versuch `white-scaling-cloud-002` auf
`5ae263a5cddd65417aa5d5466646218168d074e7` erhält dieselben Eingaben und
Budgets. 002 ist vollständig abgeschlossen und lesend bestätigt: 39 erfolgreiche
Prozesse, 72 feste Optimierungen, 21 freie Suchen einschließlich drei exakter
Wiederholungen; 1132 Quelldateien unverändert. Serienwandzeit 2729,867 s.
Der geschützte Export bindet 93 Originalformeln, 93 PNGs und alle Punktdaten.
Die neuen 002-Archive sind von den nachstehenden bereits geschlossenen
001-Archiven getrennt.

Neue, unverändert erhaltene Archive und Quellenpakete:

| Archiv | SHA-256 |
| --- | --- |
| `white-scaling-cloud-001-aborted-originals.tar.gz` | `05828cd3337d5e5c35ad23a2946f5945e144610eb7c5c2b5c056a50b077e715a` |
| `white-scaling-technical-001-originals.tar.gz` | `02104c51ff774683ed5fafd594602dff17421739db1ae635ac04c928eee8279f` |
| `white-scaling-cloud-001-closed-evidence.tar.gz` | `fcb6368cb3aeefcf697d45f6e5bb53b493005647ce80cb5a9884cc174c606e97` |
| `ringdown-sr-source-d72202e341a5.tar.gz` | `e16ef6884bc9899348ea6862e85007b070a11af9ca66b1fefdadc9e93bc6bb9d` |
| `ringdown-sr-source-5ae263a5cddd.tar.gz` | `7ffca5d95697f95bf8f561ab933790d35c241f074972a215957d2e857c2c97a1` |
| `ringdown-sr-history-through-5ae263a.bundle` | `6ea31fbc481af792cf9814ec1eb9e4ad27a96d0e4c84c75f997f61389b2e6b6c` |

Ablagehinweis: separates Exportpaket `white-scaling-downloads-001`, darin
`archive-catalog.json`, SHA-Dateien und eine kleine Übersicht. Alle Dateien
sind kleiner als 24 MiB. Archivnutzdateien und Originalverzeichnisse sind
vor/nach dem Packen identisch; 196 Quellenbindungen und acht tatsächlich
gelesene Julia-Paketquellen sind geprüft. Das Git-Bundle erlaubt die geprüfte
Offline-Wiederherstellung der 224 Vorgängercommits einschließlich beider
Ausführungsstände. Das Nachweispaket trennt gezielte lokale Tests und
erfolgreiche Draft-Vorprüfung ausdrücklich von noch ausstehender voller
Ready-CI. Der Wiederholungslauf 002 ist in diesen abgeschlossenen Archiven
nicht enthalten. Unabhängige Sicherung weiterhin unbestätigt.

#### Abgeschlossener White-Skalierungslauf 002

Ausführung auf `5ae263a5cddd65417aa5d5466646218168d074e7`, vollständiger
lesender Verifier, unabhängiger Zahlen-/Kosten-/Bestandsaudit und geschützter
Export bestanden. Die drei Archive sind getrennt in `white-scaling-downloads-002`
bereitgestellt. Originaldaten und Export benötigen jeweils zwei Teile von
höchstens 24 MiB; Katalog, SHA-Dateien und geprüfter Zusammenfügehelfer liegen
daneben. Alle Nutzdateien sind byteweise zurückgeprüft; die tatsächlichen Teile
wurden erfolgreich wieder zusammengesetzt.

| Archiv | Bytes | SHA-256 |
| --- | ---: | --- |
| `white-scaling-cloud-002-completed-originals.tar.gz` | 25.357.982 | `269ff9cecc4730f8f9c63a8e3b850139fd3d8a8d48f1df9ad97023b8f4c6816a` |
| `white-scaling-cloud-002-guarded-original-export.tar.gz` | 27.192.750 | `dc647666c3baa55923255c4461f0f59e1df43c24a9b28d7b8c3d946450d3166f` |
| `white-scaling-cloud-002-complete-audit-and-mechanism.tar.gz` | 175.224 | `8ef0bba177912e69863deddee3ea019e941969ae223be0830104beb7fabcf8c5` |

Das Exportarchiv erhält den unveränderten alten Export einschließlich äußerem
Guardbeleg, Quelleninventar und Nachbar-Kostenbeleg. Ein inneres `verified`
allein gilt nicht als ergänzte Abschlussprüfung. Das Evidenzarchiv bindet
abgeschlossenen Audit, Skripte, Gegenfälle, Logs und tatsächlich gelesene
Backendquellen. Die obigen 5ae-Quellenpakete und das Git-Bundle gelten weiter.
001-Archive und Originale sind unverändert. Unabhängige Zweitsicherung offen.

### Gezielte Auswahlprüfung vom 23.11.2026

`offgrid-selection-cloud-001`, Vorabplan
`6f41817cd0102d7a204a4e28cb5b3a77fc74271f`, Ausführung
`9f13a6714bb902101a55feea75053a64c85cb4ef`. Alle 156 eindeutigen Pakete,
468 Ausgaben, 8344 Originalkandidaten und 16688 neue Scores vollständig
lesend geprüft. Keine neue Suche, kein Refit, keine Enthaltung oder fehlende
Ausgabe; 4209 konsumierte Dateien unverändert. Aufruf 152,906 s Wandzeit;
Ergebnis, Kosten, Grenzen und Vorschläge im [Befund](white_loss_scaling.md).
Die Off-grid-Gruppenmittel sinken gegenüber der Originalauswahl; der primäre
Rastervergleich gegen Same-grid ist gemischt. Bekannte Entwicklungsdaten und
zusätzliche synthetische Beobachtungen, keine unabhängige Bestätigung.

Getrennte Ablage `offgrid-selection-downloads-001`, ausschließlich Downloads
bis 24 MiB: vier Publikationsteile und neun Teile der konsumierten Prüfkopie;
alle Archive einschließlich tatsächlicher Wiederzusammensetzung rückgeprüft.
Die Prüfkopie enthält exakt die 3332 konsumierten Originaldateien samt drei
Originalinventaren. Sie ersetzt nicht den vollständigen ursprünglichen
Folgestudienbestand. Der unabhängige Audit ist abgeschlossen und separat gebunden.

| Archiv | Bytes | SHA-256 |
| --- | ---: | --- |
| `offgrid-selection-cloud-001-complete-publication.tar.gz` | 88.532.674 | `cef195f7ddd475bfccbea83462012672e05e1eaf6a0bed69d3e4a4affd2518dd` |
| `offgrid-selection-cloud-001-consumed-original-inputs.tar.gz` | 205.112.744 | `6f42243de7157ea7bee48a70e72306e32d0c95fa36ba379e50d6424c516665a3` |
| `offgrid-selection-cloud-001-independent-audit-evidence.tar.gz` | 427.662 | `a6e003e872c77d5db2fec76a8d4d9dde5e57d44528853041a31098ab949577f1` |
| `ringdown-sr-source-9f13a6714bb9.tar.gz` | 2.192.268 | `f7b16636d1f75e0421e2f7087c992371d196daa22c7ced73ba80b17e60f586db` |
| `ringdown-sr-history-through-9f13a671.bundle` | 2.865.084 | `cdd5a9a7a127b5a15027602480bdc05f965cb211466c02e65adb282fce682c0c` |

Die Publikation enthält alle Originalformeln, Punktdaten und Plots, außerdem
den zwingenden benachbarten `-call.json`-Beleg sowie Lauf-/Verifikationslogs.
Die Quellenhistorie ist bis zum tatsächlichen Ausführungscommit offline
wiederhergestellt und geprüft, einschließlich des vorher eingefrorenen Plans.
Kleine Archivübersicht, SHA-Dateien und geprüfter Helfer liegen bei.
Unabhängige Zweitsicherung weiterhin unbestätigt.

#### Gemeinsame grafische Übersicht

Separates, vollständiges Kleinpaket
`ringdown-white-scaling-and-selection-overview.zip`, **1.860.062 Bytes**,
SHA-256 `9060729e126a0f54b0d657304aa39aa16885686af52ca5020afb080f067237fc`.
Enthalten sind beide Pilotübersichten, die lineare und Symlog-Auswahlansicht,
alle 156 primären Punkte und zwölf Gruppen sowie sämtliche 93 + 468 ausgewählten
Originalformeln/Bäume mit den numerischen Daten der Übersichtsgrafiken.
Die vollständigen Kurvenpunktdaten gehören zu den separaten Originalexporten.
Sieben Ausgangs-/Prüfbelege
sind bytegleich eingebunden. Alle 561 dargestellten Formeltexte, 228 lokalen
HTML-Verweise, 40 Paketdateien und ZIP-Prüfsummen sind geprüft; die wissenschaftlichen
Abbildungen sind visuell kontrolliert. Die große Originalpublikation bleibt
ein separates Archiv. Dieses Darstellungs-ZIP ersetzt keine Original- oder
Eingabearchive und keine unabhängige Sicherung.

### Lesende Strukturprüfung und Pilotabschluss vom 23.11.2026

`pilot-structure-closeout-001`, tatsächliche Ausführungsquelle
`aef40517334da106a6d6582963e720525056fbb0`. Der unveränderte begrenzte
Strukturerkenner prüft alle **468 ausgewählten Ausgaben aus 156 Paketen**
(26 bekannte Entwicklungsfälle × sechs Arme × drei Auswahlregeln).
Keine Fits, Suchen, erneute Auswahl, Konstantenanpassung oder neuen
Vorhersageberechnungen. Befund, Beweisgrenzen und Entscheidungen stehen im
[Pilotabschluss](pilot_closeout.md); das
[Hauptversuchsprotokoll](main_study_protocol.md) ist separat davon ein noch
nicht ausgeführter Plan mit frischen Fällen.

18 technische Referenz-/Bindungsprüfungen bestehen vor der Anwendung.
Die Strukturprüfung umfasst 375 unterschiedliche Beweisaufrufe und 93 exakte
Cachetreffer. Der erste Replay rechnet alle 468 Ausgaben ohne Cache nach,
bricht aber beim Vergleich nativer Tupel mit gespeicherten JSON-Listen im
Präzisionsfeld ab. Dieser gesperrte Fehlversuch mit seinen Teilständen,
Fehlern und Kosten bleibt unverändert erhalten. Ein separat geprüfter Verifier
vergleicht kanonische JSON-Datensätze; vier gezielte Gegenprüfungen erhalten
die Ablehnung veränderter Beweise, Status, Zahlen, Präzision und Felder.
Replay `verification-002` bestätigt **468/468 Datensätze bytegleich ohne Cache**.
Der unabhängige Evidenz-/Zensusaudit bestätigt Originalkandidaten, Intervalle,
Gruppenzahlen, Statusübergänge und Verifierbindungen; er führt keine zusätzliche
mathematische Klassifikation durch.

Für Original-/Same-grid-/Off-grid-Auswahl sind 0/48/41 Familienmitgliedschaften
belegt, 9/6/3 Nichtmitgliedschaften belegt und 147/102/112 ungeklärt.
Ungeklärt bedeutet kein bewiesenes Nichtmitglied; Familienmitgliedschaft
belegt keine richtigen physikalischen Parameter. Domainbefunde bleiben davon
getrennt. Resttermquantifizierung und neue Parametermatches sind nicht bewertet.
Diese retrospektive Auswertung bekannter Fälle ist keine unabhängige Bestätigung.

Gemessene Wandzeiten: Strukturprüfung 8,714 s, erster abgebrochener Replay
3,333 s, Replay 002 8,195 s. Die Summe der ungerundeten Aufrufzeiten ist
**20,241 s**; technische Tests, unabhängige Audits, Galerie und Archivierung
sind darin nicht enthalten. CPU-Scope ist `self_plus_reaped_children`;
die CPU-Messung des Abbruchs ist unvollständig. Verschachtelte Zeiten werden
nicht nochmals addiert; die vollständigen Kostenbelege bleiben im Nachweisarchiv.

Getrennte Dateien im gemeinsamen Exportordner `pilot-closeout-001`:

| Archiv / Darstellung | Bytes | SHA-256 |
| --- | ---: | --- |
| `pilot-structure-closeout-evidence.tar.gz` | 10.436.906 | `9a28dc5359d50e71fe0cfdee776d415ea18e7b25edafa0490d4c50251a6d1a1c` |
| `pilot-structure-closeout-overview.zip` | 560.122 | `4f5843552378e166f23e2b62d9ebae8275d0b1180db8ce756bdf2e88b16e7faf` |
| `pilot-structure-closeout-full-gallery.zip` (nach Zusammenfügen) | 61.520.309 | `f9066891dac4621b1b6ec674983d15520b06f56cfc0cf5340f7dd76118b81ada` |

Der Nachweiskatalog `pilot-structure-closeout-evidence-catalog.json` hat
SHA-256 `3412649d238b14bf5f1b03324e32718ca4fea1de25a36724390d80f1913dc6cf`
und bindet 373 Nutzdateien ohne den Katalog selbst. Das Archiv enthält den
gebundenen Plan, Adapter, Referenzen, erfolgreichen Run, beide Replayversuche,
separaten Audit, Quellenarchiv und Git-Bundle sowie eine genaue Eingabeteilmenge.
Originaldateien wurden byteerhaltend gepackt; für die Archivierung liefen
keine wissenschaftlichen Operationen oder Tests erneut.

**Replayabhängigkeiten:** Der unveränderte Adapter verlangt alle 789 Dateien
des ursprünglichen flachen Auswahlexports. Enthalten sind 317 davon,
darunter Bericht und alle 156 Paket-JSONs; **472 originale PNG-, CSV- und
SVG-Dateien fehlen im Nachweisarchiv**. Ihre exakten Namen und Hashes stehen
in `input-subset/dependency-catalog.json`. Die Vollgalerie liefert originale
Panel-PNGs und Panel-CSV, stellt aber nicht automatisch sämtliche fehlenden
Dateien einschließlich SVG und zusätzlicher Summen-CSV wieder her. Ein
vollständiger Replay benötigt den vollständig restaurierten Originalauswahlexport,
die beigefügten Originalanker und ein kompatibles gesperrtes Python-Umfeld.
Die Laufzeitumgebung ist nicht mitarchiviert; Versionen und `uv.lock` sind
gebunden. Das vollständige `common.npz` ist erhalten, für die Strukturintervalle
wurden nur seine beiden Zeitachsen gelesen. Große frühere Workerarchive
werden von diesem Adapter nicht konsumiert und gehören nicht zu diesem Paket.
Das Archiv ist lesbar, aber kein allein vollständiges Replaypaket.

Die finale Darstellung stammt aus `publication-002`; `transfer-002` liefert
die Vollgalerie in drei Teilen von höchstens 24 MiB sowie den kleinen
Zusammenfügehelfer in `pilot-structure-closeout-gallery-tools.zip`.
Der Helfer prüft Teilhashes, Originalhash und ZIP-Prüfsummen. Übersicht,
Teile und Helfer sind zusätzlich bytegeprüft im gemeinsamen Exportordner
bereitgestellt. Die Übersicht enthält alle 468 Formeltexte und Strukturstatus;
unveränderte Originalkurven und vollständige Punktdaten liegen in der
Vollgalerie. Beweiszertifikate gehören zum Nachweisarchiv. Diese Darstellungen
ersetzen weder die Originalauswahlexporte noch eine unabhängige Sicherung.
Dauerhafte Ablage und geprüfte Zweitkopie außerhalb der Arbeitsumgebung
bleiben unbestätigt; frühere Archive und deren Belege gelten unverändert weiter.

### Hauptserie Manjaro 001

Der erste wissenschaftliche Lauf begann am 23.11.2026 auf
`e366f50b9cbff0e8d6dd4fc8035e0c09cdc103f7`. Laut übermitteltem
Terminalprotokoll bestanden die acht technischen N103-Zehnerworker, ihr
lesender Replay und die technischen Plotprüfungen. Alle 80 Hauptfälle wurden
vor der ersten Hauptsuche gebunden und geprüft, das Shared-Archiv beim
Schreiben mit seinem Quellbestand abgeglichen.

Der Abschnitt 200 Hz / 4 ms endete am 25.11.2026 um 06:21 Uhr MEZ.
Abschnittsstatus und Kostenbeleg stimmen bei den 25 als abgeschlossen
gespeicherten Fall-IDs überein. Der 26. Fall `signal_200_4ms-ar1-16` war
beim Abbruch in Bearbeitung, 14 Fälle waren noch geplant. Der zweite
Signalabschnitt hatte noch nicht begonnen. Der erste Abschnitt verbuchte
115.983,451 s Wandzeit. Darin sind die 1.911,689 s des abgebrochenen Falls
enthalten. Beide CPU-Messungen sind als unvollständig gekennzeichnet.

Im E64-Arm des betroffenen Falls erreichte Worker 4 alle 1.000 Iterationen.
Der Fit dauerte 255,810 s. Beim Replay des elften Kandidaten der gespeicherten
Formeltabelle war die Vorhersagereferenz an 16 der 103 Trainingspunkte zu
breit. Der Kandidat (Komplexität 19) hatte den kleinsten Trainingsverlust dieses
Workers. Eine nachträgliche Auswertung aus der ursprünglichen Formeltabelle
und den Zeitbits bestätigte den Befund. Eine unabhängige Rechnung mit
zulässigen binären Rundungen bestätigte dieselben 16 Überschreitungen.
Der frische Julia-Replay reproduzierte alle elf gespeicherten Verluste
bitgenau. Die historischen Vorhersagevektoren fehlen im Diagnosearchiv.
Für diesen Arm liegt keine freigegebene Siegerformel vor.

| Beleg | Umfang und Prüfstand |
| --- | --- |
| `main-study-manjaro-001-shared.tar.gz` | Manjaro meldete den erfolgreichen Byte- und Bestandsabgleich. |
| `main-study-manjaro-001-partial.tar.gz` | Die Rückmeldung vom 25.11. bestätigt den lokalen Byte- und Bestandsabgleich unter `results/main-study-manjaro-001/archives/`. Für das Gesamtarchiv wurden hier weder die Bytes noch ein Hash übermittelt. |
| `ar1-16-e64-member-04.tar.gz` | 191.607 empfangene Bytes, SHA-256 `b0d733dcdc95d22559a0322bc3311b25d152f7a13591b7b8c5d3c3ccce9bc066` mit Begleitdatei abgeglichen. Die Nachprüfung erfasste die Worker-Eingaben und 206 Quellenhashes, die Originaltabelle sowie verfügbare Status- und Kostenbelege. |
| `Diagnose.zip` | Separater lesender Diagnoseexport mit Originalarchiv, Auswertungsskripten, Punktdaten und Grafik der Referenzbreiten. 406.270 Bytes, SHA-256 `af3ff8043002321a5039bc602bc4ee9365e7cce065b58e7679da8f88458c3fc1`. |

Die vollständigen Fallbelege der 25 als abgeschlossen erfassten Fälle waren
im gezielten Diagnosearchiv nicht enthalten. Ihre unabhängige wissenschaftliche
Verifikation und die Hashprüfung einer dauerhaften Zweitkopie des Teilarchivs
sind offen. Die [Regel für eine künftige Hauptserie](main_study_reference_width_v2.md)
gilt ab einer eigenen Lauf-ID. Der ursprüngliche Abschnitt bleibt abgebrochen.

### Hauptserie Manjaro 002

Ausführungscommit `b13a8eef308959bffcca4cf4ffa5cc11feebf781`, [PR109](https://github.com/craexxn/ringdown-sr/pull/109).
Das Manjaro-Terminalprotokoll vom 26.11.2026 dokumentiert acht erfolgreiche
N103-Zehnerworker, deren Replay und Plotprüfung, die Bindung der 80 Fälle und
den Abgleich von `main-study-manjaro-002-shared.tar.gz` mit dem Quellbestand.
Der erste Signalabschnitt begann am 26.11. um 06:26 Uhr MEZ und endete am
27.11. um 12:36 Uhr MEZ beim Replay des zweiten E64-Workers von
`signal_200_4ms-ar1-15`.

Die monotone Fitdauer beträgt 219,586076 s, das umgebende Intervall der
UTC-Zeitstempel 213,447125 s. Die UTC-Dauer ist damit 6,138951 s kürzer.
Die native Zeitprüfung brach ab, bevor ihr eigener numerischer Uhrbeleg
gespeichert wurde. Im Zeitfenster protokollierte `systemd-timesyncd` einen
Serverkontakt. Eine rückwärtige Uhrkorrektur ist plausibel. Ein individueller
Zeitsprung und sein Auslöser sind im Journal nicht ausgewiesen.

Das übermittelte Protokoll `lauf002-pruefung-20261130-061448.txt`
(4.651 Bytes, SHA-256
`c6eaaf9e4e74f82d435acf5ed0a79ca6fa310fa9a065004771d3dab3facb38a0`)
dokumentiert die lesende Prüfung auf Manjaro mit dem ursprünglichen
Programmstand. Nach Prüfung der gemeinsamen Voraussetzungen wurden 24 von
24 Fallberichten mit ihren Kosten bestätigt und die gelesenen Originale
abschließend abgeglichen. Das Protokoll enthält für jeden Fall die
Berichtsprüfsumme. Der erste Signalabschnitt des ursprünglichen Laufs
endete mit dem Status `aborted`. Die Fortsetzung übernahm diese 24 Fälle
und berechnete weitere 16 bei 200 Hz und 40 bei 250 Hz.
[Fortsetzung auf Fallebene](main_study.md#fortsetzung-von-lauf-002)

Am 03.12.2026 liegen der Abschlussbericht und die beiden erfolgreichen
Aufrufprotokolle der Fortsetzung mit Steuerungscommit
`a1c67fc2806e2401aabf0b9a39a5eeb2a120bc0a` vor. Die separate lesende
Verifikation auf Manjaro prüfte die 80 Fälle, die Kosten und beide Archive.
316 der 320 Methodenpakete haben einen auswertbaren relativen L2-Fehler.
Bei vier Paketen griff die Regel für eine zu breite Vorhersagereferenz.
[Wissenschaftlicher Befund und Nachrechnung](main_study_results_manjaro_002.md)

| Übermittelter Beleg | Bytes | SHA-256 der empfangenen Datei |
| --- | ---: | --- |
| `lauf-002-auswertung.tar.gz` | 4.396.183 | `fc14638eb5480040aedbde28816bb35c8b30a61cc6d90922b778bc25a9e3691a` |
| `final/results.json` im Auswertungspaket | 38.272.489 | `187e059574367afb55de206c8c2ffdccd82537943710ec465cf334bcc6032c2e` |
| `main-study-manjaro-002-run-20261130-100915-5QZYP4.log` | 6.153 | `bbce0c992afd64c7904a615a196a3734a5f76baf742a55b9219c22ffd4a269f4` |
| `verify.log`, separat und bytegleich im Paket | 3.117 | `be3a34aef1e3eca35afb046d7fadae43edaf5262b5d967ab9c9ba5c2f0d52cfc` |

Die beiden mitgelieferten Prüfsummendateien nennen
`a56234cc474862fdb3a4373696eb9e6712fb6375f3e789145c2648ae31b6272a`
für `continuation.zip` und
`c314e22dabe0258c6885eb497465d50cf0aa120844742244252c19af6dd633fc`
für `main-study-manjaro-002-shared.tar.gz`. Der Abschlussbericht bindet
dieselbe Shared-Prüfsumme. Die vollständigen Archivdateien liegen auf dem
Ausführungsrechner. Ihr Byteabgleich ist im Manjaro-Protokoll belegt.
Die dauerhafte Ablage und eine geprüfte zweite Kopie sind offen.

Für den [Export des technischen Vorlaufs](thesis_export.md#technischen-vorlauf-002-lokal-einbinden)
bindet `source_receipt.technical_report_sha256` in `final/results.json`
den Einzelbericht `main-study-manjaro-002/technical/completion/assessment_report.json`
mit SHA-256 `78151ca29a0a3392bcbd1f1709304550aea65bbdebe01c2b559489f0e63fb050`.
Diese Identität kann unabhängig von einer Übertragung des Shared-Archivs
geprüft werden.

Die separate nachträgliche Familienprüfung vom 03.12.2026 schließt alle 284
ursprünglich ungeklärten vollständigen Formeln als exakte einzelne Ringdowns
aus. Einschließlich der 32 ursprünglichen Ausschlüsse ergibt das 316/316
ausgewählte Nichtmitglieder bei vier Paketen ohne Formel. Zwei voneinander
getrennte Intervallrechnungen prüfen die in `final/results.json` gebundenen
Originalbäume. Mitgeliefert sind eine Tabelle aller 320 Pakete, die exakten
Intervalle, Kontrollfälle, die Prüfskripte und ein Kurvenbeispiel.
Das geprüfte Nachweispaket `hauptserie-002-familienpruefung.zip` umfasst
499.709 Bytes und hat SHA-256
`18dfec5009e3a44f9f95e5703bfffb7af3cc6e163f7e477396d9c3ad9d5fdfb9`.
Seine zweite Archivkopie ist offen. [Methodik und Aufschlüsselung](main_study_results_manjaro_002.md#nachträgliche-zuordnung-der-284-ursprünglich-ungeklärten-formeln)

### Hanford O3b Segmentprüfung 001

Das am 12.12.2026 auf Manjaro erstellte Paket
`hanford-segmentpruefung-20261212-071029Z.zip` umfasst 15.693 Bytes,
SHA-256 `492be65a3b2e0778a30e6933cf5d85723b36757e5da69ef96ee5383206b69a06`.
Es enthält die acht originalen GWOSC-Segmentantworten zum Produkt
`O3b_4KHZ_R1` und den mitgelieferten Befund. Alle acht Eingabeprüfsummen
wurden geprüft. Die nachgerechnete Schnittmenge umfasst 295 s und 32 s.
Das separate Paket `h1-o3b-katalogabgleich.zip` mit versionierten
Katalogständen, Prüfskript, GPS-Tabelle und Quelleninventar umfasst
170.378 Bytes, SHA-256
`035c06fd120abf24d4d0c8c03ab19579bf0f5922724ba86627c68eb7cf9aa9ef`.
Es wurde hier aus Katalogkopien erstellt. Die anschließende Messdatenprüfung
ist unten dokumentiert. Eine unabhängige dauerhafte Zweitkopie der
Pakete ist offen. [GPS-Intervalle und Einordnung](hanford_o3b.md#ergebnis-der-acht-segmentmasken)

### Hanford O3b Messdatenprüfung 001

Das am 12.12.2026 auf Manjaro erstellte Paket
`hanford-messdaten-20261212-075225Z.zip` umfasst 10.344.741 Bytes,
SHA-256 `886a6ebe7f7b57df31145c43d8775ab7e03c8288733e20ab8b0433967e91b373`.
Das Manifest bindet die oben dokumentierte Maskenprüfung und nennt die
Quell-URLs und Prüfsummen der beiden vollständigen GWOSC-Dateien.
Alle sechs übertragenen Arrays und 2.616 geforderte Sekundenbits wurden
hier gegen die jeweiligen Belege geprüft. Ein erneuter Abruf der vollständigen
HDF5-Dateien war in der Auswertungsumgebung gesperrt (HTTP 403). Deren
Vollhashes sind Angaben aus dem Manjaro-Abruf.

Das Auswertungspaket `hanford-rauschpruefung-001.zip` umfasst 734.562 Bytes,
SHA-256 `1d3e1a824dfa47e9c31b843f37694de8e5bc37f0691dc362157fbdb48114e0b4`.
Es enthält den
Integritätsabgleich, die Zeit- und Spektraldiagnosen mit Abbildungen und
Punktdaten sowie beide Rasterprüfungen der geschätzten Kovarianz.
Die 31 Einzelprüfsummen wurden verifiziert. Eine Wiederholung aus den beiden
Eingabepaketen reproduzierte alle 16 erzeugten Ergebnisdateien bytegenau.
Die Messdaten stammen aus zwei Abschnitten, die E64-Gewichtungsprüfung
aus einem. Es gab keine wissenschaftlichen Suchstarts. Eine unabhängige
dauerhafte Zweitkopie ist offen. [Methoden, Einzelwerte und Folgerung](hanford_o3b_rauschpruefung.md)

### Hanford O3b Technischer Vorlauf 001

Am 12.12.2026 wurden in der Cloud die [registrierten Kontrollen](hanford_o3b_vorlauf_001.md)
für beide Fensterlängen und alle vier gepaarten Amplitudenschätzungen
auf dem oben gebundenen Messdatenarchiv abgeschlossen. Für Protokoll und
benutzte Projektmodule gilt `b4a184de59dad1fdbf0e59c7a3171c2a6ea08147`.
Der externe Treiber und die unabhängigen Prüfroutinen liegen mit allen
Punktdaten und Abbildungen im Paket `hanford-vorlauf-001.zip`,
144.497 Bytes, SHA-256
`792838637c36274605ef129aa811740f9f8f7f8e8ac46a69c86414231793c9fd`.
Die erste Rechnung dauerte 0,260 s bei 0,258 CPU-s ab der Datenprüfung
bis zur Berichtsausgabe, ohne Importe, Gegenrechnung und Plot.
Es gab zwei technische Injektionen bei vorgegebener Form und null freie
Suchstarts. 23 interne Prüfsummen und der ZIP-Inhalt sind geprüft.
Die Wiederholung reproduzierte sieben Ergebnisdateien einschließlich PDF
bytegenau. Der Zeitnachweis enthält eigene Messzeiten. Die dauerhafte
Zweitkopie ist offen. [Befund und nachträgliche Plausibilitätsprüfung](hanford_o3b_vorlauf_001_befund.md)

### Hanford O3b Freie Formelsuche 001

Am 12.12.2026 wurden in der Cloud alle acht [technischen Suchen](hanford_pysr_technical_001.md)
auf den beiden Injektionen des vorherigen Vorlaufs abgeschlossen. Die Festlegung
`cf50c2ae6f19df589de09a6f3f4b4b9d6a7ba8f6` ging dem ersten Suchstart voraus.
Ausführungsstand des Projekts war `475d5e0fb8405382e0bc0c496c1c1573fa426a23`.
Der externe Treiber `code/technical.py` hat SHA-256
`8dde407caa960cf576df09d5f359f7b4800c0c91d4584c9e26fa117f599e0053`.
Das Paket `hanford-pysr-001.zip`, 4.399.328 Bytes, SHA-256
`da38500ac646a860203d2ec6b1cc77061e7167ecd390a438dea8e9e5b4ad5b87`,
enthält Eingaben, Originalworker, Prüfroutinen, getrennte Auswertung,
Originalformeln, Punktdaten und den PDF-Bericht.

Alle acht Worker mit je zehn Iterationen endeten ohne Ausfall oder Ersatz.
Die Summe der überlappenden Workerzeiten beträgt 2.771,053 s bei 723,360 CPU-s.
Von der ersten Startmarke bis zum letzten gespeicherten Workerabschluss
vergingen rund 713 s. Eine Gesamtmessung einschließlich Vorbereitung,
Nachprüfung und Archivierung liegt nicht vor. Das lesende Projektreplay und
die separate Nachrechnung am entpackten Archiv bestätigten die 40 Kandidaten.
Alle 32.776 zusätzlichen Rasterpunkte und 277 internen Prüfsummen sind geprüft.
Die Wiederholung der Auswertung reproduzierte Kennzahlen, Punktdaten,
Intervallprüfung und Verlusttabelle bytegenau. Es gab keine wissenschaftlichen
Viererpakete. Die dauerhafte Zweitkopie steht aus.
[Befund und nachträgliche Diagnosen](hanford_pysr_technical_001_befund.md)

### Hanford O3b E64-Budgetvergleich 001

Am 12.12.2026 endeten in der Cloud vier E64-Entwicklungspakete mit
16 von 16 abgeschlossenen Suchen zu je 1.000 Iterationen. Der
[Vergleich](hanford_e64_budget_001.md) nutzt den Entwicklungszeitpunkt
des technischen Vorlaufs. Festlegung vor dem ersten Start auf
`83732078f0535847ea77223bcbf7c61c6080c9c9`, ausführbarer Projektstand
`0879ee6ffa780cabff090887526da4cef9533185`. Der vorab gebundene externe
Treiber `code/budget.py` hat SHA-256
`ee82d57c4ba39f0fc0cd48fa06cb0f5996c0b18403e845d4676345db68edb99f`.
Alle fünf Programme im Archiv entsprechen der Git-Kopie auf
`ecb0569a3cc06004d5cd15f1efbced0e1cb8ea40`.

Das Paket `hanford-e64-001.zip`, 15.079.229 Bytes, SHA-256
`0d07cb156c68affe43ca6329f8abff21b3aacb5f3753dd492a0c3b94d8e8d8ef`,
enthält Eingaben, Originale, Berichte, vollständige Formel- und Punktdaten
sowie die getrennte Nachrechnung. Alle Worker endeten mit Rückgabecode 0,
alle vier Pakete mit Erfolg. Der übergeordnete Shell-Aufruf lieferte aus
ungeklärter Ursache Code 1. Es gab keine Ersatzstarts. Vom ersten Start
bis zum letzten Paketende vergingen 2.367,510 s bei 8.201,291 s
überlappender Workerzeit und 8.024,171 CPU-s der Worker. Auswertung und
Archivierung sind darin nicht enthalten. Am entpackten Archiv wurden die
564 internen Prüfsummen, die vier Pakete und 255 Kandidaten verifiziert.
Die Wiederholung reproduzierte alle zehn Ergebnisdateien einschließlich
Prüfbericht und PDF bytegenau. Die dauerhafte Zweitkopie steht aus.
[Befund und nachträgliche Fehlerzerlegung](hanford_e64_budget_001_befund.md) ·
[Prüfanleitung](hanford_e64_budget_replay.md)

### Hanford O3b Vorverarbeitung 001

[Festlegung](hanford_preprocessing_001.md) auf
`94aeec545e1ac87caaf9351291d07af9ea15bcaf`. Am 12.12.2026 wurden auf
`279de880f110fda960ec7d870a53cbad30a9b91c` in der Cloud drei Verfahren
an je 128 signalfreien Kontrollzeiten für beide Fensterlängen geprüft.
Das [Messdatenarchiv](#hanford-o3b-messdatenprüfung-001) und die sechs
Arrayprüfsummen wurden abgeglichen. Die elf Freigaben sind in allen drei
Datenrollen durchgehend gesetzt. Alle sieben Kovarianzschätzungen und
768 Kontrollzeilen sind rechnerisch bestätigt. Bei der linearen Vorhersage
liegen Q/N und die drei mittleren z² in beiden Fenstern über den
Orientierungsgrenzen. Keine Injektion und keine Suche.

`hanford-preprocessing-001.zip`, 2.023.536 Bytes, SHA-256
`0f3a5aaffcbe7e9801520a972818b698860b78a0a47de97de9fcb8812aa5037d`,
enthält die Festlegung, Programme, Ergebnismatrizen, Plotdaten, Grafik
und den unabhängigen Prüfbericht. Die separate Übersicht beruht auf
`9302f492d2d1b5f53a0293828e58f1878001f17e`. Gemessen wurden 1,726 s
Laufzeit und 1,714 CPU-s einschließlich PDF, ohne Importe, Gegenrechnung,
Übersicht und Archivierung. Die 17 internen Prüfsummen wurden nach dem
Entpacken bestätigt. Die Gegenrechnung am entpackten Ergebnis reproduzierte
den Prüfbericht bytegenau. Die dauerhafte Zweitkopie steht aus.
[Befund und offene Entscheidung](hanford_preprocessing_001_befund.md)

### Hanford O3b Vorverarbeitung 002

[Festlegung](hanford_preprocessing_002.md) auf
`8a75ef4f275d0754a9dfa7ea221820855a078bc0`. Am 12.12.2026 auf
`04d9e4057e9aef86a2f03298aa3850a3341e63ec` in der Cloud ausgeführt
und unabhängig nachgerechnet. Das [Messdatenarchiv](#hanford-o3b-messdatenprüfung-001)
und die elf Freigaben der drei Rollen wurden erneut geprüft. Die 256
linearen Referenzzeilen und ihre Schätzungen stimmen exakt mit dem
[Archiv 001](#hanford-o3b-vorverarbeitung-001) überein. Alle 13 Schätzungen,
974 blockweisen Trainingsresiduen und 512 Kontrollzeilen sind bestätigt.
Alle geplanten Rechnungen abgeschlossen, keine Ausfälle oder Abbrüche.
Vier von 14 Warnschwellen der blockweisen Schätzung verletzt. Keine
Injektion und keine Suche. [Befund und Entscheidung](hanford_preprocessing_002_befund.md)

`hanford-preprocessing-002.zip`, 8.102.412 Bytes, SHA-256
`bfa407ae766aa95c4d56d4b13fdfbef61afa7f107bb9eb0f010b33488b1d1842`,
enthält Programme, Festlegung, Befund, PDF, Plotdaten, Matrizen,
Einzelwerte und Prüfbericht. 1,377 s Laufzeit und 1,367 CPU-s nach
Importen einschließlich Grafik und Herkunftsabfrage. Der gesamte
Aufruf über uv dauerte 2,497 s, die Gegenrechnung separat 1,822 s.
Die Verpackung und Archivprüfung sind darin nicht enthalten.
Alle 15 Prüfsummen wurden nach dem Entpacken geprüft und der Prüfbericht
bytegenau reproduziert. Das Paket liegt im Cloud-Export. Die dauerhafte
Ablage und Zweitsicherung stehen aus.

### Hanford O3b Fallstudie Vorprüfung 001

Am 15.12.2026 auf `d1755aa82bfa586d7a00f6419ddcf93e6a367413`
in der Cloud ausgeführt. [Plan](hanford_case_study_001.md) und
[technische Prüfung](hanford_case_preflight_001.md) verwenden das
[Messdaten-ZIP](#hanford-o3b-messdatenprüfung-001) und das
[E64-ZIP](#hanford-o3b-e64-budgetvergleich-001) mit geprüften SHA-256.
Der erste Abgleich brach bei der 200-Hz-Injektion ab (2,771 s äußerer
Aufruf). Mit dem dokumentierten CPU-Profil stimmen alle historischen
Eingaben bitgenau. Acht analytische Referenzen am Entwicklungszeitpunkt,
keine Ausfälle im abgeschlossenen Durchgang. Alle 224 Suchen stehen aus.

`hanford-case-preflight-001.zip`, 93.778 Bytes, SHA-256
`f717595716a44bc089688b9844275f2830b2f312dce78ead9563f750e2c20ffd`,
enthält Prüfbericht, Laufzeitbeleg, PDF, CSV und `SHA256SUMS`. Die
Prüfung einschließlich Grafik und Herkunftsabfrage dauerte 0,953 s
und 0,940 CPU-s nach Importen, ohne Schreiben und Verpacken.
Die lesende Nachprüfung dauerte separat 3,075 s über uv. Die drei
Ergebnisdateien wurden bytegleich reproduziert und alle vier
Prüfsummen im ZIP bestätigt. Das Paket liegt im Cloud-Export.
Dauerhafte Ablage und unabhängige Zweitsicherung stehen aus.

### Hanford O3b Fallstudie Technik Cloud 001

Am 15.12.2026 auf `496ae26a50213f51f9b68fedba7de6f06823a861`
mit dem [Plan](hanford_case_study_001.md) aus
`f1ccddf4a1839df52c617fe2879395b6fd45e3e6` ausgeführt.
Die [Vorprüfung](#hanford-o3b-fallstudie-vorprüfung-001) benennt beide
Eingabearchive. Nur die Entwicklungsinjektion bei GPS 1260703630.
Je ein Worker mit zehn Iterationen für beide Signale, je zwei Längen
und Gewichtungen. Alle acht ausgewählten Formeln und die Eingaben
wurden lesend geprüft. Alle acht Rückgabecodes waren null. Keine
Unterbrechung der Worker. Der äußere Cloud-Aufruf endete bei der
anschließenden Anzeige der beiden Protokolle mit Code 1. Die lokale
Version von `tail` wies `tail -1` mit zwei Dateinamen zurück. Der
korrigierte Aufruf `tail -n 1` zeigt für die Technik und die separate
Verifikation jeweils `completed`. Diese Loganzeige ist kein Bestandteil
des Manjaro-Starters. Die technischen Ausgaben dienen ausschließlich
dem Funktionstest. Die sieben wissenschaftlichen Fenster blieben für
die [lokale Ausführung auf Manjaro](hanford_case_manjaro.md) reserviert.

| Messung | Sekunden |
| --- | ---: |
| Technischer Aufruf der Steuerung | 738,850 |
| CPU des Aufrufs einschließlich abgeholter Prozesse | 736,147 |
| Darin enthaltene Summe der Workerzeiten | 724,147 |
| Darin enthaltene Summe der Fitzeiten | 450,265 |
| Getrennte lesende Abschlussverifikation | 9,955 |

1.375.442 Verlustaufrufe während der Fits. Die Steuerungsmessung
beginnt nach dem äußeren Python-/Julia-Launcher und den Importen.
Sie umfasst die Kalibrierung, acht Referenzen, Worker, Grafik und
Archivierung. Der Cloud-Lauf verwendete die gebundene Umgebung mit
einer CPU und dem NumPy-Profil der Vorprüfung. Die Protokolle enthalten
auch die getrennten Phasenzeiten. Einrichtung, zusätzliche Gegenrechnungen
und Verpackung der Belege sind in der Steuerungsmessung nicht enthalten.

Auf `5cff0c289aa23fe57f57a5356d5916c26630f7f2` bestätigte die
[Gegenrechnung](../scripts/check_hanford_technical.py) alle 33
Kandidaten, die Auswahl aus den nativen Verlusten, die Eingabepaarung
und die Kosten. Für die 0,246 s dauernde Nachrechnung wurden die
gewichteten Verluste direkt mit einem linearen Gleichungssystem
berechnet. Größte absolute Verlustdifferenz 5,83 × 10⁻¹¹, größte relative
Differenz bei positivem Verlust 4,17 × 10⁻¹¹. Größte absolute Abweichung
bei den vorzeichenoffenen Amplitudenschätzungen 2,35 × 10⁻¹² in Einheiten
von 10⁻²⁰ Strain. Keine Änderung der Auswahl oder der Prüftoleranzen.

Die ursprüngliche zusätzliche Kostenprüfung konnte achtmal 0,1 s
durch sequenzielle Addition anders runden als die Python-3.12-Summe
des Berichts. Sie verwendet nun dieselbe Summierung mit unveränderter
exakter Prüfung. Ein weiterer Regressionstest zeigte, dass die
Normierung vor der Subtraktion eine Differenz benachbarter
Gleitkommawerte auslöschen konnte. Die späten und randbezogenen
Kennzahlen verwenden nun die Zweierpotenzskalierung des Hauptfehlers.
Die [erneute Bewertung der Originalausgaben](../scripts/verify_hanford_technical_001.py)
dauerte 6,622 s. Bei 13 von 56 geprüften Hilfswerten
änderte sich die Rundung, maximal absolut um 5,68 × 10⁻¹⁴.
Alle übrigen Bewertungsfelder und alle 24 Grafik-, Formel- und
Plotdatendateien stimmen bytegenau. Keine Neusuche. Die ursprünglichen
Dateien bleiben auf dem Stand des technischen Aufrufs erhalten.

| Datei | Bytes | SHA-256 |
| --- | ---: | --- |
| `hanford-case-technical-cloud-001.zip` | 4.374.105 | `cea6978a60ee5ed4bf8a37724e38cab00449c16520eac1e908a55ff094351455` |
| `hanford-case-technical-cloud-001-auswertung.tar.gz` | 2.109.659 | `283ff6236b2341fc619e2399a5c164202df18522cdc72ca01f5295fbe8e76026` |
| `hanford-case-technical-cloud-belege.zip` | 863.485 | `bb86f7cf90886021ceb52b93bfc67f59df27d75df42129e415854b4aa729b599` |

Die beiden Laufarchive wurden aus dem Ergebnisverzeichnis bytegleich
nachgerechnet. Das ergänzende Belegpaket enthält auch die Aufrufprotokolle,
die Gegenrechnungen und die acht unveränderten Grafikseiten in einer
gemeinsamen PDF. Ablage im Cloud-Export. Dauerhafte Sicherung und
unabhängige Zweitkopie stehen aus. Die technische Prüfung auf Manjaro
muss den dortigen Ausführungscommit und die lokale Umgebung verwenden.

### Hanford O3b Fallstudie Manjaro 001

[Ergebnisse und Nachrechnung](hanford_case_results_manjaro_001.md) ·
[Plan](hanford_case_study_001.md) · [Laufweg](hanford_case_manjaro.md)

Am 15. und 16.12.2026 auf `166d944141b63e84acaf58e69b8a074c5c0cb2c9`.
Eingaben aus der [Messdatenprüfung](#hanford-o3b-messdatenprüfung-001)
und dem [Entwicklungsversuch](#hanford-o3b-e64-budgetvergleich-001).
Die technische Abnahme auf Manjaro ergab acht von acht Ausgaben am
Entwicklungspunkt. Wissenschaftlich 56 abgeschlossene Paketversuche,
224 Starts und 55 ausgewählte Formeln. In Block 6 bei 250 Hz und
50 ms blieb E64 wegen der Referenzbreite ohne Auswahl. Beide Läufe
wurden auf Manjaro lesend verifiziert. Die Zeit- und Kostenangaben
einschließlich des fehlenden Pakets stehen im Ergebnisbericht.

| Datei | Bytes | SHA-256 |
| --- | ---: | --- |
| `hanford-case-technical-manjaro-001.zip` | 4.381.436 | `25f15afe987695b47049dc7b6c7d8e1822afe045b64c0460778f837348b14d1f` |
| `hanford-case-technical-manjaro-001-auswertung.tar.gz` | 2.110.070 | `6b3c9e754726832e45395392a7a979db217adcc54ef1fb92f5e69adfe3c2a07e` |
| `hanford-case-manjaro-001.zip` | 152.943.235 | `6000145eadc3a78537d9250ff9611f12ec6a2e9f68f20782df84dca4d7435f19` |
| `hanford-case-manjaro-001-auswertung.tar.gz` | 15.208.286 | `211856b46c3b11d5b6218e7a9fdb1ba806361ddae6298495b8e125710f66f222` |
| `hanford-uebergabe-IWcbIY.tar.gz` | 17.314.405 | `a6774f6adb6ff6acce8a24ff6fc15a692913c3425fc979daf26f61f22ae81999` |
| `hanford-case-001-nachpruefung.zip` | 21.503.653 | `d6df7c3559fd74a994a178bdeeaaa43c77e4029b5535bba7100fd59599e32ca8` |

Die Übergabe enthält beide Auswertungspakete, alle vier Prüfsummendateien,
Commit, Umgebungs- und Laufprotokolle sowie die technische Gegenrechnung.
Beide Auswertungspakete wurden am 17.12. byteweise geprüft, die
Voll-ZIPs nur anhand der Prüfsummendateien und Manjaro-Protokolle
abgeglichen. Der getrennte Cloud-Export der Nachprüfung auf
`b98c385681b53e129aea846443732a8ead2e5b78` enthält das unveränderte
wissenschaftliche Auswertungspaket, die 57 zusammengeführten Originalseiten,
die Übersicht mit Plotdaten, die Nachrechnungen und `SHA256SUMS`.
Die ergänzenden Intervallnachweise ändern keine Auswahl.
Die Vollarchive liegen laut Laufbelegen auf Manjaro. Dauerhafte
Archivablage und unabhängig geprüfte Zweitkopien sind offen.

### Synthetische Ergänzungsserie Manjaro 001

Am 12.12.2026 ist der Lauf `main-study-matrix-manjaro-001` mit beiden
Aufrufprotokollen belegt. Der registrierte Ergänzungscontroller ist
`1ef9622f0ba245ec1618233785b2c0d3929365ea`, der wissenschaftliche Stand
`b13a8eef308959bffcca4cf4ffa5cc11feebf781`. Die Registrierung bindet
den ursprünglichen 002-Bericht mit der hier bereits dokumentierten
Prüfsumme. Von 800 geplanten Paketen sind 160 übernommen und 640 neu.
Die lesende Verifikation auf Manjaro schloss die Kontrolle von Bericht,
Galerie, Quellen und Archiv ein. [Auswertung und Nachprüfung](main_study_matrix_results_manjaro_001.md)

| Beleg | Bytes | SHA-256 |
| --- | ---: | --- |
| Geprüfter Transfer `matrix-auswertung.tar.gz` | 14.755.627 | `e91865fc853a9fbc676bb4e922b2ae8f73883a980ec8c6077832633d06bb9ff8` |
| Empfangener Abschlussbericht `final/results.json` | 102.860.678 | `a4693ae14ef9ebb92d7867c2d66a570b3955e765d7b89785678cab53331920b1` |
| Originalarchiv `matrix-supplement.zip`, laut empfangener Prüfsummendatei | im Transfer offen | `a9c6ded71e0375912bccf3d8d2497ff5f37b6410b5937f03a2bbf2f0a0c0994e` |

Die elf regulären Dateien im Transfer enthalten die Registrierungen und
Aufrufprotokolle. Das vollständige ZIP, die beiden 002-Originalarchive
und die vollständige Galerie lagen hier zur erneuten Rohdatenprüfung
nicht vor. Eine unabhängig geprüfte dauerhafte Zweitkopie steht aus.

### Synthetische Fensterpaarung 001

Am 12.12.2026 wurden in der Cloud die oben verzeichneten Transfers
[der Hauptserie](#hauptserie-manjaro-002) und
[der Ergänzung](#synthetische-ergänzungsserie-manjaro-001) auf
`875c83fb060443a6dec65e400f3c83f2d28572cd` erneut geprüft.
Alle 320 Eingabehashes aus 002 sowie 240 Bindungen am gemeinsamen
Referenzpegel der Ergänzung wurden nachgerechnet. Die ersten 103 Werte
stimmen in allen 80 verlängerten Eingaben bitgenau. Keine neuen Suchen,
keine Abbrüche der Vorprüfung. Vier frühere Ausfälle der 240 betrachteten
Pakete bleiben erhalten. [Befund und Grenzen](window_pairing_001.md) ·
[Versuchsplan](synthetic_window_comparison.md)

`synthetic-window-pairing-001.zip`, 185.483 Bytes, SHA-256
`ed54099f5ae5920fe8f36821f221ab7361b7c6f2b9ab35056e64816a2d5ed50a`.
Das Paket enthält Prüfprogramme, Einzelnachweise, Bericht, Gegenrechnung
und die Grafik mit Plotdaten aus der Fassung
`eb4b0178041a877680f9716d156eeba36ecddee4`. 65,584 s Laufzeit und
65,495 CPU-s nach Importen bis zur Herkunftsabfrage. Der vollständige
Prüfaufruf über uv dauerte 67,317 s, die Gegenrechnung separat 6,146 s.
Grafik, vorbereitende Einzelkontrollen und Archivierung sind darin
nicht enthalten. Nach Entpacken alle 13 Prüfsummen bestätigt und die
Gegenrechnung bytegenau reproduziert. Ablage im Cloud-Export,
dauerhafte Ablage und unabhängige Zweitsicherung offen.

### Synthetischer Fenstervergleich Manjaro 001

Phase 7, Ausführung am 13.–14.12.2026 auf
`9b5719a23642ecd851a5495a32048cbc6e7fda9f` nach PR123.
[Plan](synthetic_window_comparison.md) · [Paarungsbeleg](#synthetische-fensterpaarung-001) ·
[Ablauf](window_comparison_manjaro.md) ·
[Befund und Prüfweg](window_comparison_results_manjaro_001.md)

Zwei technische Kontrollstarts, dann 320 wissenschaftliche Starts
mit bekannter Kovarianz. Alle 80 Pakete über 50 ms im ersten Versuch
abgeschlossen. 79 auswertbare lange und 78 historische kurze Formeln
ergeben 77 vollständige Paare. Beim neuen Ausfall greift die Breitenregel
in Block 12 bei 250 Hz unter AR(1). Die Workerzeit der neuen Pakete
beträgt 138.199,58 s einschließlich des Ausfalls. Der Befund trennt die
Kosten von Vorlauf, Quellenprüfung, Suche und Abschlussprüfung.

| Originalbeleg | Bytes | SHA-256 |
| --- | ---: | --- |
| `window.commit` | 41 | `b301acfd362763cf68dd66eb1e9f303a5ff4c64634708f7b5f79df22b95204f6` |
| `window-manjaro-001-run-20261213-051153Z-7jfnfq.log` | 72.826 | `2bdcab8d0ab038ece38ba62c7e0a2717ae831dc52ff80e54539d556acf706660` |
| `window-technical-manjaro-001.zip` | 926.128 | `abd6b4cd0056bd3c2df8eae43f22a121e0d3ead5deff9f1451f935291bae64f4` |
| `window-technical-manjaro-001-auswertung.tar.gz` | 548.976 | `dcf085bd8650d5f4857ef2eb9a227ee3fdc3840227c15d22c9f800a094dab511` |
| Technik, `final/results.json` | 332.872 | `184aaaa06e5c6b05d370e81c17fb445766b9235416dfd1c4f190a8e16ad04766` |
| `window-manjaro-001.zip` | 227.313.051 | `ee4a93d4569fbf809287c34a1050bd12606500cdede27c82591b75219145bced` |
| `window-manjaro-001-auswertung.tar.gz` | 37.485.230 | `d325b20139914e64c5815f18dd149f8dc7a4854dcdd69f66fe017ce370142896` |
| Wissenschaft, `final/results.json` | 25.515.107 | `009c98c8984105e5810544b38ed8d26b8c85ef5d8228071b1f9d4ec151456f41` |

Am 15.12.2026 alle vier Prüfsummendateien mit dem Aufrufprotokoll
abgeglichen. Die ZIP-Größen und Prüfsummen stammen aus den Quittungen
von Manjaro. Die vollständigen ZIPs lagen in der Cloud nicht vor.
Die beiden Teile `.part-0000` und `.part-0001` ergeben zusammen den
unveränderten wissenschaftlichen Transfer. Beide komprimierten Transfers
und alle 9 bzw. 485 internen SHA-256 bestätigt. Der wissenschaftliche
Transfer enthält die Originalplots mit Formeln und CSV samt Ausfällen.
Die wissenschaftliche Registrierung hat SHA-256
`d24498f2f6917e8dac50bb320dc4c5cb70a23db9cc821ff9aebbdedc36d628fb`.

Die [Nachprüfung](../scripts/check_window_transfer.py) auf
`d0260e206a552963c40f618f61685c9e89c75b81` reproduziert mit den beiden
historischen Transfers die Bewertungen und alle Plotdateien. Der
vollständige Prüfaufruf über uv einschließlich der nachträglichen
Rang- und Nennerprüfungen dauerte 101,816 s. Die Kontrollrechnungen
aus Plotdaten und Originalbäumen sind getrennt ausgeführt. Die
ursprüngliche Kandidatenauswahl ist nur auf Manjaro anhand der
Workerverzeichnisse überprüft. Keine neue Suche.

Das getrennte Prüfarchiv `window-manjaro-001-nachpruefung.zip`
(1.052.897 Bytes, SHA-256
`0e2c9c66c3dd4a99e9f849ece768b938982742678abded118d60a8f808b82793`)
enthält die vier Prüfprogramme auf
`17435eec565a482f6f0530605f920b269d4051db`, die maschinenlesbaren
Nachweise, beide Gegenrechnungen, die Differenzgrafik und zwei
Fallbeispiele einschließlich unveränderter PDF-, CSV- und Formeldateien.
Alle 22 internen Prüfsummen im erzeugten ZIP bestätigt. Ausgaben der
beiden separaten Prüfer bytegleich mit den unabhängigen Kontrollrechnungen.

Die Lesefassung `window-manjaro-001-kurzbefund.pdf` (549.030 Bytes,
SHA-256 `2b6737d1fc604ae625ff7565248ff64840e5c5e11b162bba8715efb107e19b01`)
verbindet eine Seite Kurzbefund mit den fünf Originalgrafiken aus der
Nachprüfung. Ablage beider Dateien im Cloud-Export. Dauerhafte gemeinsame Ablage und zweite
unabhängige Sicherung der Originale und der Nachprüfung bleiben offen.

### Synthetischer Fenstervergleich Technik

Phase 7, 12.12.2026. Der [Manjaro-Ablauf](window_comparison_manjaro.md)
bindet den [Plan](synthetic_window_comparison.md) auf
`ab96ea54bacf808618c22e584dec73319b1d4ffc`. Die lesende Kontrolle der
beiden Transfers reproduzierte die 80 K-Bewertungen der kurzen Suche
einschließlich der zwei fehlenden Ausgaben. Die alten Rohverzeichnisse
liegen nur auf dem Ausführungsrechner vor. Der vollständige Abgleich
mit den historischen Prüfern und alle 320 wissenschaftlichen Starts
folgten beim [Manjaro-Lauf](#synthetischer-fenstervergleich-manjaro-001).

Die Cloud-Vorläufe nutzten ausschließlich die zwei technischen
AR(1)-Fälle mit je einem Start über zehn Iterationen auf 205 Messpunkten.
Die erste Umgebungsprüfung scheiterte am nicht beschreibbaren
Standarddepot, die zweite an der automatischen Bibliothekssuche von
PythonCall. Mit dem vorhandenen Julia-Depot und dem expliziten Pfad zur
Bibliothek des gebundenen Python-Interpreters über `JULIA_PYTHONCALL_LIB`
bestand die Prüfung. Keine Änderung der Versionen oder Suchparameter.

| Lauf | Commit | Aufruf in s | CPU in s | davon Workerzeit in s¹ | Separate Verifikation in s |
| --- | --- | ---: | ---: | ---: | ---: |
| 001 | `c284a0e49b4fbf8f44381bcc7329b48c2251d06d` | 193,854 | 191,954 | 188,192 | 3,894 |
| 002 | `937f7b3d9ccf283d50a8103cd7d7c30cddd1fab8` | 173,163 | 172,021 | 167,919 | 4,736 |

¹ Summe der beiden Worker-Wandzeiten, in der Aufrufdauer enthalten.
Zeitgrenzen der Messung sind Eintritt und Austritt der Controlleroperation.
CPU umfasst den Prozess und abgeholte Kinder. Installation,
Umgebungsprüfungen, äußerer Launcher und zusätzliche Gegenrechnungen
sind darin nicht enthalten.

- **001 ohne Abnahme.** Beide Worker beendeten ihre Suche und die
  Verifikation gelang auf dem damaligen Stand. Im ersten Worker meldete
  Julia jedoch einen Ladefehler von `SymbolicRegressionPythonCallExt`.
  Der Controller sperrt bei diesem Fehler inzwischen die Fortsetzung.
- **002 technisch bestanden.** Beide Worker ohne diesen Fehler, separate
  Nachrechnung von Kandidaten, Auswahl, Plotdaten, PDF und Archiven.
  Die Auswahl stimmte in beiden Läufen überein. Für die zwei bzw. fünf
  Kandidaten bestätigt die [AR(1)-Gegenrechnung](../scripts/check_window_innovations.py)
  die Auswahl. Maximale absolute Differenzen über beide Fronten
  von 002 betragen 7,11 × 10⁻¹⁵ bei den geweißten Residuen und
  2,67 × 10⁻¹⁵ beim Verlust. Keine Änderung der Prüfschwellen.
  Die technischen Formeln und Fehler dienen keiner Methodenentscheidung.

Beide ZIPs im Cloud-Export. Nach Entpacken je 72 interne Datei-Prüfsummen
bestätigt. Dauerhafte Ablage und unabhängige Zweitsicherung offen.
Die jeweiligen Übertragungspakete enthalten nur Registrierung und
Abschlussauswertung sowie die interne Prüfliste.

| Archiv | Bytes | SHA-256 |
| --- | ---: | --- |
| `window-technical-cloud-001.zip` | 926586 | `f36a57f2a7c9b5f8e5d57507127480c676942df9c8b200eecde95404ded6f2a3` |
| `window-technical-cloud-001-auswertung.tar.gz` | 549196 | `5d3b507adc141e56deaa1694a024919ce388c61226ef4178ba401e861231efb7` |
| `window-technical-cloud-002.zip` | 924841 | `76f64ca5d4f7bb18a518e95a4061eb47a2b530044982250b8f5b4e025d98dd67` |
| `window-technical-cloud-002-auswertung.tar.gz` | 548825 | `4a6653682de9944ac05d3b0bba44ecf6bb0d0304e8ffd98f814d9414a846bfc6` |

### Technische Hauptserienabnahme vom 23.11.2026

Der [Laufweg samt Entwicklungsabnahme](main_study.md#technische-entwicklungsabnahme)
gehört zu [PR107](https://github.com/craexxn/ringdown-sr/pull/107),
Leitfadenphase 7. Plan und vollständige Seedtabelle sind vor Beobachtungen an
`126b39e311eceeb12102cf09e6da57deb735025b` gebunden; tatsächlicher sauberer
Ausführungscommit beider Cloud-Vorläufe ist
`7fa2a45f55d3084dee16baf6952ed7053605f953`.

- `main-study-development-001`: Umgebungsabbruch vor der ersten Suche;
  alle acht Worker vorbereitet, kein Fit begonnen. Fehlende Depotbindung
  führt beim Julia-Start zu einem schreibgeschützten Cachepfad. Originale,
  Workerlog und 19,092 s unvollständiger Abbruchkosten bleiben erhalten.
- `main-study-development-002`: acht erfolgreiche N103-Zehnerworker mit
  eigenen technischen Eingaben und ursprünglichem lokalen Profil 300/5.
  Separater Replay, Originalplots und Plotverifikation bestanden;
  alle 261 Originaldateien sind unverändert. Keine Hauptsuchen oder
  wissenschaftliche Qualitätsaussage. Gesamter Vorlauf 669,334 s;
  getrennte Aufrufkosten stehen im verlinkten Bericht.
- Die vollständige Python-Suite auf diesem unveränderten Checkout besteht
  mit 4.955 Tests. Erhaltene frühere Precheck-/Diagnosefehler sind getrennt
  dokumentiert; keine Schutzprüfung wurde gelockert. Die
  [vollständige Ready-CI 45234592530](https://github.com/craexxn/ringdown-sr/actions/runs/45234592530)
  besteht ebenfalls mit 4.955 Tests, allen 35 nativen Fachschritten und dem
  Abschlussgate; PR107 ist als `2774b9e` übernommen. Historische
  Ausführungscommits dieser Archive bleiben unverändert. Der spätere
  Manjaro-Lauf ist oben separat erfasst.
- Originalnachweispaket: `main-study-development-001-002.tar.gz`.
  525.145.561 Bytes; SHA-256
  `96931e3479c0d7dd07fafde2ae3d5365dd2baa5dd7fd7af36e011603d3ed2c8a`.
  Alle 449 Quelldateien plus Inhaltsmanifest sind aus dem Archiv zurückgelesen
  und gegen ihre Dateibytes geprüft; Originale danach unverändert.
  Enthalten sind beide unveränderten Vorläufe, Originalplots/Formeln/Punktdaten,
  Prüfprotokolle, unabhängiger Artefaktaudit samt Skript, getrennte Kosten,
  Quellcode-Snapshot und Dateiinventar. Der Audit bestätigt alle acht
  Galerieausgaben und 17.224 CSV-Punktzeilen einschließlich vollständiger
  linearer SVG-Darstellung.
- Ablage: lokaler Cloud-Exportordner `main-study-development-001-002`.
  Ausführungs- und Plancommit bleiben über die PR107-Historie erreichbar.
  Dauerhafte gemeinsame Ablage und unabhängige Zweitkopie **nicht bestätigt**.

### Priorisierte fehlende Belege

Ergänzung vom 12.11.2026: Das Bestätigungsarchiv 001 mit allen drei
wissenschaftlichen Abschnitten und technischem Manjaro-Vorlauf liegt vollständig
vor und ist lesend geprüft. Dafür fehlen keine weiteren Laufdateien. Die
älteren technischen Vorläufe in der folgenden Tabelle werden dadurch nicht
rückwirkend belegt; dauerhafte Archivablage und unabhängige Zweitkopien bleiben offen.

Abgleich am 06.11.2026 auf main `4df7eca`: Repository, lokale Worktrees,
bereitgestellte Anhänge und vorhandene Auditablagen geprüft; ergänzend die
zugänglichen Übergaben aus „zzz5_Implementierungspipeline“ und
„1_Schreibarbeit“ lesend abgeglichen. Kein Zugriff auf die privaten Geräteablagen
oder Backups. Die vier großen Originalserien, der Kreuzvergleich, beide frühen
rauschfreien Serien, Neustart-Abbruch 001 und Abschluss 002 sowie Zeitbudgetlauf
001 sind vorhanden und gezielt geprüft; diese Dateien werden nicht erneut angefordert.
Lokale technische Fixtures sind keine Manjaro-Originalserien. Die historischen
R1–R3-Prüfnachweise werden übernommen, ihre Audits nicht pauschal wiederholt.

| Priorität / Bezug | Benötigter Beleg | Zweck und betroffene Aussage |
| --- | --- | --- |
| 1 — `global-restarts-technical-001` auf Manjaro | Abschlussausgabe und vorhandener Prüfbericht einschließlich lesender Verifikation mit Herkunft; nur bei Unklarheit der ganze unveränderte technische Ordner. | Technischen lokalen Erfolg belegen; Startmeldung allein genügt nicht. Keine wissenschaftliche Ergebnisbehauptung und keine neue CI-Archivpflicht. |
| 1 — `iteration-time-prefix-001` und `iteration-time-technical-001` auf Manjaro | Vorhandene Abschlussausgaben bzw. Prüfberichte der technischen Vorläufe. | Ausführung der vorgesehenen Präfix-/Timerkontrollen dokumentieren; das bestandene wissenschaftliche Archiv beweist diese separaten Vorläufe nicht. Kein automatischer Wiederholungsauftrag. |
| 1 — Archivablage und Zweitkopien | Verständliche Bezeichnungen beider Speicherziele, Liste tatsächlich vorhandener Dateien und Ergebnisse der SHA-256-Prüfung beider Kopien mit Prüfdatum. Bei Backup lesenden Wiederherstellungscheck angeben. | Dauerhafte Sicherung; Metadaten genügen, keine erneute Übertragung bereits vorhandener Archive erforderlich. |
| 3 — `sr-repeatability-wsl2-threads1-001`, `sr-repeatability-manjaro-threads1-001` | Zunächst ursprüngliche Berichts-/Herkunftsmetadaten mit vollständigen Ausführungs-/Werkzeugcommits und Abschlussstatus; zugehörige Originalarchive bei fehlenden internen Belegen. Namen/Hashes stehen oben. | Ältere technische Wiederholbarkeitsdokumentation vervollständigen; keine zusätzliche Leistungsstudie. |
| 3 — frühe Portabilitätsläufe | Für die zwölf oben einzeln aufgeführten Geräte-/Lauf-IDs tatsächliche Archivnamen/Hashes bzw. unveränderte Ergebnisordner; besonders die vier AR(1)-Schema-1-Läufe mit fehlender Git-Herkunft. | Ältere technische Übertragungsnachweise, kein Engpass der aktuellen Neustartauswertung. Zuerst vorhandene Metadaten zuordnen; keine Wiederholung der Läufe. |

Nachlieferungen gezielt gegen vorhandene Quellen prüfen. Fehlende historische
Metadaten nicht aus heutigem Code ergänzen; neu gepackte Ordner sind nicht das
frühere Originalarchiv. Entscheidungen und Originalberichte bleiben erhalten;
neue Prüfungen werden mit Datum und Umfang separat ergänzt.
