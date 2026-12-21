# Leitfaden: wiederholbare Ringdown-Rekonstruktion und Übergang zu Rauschversuchen

Phase 7, Stand 21.12.2026. Der [lesende Export](thesis_export.md)
verknüpft die vier abgeschlossenen Serien mit der Manuskriptfassung
vom 21.12. und trennt die Nachrechnung von der noch offenen Textprüfung.

Die synthetische Hauptserie umfasst 24 ursprüngliche
und 56 in der Fortsetzung abgeschlossene Fälle. Die vorab festgelegten
Vergleiche bei 200 und 250 Hz zeigen unter AR(1)-Rauschen keinen verlässlichen
Rekonstruktionsvorteil durch 4096 gegenüber 64 s Hintergrund. Der Abschlussbericht
und die separate lesende Verifikation auf Manjaro liegen vor.
[Hauptserienbefund](main_study_results_manjaro_002.md) ·
[Ergebnisindex](results_index.md#hauptserie-manjaro-002)

Die abgeschlossene Ergänzung lieferte 791 auswertbare Formeln in
800 Paketen. Längerer Hintergrund verbesserte die Kovarianzschätzung.
Ein größerer Vorteil für die Kurvenrekonstruktion bei stärkerem Rauschen
ließ sich für keines der beiden Signale belegen.
[Ergebnisse der Ergänzung](main_study_matrix_results_manjaro_001.md)

Die [technische Vorprüfung](window_pairing_001.md) bestätigt alle 80
synthetischen Fensterpaare auf Eingabeebene. Der
[Versuchsplan zum Suchfenster](synthetic_window_comparison.md) trennt
die gemeinsame Bewertung auf 25 ms von der zusätzlichen Bewertung
der langen Formel über 50 ms. Der [Ablauf auf Manjaro](window_comparison_manjaro.md)
bindet die 205er-Suche an diesen Plan, die beiden technischen Kontrollen
und die historische Nachrechnung. Der [abgeschlossene Vergleich](window_comparison_results_manjaro_001.md)
ergibt bei bekannter Kovarianz unter AR(1) für 200 Hz einen Vorteil
des längeren Fensters auf dem festen Hauptraster. Für 250 Hz erlaubt
die unvollständige Paarung nur eine bedingte Beschreibung. Trotz teils
kleiner Rasterfehler schließen die nachträglichen Rangprüfungen alle
157 verfügbaren Originalformeln als exakten einzelnen Ringdown aus.

In H1/O3b trägt [ein Dezemberabschnitt](hanford_o3b.md) nach allen
Ausschlüssen ein Training mit 64 s. Der [E64-Budgetvergleich](hanford_e64_budget_001_befund.md)
an einem Entwicklungszeitpunkt motivierte die begrenzte
[Prüfung der Vorverarbeitung](hanford_preprocessing_001_befund.md) auf Rauschen.
Die [abschließende Diagnose mit ausgelassenen Zeitblöcken](hanford_preprocessing_002_befund.md)
ergab nach linearer Vorhersage bei 25 und 50 ms weiterhin zu große
normierte Fehler in der konstanten Richtung, bei 50 ms auch für beide
Ringdowns. Diese Vorverarbeitung wird nicht als Standard empfohlen.
Eine weitere Abstimmung an den bekannten Kontrollzeiten entfällt.
Die [H1-Fallstudie](hanford_case_study_001.md) vergleicht O und E64 bei
25 ms sowie ergänzend bei 50 ms für beide Signale an sieben Zeitpunkten.
Die [Vorprüfung](hanford_case_preflight_001.md) bestätigt die bisherigen
E64-Eingaben. Die [Manjaro-Anleitung](hanford_case_manjaro.md) trennt
die acht technischen Worker am Entwicklungszeitpunkt von den 224
wissenschaftlichen Starts. Eine bekannte Detektorkovarianz ist nicht verfügbar.
Mehrere Zeitfenster im Dezember liefern keine unabhängigen Detektorepochen.
Im [abgeschlossenen Manjaro-Lauf](hanford_case_results_manjaro_001.md)
sinkt L₂₅ mit E64 gegenüber O bei 25 ms in fünf von sieben Paaren bei
200 Hz und sechs von sieben bei 250 Hz. Die längere E64-Suche verbessert
L₂₅ in fünf von sieben bzw. drei von sechs verfügbaren Paaren. Insgesamt
liegen drei der 55 freien Formeln unter dem Fehler der Nullkurve.
Die Intervallprüfung schließt alle 55 als exakte einzelne Ringdowns aus.
Ein Paket fällt unter die Breitenregel. Die [Gesamtauswertung](study_synthesis.md)
schließt die vier Serien ab. Es folgen die wissenschaftliche Darstellung
und der Nachweis der [dauerhaften Sicherung](results_index.md).
Keine weitere Methodenwahl an den sieben Platzierungen.

Stand 25.11.2026. Der erste wissenschaftliche Hauptlauf endete im
ersten Signalabschnitt beim Replay. Das Teilarchiv wurde auf Manjaro geprüft.
Der [Ergebnisindex](results_index.md#hauptserie-manjaro-001) ordnet Originale,
Kosten und unabhängige Diagnose zu. Die [Ergänzung zur Hauptserie](main_study_reference_width_v2.md)
regelt den nachgewiesenen Breitenfehler für eine neue Ausführung.

Historische Hauptserienanbindung vom 23.11.2026: Nach Übernahme des
[Pilotabschlusses](pilot_closeout.md) in PR106 ist der
[verbindliche Hauptplan](main_study_plan.md) in
[PR107](https://github.com/craexxn/ringdown-sr/pull/107) technisch umgesetzt.
Plan und vollständige Seedtabelle sind vor Beobachtungen in
`126b39e311eceeb12102cf09e6da57deb735025b` gebunden. Die Matrix umfasst
zwei Signalbedingungen, O/K/E64/E4096 und 80 unabhängige Blöcke mit
1280 Workern bei R4×1000, lokal 300/5. Relativer L2-Fehler,
Formelstruktur, Domain, Ausfälle und tatsächliche Kosten bleiben getrennte
Endpunkte. Acht kurze N103-Integrationsworker prüfen den neuen Laufweg;
sie sind keine zusätzlichen wissenschaftlichen Fälle oder Qualitätsauswahl.
[Startfolge](main_study.md) und [aktueller Prüfstand](representation_implementation_status.md)
trennen Implementierung, technische Abnahme und wissenschaftliche Ausführung.
4.955 Python-Tests, acht echte Cloud-Zehnerworker, separater Replay und
gebundene Originalplots sind geprüft; gezieltes KI-basiertes Integrationsreview
ohne offene Korrektur. Die [vollständige Ready-CI](https://github.com/craexxn/ringdown-sr/actions/runs/45234592530)
mit allen 35 nativen Fachschritten ist bestanden; PR107 ist als `2774b9e`
übernommen. Der nächste Schritt ist der neue Manjaro-Start auf `e366f50`
mit eingebautem technischem Vorlauf. Dessen tatsächliche Ausführung und
die wissenschaftliche Hauptserie sind noch nicht nachgewiesen.

Phase 7, Pilotabschluss vom 23.11.2026: Die
[begrenzte Struktur-/Domainprüfung](pilot_closeout.md) aller 468 bereits
ausgewählten Originalausgaben ist mit getrenntem Replay und Evidenzaudit
abgeschlossen. 0/48/41 Familiennachweise bei Original/Same-grid/Off-grid
gehen mit 147/102/112 ungeklärten Familienfragen einher; sie belegen keine
richtigen physikalischen Parameter. Die bisherigen Grenzen werden im
[Hauptversuchsprotokoll](main_study_protocol.md) zu getrennten Endpunkten.
Die Pilotentwicklung ist beendet, ohne einen positiven Dauereffekt oder
perfekte Rekonstruktion als weitere Abschlussbedingung zu verlangen.
Beschlossen: R4×1000, lokal 300/5, tatsächliche Kosten zusätzlich vergleichen.
Die hier zunächst vorgeschlagene Hauptmatrix ist inzwischen im oben
verlinkten Plan gebunden; ihre technische Serienanbindung folgt getrennt.
Keine neue Hauptsuche ausgeführt, keine offene weitere Pilotoptimierung.

Vorheriger Phase-7-Abgleich vom 23.11.2026: Der
[kleine White-Skalierungspilot](white_loss_scaling_plan.md) ist vollständig
abgeschlossen und lesend bestätigt: gleiche feste Endkurven bei verschiedenen
Pfaden, deutlich verschiedene freie Fronten, nur zwei unabhängige Rauschfenster.
[Aktueller Prüf-/Befundstand](white_loss_scaling.md).
Die daraus und aus der bisherigen Kandidatendiagnose begründete einzelne
[Auswahlintervention](offgrid_selection_plan.md) ist nach gesondertem Vorabplan
an sämtlichen 156 vorhandenen Paketen abgeschlossen und unabhängig geprüft.
Zusätzliche verrauschte Beobachtungen erlauben bessere Gruppenmittel gegenüber
Original; der isolierte Rastervergleich ist gemischt. Historische Regeln und
Komplexitätsgrenze bleiben erhalten. Die damals empfohlene lesende
Struktur-/Domainbewertung ist im oben verlinkten Pilotabschluss ausgeführt.
Der neue Hauptentwurf setzt zusätzliche Signalbeobachtungen nicht als
verfügbare Einzelevent-Information voraus.

Übernommener technischer Begleitauftrag zu Phase 1: Der
[CI-Sparplan](github_actions_savings_plan.md) bündelt lokale Prüfungen vor dem
Ready-Wechsel und führt native Kontrollen seriell aus. Die wissenschaftlichen
Phasen und Kriterien bleiben erhalten; tatsächlicher Prüf- und Übernahmestand
im [Fortsetzungsstand](representation_implementation_status.md).

Historischer Ergebnisabgleich vom 22.11.2026 zu Phase 7:
Die [Auswertung mit Originalnachprüfung](noise_followup_results_manjaro_001.md)
prüft 156 Paketausgaben, alle Primärkontraste, Einzelworker und Originalplots;
39 ausgelassene lange Rauschdateien sind bitgenau rekonstruiert.
624 wissenschaftliche und sechs technische Worker sind erfolgreich; die
offiziellen Serienreplays sind bestanden; die frischen Exporte sind bytegleich.
Beide Serienaufrufe benötigen zusammen
53,53 Stunden. Kein belegter primärer SR-Gewinn durch 4096 gegenüber 64 s;
der mittlere Jitter-K-Vorteil wird stark von zwei Uniform-K-Fehlern geprägt.
Beide marginalen Primärintervalle umfassen null. Die zwölf Schätzerfälle
sind identisch zur bisherigen Entwicklungsdiagnose, keine neue Bestätigung.
An den 20 tatsächlichen wissenschaftlichen AR(1)-Fällen verbessert längerer
Hintergrund alle Kovarianzen, aber nur acht ausgewählte Formeln. Eine gezielte
Prüfung von 333 Kandidaten aus 24 Workern findet in allen sechs Problemfällen
bereits bessere Alternativen, erkennbar mit nachträglichem Wahrheitszugriff;
die ursprüngliche Trainingsverlust-Auswahl ist korrekt reproduziert.
Priorisiert vorgeschlagen sind eine kleine White-Skalierungskontrolle und
eine darauf begründete einzelne Intervention; keine pauschale Komplexitätsgrenze
oder erneute automatische `best`-Wahl. Neue Signalbedingungen und Präzisionsziele
gehören in eine spätere getrennte Bestätigung. Keine neue Suchserie oder
Protokolländerung durch diese Einordnung; Grenzen und Literatur im Bericht.

Historischer Methoden- und Umsetzungsabgleich vom 19.11.2026 zu Phase 7:
Die [Folgestudie zu Hintergrunddauer und Messraster](noise_followup_plan.md)
ist nach vorab gebundenem Plan in PR #102 implementiert. Sie verbindet
eine getrennte Schätzerdiagnose ohne SR mit 416 + 208 geplanten neuen
wissenschaftlichen Workern. Die [Entwicklungsabnahme](noise_followup_development_001.md)
belegt sechs technische Worker und 48 lesend bestätigte Schätzungen.
Vollständige Ready-CI und wissenschaftliche Suchausführung werden getrennt geführt;
[Prüfstand](representation_implementation_status.md)
und [Bedienung](noise_followup.md) werden getrennt geführt.

Historischer Ergebnisabgleich vom 14.11.2026: Die
[unabhängige Bestätigung](restart_confirmation_results_manjaro_001.md) aus Phase 6
ist einschließlich technischem Vorlauf auf main `c3da991` ausgeführt und vollständig
lesend geprüft. 150 frische Suchen; R erreicht 8/10, 10/10 und 4/10 gemeinsame
A-/Originalfamilienerfolge, I 4/10, 5/10 und 7/10. Damit ist die vorab beschlossene
8/10-Grenze je Signal verfehlt. Auch die nachträgliche Vereinigung beider Arme
erreicht nur 9/10, 10/10 und 7/10 gemeinsame Erfolge; sie belegt keine vorab
festgelegte kombinierte Auswahlstrategie. PR #82 ist samt dieser Ergänzung
übernommen. Die zweite Intervention ist inzwischen als
[Zeitkoordinatenvergleich](time_coordinate_results_manjaro_001.md) mit 16 frischen
Suchen auf main `91d461c` nach PR83 ausgeführt und vollständig lesend bestätigt.
Der Befund ist gemischt: u=32t verbessert die hohe und verschlechtert die niedrige
Variante. PR84 hat diesen Befund als `fbdb450` übernommen. Der
[vor Implementierung eingefrorene Budgetvergleich](restart_budget_plan.md)
4 × 1.000 gegen 2 × 2.000 ist nach vollständiger CI mit PR85 als `680af98`
übernommen und wissenschaftlich ausgeführt: 48 frische Suchen, 16 Paketausgaben
und t als gemeinsame Referenzkoordinate. Der
[vollständig lesend bestätigte Befund](restart_budget_results_manjaro_001.md)
ist erneut gemischt; wissenschaftliche Gesamtprüfung und technischer Vorlauf bestanden.
PR86 hat den Ergebnisstand als `11c844d` übernommen. Die unten datierte
Planentscheidung vom 13.11.2026 führt zur erneuten Bestätigung in Phase 6:
drei neue feste Signaldefinitionen mit je zehn gepaarten Blöcken für
4 × 1.000 als Kandidaten und 2 × 2.000 als aktive Kontrolle, 180 frische Suchen.
Das [Protokoll](restart_budget_confirmation_plan.md) ist vor Implementierung
festgelegt; seine öffentliche Commitbindung ist `352b7b5`. Der neue Laufweg ist
nach vollständiger Ready-CI mit PR #87 als `6bc0282` übernommen. Die
[wissenschaftliche Bestätigung 001](restart_budget_confirmation_results_manjaro_001.md)
ist auf diesem Stand ausgeführt: R erreicht 10/10, 10/10 und 9/10 gemeinsame
A-/Originalfamilienerfolge, L getrennt 9/10, 7/10 und 7/10. R erfüllt damit
die vorab festgelegte praktische Grenze auf allen drei neuen Innenbereichsfällen;
die vollständige eigene lesende Verifikation samt technischem Vorlauf ist bestanden.
Keine automatische weitere Suchintervention und kein unmittelbarer Rauschpilot. Historische
Protokolle, Seeds, Eingaben und Entscheidungsregeln bleiben eingefroren. Profilübernahme in
den allgemeinen gewichteten Laufweg bleibt vor einem späteren Rauschpilot
gesondert zu prüfen. Die folgenden datierten Einordnungen erhalten ihre Historie.

Version 2, Planungsstand: 06.11.2026, nach Übernahme von PR #73 und #74.
Historische Konkretisierung am selben Tag nach PR #75: Phase 2 abgeschlossen;
[Protokoll](global_restart_comparison_plan.md) für Phase 3 vor Implementierung
eingefroren, [Laufweg](global_restart_comparison.md) in technischer Prüfung.
20 frische Suchaufrufe, vollständige Seeds und unabhängiges Zusatzraster sind
festgelegt. Keine wissenschaftliche Ausführung durch diese Planfortschreibung.
Version 1 wurde mit PR #69 eingeführt. Alle drei Bewertungsstufen sind mit
PR #69, #70 und #72 implementiert, technisch geprüft, übernommen und lesend
auf die 78 Originalauswahlen angewandt. Die [technische Optimierung](assessment_performance.md)
aus PR #73 und die [Archivregel](results_archiving.md) mit
[Ergebnisindex](results_index.md) aus PR #74 sind ebenfalls übernommen.
Sicherungskopien bleiben separat nachzuweisen.

Planergänzung vom 06.11.2026 während der erneuten PR76-Prüfung: der
[begrenzte Budgetvergleich](iteration_time_budget_plan.md) ergänzt Phase 3 um
2.000 Iterationen gegenüber 400 Sekunden im nativen Suchfenster. Vier gepaarte
Seeds, vorab festgelegte Wiederverwendung des gesamten PR76-Kontrollarms oder
vollständig frischer Ersatzmodus; keine zusätzliche offene Optimierungsschleife.
Der PR76-Versuch bleibt ein separater wissenschaftlicher Manjaro-Lauf.

Umsetzungsabgleich vom 06.11.2026: PR #76 ist nach korrigierten Schutzregeln,
gezieltem KI-Nachreview und vollständiger CI als `b547bb3` übernommen.
Der getrennte [Zeitbudgetlaufweg](iteration_time_budget.md) ist mit der
Veröffentlichungsvorbereitung nach vollständiger CI und separatem KI-Review
in PR #77 übernommen (`823732f`). Die Quellenprüfung zeigt
eine konkrete Wiederverwendungslücke: Das bisherige PR76-Format zeichnet die
tatsächlichen Julia-/GC-Threads und native CPU-Affinität nicht vollständig auf.
Serielle Suche und BLAS=1 ersetzen diesen Nachweis nicht. Der Import entscheidet
deshalb konservativ anhand der Originalbelege; ein ungeeigneter Kontrollarm
startet keinen automatischen Ersatzlauf. Das eingefrorene Design mit ausdrücklich
gewähltem `fresh_all` bleibt unverändert, ebenso PR76 und seine Originaldaten.

Dokumentationsabgleich vom 06.11.2026 zu Phase 1 und 3: Der
[Seed-/Treiber-Kreuzvergleich](seed_driver_crosscheck_results_manjaro_001.md)
ist nun am Originalarchiv verifiziert. Die
[beiden frühen rauschfreien Serien](early_control_archive_audit_001.md) sind
ebenfalls an den nachgereichten Primärdateien bestätigt. Beim globalen Vergleich
ist [Abbruch 001](global_restart_results_manjaro_001.md) mit 19 fertigen Zellen,
unterbrochener Zelle 20, Teilkosten und gesperrter Freigabe geprüft.
Der getrennte [Lauf 002](global_restart_results_manjaro_002.md) ist nun vollständig
lesend bestätigt; ebenso der [Zeitbudgetlauf 001](iteration_time_results_manjaro_001.md)
mit acht frischen Suchen. Ihre getrennten Einordnungen folgen im Phase-3-Abschnitt unten.
Fehlende Primärbelege und Sicherungen werden im
[Ergebnisindex](results_index.md#priorisierte-fehlende-belege) priorisiert.
Dies ist Quellen- und Statuspflege, keine Änderung der Versuchspläne.

Die Planungsänderung vom 06.11.2026 zieht das unregelmäßige Zusatzraster in die
Entwicklungsphase vor, präzisiert frische Einzelsuchen gegenüber Fortsetzung
und trennt Gesamtkosten von neuem Aufwand. Zuerst erfolgt die
[begrenzte Endfrontdiagnose](endfront_diagnostic_001.md), anschließend die
Vorbereitung des Suchvergleichs. Wissenschaftliche Ausführung bleibt ein
separater Schritt. Historische Berichte und eingefrorene Protokolle bleiben
unverändert; deren damalige Ausblicke sind kein aktueller Arbeitsauftrag.

Diese Datei hält die vereinbarte Vorgehensrichtung fest. Konkrete Seeds,
Auswahlregeln, Budgets und noch offene methodische Einzelentscheidungen werden
vor Ausführung im jeweiligen Versuchsprotokoll festgelegt. Vorgeschlagene
Zahlen sind unten ausdrücklich gekennzeichnet. Planvorgaben allein belegen keine
Implementierung oder wissenschaftliche Ausführung; datierte Ergebnisabgleiche
verweisen dafür auf die jeweiligen Berichte.

## Rolle und Pflege

- Die [Veröffentlichungsprüfung](publication_review.md) ergänzt die
  organisatorische Quellen- und Archivpflege aus Phase 1. Lizenzierung und
  Repository-Sichtbarkeit ändern weder die wissenschaftlichen Kriterien noch
  die Reihenfolge der Suchversuche; eine öffentliche Umstellung bleibt separat.
- Die [Archivierungsrichtlinie](results_archiving.md) und der
  [Ergebnisindex](results_index.md) ergänzen Phase 1 um die dauerhafte
  Zuordnung vorhandener Versuche, Quellen und Bewertungen. Die Regelung ist
  dokumentiert; Archivablage und zweite gesicherte Kopie bleiben separat
  nachzuweisen. GitHub-Releases sind eine optionale zusätzliche Ablage.
- Diese Datei ist die zentrale Quelle für Reihenfolge, Begründung und
  Entscheidungskriterien des weiteren Vorgehens.
- [README](../README.md#projektstatus) bleibt der Einstieg;
  [Fortsetzungsstand](representation_implementation_status.md) führt den
  aktuellen Bearbeitungsstand, Prüfnachweise und nächsten konkreten Schritt.
  Beide verlinken hierher; die Roadmap wird dort nicht vollständig kopiert.
- Jeder fachlich relevante PR nennt seine Phase in diesem Leitfaden und
  aktualisiert den Fortsetzungsstand. Änderungen an der Route werden im
  zuständigen PR begründet; der Fortsetzungsstand verlinkt Entscheidung und Belege.
- Bereits ausgeführte oder eingefrorene Versuchsprotokolle bleiben unverändert.
  Geänderte Regeln gelten als neue Version für zukünftige Versuche;
  retrospektive Neubewertungen werden ausdrücklich so bezeichnet.
- Vor jedem neuen Arbeitspaket aktuellen Repository- und PR-Stand prüfen.
  PR-Nummern sind Verweise auf tatsächliche PRs, keine reservierten Arbeitspakete.

Pflegepräzisierung vom 06.11.2026: Nach jedem fachlichen Entscheid oder Versuch
die vorhandenen Quellen zu einer prüfbaren Kette verbinden:

1. Ausgangsproblem, datierte Entscheidung mit Begründung/Alternativen und Status
   im zuständigen Leitfaden- oder Methodenabschnitt festhalten: vorgeschlagen,
   beschlossen, implementiert, ausgeführt oder geprüft.
2. Auf eingefrorenen Plan samt Commit/Hash und vorhandene Konfiguration verweisen;
   Datenrollen, Seeds, Profil, Budget, Auswahl und Kriterien dort erhalten.
3. Im Ergebnisbericht tatsächlichen Ausführungsstand und Umgebung belegen,
   vollständige, fehlgeschlagene, abgebrochene und nicht ausgeführte Fälle sowie
   bekannten Aufwand nennen. Befehlsvorschläge und Schätzungen sind keine Messung.
4. Befunde, Gegenbefunde, Prüfumfang und Aussagegrenzen mit den unveränderten
   Originalen verbinden; technische Prüfung, wissenschaftliche Ausführung und
   retrospektive Bewertung trennen. Zulässige Konsequenz und offene Frage nennen.
5. Im vorhandenen Index Archivhash, Auffindbarkeit und tatsächliche Sicherung
   nachführen; README/Fortsetzungsstand knapp abgleichen. Keine zweite Chronik
   oder manuelle Kopie aller Manifestfelder anlegen.

Frühere Hauptstudienüberlegungen wie 2.048 äußere Iterationen bleiben historisch;
sie sind keine endgültige Budgetfestlegung. Das endgültige Profil und der
Kostenabgleich sind vor den späteren Hauptversuchen separat festzulegen.

## Ziel und Ausgangspunkt

Ziel ist eine wiederholt erfolgreiche freie Rekonstruktion der Ringdown-Familie

\[
g(t)=e^{-\gamma t}\,[a\cos(\omega t)+b\sin(\omega t)],
\qquad \gamma>0,\ \omega>0,\ a^2+b^2>0.
\]

Damit wird eine interpretierbare Grundlage für die Untersuchung von Rauschen,
Hintergrunddatenmenge und Kovarianzgewichtung geschaffen. Ein Fit mit bereits
vorgegebener Ringdown-Struktur bleibt ein privilegiertes Kontrollverfahren.

Der am 05.11.2026 zunächst übermittelte Befund zum
[Seed-/Treiber-Kreuzvergleich](seed_driver_crosscheck_results_manjaro_001.md)
ist seit der lesenden Originalarchivprüfung vom 06.11.2026 im beschriebenen
Umfang bestätigt: Seed 20261201 reproduziert unter dem Transferworker die
Staffelfront mit sieben Kandidaten und A-Auswahl; Seed 20261210 unter dem
Staffelworker die Transferfront mit elf Kandidaten und D-Auswahl. Tatsächlicher
Orchestrierungscommit, Archivhash, Prüfungen und Kosten stehen im Ergebnisbericht.

Für diese zwei gezielt gewählten Seeds am rauschfreien Ankersignal unter dem
gemeinsamen Einzelzelladapter folgt das gespeicherte Ergebnis dem Seed. Das
stützt die Untersuchung der Suchrobustheit und begründet ohne neuen Gegenbefund
keine weitere breite Treiberfehlersuche. Es beweist weder identische Suchverläufe,
allgemeine Implementierungskorrektheit noch eine bestimmte Erfolgswahrscheinlichkeit.
Eine automatische Budgeterhöhung folgt daraus nicht.

Die abgeschlossene [Kurvenbewertung](supplemental_assessment_results_001.md),
[Strukturprüfung](supplemental_structure_results_001.md) und
[Restdiagnose](supplemental_remainder_results_001.md) ändern die Einordnung:

- Die äußere Staffel aus PR #63 erreicht bei 500, 2.000 und 5.000 Iterationen
  jeweils 5/5 Klasse-A-Kurven und gültige Originalmitglieder der Ringdown-Familie.
  Die frühere Strukturzählung 4/5, 3/5, 2/5 beruhte auf Erkennungsgrenzen;
  die historischen Zählungen werden nicht rückwirkend ersetzt.
- Die frischen Referenz-Seeds aus PR #65 bleiben bei 0/3 A-Kurven. Daher hat
  Suchrobustheit Vorrang vor einer vollständigen formalen Entscheidung aller
  ungeklärten Schreibweisen.
- Unter 43 A-Kurven sind 38 gültige Originalmitglieder, zwei passende stetige
  Fortsetzungen bei Originaldefinitionslücken und drei ungeklärte Familienbefunde.
  Das beschreibt den Datenbestand, keine gepoolte Erfolgsquote. Die Restdiagnose
  beweist 41 Schranken, davon 40 Nullreste; diese Zählung ist ein anderer Endpunkt.
- Ein Familiennachweis bewertet neue Parameterübereinstimmungen weiterhin nicht.
  `new_parameter_match` bleibt ohne neuen dokumentierten Vertrag `not_assessed`.

Die Phasennummern sind von den abgeschlossenen drei Bewertungsstufen zu
unterscheiden. [Intervall-/Strukturregeln](supplemental_structure.md) und
[Resttermregeln](supplemental_remainder.md) einschließlich Ressourcen sind
beschlossen. Für zukünftige Läufe gelten weiterhin die gebundenen Datenrollen
und Raster des [Bewertungsvertrags](supplemental_assessment.md).

## Phasenfolge

| Phase | Arbeitspaket | Ergebnis beziehungsweise Entscheidung |
|---|---|---|
| 1 | Bewertung abgeschlossen | Kurve, Struktur, Definitionsbereich und Restdiagnose; neue Parametermatches nicht bewertet |
| 2 | Vorhandene Endfronten diagnostizieren | Erkennungs-, Auswahl-, Konstanten- und Suchprobleme unterscheiden |
| 3 | Globale Neustarts mit längeren Einzelsuchen vergleichen | Eine begründete Suchstrategie auswählen oder unzureichenden Nutzen festhalten |
| 4 | Nur bei Bedarf eine zweite Suchintervention | Zeitkoordinate unter dem aktuellen Profil prüfen |
| 5 | Ausgewähltes Profil in den späteren Laufweg übernehmen | Rauschfreie Kontrollausführung und korrekte gewichtete Optimierung nachweisen |
| 6 | Eingefrorene Konfiguration unabhängig bestätigen | Übergang zum Rauschpilot oder Entscheidung über den Forschungsanspruch |
| 7 | Kleiner Rauschpilot | Technische und methodische Grundlage für die Hauptversuchsplanung |

Die technische Vorbereitung der Rauschpipeline mit bekanntem Strukturfit kann
parallel erfolgen. Die freie SR wird im Rauschpilot nach Phase 6 untersucht.

## 1. Abgeschlossene Bewertungsgrundlage

Kurvengüte, Struktur, Originaldefinitionsbereich und Parameterübereinstimmung
bleiben getrennte Angaben. Vorschlag für den gemeinsamen rauschfreien
Erfolgsendpunkt: Kurve A, nachgewiesene Ringdown-Familie und gültiger
Definitionsbereich im vorab festgelegten Zeitfenster. Parameterabweichungen
werden zusätzlich ausgewiesen; etwaige Grenzwerte sind vorher festzulegen.

Die Kurvenskala verwendet jeweils den schlechteren relativen RMS- beziehungsweise
Maximalfehler aus Trainings- und Zwischenpunktraster. Beide Grenzen müssen
erfüllt sein; es gilt die beste erreichte Klasse:

| Klasse | Relativer RMS | Relativer Maximalfehler |
|---|---:|---:|
| A | <= 0,1 % | <= 1 % |
| B | <= 1 % | <= 2 % |
| C | <= 5 % | <= 10 % |
| D | übrige auswertbare Fälle | übrige auswertbare Fälle |

Nicht auswertbare Fälle erhalten einen eigenen Status, keine Klasse D.
Normierung erfolgt über Signalnorm beziehungsweise Spitzenamplitude,
nicht über den einzelnen Signalwert. Die implementierten Bewertungsverträge
sind die maßgebliche Quelle für exakte Grenzen und Rasterdefinitionen.

Für die Struktur gelten die drei Befunde „nachgewiesen passend“,
„nachgewiesen außerhalb der Zielklasse“ und „ungeklärt“. Gleichwertige
Exponential-, Sinus-, Kosinus- und Phasendarstellungen werden berücksichtigt.
Normalisiert wird eine Analysekopie; Definitionsbedingungen bleiben erhalten.
Positive Referenzfälle und Gegenbeispiele prüfen die Regeln.

Stetige Fortsetzung und quantifizierte Restterme bleiben eigene Befunde.
Soll daraus ein nachbearbeitetes Ausgabemodell entstehen, muss das Verfahren
vor der Bestätigung feststehen und anschließend in allen Vergleichsarmen
gleich angewendet werden. Original und bearbeitetes Modell getrennt berichten.

## 2. Vorhandene Kandidatenfronten diagnostizieren

Historische Originalauswahlen bleiben erhalten. Zusätzliche Diagnosen prüfen,
ob eine passende Formel in der Endfront vorhanden, aber nicht erkannt oder
nicht ausgewählt wurde; ob die richtige Familie schlechte Konstanten besitzt;
oder ob geeignete Kandidaten fehlen. Definitionslücken und zusätzliche Terme
werden separat erfasst.

Eine Endfront beschreibt nicht alle während der Evolution erzeugten Formeln.
Ein diagnostisch passender Kandidat ist kein nachträglicher Ersatz für die
ursprünglich ausgewählte Formel.

Der [vorab festgelegte Umfang und Befund](endfront_diagnostic_001.md) priorisiert
die drei Transfer-Referenzfälle und begrenzt sich auf die vier großen Serien.
Keine Erkennerentwicklung zur Verbesserung der Erfolgszahlen. Fehlende Archive
bleiben sichtbar; nur vorhandene und gebundene Primärdaten dürfen als neue
Frontbefunde bestätigt werden. Der übermittelte Befund „kein anderer A-Kandidat
in den 15 Nicht-A-Fronten unter 362 Staffel-/Transferkandidaten“ wurde inzwischen
an den Originalarchiven bestätigt. Dasselbe gilt für alle 35 Nicht-A-Fronten
der vier Serien. Die drei Referenzfronten enthalten auch kein nachgewiesenes
Originalmitglied; fehlende Nachweise bleiben ungeklärt. Eine vollständige formale
Entscheidung aller offenen Formeln ist keine Voraussetzung für Phase 3.

## 3. Erster Entwicklungsvergleich: Neustarts gegen längere Suche

Beschlossenes Entwicklungsdesign bei unverändertem lokalem Profil 300/5
(300 Optimiereriterationen und fünf zusätzliche lokale Neustarts):

| Variante | Äußere Suche | Zweck |
|---|---|---|
| Referenz | 1 x 500 | Bisheriges Arbeitsprofil |
| Längerer Lauf | 1 x 2.000 | Nutzen einer frisch gestarteten längeren Einzelsuche |
| Globale Neustarts | 4 x 500 | Nutzen unabhängig begonnener Suchen |

Entwicklungskontrollen: erfolgreicher Seed 20261201 und bisher erfolglose
Anker-Seeds 20261210 bis 20261212. Dies ist eine bewusst ausgewählte Diagnosemenge,
keine Schätzung einer allgemeinen Erfolgsquote. Zusätzliche Seeds und disjunkte
Seed-Blöcke vorab festlegen. Eingeschaltete Häufigkeitsschalter, allgemeine
Grammatik, `should_simplify=false` und alle übrigen verifizierten Einstellungen
bleiben gleich. Vier globale Neustarts bedeuten vier vollständig neue SR-Suchen;
die fünf zusätzlichen lokalen Neustarts betreffen die Konstantenoptimierung.
Ein neuer 2.000er-Lauf mit demselben Seed ist ohne tatsächlich weiterverwendeten
Checkpoint keine Fortsetzung eines historischen 500er-Laufs.

Bei nachweislich identischen Bedingungen kann jeder historische 500er-Lauf
als Referenz und erstes Mitglied seines Neustartpakets verwendet werden.
Dann sind 16 neue Suchaufrufe erforderlich: vier lange und zwölf zusätzliche
kurze Läufe. Andernfalls werden genau 20 frische Suchaufrufe vorbereitet;
jede 500er-Referenz ist zugleich das erste Mitglied ihres Viererpakets.
Die Originalarchive sind geprüft; eine Wiederverwendung benötigt zusätzlich
die identischen tatsächlichen Ausführungsbedingungen des neuen Manjaro-Laufwegs.
Der startbare Standard wird deshalb der frische 20-Aufrufe-Pfad, ohne
stillschweigende Wiederverwendung. Ein späterer 16-Aufrufe-Pfad benötigt vorab
Quellen-, Daten-, Options-, Versions- und Kostenprüfung sowie dieselbe
vorher eingefrorene Paket-/Rasterregel.

Ein Viererpaket liefert ein Algorithmusergebnis. Die Auswahlregel wird vorab
festgelegt: niedrigster endlicher nativer Trainingsverlust, dann kleinste
Komplexität, dann die vorab gespeicherte Mitgliedsreihenfolge. Saubere
Signalwahrheit, Klasse, Strukturdiagnose und Diagnosepunkte dienen weder der
Auswahl noch dem vorzeitigen Beenden. „Passender Kandidat irgendwo vorhanden“
getrennt ausweisen. Ausfälle und nichtendliche Verluste bleiben im Nenner;
ein Paket ohne gültiges Mitglied liefert keine ausgewählte Ausgabe.

Gemeinsame Kurven-/Strukturerfolge, kontinuierliche Fehler und tatsächliche
Kosten vergleichen. Historische Kosten bei Wiederverwendung mitzählen;
gleiche äußere Iterationssummen garantieren keine gleichen Rechenkosten.
Keine Fortsetzung durch zusätzliche Seeds bis zum gewünschten Ergebnis.

Vor Implementierung wird das konkrete Protokoll eingefroren: alle 16 Seeds in
vier disjunkten Blöcken, Eingabebits, Versionen/Optionen, Ausfallbehandlung,
Endpunkte, Laufzeit und Zielfunktionsaufrufe sowie Anschlussentscheidung.
Historische Kosten zählen bei Wiederverwendung zum gesamten Algorithmusaufwand;
aktuell zusätzlicher Aufwand wird separat ausgewiesen. Ein Neustartvorteil
bleibt eine Hypothese, kein aus Literatur oder bisherigen Befunden abgeleitetes
Ergebnis. Wird ein konkreter technischer Fehler oder vorrangiger Engpass
nachgewiesen, wird dieser vor dem wissenschaftlichen Vergleich behandelt.

### Ergebnis und Anschlussentscheidung vom 06.11.2026

Der [abgeschlossene Lauf 002](global_restart_results_manjaro_002.md) mit 20 frischen
Suchen erreicht 1/4 A bei der Referenz und jeweils 4/4 bei langen Suchen und
Neustartpaketen. A plus gültige Originalfamilie: 1/4, 3/4, 4/4; ein langer
A-Fall bleibt formal ungeklärt, ohne Definitionslücke. Die A-Zahl ist gegenüber
der Referenz verbessert, zwischen den beiden verbesserten Armen gleich.
Die eingefrorene Regel bevorzugt daher die Pakete anhand der vollständig
aufgezeichneten Verlustaufrufe: 8,24 % weniger als lange Suchen. Ihre summierte
Workerzeit ist allerdings 14,14 % höher. Keine allgemeine Erfolgswahrscheinlichkeit,
kein Laufzeitvorteil und keine automatische Profilumstellung ableiten.

Die bewusste Profilübernahme und unabhängige Bestätigung sind damit der
vorgesehene Anschluss. Der bereits separat eingefrorene begrenzte
Halteregelvergleich aus PR77 ist inzwischen ebenfalls abgeschlossen; Befund unten.
Die technische Eignungsprüfung von 002 bestätigt die fehlende historische
CPU-/Julia-/GC-Threadbindung aller vier Kontrollen. Die vorab begründete Wahl
`fresh_all` wurde mit acht frischen Suchen ausgeführt, ohne ergebnisabhängige
Kontrollauswahl oder Mischung mit historischen Zellen.
Zeitnormalisierung bleibt nur die bereits bedingt vorgesehene zweite Intervention;
dieser Befund begründet keine weitere offene Suchoptimierung. Vor dem Rauschpilot
Profil im allgemeinen Laufweg bewusst übernehmen und an unberührten Fällen
bestätigen; die Gewichtung muss Struktur- und Konstantensuche gemeinsam bestimmen.

### Ergänzender begrenzter Halteregelvergleich

Am 06.11.2026 beschlossen: zusätzlich 2.000 äußere Iterationen gegen
400 Sekunden Backend-Suchzeit bei identischem 300/5-Profil vergleichen.
Die Zeit stammt aus ungefähr 400,34 Sekunden historischer mittlerer Fitzeit;
interne Suchzeit und Fit-/Workerzeit sind unterschiedliche Abschnitte, daher
keine exakte Kostenangleichung. Die Reserve 1.000.000 darf keine unbemerkte
Größenaufwärmung oder sonstige Änderung der Suchdynamik bewirken.
Timersemantik, Gegenprüfung und Interpretation stehen im
[eingefrorenen Protokoll](iteration_time_budget_plan.md).

Die vier PR76-Seeds bleiben gepaart. Vor Kenntnis ihrer wissenschaftlichen
Ergebnisse wird Wiederverwendung aller vier 2.000er-Kontrollen als Standard
festgelegt: vier neue Zeitläufe, vorher vollständige technische/methodische
Eignungsprüfung einschließlich Umgebung und Kosten. Fehlt dieser Nachweis,
ist ausschließlich der explizit gewählte Ersatzmodus mit allen vier Kontrollen
frisch zulässig: acht neue Suchen. Keine Mischgruppe oder ergebnisabhängige
Auswahl. Die Modusentscheidung wird vor dem ersten neuen Fit gebunden.

Mehr A bei höchstens gleichem gemessenem Workeraufwand ist ein Entwicklungssignal;
mehr A mit Mehrkosten ein Qualitätsgewinn mit Mehrkosten. Gleichstand belegt
keinen Kurvengewinn, weniger A eine Verschlechterung dieser Entwicklungsfälle.
Paare, Strukturänderungen, offene Beweise und unbekannte Kosten bleiben sichtbar.
Keine allgemeine Erfolgsquote, automatische Budgetstaffel oder neue offene
Suchintervention. PR76 wird separat ausgeführt und nicht ersetzt. Anschließend
bleiben bewusste Profilübernahme, gegebenenfalls Zeitnormalisierung als zweite
Intervention, unabhängige Bestätigung und Rauschpilot in der bestehenden Ordnung.

### Ergebnis des Halteregelvergleichs vom 06.11.2026

[Zeitbudgetlauf 001](iteration_time_results_manjaro_001.md): alle acht Suchen
im frischen Modus abgeschlossen und lesend bestätigt. I erreicht 4/4 A,
Z 3/4 A; jeweils 3/4 A plus nachgewiesene Originalfamilie. Ein A-Verlust bei
Seed 20261211, keine A-Gewinne. Familiennachweise bleiben in diesem Paar
ungeklärt; keine Definitionslücke. Die eingefrorene Regel bewertet die
verringerte A-Zahl als Verschlechterung dieser Entwicklungsfälle. Insgesamt
12,51 % weniger Workerzeit und 13,32 % weniger Verlustaufrufe rechtfertigen
daher keine Übernahmeempfehlung für das 400-Sekunden-Profil. Alle Zeitläufe
enden regulär; kein technischer Fehler als Erklärung nachgewiesen.

Historische Planfortschreibung vom 06.11.2026; die spätere Konkretisierung steht
in Phase 6: kein nachträgliches Budgettuning oder weiterer Laufauftrag.
Die Viererpakete aus dem getrennten Neustartvergleich bleiben der Kandidat für
bewusste Profilübernahme und unabhängige Bestätigung. Zuerst Profil und
Bestätigungsprotokoll mit unberührten Fällen, Ausfall-/Kostenregeln und praktischer
Entscheidungsgrenze festlegen. Diese vier bekannten Seeds gelten nicht als
unabhängige Bestätigung. Unterschiedliche Worker-Messbereiche der beiden Serien
verbieten einen unmittelbaren Zeitkostenvergleich zwischen PR76-Paketen und
PR77-Zeitarm; keine gepoolte Erfolgsquote. Die späteren Phasen bleiben bestehen.

### Unregelmäßiges Zusatzraster bereits in der Entwicklung

Training und bisherige Zwischenpunkte liegen gemeinsam auf einem regelmäßigen
Raster von `1/32768` Sekunden. Dadurch existieren theoretische Frequenz-Aliase.
Ein unregelmäßiges Raster reduziert diese Blindstellen. Erzeugungsregel,
Punktzahl und eigener RNG-Seed werden vorab festgelegt; konkrete Punkte werden
vor der ersten Suche gespeichert und gehasht. Ein eigener Generator darf den
Zufallszustand der Suche nicht verändern.

Das Zusatzraster dient ausschließlich der Diagnose: kontinuierliche relative
RMS-/Maximalfehler berichten, ohne neue Grenzwerte keinen Bestehensmarker oder
nachträglichen Ausschluss erzeugen. Historische A–D-Klassen bleiben unverändert.
Das Raster ersetzt keinen Definitionsnachweis und garantiert keine allgemeine
Identifizierbarkeit. Familienzugehörigkeit und physikalische Parameter bleiben
getrennt; neue Parameterdiagnosen brauchen zuvor eine dokumentierte Regel.

## 4. Zweite Intervention nur bei Bedarf

Priorität hat die Skalierung der Zeitkoordinate unter dem nun ausgewählten
Suchprofil, beispielsweise u = 32t für das bisherige Zeitfenster. Die Skalierung
wird aus dem Messfenster abgeleitet, nicht aus den wahren Signalparametern.
Einheiten, Auswertung und Rückrechnung der physikalischen Parameter festlegen.

Der frühere Skalierungsversuch mit lokal 20/2 und ausgeschalteten
Häufigkeitsschaltern beantwortet diese Kombination nicht. Dieselben
Entwicklungskontrollen und eine vorher festgelegte Vergleichsregel verwenden.

Vorerst unverändert lassen:

- `should_simplify=false`, bis der bekannte Fehler der Verlustkonsistenz
  durch eine gezielte technische Gegenprüfung beziehungsweise Backendkorrektur
  geklärt ist.
- Allgemeine Grammatik; ein Verbot trigonometrischer Verschachtelungen bleibt
  eine begründungsbedürftige Reserve, kein automatisch folgender Versuch.
- Weitere Populations-, Komplexitäts-, Mutations- und Optimierereinstellungen.

Kein Ringdown-spezifisches Vortraining und kein Template als stillschweigender
Ersatz für freie Formelfindung. Stärkeres Vorwissen wäre eine eigene Methode.

### Begrenzte Konkretisierung nach PR82, beschlossen am 12.11.2026

Auf die negative Bestätigung folgt der vor Implementierung eingefrorene
[Zeitkoordinatenplan](time_coordinate_plan.md), Umsetzung und Befehle im
[Laufweg](time_coordinate.md). Acht neue gepaarte Entwicklungsblöcke:
zwei anchor, zwei variant_low, vier variant_high. Je Block frische 1 × 2.000 in
t und 1 × 2.000 in u=32t, insgesamt 16 Suchen. Faktor 32 aus dem Messfenster,
beide Zeitkoordinaten in Sekunden; keine Ableitung aus wahren Signalparametern.
300 lokale Optimiereriterationen plus fünf zusätzliche Neustarts, Grammatik,
Häufigkeitsschalter, Vereinfachungsregel und alle übrigen Optionen unverändert.
Keine historischen Übernahmen oder Checkpointfortsetzungen.

Die Literatur und bisherigen Befunde begründen diese Frage, nicht einen Vorteil
der Skalierung. Die eingefrorene Richtungsregel vergleicht beide Endpunkte
pro Signal, lässt widersprüchliche Ergebnisse offen und verändert keine 8/10-Grenze.
Originalauswahl, physische Bewertung q(32t), Kosten und alle Ausfälle erhalten.
Das Zusatzraster bleibt diagnostisch; Parameterübereinstimmung bleibt `not_assessed`.
Bei zu großem physischem Kompositionsbaum greifen weiterhin die bestehenden
Beweisgrenzen; solche ungeklärten Fälle gesondert von Kurvenfehlern zählen.

Anschließend **4 × 1.000 gegen 2 × 2.000** mit derselben ausdrücklich gewählten
Koordinate und lokal 300/5 vergleichen: je 4.000 äußere Iterationen, nicht
notwendig gleiche Kosten. Dies ist ein begrenzter Folgeabgleich der Budgetaufteilung,
kein offener dritter Suchhebel. Zuvor eigene Seeds, Paarung, verlustbasierte
Paketwahl, Ausfall-/Kostenregeln und Anschlussentscheidung einfrieren; keine
automatische Ausführung oder Sprung zu 4 × 2.000. Bei gemischtem Koordinatenbefund
die Entscheidung dafür ausdrücklich begründen.

Die bisherige Bestätigung bleibt als negativer historischer Befund erhalten.
Ihre Signale gelten ab jetzt als Entwicklungswissen; spätere unabhängige
Bestätigung braucht unberührte Fälle. Die Grenze von höchstens zwei begründeten
Suchinterventionen und die anschließende Einordnung mit der Betreuung bleiben
bestehen. Keine weiteren Suchhebel oder Seeds bis zum gewünschten Erfolg anhängen.

### Befund und Anschlussentscheidung vom 12.11.2026

PR83 ist nach vollständiger CI als `91d461c` übernommen. Der
[Zeitkoordinatenlauf 001](time_coordinate_results_manjaro_001.md) ist auf diesem
Stand ausgeführt und vollständig lesend bestätigt: 16 wissenschaftliche Suchen,
vier technische Vorlaufworker separat, keine Ausfälle. Die eingefrorene
Einordnung lautet **gemischt**. T/U erreichen auf anchor je 2/2 A ohne
Familiennachweis, auf variant_low 2/2 gegen 1/2 A (gemeinsam 2/2 gegen 0/2),
auf variant_high 1/4 gegen 3/4 A (gemeinsam 1/4 gegen 2/4).

Bei sechs ausgewählten U-Formeln, darunter vier A-Kurven, überschreitet die
physische Komposition die bestehende 20-Knoten-Grenze. Diese Nachweise bleiben
ungeklärt; kein Suchfehler und kein Beleg einer falschen Familie. Schon die
Kurvenzahlen ohne Familienprüfung widersprechen einem einheitlichen Vorteil.
U benötigt beobachtet je Signal rund 10–15 % weniger Workerzeit; dies hebt
den Kurvenverlust auf der niedrigen Variante nicht auf. Keine gepoolte Erfolgsrate.

Für die Vorbereitung des separat einzufrierenden **4 × 1.000 gegen 2 × 2.000**
bleibt **T auf allen Signalen in beiden Armen die gemeinsame Referenzkoordinate**.
Begründung ist die gezielte Untersuchung der Budgetaufteilung bei fortgeführtem
Profil; kein nachgewiesener Sieg von T. U bleibt ein offener Entwicklungsbefund,
wird aber weder signalabhängig übernommen noch nachträglich mit T kombiniert.
Plan, neue Seeds, Paarung, verlustbasierte Paketwahl, Ausfälle, Kosten und
Anschlussregel vor Implementierung einfrieren. Dieser Ergebnisbefund startet
keine neuen Suchen und verändert weder den eingefrorenen Koordinatenplan noch
die negative unabhängige Bestätigung.

### Eingefrorener Budgetvergleich nach PR84, 12.11.2026

Der [Plan](restart_budget_plan.md) ist zusammen mit Seeds, Eingaben und Erzeuger
in `2cb96a7fef73a05e6c45564292dbce2c3d7f1583` vor Implementierung eingefroren.
R hat vier frische 1.000er-Mitglieder, L zwei frische 2.000er-Mitglieder;
ursprüngliches t und lokal 300/5 bleiben gleich. Zwei anchor-, zwei niedrige und
vier hohe Blöcke ergeben 48 Aufrufe, 16 ausgewählte Paketausgaben und 32 verschiedene
Seeds. Die ersten beiden Seeds jedes Blocks paaren beide Arme, ohne Suchzustände
weiterzugeben. Die stärkere Vertretung der hohen Variante behält den begrenzten
Entwicklungsumfang des Koordinatenversuchs bei; keine allgemeine Erfolgsquote.

Die eingefrorene Richtungsregel vergleicht A-Zahl und gemeinsamen Familienerfolg
je Signal: auf keinem Signal kleiner, mindestens ein gemeinsamer Erfolg größer.
Reiner A-Gewinn ohne gemeinsamen Gewinn und widersprüchliche Richtungen bleiben
gemischt; gleiche Zahlen bleiben gleich. Kosten beschreibend erhalten, kein
nachträglicher Kostengleichstandsentscheid und keine automatische Profilübernahme.
Alle Pakete/Mitglieder einschließlich Ausfällen behalten Nenner und Kosten.
Neue Seeds oder dritte Suchinterventionen bis zum gewünschten Erfolg sind
ausgeschlossen. Nach diesem begrenzten Abgleich folgt die begründete Einordnung
mit der Betreuung vor unabhängiger Bestätigung auf unberührten Fällen.

[Laufweg und Archivbefehle](restart_budget.md) werden technisch geprüft.
Zwölf winzige Kontrollworker prüfen beide Mehrmitgliedspakete; die wissenschaftliche
48-Aufruf-Serie bleibt ein gesonderter Manjaro-Schritt. Keine Änderung älterer
Pläne, Berichte, Bewertungsverträge oder praktischer Bestätigungsgrenzen.

### Budgetbefund und weitere Einordnung vom 13.11.2026

Die vorstehende Vorbereitung ist mit PR85 nach vollständiger CI übernommen.
Der [Budgetlauf 001](restart_budget_results_manjaro_001.md) umfasst alle 48
geplanten Suchen und 16 Paketausgaben bei unverändertem t und lokal 300/5,
ohne Ausfälle. R bezeichnet 4 × 1.000, L bezeichnet 2 × 2.000.
Die unveränderte vollständige Verifikation bestätigt 48 wissenschaftliche Zellen
und zwölf technische Vorlaufworker; alle zwölf Exportdateien sind bytegleich.
Quellenbindung, unabhängige Zählungen und Endfrontdiagnose ebenfalls geprüft.

| Signal | R / L: A-Ausgaben | R / L: A mit Originalfamilie |
| --- | --- | --- |
| anchor | 2/2 · 2/2 | 2/2 · 2/2 |
| variant_low | 2/2 · 1/2 | 2/2 · 1/2 |
| variant_high | 4/4 · 4/4 | 2/4 · 3/4 |

Nach der eingefrorenen Regel ist der bestätigte Befund **gemischt**: R gewinnt
auf der niedrigen Variante einen gemeinsamen Erfolg, L auf der hohen einen.
Auf der hohen Variante sind alle Ausgaben A; zwei Originalausgaben besitzen
Definitionslücken mit gültiger Fortsetzung, ein weiterer Familiennachweis bleibt
wegen eines Zusatzterms ungeklärt. Weder Fortsetzungen noch ungeklärte Formeln
nachträglich als gültige Originalmitglieder zählen. Die bestehenden Beweisgrenzen
und Originalauswahlen bleiben unverändert.

R benötigt je Signal 25,30 %, 6,73 % und 4,94 % mehr Workerzeit als L.
Kosten liefern keinen nachträglichen Gleichstandsentscheid. Die beobachteten
Kurvenerfolge sind ein Befund dieser gezielten Entwicklungsfälle; andere Seeds,
Budgets und Pakete erlauben keinen ursächlichen Verbesserungsnachweis gegenüber
den früheren 4 × 500-/1 × 2.000-Serien. Keine gepoolte Erfolgsquote und keine
nachträgliche beste Auswahl über beide Arme. U wurde hier nicht getestet;
sein früheres signalabhängiges Indiz bleibt offen.

Nach abgeschlossener Quellenprüfung folgt die gemeinsame Einordnung mit der
Betreuung und eine begründete Entscheidung über ein festes Profil für unabhängige
Bestätigung auf unberührten Fällen oder die Begrenzung der erreichbaren Aussage.
Die frühere verfehlte 8/10-Grenze bleibt bestehen; zwei/zwei/vier bekannte
Entwicklungsblöcke prüfen sie nicht erneut. Kein automatischer weiterer
Iterations- oder Koordinatenvergleich, keine dritte Suchintervention bis zum
gewünschten Erfolg. Die bewusste Profilübernahme in den tatsächlichen allgemeinen
gewichteten Laufweg bleibt vor einem späteren Rauschpilot erforderlich;
Struktursuche und Konstantenoptimierung müssen dieselbe Gewichtung verwenden.

## 5. Suchprofil in den tatsächlichen späteren Laufweg übernehmen

Beim historischen Codeabgleich auf main 46da82ec7bfe24614e0b3fc3203258535343d848 verwendete
`src/ringdown_sr/symbolic.py` im allgemeinen Suchprofil lokal 20/2 und
ausgeschaltete Häufigkeitsschalter. Die jüngsten rauschfreien Spezialversuche
verwendeten 300/5 und eingeschaltete Schalter. Dies ist bei Übernahme erneut
zu prüfen und vor dem Rauschpilot bewusst abzugleichen.

Das ausgewählte Profil einschließlich Zeitkoordinate, Vereinfachung,
Kandidatenauswahl und Nachbearbeitung in den tatsächlich vorgesehenen
Laufweg übertragen. Dort zuerst rauschfrei kontrollieren. Die gewichtete
Zielfunktion muss sowohl die Struktursuche als auch die lokale
Konstantenoptimierung bestimmen; eine Übernahme des Profils darf sie nicht
unbemerkt durch gewöhnliche MSE ersetzen.

## 6. Eingefrorene Bestätigung

Konkretisierung und Beschluss vom 09.11.2026 nach lesender Auswertung beider
Vergleiche und Übernahme von PR79: [Bestätigungsprotokoll](restart_confirmation_plan.md)
mit drei festen Signalen, davon der Anker und zwei bisher ungenutzte Kombinationen;
je zehn neue gepaarte Seedblöcke. Viererpakete mit je 500 Iterationen gegen eine
frische 2.000er-Kontrolle, beide bei lokal 300/5. 30 Paketausgaben plus 30
Kontrollausgaben aus insgesamt 150 Suchaufrufen. Die frühere 120-Aufruf-Variante
betrachtete nur das ausgewählte Profil; 30 lange Kontrollen kommen für den
beschlossenen direkten Vergleich hinzu. Keine erneute offene Budgetoptimierung.

Praktische Grenze für das vorab ausgewählte Neustartprofil beschlossen:
**mindestens 8/10 gemeinsame A-/Originalfamilienerfolge je Signal**.
Offene Familienbeweise sind keine bestätigten gemeinsamen Erfolge und kein
Nachweis der Nichtzugehörigkeit. Die Grenze ist kein Literaturstandard,
kein statistischer Nachweis von mindestens 80 % wahrer Erfolgswahrscheinlichkeit
und kein Überlegenheitskriterium gegenüber der langen Suche. Beide Arme,
Paarungen, Ausfälle, marginale Unsicherheitsintervalle und reale Kosten berichten;
keine gepoolte Erfolgsquote über unterschiedliche Signale.

Drei getrennt ausführbare, vorher vollständig geplante Signalabschnitte mit
je 50 Aufrufen erlauben Pausen. Die gemeinsame Entscheidung erfordert die
lesende Prüfung aller Abschnitte mit gleicher Herkunft und numerischer Umgebung.
Auch nach einem negativen ersten Abschnitt bleiben die weiteren vorgesehen.
Kein Resume oder automatischer Wiederholungsauftrag nach Abbruch. Seeds,
Signale, Reihenfolge, Auswahl, Kosten und Fristen stehen im eingefrorenen Plan;
[Bedienung](restart_confirmation.md), tatsächliche Prüfungen und Ausführung
im [Fortsetzungsstand](representation_implementation_status.md) getrennt führen.

Das unregelmäßige Prüfraster bleibt ausschließlich diagnostisch. Historische
A–D-Regeln, Struktur-/Restverträge und Parameterstatus bleiben erhalten. Tuning
an Bestätigungsfällen würde sie zu Entwicklungsfällen machen. Vor dem Rauschpilot
ist das geprüfte 300/5-Profil im allgemeinen späteren Laufweg ausdrücklich zu
übernehmen; seine Gewichtung muss Struktur- und Konstantensuche bestimmen.
Die jetzige rauschfreie Bestätigung allein belegt diesen gewichteten Pfad nicht.

### Bestätigungsbefund und Planfortschreibung vom 12.11.2026

Die [vollständig geprüfte Serie 001](restart_confirmation_results_manjaro_001.md)
umfasst alle 150 geplanten Suchen und den technischen Manjaro-Vorlauf.
R erzielt auf anchor/variant_low/variant_high 10/10, 10/10, 4/10 A-Ausgaben,
davon 8/10, 10/10, 4/10 mit gültiger Originalfamilie. I erzielt 5/10, 7/10,
7/10 A, davon 4/10, 5/10, 7/10 gemeinsam. Die praktische Grenze ist beim dritten
Signal verfehlt; dort sind alle A-Familien nachgewiesen, sodass offene
Strukturbeweise den A-Verlust nicht erklären. Keine Ausfälle, alle Kosten bekannt.
R benötigt je Signal rund 22–26 % mehr Workerzeit und geringfügig weniger
Verlustaufrufe. Weder allgemeine Überlegenheit noch Laufzeitgewinn bestätigt.

Die am 12.11.2026 ergänzte [Kombinationsdiagnose](restart_confirmation_results_manjaro_001.md#nachträgliche-kombination-beider-arme)
zählt je Block höchstens einen Erfolg aus den beiden Originalausgaben:
9/10, 10/10 und 7/10 A plus Originalfamilie. Bei variant_high ergänzen die
R-Ausgaben keinen I-Erfolg; beide Arme verfehlen A in Block 1, 5 und 7.
Damit schließt auch diese Rückschau die Wiederholbarkeitslücke nicht.
Die Verwendung nachträglicher Klassen-/Familienkenntnis ist keine zulässige
Auswahlregel eines neuen Verfahrens. Eine tatsächliche Kombination benötigte
eine vorab festgelegte Auswahl und die Kosten aller fünf Suchen mit insgesamt
4.000 äußeren Iterationen je Block; sie ist hier nicht bestätigt oder beschlossen.

Die begrenzte Diagnose aller gespeicherten Fronten findet auch in den sechs
Nicht-A-Paketen des dritten Signals keine alternative A-Ausgabe. Das belegt
keine vollständige Evolutionsgeschichte und identifiziert noch keine konkrete
Suchursache. Die drei Signale erlauben keine isolierte Erklärung durch Frequenz
oder einen anderen gleichzeitig veränderten Parameter.

Historische Einordnung vor der oben datierten Konkretisierung von Phase 4:
Gemäß eingefrorenem Plan den Befund und Forschungsanspruch mit der
Betreuung einordnen: Grenzen freier SR oder stärkeres Vorwissen als ausdrücklich
benannte Variante. Die Grenze nicht nachträglich lockern, keinen jeweils besten
Arm als Ersatz auswählen und keine zusätzlichen Seeds bis zum Erfolg anhängen.
Die bereits bedingt vorgesehene Zeitnormalisierung bleibt eine begründungsbedürftige
zweite Intervention, kein automatischer Laufauftrag. Tuning an diesen Fällen
würde sie zu Entwicklungsfällen machen. Der Rauschpilot folgt nicht unmittelbar
auf diese verfehlte Bestätigung; seine Voraussetzungen und die bewusste
Profilübernahme aus Phase 5 bleiben bestehen.

### Erneute Bestätigung beschlossen am 13.11.2026

Der gemischte Budgetbefund begründet eine begrenzte Bestätigung der unveränderten
Verfahren auf **drei neuen Signaldefinitionen**. R: 4 × 1.000 bleibt vorläufiger
Kandidat wegen seiner durchgehenden A-Kurven im Entwicklungsbestand;
L: 2 × 2.000 bleibt aktive Kontrolle wegen geringerer Workerzeit und des höheren
gemeinsamen Erfolgs auf der hohen Entwicklungsvariante. Dies ist keine belegte
allgemeine Überlegenheit von R und keine nachträgliche Umdeutung der früheren
negativen Bestätigung.

Der [getrennt eingefrorene Plan](restart_budget_confirmation_plan.md), Seeds,
Eingaben und Erzeuger sind vor Implementierung festgelegt; die öffentliche
Commitbindung des unveränderten Inhalts ist `352b7b5`.
`confirm_low`, `confirm_mid` und `confirm_high` erhalten je zehn gepaarte
Blöcke: insgesamt 180 frische Suchen, 120 verschiedene Seeds und 60 Paketausgaben.
Beide Arme bleiben in ursprünglichem t, lokal 300/5 und sonst unveränderten
Optionen; keine Kombination mit 4 × 500, keine neue Koordinaten- oder Budgetstaffel.
Der [Manjaro-Laufweg](restart_budget_confirmation.md) trennt technische Abnahme,
spätere wissenschaftliche Ausführung und lesende Gesamtverifikation.

Hauptentscheidung ist vorab R zugeordnet: **mindestens 8/10 gemeinsame
A-/Originalfamilienerfolge auf jedem der drei Signale**. L erhält dieselbe
praktische Prüfung separat; ein L-Erfolg ersetzt keine verfehlte R-Grenze.
Lückenhafte Originale mit gültiger Fortsetzung und ungeklärte Zusatzterme
zählen nicht als gültige Originalfamilie. Die bestehenden Beweisgrenzen und
`not_assessed` für neue Parameterübereinstimmungen bleiben bestehen.
Gepaarte Gewinne/Verluste, Kosten und marginale exakte Binomialintervalle
beschreiben den Vergleich; keine nachträgliche Armwahl, gepoolte Erfolgsquote,
Signifikanz- oder Überlegenheitsentscheidung. Zehn Blöcke sind eine pragmatische
Begrenzung, keine behauptete Powerberechnung; 8/10 belegt nicht eine wahre
Erfolgswahrscheinlichkeit von mindestens 80 %.

Die drei Kombinationen sind vorab festgelegte Innenbereichsfälle des bekannten
Parameterkastens, keine zufällige Signalstichprobe und kein erneuter Test der
zuvor schwierigen Randkombination. Neue Seeds allein auf den bereits benutzten
Signalen würden keine Übertragung auf neue Signaldefinitionen prüfen. Auch
ein positives Ergebnis dieser Serie hebt die früheren negativen Befunde nicht
auf und bestätigt keine Robustheit auf dem ganzen Parameterkasten.

Alle vorgesehenen Fälle einschließlich zulässiger Ausfälle bleiben im Nenner
und in den Kosten; kein vorzeitiger wissenschaftlicher Abbruch, kein automatischer
Neustart oder zusätzliche Seedrunde bis zum gewünschten Ergebnis. Integritätsfehler
und Unterbrechungen sperren die Freigabe. Bei Nichterfüllung Befund und erreichbaren
Forschungsanspruch mit der Betreuung einordnen, keinen weiteren Suchhebel öffnen.
Die bewusste Profilübernahme nach Phase 5 in den allgemeinen gewichteten Laufweg
bleibt vor dem Rauschpilot erforderlich: Gewichtung sowohl in Struktursuche als
auch Konstantenoptimierung. Diese rauschfreie Bestätigung prüft diesen späteren
gewichteten Laufweg nicht.

### Bestätigungsbefund und Anschluss vom 14.11.2026

Der [Originalbefund](restart_budget_confirmation_results_manjaro_001.md) umfasst
alle 180 frischen Suchen, 60 verlustbasiert ausgewählte Paketausgaben und keine
Ausfälle. R: 4 × 1.000 erreicht auf `confirm_low`, `confirm_mid`, `confirm_high`
jeweils 10/10 A-Kurven und 10/10, 10/10, 9/10 gemeinsame Originalfamilienerfolge.
L: 2 × 2.000 erreicht 9/10, 9/10, 8/10 A-Kurven und 9/10, 7/10, 7/10 gemeinsame
Erfolge. Die praktische Hauptgrenze ist für R erfüllt, für L nicht; dies ist
keine statistische Überlegenheitsentscheidung und keine Auswahl zwischen Armen.
Die vollständige eigene lesende Verifikation und alle zwölf bytegleichen
wissenschaftlichen/technischen Verify-Exporte bestätigen diesen Befund.

Nach dieser abgeschlossenen Quellenprüfung folgt der bereits vorgesehene abgegrenzte
Schritt aus Phase 5: den tatsächlichen allgemeinen Laufweg erneut gegen den
bestätigten Spezialtreiber abgleichen und das gewählte R-Profil bewusst übernehmen.
Dazu gehören ursprüngliche Zeit t, vier vollständig frische 1.000er-Suchen,
lokal 300/5, beide Häufigkeitsschalter, allgemeine Grammatik,
`should_simplify=false` und genau eine verlustbasierte Paketausgabe. Zuerst dort
rauschfrei kontrollieren; bei gewichteten Läufen muss dieselbe Gewichtung
Struktursuche und Konstantenoptimierung bestimmen. Diese Ergebnisdokumentation
implementiert oder startet weder die Profilübernahme noch den Rauschpilot.

Keine zusätzliche Iterationsstaffel, Kombination mit 4 × 500, nachträgliche
Formelbereinigung oder weitere Seedrunde auf diesen Bestätigungsfällen.
Kosten bleiben gemessen und getrennt vom praktischen Kriterium. Drei feste
Innenbereichssignale und marginale Binomialintervalle bestätigen keinen ganzen
Parameterkasten oder eine wahre Erfolgswahrscheinlichkeit von mindestens 80 %.
Die alte negative Bestätigung, gemischten Entwicklungsbefunde und
`not_assessed` für neue Parameterübereinstimmungen bleiben unverändert.

### Profilübernahme beschlossen am 14.11.2026

Nach Übernahme der Ergebnisdokumentation in PR #88 auf `1f2cb1e` wird der
Anschluss aus Phase 5 umgesetzt. Der allgemeine Schema-3-Weg verwendete bisher
eine Suche je Gewichtungsarm und lokal 20/2. Deshalb erhält der allgemeine
Laufweg einen ausdrücklich gewählten Schema-4-Paketauftrag: vier frische
1.000er-Suchen bei lokal 300/5, eingeschalteten Häufigkeitsschaltern,
allgemeiner Grammatik, `should_simplify=false`, ohne Größen-Warmup und in
ursprünglicher Zeit t. Alte Aufträge und Archive bleiben unverändert.

Jeder Gewichtungsarm erhält denselben vorab gespeicherten Viererseedblock,
aber eigene Prozesse. Je Paket wird genau eine unveränderte Originalauswahl
nach tatsächlichem Trainingsverlust, Komplexität und Mitgliedsposition gewählt.
Trainingsverluste unterschiedlicher Gewichtungsarme werden nicht zur Armwahl
verglichen. Die feste Kovarianz bestimmt weiterhin sowohl Struktursuche als
auch Konstantenoptimierung. Der reine MSE-Replay des Spezialtreibers darf
nicht unbesehen auf gewichtete Verluste übertragen werden; native
Residuenreduktion und Baumvorhersage sind getrennt numerisch abzusichern.

Die Abnahme verwendet kleine technische Suchbudgets, feste analytische
Gewichtungsfälle und saubere Beobachtungen mit einer separat festgelegten
positiv definiten Testkovarianz. Diese technische Gewichtungsmatrix behauptet
kein vorhandenes Rauschen und umgeht nicht die positive Varianzvorgabe der
bestehenden Datengenerierung. Reduzierte Budgets werden ausdrücklich
gespeichert und sind kein wissenschaftlicher R-Erfolgsnachweis. Details,
Prüfstand und Bedienung stehen im bestehenden
[Pilotdokument](symbolic_pilot.md#bestätigtes-r-profil-im-allgemeinen-laufweg-schema-4)
und [Fortsetzungsstand](representation_implementation_status.md).

Dies öffnet keinen dritten Suchhebel. Der Bestätigungsbefund bleibt auf seine
drei festen Signale begrenzt. Nach technischer Abnahme folgt die begrenzte
Rauschpilotplanung mit getrennten Rausch-, Hintergrund- und Suchzufallsquellen;
keine wissenschaftliche Ausführung wird durch diesen Implementierungsschritt
vorweggenommen.

Technischer Stand, ergänzt am 14.11.2026:
[PR #89](https://github.com/craexxn/ringdown-sr/pull/89) ist nach KI-basiertem
Review und vollständiger [Ready-CI](https://github.com/craexxn/ringdown-sr/actions/runs/43601849555)
als `8b9c6ef` übernommen. Auf `609bc29` bestanden zuvor lokal 3.896 Pythonfälle,
sechs kleine native Worker und neun analytische Gewichtungs-/Optimiererfälle.
Der technische Manjaro-Vorlauf auf dem tatsächlichen Merge ist inzwischen am
Originalarchiv lesend bestätigt: sechs kleine Suchworker und neun analytische
Kontrollen, ursprüngliche Dateien unverändert. Damit ist die zusätzliche
technische Kontrolle abgeschlossen. Sie ist keine wissenschaftliche Rauschserie
und erweitert die Aussagegrenzen der unabhängigen Bestätigung nicht.
Das wissenschaftliche Rauschpilotprotokoll ist inzwischen beschlossen und
mit PR91 übernommen; seine Ausführung bleibt separat. Prüfnachweise im
[Fortsetzungsstand](representation_implementation_status.md), Archiv und offene
Sicherung im [Index](results_index.md#technische-profilübernahme-vom-14112026).

## 7. Rauschpilot und Hauptversuchsplanung

Konkretisierung vom 14.11.2026: Der getrennt versionierte
[beschlossene Plan](noise_pilot_plan.md) setzt den bestehenden Rahmen in eine
begrenzte Matrix um. Festgelegt sind 144 neue Suchen: `confirm_mid`,
weißes und AR(1)-Rauschen bei sigma/A=0,05, sechs unabhängige Blöcke je Modell,
drei Arme mit je vier 1.000er-Suchen bei lokal 300/5. Die Alternative mit
72 Aufrufen wurde wegen geringerer Replikation nicht gewählt; 288 Aufrufe
sind für den ersten Pilot zurückgestellt. Mehr Wiederholungen je
Bedingung haben zunächst Vorrang vor zusätzlichen Pegeln. Ein bekanntes Signal
und eine feste Hintergrundmenge ergeben einen explorativen Pilot, keine neue
unabhängige Bestätigung oder allgemeine Erfolgswahrscheinlichkeit.

Die Literaturgrundlage ist im Protokoll mit ihrem jeweiligen Geltungsbereich
benannt. Die bestehende Kovarianzmethode bleibt erhalten; die Mengen
64/128/256 werden als ein bewusst datenarmes Szenario eingeordnet. Primärmaß
ist der amplitudennormierte Fehler zur sauberen Wahrheit nach unveränderter
Auswahl. Ausfälle, Zusatzraster und Strukturbeweise bleiben getrennt.
Stand vom 15.11.2026: PR90/91 und der vollständige
[Implementierungslaufweg aus PR92](noise_pilot.md) sind übernommen; vollständige
CI bestanden. Der Manjaro-N128-Vorlauf ist am Original lesend bestätigt:
drei erfolgreiche Zehnerworker bei lokal 300/5, vollständiger Aufruf
161,847 Sekunden, keine neuen Suchen bei der Nachprüfung. Der Ressourcenbefund
begründet keine Friständerung. Die 144er-Serie ist der nächste separate
Ausführungsschritt auf unverändertem `eb663a0`; am 15.11.2026 war ihr Start
noch nicht belegt. Der nachgereichte wissenschaftliche Befund folgt unten.
Gerätebelege, Kosten und Grenzen des Vorlaufs stehen im
[Fortsetzungsstand](representation_implementation_status.md#technischer-manjaro-n128-nachweis-vom-15112026).
Der Vorlauf ist kein wissenschaftlicher Robustheits- oder Laufzeitnachweis
für Tausenderläufe. Das eingefrorene Protokoll und historische Bewertungen
bleiben unverändert.

**Auswertung und nächste Planung, ergänzt am 16.11.2026:** Der separate
[144er-Pilot 001](noise_pilot_results_manjaro_001.md) ist inzwischen vollständig
lesend bestätigt: 36 Paketausgaben, keine Ausfälle, rund 13 h 12 min Serienzeit.
Geschätzte Gewichtung erreicht gegenüber gewöhnlicher MSE keinen kleineren
mittleren primären Rekonstruktionsfehler: Delta +0,000418 bei white und
+0,003293 bei AR(1), jeweils sechs vollständige Paare. Das ist eine Beschreibung
dieses Piloten, kein allgemeiner Nachweis einer Unterlegenheit oder Gleichwertigkeit.
Die bekannte Kovarianz bringt unter AR(1) ebenfalls keinen deutlichen mittleren
Gewinn und zeigt in Block 5 eine nachgerechnete Zwischenpunktspitze bis 1,83 A;
Zusatzraster und Definitionsnachweis bleiben getrennte notwendige Diagnosen.
Die geschätzte AR(1)-Matrix stammt aus M_train/N=0,5 mit starkem
Shrinkage; daraus folgt keine isolierte Kausaldiagnose des SR-Ergebnisses.

**Anschlussentscheidung vom 16.11.2026:** Nach Übernahme des Ergebnisnachtrags
mit PR93 folgt zunächst die [begrenzte Hintergrundstudie](noise_background_plan.md):
20 frische AR(1)-Blöcke als Hauptfrage und sechs frische white-Kontrollblöcke,
**520 Suchen und 130 Paketausgaben**. Pro Block O/K einmal neu und E bei
64/256/1.024 Trainingsfenstern. Kleine Trainingsmengen sind exakte Präfixe des
1.024er-Pools; unabhängige Validierung 128 und Kontrolle 256 bleiben konstant.
Bekanntes Signal, Pegel, Schätzer und Profil 4 × 1.000 bei lokal 300/5 bleiben
fest. Keine historische Kontrollwiederverwendung, keine neue Suchbudgetstaffel,
Grammatikänderung oder Zeitkoordinatenoptimierung.

Künftig primär E1024 minus O des RMSE/A auf einem neuen vorab gebundenen
unregelmäßigen Raster; sekundär E1024 minus E64. Der geänderte Endpunkt folgt
aus den nachgewiesenen Zwischenpunktspitzen und gilt ausschließlich prospektiv.
Historischer Trainingsendpunkt und alle 144er-Bewertungen bleiben erhalten.
Deskriptive Effekte, Streuung, approximative Unsicherheit und geplante Ausfallnenner
getrennt berichten; kein automatischer Sieger, kein binärer Bestehensmarker,
keine Übertragung von 8/10. Die Fallzahl ist eine Ressourcen-/Präzisionsabwägung,
keine Powergarantie aus sechs Pilotpaaren. Eine spätere konfirmatorische
Effekt-/Äquivalenzaussage benötigt eigene Grenzen und Fallzahlplanung.

Ergebnisse ab diesem Beschluss mit **Plot und vollständiger Originalformel**
samt zugeordneten Quelldaten liefern, bei Serien für alle geplanten Ausgaben.
Native Trainingsvorhersage und lesenden Replay an festgelegten Rastern
unterscheiden; auch Ausfälle, Definitionslücken und Spitzen sichtbar lassen.
Keine geglättete Ersatzformel und keine Plotbewertung als Suchauswahl verwenden.

**Umsetzung, ergänzt am 16.11.2026:** Der Methodenplan ist mit PR94 getrennt
übernommen und bleibt unverändert. Der [fünfarmige Laufweg](noise_background.md)
mit bestehenden Adaptern, lesender Verifikation und gebundenem Plotexport ist
nach lokalen Prüfungen, gezielten KI-Reviews und vollständiger Ready-CI
mit [PR #95](https://github.com/craexxn/ringdown-sr/pull/95) ausdrücklich
freigegeben und als `bd42634b888c2dbaa5a92726b9a1f9851c766a48` übernommen.
Der neue Manjaro-Vorlauf ist mit fünf nativen N128-Zehnerworkern, separatem
Replay sowie allen fünf Plots, Originalformeln und Punktdaten am Originalarchiv
lesend bestätigt. Gesamtaufruf 245,764 s, längster Worker 49,237 s;
die Ressourcenbewertung begründet keine Änderung der eingefrorenen Fristen.
Details und Grenzen stehen im
[Fortsetzungsstand](representation_implementation_status.md#technischer-manjaro-n128-nachweis-vom-16112026).
Der anschließend übermittelte wissenschaftliche Versuch ist nach Vorbereitung
aller 26 Eingaben begonnen und bei `ar1-01/estimated_64/member-04` durch den
Uhrenintegritätswächter gesperrt. Ein System-Suspend innerhalb des Fits ist
im übermittelten Journal belegt; Kalender- und monotone Fitzeit unterscheiden
sich um 183,904537 s. Übermittelte Serienabbruchzeit 4.674,278525 s monoton,
ohne Suspend und mit unvollständiger CPU-Messung; Einzelheiten oben im
Fortsetzungsstand. Kein verifiziertes wissenschaftliches Ergebnis oder
Originalarchiv übermittelt. Nächster Schritt ist die unveränderte Bewahrung
des Versuchs, lesende Prüfung der Originale und Teilkosten sowie Vorbereitung
eines Betriebswegs mit Suspend-Sperre. Der Laufweg enthält dafür getrennte
Archivierungsbefehle und einen noch nicht gestarteten manuellen Versuch 002
unter unverändertem Protokoll; keine Teilresultate aus 001 übernehmen.
Kein automatischer Neustart, keine Umklassifikation
zum numerischen Fehler und keine Änderung von Methoden, Uhrenwächter oder
Fristen; der Dokumentationsbranch ersetzt den Ausführungscheckout nicht.
Die alte 144er-Serie war bereits wissenschaftliche Ausführung;
der technische Vorlauf für die neue Studie liefert keine neuen Qualitätsnachweise
oder Laufzeit-/Speichergarantie. Gemeinsame Archivablage und Zweitkopie bleiben offen.

**Ergebnisnachtrag vom 19.11.2026:** Der getrennte
[Hintergrundlauf 002](noise_background_results_manjaro_002.md) umfasst
520 abgeschlossene Suchen und 130 erfolgreiche Pakete bei rund 50 h 42 min
Serienzeit. Das vollständige Archiv samt repariertem Plotexport ist hashgeprüft;
unabhängige Statistik-, Herkunfts- und Plotaudits sowie die eigene vollständige
Serienverifikation bestehen. Die Originalauswahl bleibt erhalten.

Mehr Hintergrundtraining verbessert Matrixabweichung und Kontrollscore in
allen 20 AR(1)-Blöcken; der primäre mittlere SR-Kontrast E1024−O ist dennoch
**+0,01697744**, mit approximativem marginalem 95%-Intervall
**[−0,01576760; +0,04972247]**. Einzelne Zwischenpunktspitzen, darunter
16,310949 A, bleiben in allen Statistiken und Grafiken sichtbar. Dieser Befund
begründet keine automatische Armwahl und keine weitere Hintergrundstaffel.

Die danach beauftragte [lesende Endfrontdiagnose](noise_background_candidates_manjaro_002.md)
ist am 19.11.2026 mit zuvor festgelegtem Umfang durchgeführt: 636 gespeicherte
Kandidaten aus 48 Workern, sechs auffällige Fall-Arme und deren gewöhnlich
gewichtete Vergleiche. Alle sechs auffälligen Ausgaben haben bereits im
ausgewählten Worker Alternativen mit kleineren RMSE und Maximalfehlern auf
beiden Zusatzrastern. Ihre ursprüngliche Trainingsverlustauswahl ist korrekt;
die nachträglich anhand der Wahrheit benannten Diagnosezeugen ersetzen sie nicht.

Damit ist die methodische Auswahlfrage vor einer langen Wiederholungsserie
vorrangig zu klären. Ein Suchzufallsvergleich bei festen Inputs und Matrizen
könnte die Streuung der bisherigen Regel weiterhin untersuchen; allein durch
Wiederholung ist keine Behebung der Zwischenpunktfehler begründet. Ein solcher
Lauf wäre gesondert vorab zu planen und bleibt ein Vorschlag.
Frequenzgrenzen, Grammatik-, Auswahl- oder Samplingänderungen sind eigenständige
Methodenänderungen. Keine neuen Seeds, Budgets oder Läufe sind damit beschlossen.
Der eingefrorene Hintergrundplan bleibt unverändert; weitere Bedingungen erst
aus dem vollständigen Befund begründen.

**Methodenentscheidung vom 19.11.2026:** Der anschließend beauftragte
[lesende Auswahlvergleich](noise_background_selector_pilot_001.md) prüft genau
eine festgelegte Alternative auf allen 130 bisherigen Paketen: PySRs
`best`-Heuristik auf einer ausdrücklich definierten gemeinsamen Front der
vier Worker gegenüber der unveränderten Trainingsverlustwahl. Die Regel nutzt
keine saubere Wahrheit zur Auswahl, keine neue Messung und keine neue Suche.
Der Faktor 1,5 stammt aus PySR 2.6.0 und wird nicht aus den auffälligen
Beispielen angepasst. Auswahl, Gleichstände und numerische Randfälle sind
vor neuer Auswertung gebunden; diese Daten bleiben Entwicklungsdaten.
Ein tragfähiger Pilotbefund soll die Vorbereitung eines frischen Vergleichs
mit 32 AR(1)- und zehn weißen Blöcken, O/K/E1024 und je vier Suchworkern
begründen. Die 504 Worker sind eine Ressourcenplanung für das verfügbare
Zeitfenster, keine Powerberechnung oder bereits ausgeführte Studie.

**Ergebnisabgleich desselben Methodenpiloten vom 19.11.2026:** Die vollständige
Auswertung und unabhängige Gegenrechnung der 260 Ausgaben ergeben einen
negativen Entwicklungsbefund für diese eine festgelegte Heuristik. In allen
zehn Modell-/Armgruppen steigt der mittlere unregelmäßige RMSE; beim vorher
benannten Fokus AR(1)/E1024 von 0,04071315 auf 0,08743199. Die Regel korrigiert
einige bekannte Spitzen, erzeugt aber neue große Fehler auch mit einfachen
hochfrequenten Originalformeln. Der detaillierte
[Befund](noise_background_selector_pilot_001.md) erhält alle Verbesserungen,
Verschlechterungen und numerischen Grenzen. Die Bedingung eines tragfähigen
Pilotansatzes für die vorgeschlagene 504-Worker-Serie ist damit fachlich nicht
gegeben; das ist keine nachträglich eingeführte statistische Bestehensgrenze.
Keine weitere Regelanpassung oder lange Suche ausführen. Vor einem anderen
Versuch klären, welche zusätzliche Information oder wissenschaftlich begründete
Modellbeschränkung das erkennbare Problem adressieren soll. Die bestehenden
Originalstudien und der negative Methodenpilot bleiben unverändert erhalten.

**Anschlussdiagnose vom 19.11.2026:** Die
[lesende Aliasuntersuchung](noise_background_alias_diagnostic_001.md)
grenzt die Mehrdeutigkeit des gleichmäßigen Rasters an den vorhandenen
Ausgaben ein. Für zertifizierte affine Sinus-/Kosinusphasen lassen
Frequenzverschiebungen um ganzzahlige Vielfache der Abtastrate die
Messwerte in reeller Arithmetik unverändert. Keine Kovarianzgewichtung
kann solche identischen Residuen unterscheiden. Konstruierte
Aliasrepräsentanten bleiben ausdrücklich Diagnosen, keine Ersatzmodelle.
Ein kontrollierter Vergleich gleichmäßiger und tatsächlich ungleichmäßiger
Akquisition bei gleichem N ist damit eine begründete Anschlussoption;
die hierfür erforderliche kontinuierliche Fortsetzung des AR(1)-Modells
wäre eine neue, offenzulegende Annahme. Der Bericht grenzt Restaliase,
freie Phasen und numerische Rundung ein.

Die zugleich geprüfte Literaturfrage zur langen Hintergrundaufnahme bleibt
eigenständig: Die bisherigen unabhängigen Fenster entsprechen nur
2/8/32 s Samplevolumen; sie sind kein Vergleich von 64 gegen rund 4096 s
zusammenhängenden Rauschdaten. Der verlinkte Bericht ordnet den
Dauereffekt und Unterschiede der Schätzverfahren anhand der Primärquelle ein.
Vor einer Langlaufentscheidung wird zunächst ein günstiger, separat
vorab geplanter Vergleich der Hintergrunddauer und Kovarianzschätzer
empfohlen. Das ist ein Vorschlag ohne neue Seeds, Eingaben oder Ausführung.
Eine solche bessere Schätzung würde die mathematische Rastermehrdeutigkeit
nicht aufheben; beide Fragen sind getrennt zu untersuchen.

**Anschlussbeschluss und Umsetzung vom 19.11.2026:** Der danach festgelegte
[Folgeplan](noise_followup_plan.md), Vorabplancommit
`a37bf90fe439619fd263d6c06d868c6ff4ea00e8`, untersucht beide Fragen getrennt
in 26 frischen gepaarten Fällen (20 AR(1), sechs White). Eine günstige eigene
Kovarianz-/PSD-/ACF-Diagnose ohne SR geht den wissenschaftlichen Suchen voraus;
ihre technische Integrität und vollständige Rechenschaft bilden das Gate,
kein günstiger Effekt und keine automatische Auswahl eines anderen Schätzers.
Block A verwendet 416 Worker für uniforme O/K/64-s-/4096-s-Bedingungen;
Block B 208 neue Worker für tatsächlich ungleichmäßige O/K-Messungen und
referenziert die 52 gemeinsamen Uniform-O/K-Pakete aus A. Die Kontrollkosten
werden nicht als neue Suchkosten gezählt. Die kontinuierliche Fortsetzung
des korrelierten Rauschmodells ist eine ausdrücklich neue Annahme.

Primär sind unter AR(1) die gepaarten Fehlerdifferenzen 4096 s minus 64 s
und Jitter-K minus Uniform-K. Weiße Kontrollen, Ausfälle und bekannte Kosten
werden getrennt berichtet; keine neue Bestehensgrenze oder automatische
Armwahl. R mit 4 × 1.000 bei 300/5 und die ursprüngliche `accuracy`-Auswahl
bleiben erhalten. Originalformeln, alle gespeicherten Punktdaten und
Kontrastplots werden separat an ihre Quellen gebunden. Der
[Laufweg](noise_followup.md) ist in
[PR #102](https://github.com/craexxn/ringdown-sr/pull/102) implementiert.
Die [Entwicklungsabnahme](noise_followup_development_001.md) zeigt günstigere
Matrixfehler durch längeren Hintergrund für die korrelierten Diagnosefälle,
aber keinen allgemeinen Vorteil bei den weißen Kontrollen. Die methodische
Festlegung bleibt erhalten. Die wissenschaftliche Suchausführung ist offen;
der vollständige Ready-CI-Nachweis wird im PR geführt.
Die vorherige Aliasdiagnose und die historischen Versuchspläne bleiben erhalten.

Zunächst wenige Signale und Rauschbedingungen wählen. Rauschrealisierungen,
Hintergrunddaten und Suchseeds als unterschiedliche Zufallsquellen behandeln.
Mehrere Suchseeds auf einer einzigen Rauschrealisierung belegen keine allgemeine
Rauschrobustheit.

Gewichtungsverfahren anhand derselben Beobachtungsdaten und vorab bestimmten
Seed-Blöcke vergleichen. Kovarianz aus getrennten Hintergrunddaten bestimmen;
Regularisierung nachvollziehbar festlegen. Die resultierende Kovarianz bleibt
innerhalb der gesamten Suche einschließlich Konstantenoptimierung konstant.

Maßgeblich sind Fehler gegen das saubere Referenzsignal, Struktur,
Parameterabweichungen, Ausfälle und Kosten. Unterschiedlich gewichtete
Trainingsverluste sind kein gemeinsamer Qualitätsmaßstab zwischen Verfahren.
A-D bleibt eine beschreibende Skala; rauschfreies A ist unter Rauschen kein
automatisches allgemeines Bestehenskriterium.

Die beschlossene begrenzte Hintergrundstudie konkretisiert diesen nächsten
Schritt; bei ihrer Umsetzung weiterhin den
[Kovarianzplan](covariance_method_plan.md) und
[SR-Methodenplan](symbolic_regression_method_plan.md) berücksichtigen.

## Grenze des Entwicklungszyklus

Höchstens zwei begründete Suchinterventionen, danach eine eingefrorene
Bestätigung und eine Entscheidung. Bei ausreichender Wiederholbarkeit zum
Rauschpilot übergehen. Andernfalls mit der Betreuung den Forschungsanspruch
festlegen: stärkeres Vorwissen als ausdrücklich benannte Variante oder eine
Untersuchung der Grenzen freier SR. Keine unbeschränkte Parametersuche.

## Beschlossene Regeln und vor dem Rauschpilot noch festzulegen

- Zielintervall aus tatsächlichen Trainingsendpunkten, Strukturbeweise und
  Ressourcen gemäß bestehenden Verträgen anwenden; diese Regeln sind beschlossen.
- Für die neue Bestätigung ist die unveränderte Originalformel das endgültige
  Ausgabemodell; keine nachträgliche Beseitigung von Definitionslücken oder
  Zusatztermen. Eine mögliche spätere Nachbearbeitungsvariante bräuchte einen
  eigenen Methodenbeschluss und ändert diese Bestätigung nicht.
- Seeds, Bestätigungssignale, Auswahl-/Kostenregeln und 8/10-Grenze sind
  im Bestätigungsprotokoll vom 09.11.2026 festgelegt; Umsetzung, vollständige
  technische CI, separates Review und Übernahme sind mit PR #80 abgeschlossen.
  Technischer Manjaro-Vorlauf und wissenschaftliche Serie sind inzwischen
  vollständig lesend bestätigt; die praktische Grenze ist verfehlt. Dies ist
  ein historisch abgeschlossener Versuch. Aktuell gilt der gesonderte Beschluss
  vom 13.11.2026 mit neuen festen Signalen, Seeds und unveränderter strenger
  Originalfamilienregel im [neuen Bestätigungsplan](restart_budget_confirmation_plan.md);
  technische Abnahme und spätere wissenschaftliche Ausführung getrennt führen.
- Konkrete Rausch-, Hintergrund- und Gewichtungsbedingungen und der Umfang
  von 144 Suchen sind im [Protokoll](noise_pilot_plan.md) beschlossen. Endgültige
  Quellen-/Eingabenbindung vor wissenschaftlicher Ausführung
  sind dort ausdrücklich von bereits implementierten Regeln getrennt.

## Literatur und Übertragungsgrenzen

Literaturangaben und ihre Einordnung stammen aus dem bereitgestellten Leitfaden.
In dieser Dokumentationsübernahme wurde keine erneute Literaturprüfung durchgeführt.

- [Cranmer (2023): PySR und SymbolicRegression.jl](https://arxiv.org/html/2305.01582v3).
  Evolutionäre Suche kann sich früh auf ungünstige Formklassen spezialisieren.
  Das motiviert den Suchvergleich, beweist aber keinen Vorteil von 4 x 500.
- [Kommenda et al. (2020): Parameter identification for symbolic regression](https://link.springer.com/article/10.1007/s10710-019-09371-3).
  Nichtlineare Konstantenanpassung kann trotz richtiger Struktur von Startwerten
  und lokalen Optima abhängen; kein Beleg für einen Defekt unseres Optimierers.
- [La Cava et al. (2021): Contemporary Symbolic Regression Methods](https://cavalab.org/assets/papers/La%20Cava%20et%20al.%20-%202021%20-%20Contemporary%20Symbolic%20Regression%20Methods%20and%20their.pdf).
  Numerische Genauigkeit und symbolische Wiederfindung unterscheiden;
  automatische Äquivalenzerkennung besitzt Grenzen. Die dortige Definition
  symbolischer Gleichwertigkeit wird nicht unverändert übernommen.
- [Aldeia et al. (2025): Next Generation of Symbolic Regression Benchmark](https://arxiv.org/html/2505.03977v1).
  Begrenzte Konfigurationsentwicklung, getrennte Bewertung, wiederholte Läufe
  und dokumentierte Rechenressourcen. Die dortigen 30 Wiederholungen sind
  nicht mit unseren zehn je Signal gleichzusetzen. Zufällige Datenaufteilungen
  werden nicht ungeprüft auf korrelierte Zeitreihen übertragen.
- [Tenachi et al. (2023): PhySO](https://arxiv.org/html/2303.03192v2).
  Gedämpfte Oszillatoren sind unter anderen Datenbedingungen und zusätzlichem
  physikalischem Vorwissen symbolisch rekonstruierbar. Das ist keine
  Erfolgsprognose für unseren Aufbau und verlangt kein Ringdown-Vortraining.
