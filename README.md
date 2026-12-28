# ringdown-sr

Repository zur Masterarbeit über rauschgewichtete symbolische
Regression zur Rekonstruktion kurzer Ringdown-Signale.

## Projektstatus

28.12.2026, Phase 7. Alle vier Versuchsserien sind abgeschlossen.
Der [lesende Export für die Masterarbeit](docs/thesis_export.md)
erstellt Textwerte, editierbare Tabellen, Abbildungen und einen Fallindex.
Für die acht technischen Worker des Laufs 002 genügt der
[einzeln geprüfte Vorlaufbericht](docs/thesis_export.md#technischen-vorlauf-002-lokal-einbinden).
Die Zuordnung der Weißrauschspalten vom 21.12. gilt nur für die damalige
Fassung. Der [nachträgliche Manuskriptabgleich](docs/thesis_export.md)
trennt Fundstellen, unabhängige Rechnungen und fachliche Sichtprüfung.
Die Schlussfassung steht noch aus.

Die [Gesamtauswertung](docs/study_synthesis.md) verbindet die Befunde zu
Gewichtung, Hintergrunddauer, Rauschpegel, Suchfenster und Formelstruktur.
Ohne Mehrfachzählung der übernommenen Pakete ergaben 4.384 Suchstarts
1.083 ausgewählte Ausgaben und 13 Pakete ohne Auswahl.

Die synthetische Hauptserie und ihre Ergänzung sind auf Manjaro abgeschlossen.
Die lesende Verifikation auf dem Ausführungsrechner bestätigt 80 Fälle,
davon 24 aus dem ursprünglichen Lauf 002 und 56 aus der Fortsetzung.
316 von 320 Methodenpaketen lieferten einen auswertbaren Rekonstruktionsfehler.
Unter AR(1) schätzten 4096 s Hintergrund die Kovarianz in allen 60 Blöcken
genauer als 64 s. Für den Rekonstruktionsfehler ergab sich kein verlässlicher
Vorteil. Bei 200 Hz fehlen zwei Vergleichspaare, bei 250 Hz bestimmt
eine extreme Abweichung zwischen den Messpunkten den Mittelwert.
Eine nachträgliche Intervallprüfung schließt alle 284 ursprünglich ungeklärten
Formeln als exakte einzelne Ringdowns aus. 17 dieser Formeln enthalten einen
ausdrücklich erkennbaren gedämpften Kosinus mit zusätzlichen Termen.
[Auswertung der Hauptserie](docs/main_study_results_manjaro_002.md) ·
[Prüfstand und Originalbelege](docs/results_index.md#hauptserie-manjaro-002)

Die Ergänzung mit 64, 512 und 4096 s Hintergrund bei zwei gemeinsamen
Leistungspegeln lieferte 791 auswertbare Formeln aus 800 Paketen. Bei
stärkerem AR(1)-Rauschen wurde die Kovarianz bei jeder Verlängerung in allen
60 Blöcken genauer. Ein größerer Rekonstruktionsvorteil von 4096 gegenüber
64 s bei stärkerem Rauschen ließ sich für keines der Signale belegen. Bei
200 Hz waren 28/30 und bei 250 Hz 30/30 primäre Blockvergleiche auswertbar.

Der [synthetische Fenstervergleich auf Manjaro](docs/window_comparison_results_manjaro_001.md)
ist mit 320 neuen Starts und 77 von 80 auswertbaren Paaren abgeschlossen.
Mit bekannter Kovarianz und AR(1) verbessert die 50-ms-Suche bei 200 Hz
den relativen Fehler auf den ersten 25 ms in 23 von 30 Paaren
(mittlere Differenz −0,05240). Bei 250 Hz ist der Unterschied in den
27 verfügbaren Paaren im Mittel nahezu null. Keine der 157 verfügbaren
Formeln ist exakt ein einzelner gedämpfter Kosinus.
[Versuchsplan](docs/synthetic_window_comparison.md) ·
[Vorprüfung](docs/window_pairing_001.md) ·
[Ablauf](docs/window_comparison_manjaro.md) ·
[Prüfnachweise](docs/results_index.md#synthetischer-fenstervergleich-manjaro-001)

Die O3b-Prüfung für Hanford ergibt 295 s und 32 s zusammenhängende H1-Messzeit
nach allen fünf Hardware-Injektionsmasken und den beiden gewählten Qualitätsflags.
Die geprüften Katalogzeiten lassen beide Abschnitte bestehen. Im längeren
Abschnitt reicht die Messzeit für 64 s Schätzertraining. Die Rauschamplitude
um 200 und 250 Hz hängt dort wenig von der Platzierung des 64-s-Fensters ab.
Das feinere Schrumpfungsraster bestand die vorab festgelegte technische
Kontrolle an 128 neuen Zeitpunkten für 25 und 50 ms. Bei zwei Injektionen
in Kopien desselben H1-Fensters lagen die Amplitudenschätzungen bei bekannter
Signalform 6 bis 11 % über der eingegebenen Amplitude.
In der freien Suche mit je zehn Iterationen übertraf keine der acht
ausgewählten Formeln die Nullkurve auf den ersten 103 Messpunkten.
Die E64-Gewichtung bevorzugte in der nachträglichen Verlustprüfung in
allen vier Fällen die saubere Injektion gegenüber der gefundenen Formel.
Mit vier Starts zu je 1.000 Iterationen je E64-Paket sank der Trainingsverlust
in allen vier Kombinationen unter den der sauberen Injektion. Für beide Signale
lieferte das 50-ms-Paket auf den ersten 103 Messpunkten den kleineren Fehler.
Alle 16 Einzelstarts blieben in diesem Maß schlechter als die Nullkurve.
Der Entwicklungsversuch verwendet eine einzige Rauschzeit.
In [128 signalfreien Kontrollfenstern](docs/hanford_preprocessing_001_befund.md)
erhöhte der Abzug des Mittels der 64 Vorwerte den Rausch-RMS bei 25 und
50 ms. Eine lineare Vorhersage aus denselben Vorwerten verringerte ihn um
92,7 % und 79,3 %. Die Gewichtung des Restrauschens verfehlte jedoch bei
beiden Längen die technischen Kalibrierungsgrenzen.
Eine [blockweise Schätzung der Restkovarianz](docs/hanford_preprocessing_002_befund.md)
brachte die mittlere gewichtete Energie bei beiden Längen in den
Orientierungsbereich. Vier der 14 Kalibrierungsbedingungen blieben verletzt.
Damit endet die Erprobung der linearen Vorhersage ohne Empfehlung als Standard.

Die [Hanford-Fallstudie auf Manjaro](docs/hanford_case_results_manjaro_001.md)
ist mit 224 wissenschaftlichen Starts abgeschlossen. Alle 14 primären
Paare bei 25 ms sind vollständig. E64 verringert den ungewichteten
Kurvenfehler gegenüber O bei 200 Hz in fünf von sieben und bei 250 Hz
in sechs von sieben Paaren. Über beide Suchlängen schlagen drei der
55 verfügbaren Formeln die Nullkurve, alle mit E64 bei 250 Hz. Bei
bekannter Form gelingt dies allen 28 GLS-Schätzungen. Ein 50-ms-Paket
blieb wegen der Referenzbreite ohne Auswahl. Keine der 55 Formeln ist
exakt ein einzelner gedämpfter Kosinus. Die sieben Platzierungen gehören
zu einem H1-Abschnitt. Die Vergleiche sind beschreibend.

[Plan](docs/hanford_case_study_001.md) ·
[Vorprüfung](docs/hanford_case_preflight_001.md) ·
[Cloud-Probelauf](docs/results_index.md#hanford-o3b-fallstudie-technik-cloud-001) ·
[Manjaro-Ablauf](docs/hanford_case_manjaro.md) ·
[Prüfnachweise](docs/results_index.md#hanford-o3b-fallstudie-manjaro-001)

[Befund des Budgetvergleichs](docs/hanford_e64_budget_001_befund.md) ·
[Festlegung](docs/hanford_e64_budget_001.md) ·
[Ausführung und Nachprüfung](docs/hanford_e64_budget_replay.md) ·
[Freie Formelsuche im H1-Rauschen](docs/hanford_pysr_technical_001_befund.md) ·
[Hanford-Vorlauf mit Injektionen](docs/hanford_o3b_vorlauf_001_befund.md) ·
[Zeitreihen, Spektren und Gewichtung](docs/hanford_o3b_rauschpruefung.md) ·
[Hanford-Verfügbarkeit und Fenstervergleich](docs/hanford_o3b.md) ·
[Ergebnisse der Ergänzung](docs/main_study_matrix_results_manjaro_001.md) ·
[Versuchsplan](docs/main_study_matrix_supplement.md) ·
[Archivstatus](docs/results_index.md#synthetische-ergänzungsserie-manjaro-001)

Am 25.11.2026 endete `main-study-manjaro-001` nach 25 als abgeschlossen
protokollierten Fällen im ersten Signalabschnitt. Bei einem Kandidaten des
E64-Arms war das Referenzintervall an 16 von 103 Messpunkten zu breit. Der
Abschnitt verbuchte bis zum Abbruch 32 h 13 min. Das lokale Teilarchiv
wurde beim Erstellen geprüft.
Die [Belege zu Lauf 001](docs/results_index.md#hauptserie-manjaro-001) enthalten
den abgeglichenen Diagnoseumfang und die Grenzen der Nachprüfung.

Für eine neue vollständige Hauptserie legt die
[Protokollergänzung v2](docs/main_study_reference_width_v2.md) fest, wie ein
nachgewiesener reiner Breitenfehler als fehlende Ausgabe des ganzen Viererpakets
gezählt wird. Die Wiederholung verwendet dieselben vorgegebenen Daten und
Seeds. Diese Regel gilt für den am 26.11. gestarteten Lauf 002.

Historischer Implementierungsstand vom 23.11.2026. Die **Hauptserie** ist in
[PR #107](https://github.com/craexxn/ringdown-sr/pull/107) implementiert und
lokal technisch geprüft. Der [verbindliche Plan](docs/main_study_plan.md) und die
vollständige Seedtabelle sind vor wissenschaftlichen Beobachtungen in
`126b39e311eceeb12102cf09e6da57deb735025b` gebunden: zwei Signalbedingungen,
80 unabhängige Blöcke, O/K/E64/E4096, 320 Viererpakete und 1280 Suchworker.
R4×1000, lokal 300/5, bleibt fest; tatsächliche Kosten werden zusätzlich
verglichen. Die neue N103-Anbindung trennt relativen L2-Fehler,
Originalfamilie und Definitionsbereich. [Bedienung und Startfolge](docs/main_study.md)
beschreiben acht technische Worker, Eingabebindung, beide Signalabschnitte,
lesende Verifikation, Originalplots und Archivierung. **4.955 Python-Tests,
acht echte N103-Zehnerworker, separater Replay und Plotprüfung bestanden**;
261 Originaldateien blieben unverändert. Das gezielte KI-basierte
Integrationsreview hat keine offenen korrekturpflichtigen Befunde.
Die [vollständige Ready-CI](https://github.com/craexxn/ringdown-sr/actions/runs/45234592530)
ist bestanden: 4.955 Python-Tests, alle 35 nativen Fachschritte und Abschlussgate.
PR107 ist als `2774b9ebce7276f29af4d7d592264bcf092d033c` übernommen;
der Mergebaum entspricht dem geprüften Stand. Für den neuen Manjaro-Checkout
ist `e366f50b9cbff0e8d6dd4fc8035e0c09cdc103f7` festgelegt.
Auf diesem Stand begann anschließend der oben beschriebene Lauf 001.
Sein [Ausführungscheckout](docs/main_study.md#geprüfter-ausführungscheckout)
dient der Zuordnung der v1-Artefakte.

23.11.2026: Der [Pilotabschluss](docs/pilot_closeout.md) ist einschließlich
der begrenzten lesenden Struktur-/Domainprüfung fertig: 468 Originalausgaben,
separater Replay und unabhängiger Evidenzaudit. Die zusätzliche Auswahl findet
48 (Same-grid) bzw. 41 (Off-grid) nachgewiesene Familienmitglieder gegenüber
null bei der Originalauswahl; dort bleiben 147 von 156 Familienfragen ungeklärt.
Das ist kein Nachweis richtiger physikalischer Parameter oder einer allgemein
überlegenen Auswahlregel. Originalformeln, Plots, Punktdaten und der erhaltene
erste Replayabbruch sind im [Archivindex](docs/results_index.md) gebunden.

Die Pilotentwicklung ist damit abgeschlossen. Der Pilotabschluss und
[Hauptentwurf](docs/main_study_protocol.md) sind mit
[PR #106](https://github.com/craexxn/ringdown-sr/pull/106) nach erfolgreicher
Dokumentations-CI in `a0ddad1ad7751ed858a40534a8a2fd41b73be523`
übernommen. Die oben genannte Hauptumsetzung folgt daraus; keine allgemeine
Verlustumstellung oder kleinere Komplexitätsgrenze.

Der fertige Ergebnis-PR #103 ist seit 23.11.2026 nach erfolgreicher
[Dokumentations-CI](https://github.com/craexxn/ringdown-sr/actions/runs/45035553844)
in `main` übernommen (`3ee6e22`).
[PR #104](https://github.com/craexxn/ringdown-sr/pull/104) ist am 23.11.2026 nach
vollständiger [Ready-CI](https://github.com/craexxn/ringdown-sr/actions/runs/45176973402)
in `main` übernommen (`a4bafe8`): 4.791 Python-Tests, alle 34 nativen
Fachschritte und das Abschlussgate bestanden. Der vorherige 120-Minuten-Abbruch
und die bestätigte Jobfristkorrektur bleiben in der
[CI-Dokumentation](docs/ci.md#aktuelle-jobfrist-nach-pr104-abbruch) erhalten.

Vorheriger Prüfstand vom 23.11.2026: Der [White-Skalierungspilot](docs/white_loss_scaling.md) ist mit
72 festen Optimierungen und 21 freien Suchen einschließlich drei exakten
Wiederholungen vollständig lesend bestätigt. Feste Endkurven bleiben praktisch
gleich; freie Formeln unterscheiden sich deutlich. Zwei Rauschfenster begründen
keine allgemeine Verlustumstellung. Der erhaltene Abbruch 001 bleibt getrennt.
Die daraus begründete [Auswahlprüfung](docs/offgrid_selection_plan.md) ist
gesondert vorab festgelegt und vollständig geprüft: 156 Pakete, 468 Ausgaben,
keine neue Suche. Mit zusätzlicher Validierungsinformation sinken die
Off-grid-Gruppenmittel gegenüber der Originalauswahl; der direkte Rastervergleich
ist gemischt und teilweise von einem Einzelwert geprägt. Die anschließend
empfohlene Struktur-/Domainbewertung ist im oben verlinkten Pilotabschluss
ausgeführt. Zusätzliche Signalbeobachtungen werden für die Hauptserie nicht
als verfügbare Einzelevent-Information vorausgesetzt. Originalformeln und
Komplexitätsgrenze bleiben unverändert.

Ausgangsbefund vom 22.11.2026: Zur in
[PR #102](https://github.com/craexxn/ringdown-sr/pull/102) übernommenen
[Folgestudie zu Hintergrunddauer und Messraster](docs/noise_followup_plan.md)
liegen die Übersicht, beide Ergebnisarchive und eine kompakte Shared-Prüfkopie
vor: 624 einzeln erfolgreiche Suchworker, 156 erfolgreiche Paketausgaben,
53,53 Stunden gemessene Serienzeit. Die 39 ausgelassenen langen Rauschdateien
sind in einer getrennten Prüfkopie bitgenau wiederhergestellt.
Die [Auswertung](docs/noise_followup_results_manjaro_001.md) bestätigt die
Berichtsstatistik, den Workerzensus und alle Originalplots.
Längerer Hintergrund zeigt keinen belegten primären SR-Vorteil;
der mittlere Jitter-K-Vorteil wird fast vollständig von zwei großen
Uniform-K-Fehlern getragen. Beide primären Unsicherheitsintervalle umfassen null.
Die Kovarianz wird in allen 20 tatsächlichen AR(1)-Fällen genauer, die Formel
nur in acht. In sechs gezielt untersuchten Problemfällen liegen bereits
bessere gespeicherte Alternativen vor; die ursprüngliche Auswahl bleibt korrekt
nach Trainingsverlust. Beide offiziellen Serienreplays sind bestanden;
die frischen Exporte sind bytegleich.
Eine kleine Skalierungskontrolle und eine einzelne begründete Methodenänderung
sind vor weiteren Großserien empfohlen; kein neuer Suchlauf. Die ursprünglichen
komprimierten Shared-Bytes und die unabhängige Archiv-Zweitkopie bleiben getrennt
von der Prüfung rekonstruierter Nutzdaten.
[Prüfstand](docs/representation_implementation_status.md),
[Archivindex](docs/results_index.md) und [Bedienung](docs/noise_followup.md)
trennen Nachweise, offene Schritte und Ausführungsbefehle.

Fortsetzungsstand: 19.11.2026; wissenschaftlicher Ausführungs- und Prüfstand
des Rauschpiloten `eb663a0` nach
[PR #92](https://github.com/craexxn/ringdown-sr/pull/92).
Der Budgetvergleich wurde auf `680af98` nach PR #85 wissenschaftlich ausgeführt;
seine aktuelle Quellenprüfung steht im
[Ergebnisbericht](docs/restart_budget_results_manjaro_001.md).
Wissenschaftlicher Ausführungs- und lesender Prüfstand des Zeitkoordinatenvergleichs
bleibt `91d461c` nach [PR #83](https://github.com/craexxn/ringdown-sr/pull/83). Die vorherige
Bestätigungsserie bleibt dem Stand `c3da991` nach PR #81 zugeordnet.
Die bestehenden Laufwege entstanden nach ausdrücklich
freigegebener Übernahme von [PR #73](https://github.com/craexxn/ringdown-sr/pull/73)
und [PR #74](https://github.com/craexxn/ringdown-sr/pull/74), anschließend
[PR #75](https://github.com/craexxn/ringdown-sr/pull/75) und
[PR #76](https://github.com/craexxn/ringdown-sr/pull/76) und
[PR #77](https://github.com/craexxn/ringdown-sr/pull/77) sowie der
Archivdokumentation in [PR #78](https://github.com/craexxn/ringdown-sr/pull/78)
und den Ergebnisberichten in [PR #79](https://github.com/craexxn/ringdown-sr/pull/79)
sowie dem Bestätigungslaufweg in [PR #80](https://github.com/craexxn/ringdown-sr/pull/80)
und dessen Statusabgleich in [PR #81](https://github.com/craexxn/ringdown-sr/pull/81).
Alle drei Bewertungsstufen sind implementiert, geprüft, übernommen und auf
78 Originalauswahlen angewandt: [Kurvenklassen](docs/supplemental_assessment_results_001.md),
[Originalfamilie und Domain](docs/supplemental_structure_results_001.md),
[quantifizierte Restterme](docs/supplemental_remainder_results_001.md).

Die Neubewertung erklärt den früheren Rückgang der Strukturzählung in der
äußeren Staffel als Erkennungsgrenze: 500, 2.000 und 5.000 erreichen jeweils
5/5 A-Kurven mit gültiger Originalfamilie. Die drei frischen Transfer-Referenzen
bleiben bei 0/3; Suchrobustheit hat deshalb Vorrang. Die 38 gültigen Mitglieder,
zwei Fortsetzungen und drei ungeklärten Familienbefunde unter 43 A-Kurven sind
eine Beschreibung des Bestands, keine gepoolte Erfolgsquote. Neue Parameter-
übereinstimmungen bleiben `not_assessed`.

Die [begrenzte Endfrontdiagnose](docs/endfront_diagnostic_001.md) ist abgeschlossen:
keine alternative A-Kurve in den 35 Nicht-A-Fronten. Gemäß
[Leitfadenphase 3](docs/ringdown_recovery_roadmap.md) ist der
[Suchvergleich](docs/global_restart_comparison.md) von 1 × 500, frischen
1 × 2.000 und 4 × 500 bei festem lokalem Profil 300/5 implementiert.
Das Protokoll ist eingefroren; Umsetzung, korrigierte Schutzregeln und vollständige
technische CI sind mit PR #76 übernommen. Der
[Manjaro-Lauf 001 wurde in Zelle 20 unterbrochen](docs/global_restart_results_manjaro_001.md);
19 fertige Zellen, Teilkosten und gesperrter Abschluss sind am Paket geprüft;
der getrennte [Lauf 002 ist vollständig lesend bestätigt](docs/global_restart_results_manjaro_002.md):
20 Suchen, Referenz 1/4 A, lange Suchen 4/4 A mit 3/4 Familiennachweisen,
Neustartpakete 4/4 A mit 4/4 Familiennachweisen. Die vorab festgelegte Regel
bevorzugt die Pakete wegen weniger Verlustaufrufen bei gleicher A-Zahl; ihre
Workerzeit ist jedoch höher. Gezielte Entwicklungsfälle, kein allgemeiner
Erfolgs- oder Laufzeitnachweis; diese Entwicklungsfälle ersetzen keine unabhängige Bestätigung.
Parallel ist der [begrenzte Zeitbudgetvergleich](docs/iteration_time_budget.md)
von 2.000 Iterationen mit 400 Sekunden Suchzeit implementiert. Sein Protokoll legt
vor Sichtung wissenschaftlicher PR76-Ergebnisse die vollständige Kontrollübernahme
oder einen vollständig frischen Ersatzmodus fest. Lokal bestehen 3.188 Pythonfälle
und sieben kleine native Suchprüfungen; PR #77 ist nach vollständiger grüner CI
und separatem KI-Review übernommen. Die lesende Eignungsprüfung von Lauf 002
lehnt die Kontrollwiederverwendung wegen fehlender tatsächlicher CPU-/Julia-/GC-
Threadbelege ab. Der [Zeitbudgetlauf 001](docs/iteration_time_results_manjaro_001.md)
ist inzwischen im Modus `fresh_all` mit acht frischen Suchen lesend bestätigt:
I erreicht 4/4 A, Z 3/4 A; beide 3/4 A mit Familiennachweis. Z benötigt insgesamt
12,51 % weniger Workerzeit, verliert aber einen A-Erfolg. Deshalb keine
Übernahmeempfehlung für 400 Sekunden.

Die [unabhängige Bestätigung](docs/restart_confirmation_results_manjaro_001.md)
ist jetzt vollständig lesend geprüft: 150 frische Suchen, drei Signale mit je
zehn gepaarten Blöcken, 4 × 500 gegen 1 × 2.000 bei 300/5. Gemeinsame
A-/Originalfamilienerfolge der Pakete: **8/10, 10/10, 4/10**; lange Suchen:
**4/10, 5/10, 7/10**. Die [vorab beschlossene Grenze](docs/restart_confirmation_plan.md)
von mindestens 8/10 je Signal ist damit **verfehlt**. Keine ausgefallene Suche;
technischer Manjaro-Vorlauf ebenfalls bestätigt. Die Pakete benötigen je Signal
22–26 % mehr Workerzeit, obwohl ihre Verlustcallback-Zahl geringfügig kleiner ist.
Gesamter gemessener Suchserienaufruf rund 11 h 16 min ohne Abschnittspausen.
Die Wirkung ist signalabhängig; kein allgemeiner Neustartvorteil und keine
gepoolte Erfolgsquote. Auch die [nachträgliche Vereinigung beider Arme](docs/restart_confirmation_results_manjaro_001.md#nachträgliche-kombination-beider-arme)
erreicht nur **9/10, 10/10, 7/10** gemeinsame Erfolge; sie ist keine geprüfte
kombinierte Auswahlstrategie und ändert den negativen Befund nicht.
PR #82 ist einschließlich dieser Diagnose nach grüner Dokumentations-CI übernommen.
Der [Zeitkoordinatenvergleich t gegen u=32t](docs/time_coordinate_results_manjaro_001.md)
ist nach vollständiger CI und Übernahme von PR #83 wissenschaftlich ausgeführt
und am Original lesend bestätigt: 16 frische 2.000er-Suchen in 2/2/4 gepaarten
Blöcken. T/U erreichen auf anchor, variant_low und variant_high **2/2 gegen 2/2,
2/2 gegen 1/2 und 1/4 gegen 3/4 A-Ausgaben**. Die eingefrorene Entscheidung ist
**`mixed`**, keine allgemeine Übernahmeempfehlung. Sechs U-Kompositionen
überschreiten die unveränderte Beweisressource; ihre Familiennachweise bleiben
ungeklärt. Auch ohne diesen Endpunkt bleibt der Kurvenbefund gemischt.
U benötigt je Signal rund 10–15 % weniger Workerzeit; die vollständigen
Abschnittsaufrufe dauern zusammen rund 2 h 26 min. Technischer Manjaro-Vorlauf
und alle lesenden Prüfungen sind ebenfalls bestätigt.
PR #84 übernimmt diesen Befund nach grüner Dokumentations-CI und gezieltem
KI-Review. Der vor Implementierung [eingefrorene Anschlussvergleich](docs/restart_budget_plan.md)
**4 × 1.000 (R) gegen 2 × 2.000 (L)** ist mit PR #85 nach vollständiger
[CI 43213172104](https://github.com/craexxn/ringdown-sr/actions/runs/43213172104)
übernommen: 3.525 Pythonfälle und sämtliche nativen Prüfblöcke einschließlich
zwölf neuer kleiner Worker. Der [wissenschaftliche Lauf 001](docs/restart_budget_results_manjaro_001.md)
umfasst 48 frische Suchen und 16 Paketausgaben in ursprünglichem t bei lokal 300/5,
ohne Ausfälle. R/L erreichen auf anchor, variant_low und variant_high
**2/2 gegen 2/2, 2/2 gegen 1/2 und 4/4 gegen 4/4 A-Ausgaben**;
mit nachgewiesener Originalfamilie **2/2 gegen 2/2, 2/2 gegen 1/2 und 2/4 gegen 3/4**.
Der vollständig lesend bestätigte Befund ist **`mixed`**; wissenschaftliche
Gesamtprüfung, technischer Vorlauf und alle zwölf bytegleichen Verify-Exporte bestätigt.

Die drei hohen A-Ausgaben ohne Originalfamiliennachweis umfassen zwei
Originalformeln mit Definitionslücken und gültiger Fortsetzung sowie eine
weitere mit ungeklärtem Zusatzterm.
538 Kandidaten aus 48 Endfronten sind unabhängig nachgerechnet; in den
19 Fronten mit Nicht-A-Originalauswahl liegt keine andere A-Kurve.
Die vollständigen Abschnittsaufrufe dauern zusammen rund **4 h 53 min 32 s**;
R benötigt je Signal **25,30 %, 6,73 % und 4,94 % mehr Workerzeit** als L.
Kosten ändern die eingefrorene Richtungsregel nicht. Neue Seeds und geänderte
Pakete erlauben keinen ursächlichen Verbesserungsnachweis gegenüber früheren Serien.

Die bekannten Signale sind Entwicklungswissen; die frühere verfehlte 8/10-Grenze
bleibt bestehen. Die am 13.11.2026 beschlossene
[erneute Bestätigung](docs/restart_budget_confirmation_plan.md) ist vor
Implementierung festgelegt; ihre öffentliche Commitbindung ist `352b7b5`:
drei neue feste Signaldefinitionen,
je zehn gepaarte Blöcke, 180 frische Suchen und 60 Paketausgaben. R: 4 × 1.000
als vorläufiger Kandidat; L: 2 × 2.000 als aktive Kontrolle, beide in t bei
300/5. R muss mindestens 8/10 A-Ausgaben mit gültiger Originalfamilie auf jedem
Signal erreichen; L wird getrennt berichtet. Keine automatische Armwahl,
Kombination mit 4 × 500 oder weitere Budgetstaffel. Der
[Manjaro-Laufweg](docs/restart_budget_confirmation.md) ist nach vollständiger
[Ready-CI](https://github.com/craexxn/ringdown-sr/actions/runs/43394100165)
mit 3.656 Pythonfällen und sämtlichen nativen Prüfblöcken übernommen.
Die [wissenschaftliche Bestätigung 001](docs/restart_budget_confirmation_results_manjaro_001.md)
ist auf `6bc0282` ausgeführt: R erreicht **10/10, 10/10 und 9/10** gemeinsame
A-/Originalfamilienerfolge und erfüllt damit die vorab festgelegte praktische
Grenze; L erreicht **9/10, 7/10 und 7/10** und verfehlt sie getrennt.
R liefert auf allen drei Signalen 10/10 A-Kurven, L 9/10, 9/10 und 8/10.
Keine Ausfälle; die vollständigen wissenschaftlichen Abschnittsaufrufe dauern
zusammen rund **19 h 5 min 51 s**. Wissenschaftliche Gesamtverifikation und
technischer Vorlauf sind vollständig lesend bestätigt; alle zwölf Verify-Exporte
sind bytegleich zum Original. Prüfstand und Aussagegrenzen stehen im Ergebnisbericht.
Drei feste neue
Innenbereichsfälle bestätigen weder den ganzen Parameterkasten noch erneut
die zuvor schwierige Randkombination. U bleibt offen. Die bewusste
Profilübernahme in den allgemeinen gewichteten Laufweg und dessen rauschfreie
technische Prüfung sind als ausdrücklich wählbarer
[Schema-4-Paketweg](docs/symbolic_pilot.md#bestätigtes-r-profil-im-allgemeinen-laufweg-schema-4)
mit [PR #89](https://github.com/craexxn/ringdown-sr/pull/89) nach KI-basiertem
Review und vollständiger [Ready-CI](https://github.com/craexxn/ringdown-sr/actions/runs/43601849555)
übernommen: 3.896 Pythonfälle und sämtliche nativen Prüfblöcke bestanden.
Der technische Manjaro-Vorlauf auf `8b9c6ef` ist am Originalarchiv lesend
bestätigt: sechs kleine Suchworker und neun analytische Kontrollen, keine
wissenschaftliche Rauschserie. Alte Schema-1–3-Aufträge behalten ihre Bedeutung.
Das [Rauschpilot-Protokoll](docs/noise_pilot_plan.md) ist mit 144 Suchen beschlossen:
ein bekanntes Signal, weißes und AR(1)-Rauschen bei
sigma/A=0,05, je sechs unabhängige Blöcke und drei Gewichtungsarme,
insgesamt 144 Suchaufrufe. Die wissenschaftliche Ausführung ist inzwischen belegt.
Der [Serienlaufweg](docs/noise_pilot.md) ist mit PR #92 nach vollständiger CI
(4.119 Pythonfälle und sämtliche nativen Prüfblöcke) übernommen. Der technische
Manjaro-N128-Vorlauf ist am Originalarchiv lesend bestätigt: drei erfolgreiche
Zehnerworker, vollständiger Aufruf 161,847 Sekunden, 103 Dateien unverändert.
Der [wissenschaftliche Pilot 001](docs/noise_pilot_results_manjaro_001.md) ist
auf `eb663a0` vollständig lesend bestätigt: 144 abgeschlossene Tausendersuchen,
36 Paketausgaben, keine Ausfälle, Serienaufruf **13 h 11 min 31 s**.
Mittlerer amplitudennormierter Rekonstruktionsfehler in Prozent für gewöhnliche /
bekannte / geschätzte Gewichtung: **1,624 / 1,666 / 1,666** bei weißem und
**2,412 / 2,406 / 2,742** bei AR(1)-Rauschen. Kein beobachteter mittlerer Vorteil
der geschätzten Gewichtung; sechs Blöcke je Modell erlauben keinen allgemeinen
Überlegenheits- oder Gleichwertigkeitsnachweis. Alle 36 Ausgaben sind auf der
strengen rauschfreien Skala D; diese Skala ist keine Pilot-Bestehensgrenze.
Eine Ausgabe des Arms mit bekannter Kovarianz zeigt zwischen Trainingspunkten einen Fehler
bis 1,83 A trotz kleinem Trainingsfehler; die Zusatzraster bleiben wesentlich.
Der Ergebnisnachtrag ist mit [PR #93](https://github.com/craexxn/ringdown-sr/pull/93)
nach grüner Dokumentations-CI als `d114017` übernommen. Am 16.11.2026 ist die
[begrenzte Hintergrundstudie](docs/noise_background_plan.md) mit **20 neuen
AR(1)- und sechs weißen Kontrollblöcken, 520 Suchen** beschlossen: O/K einmal
je Block, geschätzte Gewichtung bei 64/256/1.024 Trainingsfenstern; Profil
4 × 1.000 bei lokal 300/5 unverändert. Primär künftig E1024 minus O auf einem
neuen vorab gebundenen unregelmäßigen Raster; der historische Pilot bleibt
unverändert. Das Protokoll ist mit [PR #94](https://github.com/craexxn/ringdown-sr/pull/94)
als `8b8b356` übernommen. Der getrennte
[fünfarmige Laufweg](docs/noise_background.md) mit lesender Verifikation und
Plotexport ist nach lokalen Prüfungen, KI-basierten Reviews und vollständiger
Ready-CI mit [PR #95](https://github.com/craexxn/ringdown-sr/pull/95) als
`bd42634` übernommen. Der technische Manjaro-Vorlauf mit fünf nativen
N128-Zehnerworkern ist am Originalarchiv lesend bestätigt; seine Ressourcen
begründen keine Änderung der eingefrorenen Fristen. Versuch 001 bleibt nach
belegtem System-Suspend gesperrt; seine Originale und Teilkosten bleiben erhalten.
Der getrennte [Versuch 002](docs/noise_background_results_manjaro_002.md)
umfasst **520 abgeschlossene Suchen, 130 Paketausgaben und rund 50 h 42 min**
Serienzeit. Sein reparierter Plotexport, alle Originalformeln und 265.330
Punktwerte sind am gelieferten Archiv bestätigt; die eigene vollständige
Serienverifikation ist bestanden und ihr Export bytegleich zur Manjaro-Prüfung.
Die AR(1)-Kovarianzschätzung verbessert sich
mit mehr Hintergrunddaten in allen 20 Blöcken. Der mittlere primäre
Rasterfehler von E1024 liegt dennoch bei **4,071 % von A**, gegenüber
**2,374 %** für O; das approximative marginale Intervall der Differenz umfasst
beide Richtungen. Einzelne starke Zwischenpunktspitzen bleiben enthalten.
Keine automatische Armwahl oder neue Suchserie; Einordnung, Grenzen und
Anschlussvorschlag stehen im Ergebnisbericht. Ergebnisse sind mit **Plot,
vollständiger Originalformel und zugeordneten Plotdaten** verfügbar.
Die anschließende [lesende Kandidatenprüfung](docs/noise_background_candidates_manjaro_002.md)
umfasst 636 gespeicherte Kandidaten aus 48 Workern der sechs auffälligen
Ausgaben und ihrer gewöhnlich gewichteten Vergleiche. In allen sechs
auffälligen Ausgaben enthält schon der ausgewählte Worker Alternativen mit
kleinerem RMSE und kleineren Spitzen auf beiden Zusatzrastern. Die ursprüngliche
Auswahl folgt korrekt dem Trainingsverlust; die diagnostisch besten gemeinsamen
Alternativen über alle vier Worker haben 3,55–10,47 % höheren Trainingsverlust.
Die Originalergebnisse bleiben erhalten. Vor einer langen Wiederholungsserie
ist damit die methodische Auswahlfrage vorrangig zu klären.
Der am 19.11.2026 vor Auswertung festgelegte
[lesende Methodenvergleich](docs/noise_background_selector_pilot_001.md)
ist einschließlich unabhängiger Gegenrechnung abgeschlossen: ursprüngliche
Trainingsverlustwahl gegen eine gepoolte PySR-`best`-Regel auf allen 130 Paketen.
Alle Entscheidungen wurden vor Laden der sauberen Wahrheit gespeichert.
Der mittlere unregelmäßige RMSE steigt unter `best` in allen zehn
Modell-/Armgruppen; bei AR(1)/E1024 von **4,071 % auf 8,743 % von A**.
Einzelne große Spitzen verschwinden, andere einfache hochfrequente Formeln
erzeugen neue große Zwischenpunktfehler. Alle 260 Ausgaben und 530.660 Punkte
sind geprüft; keine neue Suche. Die Daten bleiben Entwicklungsdaten.
Dieser Befund begründet keine Übernahme von `best` und keine anschließende
504-Worker-Serie mit dieser Regel; eine andere Intervention ist vorher
fachlich zu begründen.
Die anschließende [Aliasdiagnose](docs/noise_background_alias_diagnostic_001.md)
untersucht die Frequenzmehrdeutigkeit desselben gleichmäßigen Messrasters.
Identische Samplewerte bleiben auch bei exakt bekannter Kovarianz
ununterscheidbar. Eine begründete Anschlussoption ist deshalb eine getrennte
synthetische Studie mit tatsächlich ungleichmäßigen Messzeitpunkten.
Daneben bleibt die Hintergrunddauer offen: Die bisherigen 64/256/1024
unabhängigen Fenster enthalten nur 2/8/32 s Samplevolumen und prüfen keinen
Literaturvergleich von etwa 64 gegen 4096 s kontinuierlicher Rauschaufnahme.
Auf dieser Grundlage ist die neue [Folgestudie](docs/noise_followup_plan.md)
vor Implementierung beschlossen: 26 frische gepaarte Fälle, zunächst
64 gegen 4096 s Hintergrund bei uniformer Akquisition, anschließend
ungleichmäßige Akquisition mit denselben 52 Uniform-O/K-Paketen als gebundenen
Kontrollen. Das Profil R mit 4 × 1.000 bei 300/5 und die ursprüngliche
`accuracy`-Auswahl bleiben erhalten. Die
[Auswertung vom 22.11.2026](docs/noise_followup_results_manjaro_001.md)
belegt 624 erfolgreiche Einzelworker und 156 Paketausgaben. Die nachgereichten
Dauer-/Rasterarchive sind hashgeprüft; die Shared-Nutzdaten einschließlich
39 bitgenau rekonstruierter Rauschdateien sowie die Originalplots sind geprüft.
Beide offiziellen Serienreplays sind bestanden; die frischen Exporte sind
bytegleich. Die nicht übertragenen ursprünglichen
komprimierten Shared-Bytes bleiben von der Inhaltsprüfung getrennt.
Historische Ergebnisse und Originalformeln bleiben unverändert.
Das Zusatzraster
bestimmt weder Suchauswahl noch vorzeitiges Ende. Wissenschaftliche Suchläufe
bleiben ein separater Ausführungsschritt. Umsetzung und Nachweise stehen im
[Fortsetzungsstand](docs/representation_implementation_status.md).

[CI-Sparplan](docs/github_actions_savings_plan.md),
[technische Optimierung](docs/assessment_performance.md) und
[Archivregel](docs/results_archiving.md) sind übernommen. Der
[Ergebnisindex](docs/results_index.md) führt Zuordnung und offene Sicherung:
gemeinsamer Archivordner plus zweite gesicherte Kopie, Releases optional.
Konkrete Ablageorte und geprüfte Zweitkopien sind weiterhin unbestätigt.
Die [Veröffentlichungsprüfung](docs/publication_review.md) und MIT-Lizenz sind
zusammen mit dem Zeitbudgetvergleich in PR #77 übernommen. Das Repository bleibt
bis zur gesonderten Freigabe privat; diese Vorbereitung ändert keine
wissenschaftlichen Protokolle und startet keine Versuchsserie.
Der [Seed-/Treiber-Kreuzvergleich](docs/seed_driver_crosscheck_results_manjaro_001.md)
ist jetzt am Originalarchiv lesend bestätigt. Auch die
[beiden frühen rauschfreien Serien](docs/early_control_archive_audit_001.md)
sind anhand der nachgereichten Primärdateien bestätigt; keine Wiederholung nötig.
Noch fehlende Laufbelege und
Sicherungsangaben stehen priorisiert im
[Ergebnisindex](docs/results_index.md#priorisierte-fehlende-belege).
Offizieller Bearbeitungsbeginn: 12.10.2026.
Beginn der fachlichen Pilotimplementierung: 15.10.2026.

### Historische Entwicklungsbefunde

Die folgenden Abschnitte erhalten die ursprünglichen Bewertungen und damaligen
Arbeitspläne. Ihre Ausblicke werden durch den aktuellen Leitfaden oben abgelöst;
sie geben keine erneute wissenschaftliche Ausführung frei.

Der [Manjaro-Suchbudgetlauf 004](docs/search_duration_results_manjaro_004.md)
ist vollständig abgeschlossen und unabhängig nachgerechnet: **20 Zellen,
193 Kandidaten**, alle nativen Vorhersagen und Verluste bitgleich reproduziert.
Die aufgezeichnete Gesamtdauer beträgt rund 43 Minuten.

Ohne Grammatikbeschränkung steigt die Zahl erfolgreicher Originalauswahlen
bei 2.000 statt 200 Iterationen von 3/5 auf 4/5; der neue Erfolg besitzt eine
unterstützte Ringdown-Struktur mit passenden Parametern. Mit Beschränkung
steigt die Zahl von 2/5 auf 3/5, ohne unterstützten Strukturnachweis beim neu
erfolgreichen Seed. Das ist ein positives Entwicklungssignal für das höhere
Budget ohne Einschränkung und ein zusätzlicher Approximationserfolg mit
Einschränkung. Ein Gegenfall zeigt trotz kleinerer Trainings-MSE erheblich
schlechtere Zwischenpunktfehler. Fünf adaptive Seeds am bekannten Signal
begründen keine allgemeine Leistungsvalidierung oder physikalische Identifikation.

Der [lokale Optimiererbudgetvergleich](docs/local_optimizer_results_manjaro_001.md)
ist ebenfalls abgeschlossen: **20 frische Zellen, 183 Kandidaten**, sämtliche
nativen Vorhersagen und Verluste bitgleich nachgerechnet; Gesamtdauer knapp
22 Minuten. Bei fest 200 äußeren Iterationen erreichen 100/2, 300/2, 100/5 und
300/5 jeweils **1/5, 2/5, 2/5 und 3/5 Kurvenerfolge**. Unterstützte
Rekonstruktionen bleiben in allen Gruppen 1/5. 300/5 benötigt rund 32 % mehr
summierte Zellzeit als 100/2 und verliert einen Baselineerfolg.
Es ist ein Kandidat für das nächste Arbeitsprofil, kein belegtes Optimum.

Die [äußere Staffel bei fest 300/5](docs/outer_search_ladder_results_manjaro_001.md)
ist abgeschlossen und unabhängig nachgerechnet: **20 Zellen, 164 Kandidaten**,
alle nativen Vorhersagen und Verluste bitgleich; Gesamtdauer rund 2 h 4 min.
200/500/2.000/5.000 Iterationen erreichen **1/5, 5/5, 5/5 und 5/5 Kurvenerfolge**;
die planmäßige Strukturwertung liegt bei **1/5, 4/5, 3/5 und 2/5**.
Eine getrennte nachträgliche Diagnose führt alle sechs formal nicht erkannten
Kurvenerfolge reell auf Ringdown-Formen zurück. Der Rückgang dieser Wertung
belegt daher keine schlechtere physikalische Struktur; die Originalzählungen
und der Erkenner wurden nicht verändert.

Der [Transfercheck bei 500/300/5](docs/transfer_check_results_manjaro_001.md)
ist auf Manjaro abgeschlossen und unabhängig nachgerechnet: **18 Zellen,
198 Kandidaten**, alle nativen Vorhersagen und Verluste bitgleich;
Gesamtdauer rund 50 Minuten. Je drei neue gepaarte Seeds ergeben für
anchor/frequency/decay/phase/amplitude/combined **C = 0/3, 1/3, 1/3, 2/3,
1/3, 2/3** und **S = 0/3, 1/3, 1/3, 1/3, 0/3, 1/3**.
Bereits der frische bekannte Referenzfall erreicht keinen Kurvenerfolg;
die frühere 5/5-Beobachtung überträgt sich nicht auf diese neue Seedgruppe.
500/300/5 ist damit kein belegtes robustes Rekonstruktionsprofil.
Die fünf Signaländerungen liefern einzelne Erfolge, aber keine allgemeine
Übertragbarkeit oder gemeinsame Erfolgsquote über die sechs Bedingungen.

Drei kurvengenaue Originalauswahlen bleiben formal unerkannt. Eine getrennte
nachträgliche algebraische Diagnose erklärt diese Schreibweisen; bei einem
verschachtelten Quotienten bleiben Definitionslücken an Kosinusnullstellen.
Die planmäßigen S-Zählungen und Parameterstatus bleiben unverändert.
Der [Plan](docs/transfer_check_plan.md) und alle Eingabedaten sind unverändert;
die [Bedienung](docs/transfer_check.md) dokumentiert den abgeschlossenen Laufweg,
keine Wiederholungsfreigabe. Technischer Prüfstand in
[PR #65](https://github.com/craexxn/ringdown-sr/pull/65).

2.000 und 5.000 benötigten am bisherigen Signal rund 3,05-/6,24-mal die summierte
Zellzeit der 500er-Gruppe. Ein allgemeines Optimum oder Übertragbarkeit ist
nicht belegt. Allgemeine Grammatik, `should_simplify=false`, Originalauswahl,
Strukturerkenner und numerische Prüfungen bleiben erhalten. Referenzparameter
werden für jedes Signal passend verglichen; keine Auswahl anhand der Wahrheit.

Weitere 500/1.000-Tests und die optionale Staffel mit **300/2** sind zurückgestellt,
keine automatische Anschlussfreigabe. Auch 10.000 ist derzeit nicht begründet.
Als nächster abgegrenzter Schritt ist ein
[Seed-/Treiber-Kreuzvergleich](docs/seed_driver_crosscheck.md) implementiert:
zwei feste Gegenrichtungen mit historischen Workerpfaden, vollständigem
Frontvergleich und unverändertem 500/300/5-Budget. Ein übermittelter
Nachrechnungsbefund berichtet die Reproduktion beider vollständigen Endfronten;
Primärdaten und ein versionierter Ergebnisbericht liegen hier noch nicht vor.
Die Einordnung und Grenzen stehen im [Leitfaden](docs/ringdown_recovery_roadmap.md).
Nach Abschluss der Zusatzbewertung folgen die dort beschriebenen, vorab
festzulegenden Entwicklungskontrollen und die Prüfung des tatsächlichen
späteren Laufwegs; anschließend Rauschpilot und Hauptversuchsplanung.
Die Seedabhängigkeit und eine praktikable Messregel
für Strukturstabilität müssen im Pilotdesign ausdrücklich berücksichtigt werden.
Wissenschaftliche Ausführung bleibt auf Manjaro; Hauptstudie und
wissenschaftliche Übertragbarkeit bleiben offen.
Die vorgemerkte kurze Bereinigungsbestandsaufnahme bleibt offen; funktionierenden
Code und Originalergebnisse erhalten, anschließend nur konkrete kleine Änderungen.
WSL2, Parallelisierung wissenschaftlicher Läufe und größere Umstrukturierung
bleiben zurückgestellt.

[Ergebnis und Grenzen](docs/search_duration_results_manjaro_004.md),
[Bedienung](docs/search_duration.md),
[Methodenplan](docs/search_duration_plan.md) und
[Prüf-/Fortsetzungsstand](docs/representation_implementation_status.md)
enthalten die Details. Die Startbefehle dokumentieren den abgeschlossenen
Laufweg; sie geben keine automatische Wiederholung frei.

Dieser Abschnitt ist der kurze Einstieg für neue Chats. Arbeits- und
Übergaberegeln stehen in [AGENTS.md](AGENTS.md); vor Fortsetzung sind lokale
Änderungen, Branches und PRs erneut zu prüfen.

- **Abgeschlossene Methodengrundlage:** Der geprüfte
  [Plan für Zeitdarstellung und Komplexitätshäufigkeiten](docs/search_representation_plan.md)
  ist mit PR #37 übernommen. Er ergänzt den unveränderten
  [rauschfreien Kontrollplan](docs/noiseless_control_plan.md).
- **Implementierung abgeschlossen:** Der getrennte Kontrolltreiber ist mit
  PR #39 übernommen. Die vollständige technische CI am PR-Head `cfe44bf`
  bestand. Ein übermitteltes KI-basiertes Review desselben Heads fand keine
  korrekturbedürftigen Befunde zur beauftragten Methodentreue.
  [Bedienung und Artefakte](docs/representation_control.md) sowie
  [Fortsetzungsstand](docs/representation_implementation_status.md) enthalten
  Bezugscommits, Prüfumfang und Grenzen. Die wissenschaftliche Kontrollserie
  wurde auf Manjaro ausgeführt und ihr vollständiges Originalarchiv hier
  unabhängig nachgerechnet.
- **Neuer Entwicklungsbefund:** Die [Zeitdarstellungs-Kontrollserie auf
  Manjaro](docs/representation_control_results_manjaro_001.md) ist mit neun
  abgeschlossenen Zellen und bestandener Abschlussprüfung archiviert.
  Alle 57 Kandidaten, Originalauswahlen, Fehler und Seed-Differenzen wurden
  nachgerechnet. Die Häufigkeitsschalter senken die Trainings-MSE bei allen
  drei Seeds um rund 90–97 % gegenüber der frischen Baseline. Trotzdem
  erfüllt kein Kandidat die Kurvengrenzen; der Erkenner unterstützt keine
  gefundene Struktur, Parameter und Identifikation bleiben `not_assessed`.
- **Konstantendiagnose abgeschlossen:** Der [angenommene Diagnoseplan](docs/constant_diagnostic_plan.md)
  ist mit PR #42 implementiert und auf Manjaro ausgeführt. Das vollständige
  [Originalarchiv ist unabhängig nachgerechnet](docs/constant_diagnostic_results_manjaro_001.md):
  Unter 20/2 bestehen 0/24, unter 100/2 alle 24 Fits die festen Kurvengrenzen;
  Parameterbefunde wechseln von `mismatched` zu `matched`. Bei allen 72 lokalen
  Paaren sind die ersten 20 Schritte exakt gleich. Das belegt Budgetabhängigkeit
  für die vorgegebene Struktur und das deklarierte Startgitter; freie
  Strukturentdeckung und Übertragbarkeit bleiben offen.
- **Freier Budgetvergleich abgeschlossen übermittelt:** PR #45 ist übernommen;
  vollständige technische CI und gezieltes Nachreview der Widerrufssicherung
  sind am baumgleichen Head `4e29ae4` abgeschlossen. Die
  [Manjaro-Auswertung](docs/free_optimizer_budget_results_manjaro_001.md) meldet
  sechs vollständige Zellen und bestandene Abschlussverifikation.
  100/2 senkt die Trainings-MSE bei allen drei bekannten Seeds um rund 64–80 %;
  trotzdem 0/3 erfolgreiche Originalauswahlen unter beiden Budgets und kein
  Kurvenerfolg unter insgesamt 50 Frontkandidaten. Beim Seed 20261021 steigt
  der Maximalfehler. Sechs gepostete Formeln und ihre 30 Fehlerwerte wurden
  unabhängig nachgerechnet. Der [ergänzende Quellenaudit vom 06.11.2026](docs/early_control_archive_audit_001.md)
  bestätigt inzwischen auch Herkunft, Originalauswahl und sämtliche Fronten.
  [Bedienung und Artefakte](docs/free_optimizer_budget.md).
- **Suchbeobachtung und Verifikationskorrektur:** Der
  [eingefrorene Methodenplan](docs/search_trajectory_plan.md)
  umfasst drei beobachtete 100/2-Läufe mit drei frischen Kontrollläufen.
  Feste Populationsaufnahmen beantworten keine vollständige Mutationshistorie.
  Das übermittelte KI-basierte Methodenreview empfiehlt den Entwurf nach
  Korrektur einer Interpretationsregel: fehlende Frontzugehörigkeit belegt
  kein zeitliches Verschwinden. Die Regel ist korrigiert und gezielt
  gegengeprüft. Sechs Zellen und organisatorische Grenzen sind angenommen;
  der getrennte Beobachtungspfad ist mit PR #47 und vollständiger CI übernommen.
  Der erste Manjaro-Lauf blieb bei der Prüfung von Zelle 3 unvollständig.
  Originalarchiv und fünf gezielte native Replays sind geprüft: zwei Fälle
  zeigen Unterschiede der Julia-/NumPy-Baumauswertung, drei einen Unterschied
  zwischen gespeichertem Verlust und beiden aktuellen Replays mit offener Ursache.
  Die [gebundene Verifikationsergänzung](docs/search_trajectory_replay_policy.md)
  trennt diese Nachweise und schließt ungeklärte Mitglieder von positiven
  Markern aus. PR #48 ist übernommen; das übermittelte KI-basierte Review fand
  im geprüften Umfang keine Code- oder Methodenbefunde. Die
  [vollständige CI](https://github.com/craexxn/ringdown-sr/actions/runs/41437880627)
  am Head `27d10fe` bestand mit 1.646 Python-Tests, 295 Julia-Prüfungen und
  sämtlichen Integrationen einschließlich beider letzten Haswell-Suchen.
  Head und Merge `f3c0cb4` haben denselben Dateibaum. Der frühere abgebrochene
  CI-Lauf bleibt ein historischer Teilnachweis; das technische Joblimit beträgt
  inzwischen 45 Minuten. Die frische Serie `trajectory-manjaro-002` ist
  auf Manjaro abgeschlossen und das [Originalarchiv unabhängig geprüft](docs/search_trajectory_results_manjaro_002.md):
  sechs Zellen, drei exakte Aus/an-Paarvergleiche, Abschlussprüfung bestanden.
  Weiterhin kein erfolgreicher Frontkandidat und kein Kurvenerfolg unter den
  verifizierten beobachteten Vorkommen. Unter 62.384 Positionen bleiben 157 numerisch ungeklärt und
  3.598 nicht beurteilt. Eine erkannte Exponential-Kosinus-Form wächst und
  passt schlecht; sie ist keine erfolgreiche Ringdown-Rekonstruktion.
  [Bedienung und Artefakte](docs/search_trajectory.md) sowie der
  [Fortsetzungsstand](docs/representation_implementation_status.md) halten
  Ausführungsstand und verbleibende Nachweise fest.
  Keine automatische weitere Budgetstufe, kein Produktionsprofil und keine
  allgemeine Leistungsvalidierung.
- **Forschungsanspruch bestätigt:** Das bereitgestellte Exposé verlangt freie
  Formelfindung und untersucht den Einfluss der Hintergrundlänge auf Genauigkeit
  und Strukturstabilität bei Kovarianzgewichtung. Der bekannte Strukturfit bleibt
  Referenz. Die [Literatur- und Methodenabwägung](docs/free_form_method_assessment.md)
  ist als Entscheidungsgrundlage ausgearbeitet: neun Primärarbeiten mit
  getrenntem Zugriffsstatus, Vorwissen und Übertragungsgrenzen. Darauf aufbauend
  wurde der [begrenzte Grammatikvergleich](docs/trigonometric_grammar_plan.md)
  am 03.11.2026 angenommen und mit PR #52 übernommen; #51 ist als ersetzt
  geschlossen. Die einmalige Manjaro-Serie ist abgeschlossen und ihr
  [Originalarchiv unabhängig nachgerechnet](docs/trigonometric_grammar_results_manjaro_001.md):
  sechs Zellen, Abschlussverifikation bestanden, **0/3 erfolgreiche
  Originalauswahlen in beiden Armen**, kein Kurvenerfolg unter 51 Frontkandidaten.
  Das Verbot trigonometrischer Nachfahren verbessert einen Seed deutlich,
  verschlechtert die RMS-Werte der anderen beiden und stützt die Hypothese nicht.
  Die zusätzliche Regel wird gemäß Plan nicht übernommen; der Versuch ist
  beendet. Als neuer abgegrenzter Schritt ist der oben verlinkte
  Suchbudgetvergleich unter beiden Grammatiken angenommen. Die [Bedienung](docs/trigonometric_grammar.md)
  dokumentiert den abgeschlossenen Laufweg, keine Wiederholungsfreigabe.
  Freie Formelfindung bleibt Forschungsziel; kein Produktionsprofil oder
  Hauptversuch ist freigegeben. Wissenschaftliche Suchen bleiben auf Manjaro;
  hier Vorbereitung, technische Kontrollen und lesende Audits.
  Die Abgrenzung zwischen Pilot und Hauptversuchen steht im
  [Fortsetzungsstand](docs/representation_implementation_status.md).
- **Prüfnachweise:** Die [vollständige CI zu PR #39](https://github.com/craexxn/ringdown-sr/actions/runs/41038219843)
  bestand am Head `cfe44bf`: 1.288 Python-Tests, Julia- und technische
  Integrationsprüfungen. Der Mergecommit hat denselben Dateibaum. Die
  [schlanke CI zu PR #37](https://github.com/craexxn/ringdown-sr/actions/runs/41022224068)
  bestand am Head `e92152a`; sie prüft Dokumentation, keine Numerik.
  Der [Haswell-Befund](docs/symbolic_core_results.md) enthält die unabhängige
  Nachrechnung übermittelter Originalarchive. Der
  [rauschfreie Manjaro-Befund](docs/noiseless_control_results_manjaro_001.md)
  beruht dagegen auf übermittelten Berichtsauszügen; ein unabhängiger Audit
  aller Originalartefakte ist dort ausdrücklich nicht belegt.
  Die [vollständige CI zu PR #42](https://github.com/craexxn/ringdown-sr/actions/runs/41062609710)
  bestand am Head `9202d20`. Der neue Originalarchiv-Audit prüft 48 Fits,
  144 lokale Verläufe und 6.506 Zustände; dabei keine neue Optimierung.
- **Offen:** Verifikation des neuen freien Rekonstruktionshinweises und Übertragbarkeit;
  wissenschaftliche Formelauswahl,
  numerisches Forschungsprofil und statistischer Versuchsplan vor einer
  Leistungsstudie. Dazu die [offenen Reproduzierbarkeitsentscheidungen](docs/reproducibility_decisions.md)
  und die Grenzen des neuen Methodenplans verwenden. Hauptversuche und
  wissenschaftliche Leistungsvalidierung stehen weiterhin aus.

## Implementierter Pilot auf der abgeglichenen Basis

- Gleichmäßige Zeitachse und Generator für ein einzelnes gedämpftes
  Sinussignal: `src/ringdown_sr/signals.py`.
- Weißes Gaußrauschen mit explizitem NumPy-Zufallsgenerator:
  `src/ringdown_sr/noise.py`.
- Stationäres korreliertes AR(1)-Gaußrauschen mit analytischer Kovarianz
  und gepaarten Beispielen für gewöhnlichen und gewichteten Fit.
- Gewöhnliche MSE sowie kovarianzgewichtete Verluste und Whitening
  über eine Cholesky-Zerlegung: `src/ringdown_sr/losses.py`.
- Klassischer Fit mit bekannter Ringdown-Formel, expliziten Startpunkten
  und optionaler fester Kovarianz: `src/ringdown_sr/reference_fit.py`.
- Konfigurierbarer Kontrolllauf mit TOML-Eingabe, Ergebnisdateien,
  Diagramm und Metadaten: `src/ringdown_sr/pilot.py`.
- Reiner Kovarianzschätzer aus getrennten Hintergrundfenstern mit
  ausdrücklicher Identitätsschrumpfung und Alpha-Auswahl:
  `src/ringdown_sr/covariance_estimation.py`.
- Drei gekoppelte Referenzfits mit getrennten Hintergrundrollen und
  geschätzter Kovarianz im ausdrücklich versionierten Schema 2:
  `src/ringdown_sr/covariance_pilot.py`.
- Automatisierte Python-Tests für diese Bausteine, einschließlich
  analytischer Referenzfälle, ungültiger Eingaben und des Julia-Startwegs.
- Julia-Verlustkern mit expliziter Einheitenprüfung, festem Fenster und
  voller Kovarianz sowie separaten Julia-Tests und Python-Replay.
- Deterministische Prüfung der tatsächlichen Newton-/BFGS-Konstantenanpassung
  im Julia-Backend mit unabhängigen Referenzen und Python-Nachrechnung.
- Festgelegte Python-/Julia-Umgebung und automatische GitHub-Prüfungen.
- Isolierte Laufzeitvorbereitung ohne zusätzliche Conda-Python-Umgebung;
  Prüfung gleichzeitiger Starts bei fremder aktiver CondaPkg-Sperre.
- Isolierter Adapter für einzelne freie PySR-Suchläufe mit vollständigem
  Baumexport, festem Kovarianzkontext und Verlust-Replay aller Pareto-Kandidaten.
- Vollständiger Schema-3-Pilot: drei freie SR-Arme auf denselben binären
  Eingaben, gemeinsame nachgelagerte Diagnosen und klassische Referenzen.
- Unabhängige [Alias-/Phasenreferenzen](docs/alias_references.md) für
  vorgegebene Ausdruckspaare, einschließlich kleiner Amplituden und Randfälle.
- Begrenzter [Strukturerkenner](docs/structure_recognition.md) für exportierte
  Ringdown-Ausdrücke mit exakter rationaler Koeffizientenextraktion.
- Separate [Parameter-/Aliasdiagnose](docs/parameter_diagnostics.md) mit
  rationalen π-Einschlüssen, abgesicherten Rundungsentscheidungen und
  Vorhersagevergleich gegen den unveränderten Originalbaum.

Ein vollständiger kleiner Durchlauf mit bekanntem Formansatz ist vorhanden.
Die Kovarianzschätzung ist mit Hintergrundrollen, drei Fit-Varianten und
Exporten integriert. Der [Julia-Verlustkern](docs/julia_loss_kernel.md) ist als erster
Baustein der freien Suche ergänzt. Die [Konstantenoptimiererprüfung](docs/constant_optimization.md)
ergänzt die tatsächlichen Backend-Pfade bei fest vorgegebenen Strukturen.
Der [freie Suchadapter](docs/symbolic_adapter.md) startet einzelne Arme in
neuen Prozessen. Der [Schema-3-Pilot](docs/symbolic_pilot.md) verbindet sie
mit der bestehenden Datenerzeugung und speichert alle Kandidaten sowie
gemeinsame Diagnosen. Die statistische Leistungsbewertung steht noch aus.
Die wissenschaftlichen Hauptversuche und ihre Auswertung haben noch
nicht begonnen.

Details zum aktuellen Stand: [Pilot](docs/pilot.md),
[Verlustfunktionen](docs/losses.md), [Referenzfit](docs/reference_fit.md),
[konfigurierter Durchlauf](docs/configured_pilot.md) sowie
[korreliertes Rauschen](docs/correlated_noise.md) und
[Kovarianzschätzer](docs/covariance_estimation.md) und
[Pilot mit geschätzter Kovarianz](docs/estimated_covariance_pilot.md).
Das [Portabilitätsprotokoll](docs/portability.md) enthält die bisherigen
Schema-1-Vergleiche und die neuen Schema-2-Nachweise auf Manjaro und WSL2
am selben sauberen Commit. Für Schema 3 sind auf Manjaro und WSL2 jeweils
559 bestandene Tests, beide vollständigen Audits und Diagrammanzeigen am
sauberen Commit `6ed493d` übermittelt. Zusätzliche Prüfungen bestätigen
die gespeicherte Git-Herkunft aller Stufen. Die freie SR-Suche liefert dabei
unterschiedliche Kandidatenzahlen und Verluste; die Ursache ist noch
nicht bestimmt. Ausführbarkeit und lokale Konsistenz sind bestätigt,
für diese ursprünglichen Vollprofile liegen keine rechnerübergreifend
identischen SR-Ergebnisse vor. Der spätere begrenzte
[Haswell-Vergleich](docs/symbolic_core_results.md) ist davon zu unterscheiden.
Auch der gepinnte Julia-Startweg ist lokal
unter WSL2 bestätigt. Der [PySR-Methodenentwurf](docs/symbolic_regression_method_plan.md)
wurde separat geprüft und um die Reviewpunkte präzisiert. Die freie Suche
ist im Dreiarm-Pilot integriert. Die drei Schritte der
[geplanten Parameterinterpretation](docs/parameter_interpretation_plan.md)
sind als begrenzte Strukturerkennung und separate numerisch abgesicherte
[Parameter-/Aliasdiagnose](docs/parameter_diagnostics.md) umgesetzt.
Der [lesende Export](docs/parameter_export.md) für vollständige gespeicherte Läufe ist ebenfalls umgesetzt;
wissenschaftliche Formelauswahl bleibt eine gesonderte Aufgabe.
Die [erste rauschfreie Kontrollserie auf Manjaro](docs/noiseless_control_results_manjaro_001.md)
ist vollständig übermittelt: Alle neun Zellen wurden abgeschlossen, aber keiner
der 28 exportierten Kandidaten erfüllt die festgelegten Kurvenfehlergrenzen.

## Konfigurierter Durchlauf mit gespeicherten Ergebnissen

Aus dem Projektordner:

```bash
uv run --locked ringdown-sr run configs/pilot_white.toml --output results/pilot-001
code -r results/pilot-001/plot.png
```

Der neue Ausgabeordner enthält Konfiguration, Messwerte als CSV,
Parameter und Fehlerwerte als JSON, ein Diagramm und Metadaten mit Seed,
Zufallszuständen, Softwareversionen, Codezustand und Prüfsummen.
Bestehende Ordner werden abgelehnt; für eine Wiederholung einen neuen
Namen wie `results/pilot-002` verwenden. Lokale Ausgaben unter `results/`
werden nicht versioniert und müssen separat gesichert werden.
Der [Ergebnisindex](docs/results_index.md) ordnet die dokumentierten Versuche
ihren Ausführungsständen, Originalarchiven und Bewertungen zu. Die
[Archivierungsrichtlinie](docs/results_archiving.md) regelt einen gemeinsamen
Archivordner und eine zweite gesicherte Kopie. GitHub-Releases sind optional.
Ablageorte und Sicherung sind noch zu bestätigen; die Richtlinie allein ist
keine Sicherung.
Der Kontrolllauf braucht kein Julia/PySR und legt keine Einstellungen
oder Erfolgskriterien für die Hauptversuche fest.

Die gepaarten AR(1)-Beispiele werden genauso gestartet, mit
`configs/pilot_ar1.toml` beziehungsweise `configs/pilot_ar1_ordinary.toml`
und jeweils einem neuen Ausgabeordner. Sie erzeugen dieselben Daten und
verwenden unterschiedliche Fit-Gewichtungen. Zusätzlich wird die bekannte
Modellkovarianz als `covariance.csv` gespeichert. Das ist ein Kontrollvergleich,
kein Nachweis einer Überlegenheit aus einem Einzelversuch.

Schema 2 erzeugt die drei Fits gemeinsam und schätzt die dritte Kovarianz
aus getrennten Hintergrundfenstern. Der AR(1)-Kontrolllauf wird so gestartet:

```bash
uv run --locked ringdown-sr run configs/pilot_estimated_ar1.toml --output results/estimated-ar1-001
code -r results/estimated-ar1-001/plot.png
code -r results/estimated-ar1-001/covariance_plot.png
```

Für weißes Rauschen gibt es `configs/pilot_estimated_white.toml`.
Die Ausgabe enthält zusätzlich Hintergrundfenster, rohe/geschätzte/wahre
Kovarianzen, Alpha-Diagnosen und getrennte RNG-Rollen. Bedienung,
Konfiguration, Kennzahlen und Grenzen beschreibt die
[Schema-2-Dokumentation](docs/estimated_covariance_pilot.md).

Schema 3 startet zusätzlich drei freie PySR-Suchen mit demselben kleinen
technischen Budget. Die klassischen Referenzen liegen unter `reference/`:

```bash
uv run --locked ringdown-sr run configs/pilot_sr_ar1.toml --output results/sr-ar1-001
code -r results/sr-ar1-001/plot.png
uv run --locked python scripts/check_symbolic_pilot.py --verify results/sr-ar1-001
```

Das weiße Gegenstück heißt `configs/pilot_sr_white.toml`. Alle drei Arme
erhalten dieselben Samples; ihre Gewichtung unterscheidet sich. Das letzte
Kommando rechnet gespeicherte Verluste und Diagnosen unabhängig nach.
Aufrufe, Dateien, Suchbudget und Grenzen beschreibt die
[Schema-3-Dokumentation](docs/symbolic_pilot.md).

## Sichtbarer Demolauf

Nach der Einrichtung aus dem Projektordner:

```bash
uv run --locked python scripts/demo_reference_fit.py
```

Der Aufruf zeigt vorgegebene und geschätzte Parameter sowie Fehlerwerte
im Terminal und speichert ein Diagramm im temporären Verzeichnis.
Unter Linux/WSL kann es mit `code -r /tmp/ringdown-reference-fit.png`
geöffnet werden. Ein eigener Pfad ist mit `--output /pfad/diagramm.png`
möglich. Dieser einzelne Demofall verwendet die bekannte Formel und
ersetzt keine wissenschaftliche Bewertung oder freie PySR-Formelsuche.

## Entwicklungsumgebung

Die grundlegende Installation und ein allgemeiner PySR-Polynomtest
wurden auf einem Windows-Rechner mit Ubuntu unter WSL2 sowie auf einem
Laptop mit Manjaro Linux geprüft. Als Editor wird Visual Studio Code
verwendet, unter Windows mit WSL-Anbindung.

Gemeldete Versionen:

- Python: 3.12.14
- uv: 0.12.21
- Git: 2.53.0 unter WSL2, 2.55.0 unter Manjaro
- PySR: 2.6.0
- juliacall: 0.9.36
- Julia: 1.13.1
- SymbolicRegression: 2.5.1
- PythonCall: 0.9.36

## Bibliotheken

- NumPy und SciPy: numerische Berechnungen und Optimierung
- Matplotlib: Diagramme
- pandas: tabellarische Auswertung
- SymPy: symbolische Mathematik
- PySR: symbolische Regression mit Julia-Backend

Entwicklungswerkzeuge:

- pytest: automatisierte Tests
- Ruff: Codeprüfung und Formatierung
- ipykernel: Ausführung von Python in Jupyter-Notebooks

## Einrichtung auf einem weiteren Rechner

Voraussetzungen: Git, uv und Lesezugriff auf das GitHub-Repository.
Solange es privat ist, ist eine berechtigte GitHub-Anmeldung erforderlich.
Die folgenden Befehle sind für ein Linux- beziehungsweise WSL-Terminal.

```bash
git clone https://github.com/craexxn/ringdown-sr.git
cd ringdown-sr
uv python install 3.12.14
uv sync --locked --dev --python 3.12.14
```

Programme werden aus dem Projektordner mit `uv run` gestartet.
Eine manuelle Aktivierung der virtuellen Umgebung ist nicht nötig.

## Lizenz

Der eigene Softwarecode und die zugehörige technische Dokumentation stehen
unter der [MIT-Lizenz](LICENSE), Copyright 2026 Gregor Hubmann. Externe
Abhängigkeiten und ausdrücklich anders gekennzeichnete Inhalte behalten ihre
jeweiligen Lizenzen; sie werden durch die Projektlizenz nicht umlizenziert.
Die separat verfasste Masterarbeit ist von dieser Lizenzierung nicht
automatisch erfasst. Umfang und Grenzen der Prüfung stehen im
[Veröffentlichungsbefund](docs/publication_review.md#lizenzentscheidung).

## Bestehenden Rechner aktualisieren

Im Linux- beziehungsweise WSL-Terminal aus dem Projektordner zuerst
`git status` ausführen. Bei sauberem Arbeitsverzeichnis:

```bash
git switch main
git pull --ff-only
uv sync --locked --dev --python 3.12.14
```

Damit werden die übernommenen Änderungen von `main` und die festgelegten
Python-Abhängigkeiten abgeglichen. Änderungen aus offenen Pull Requests
sind auf deren jeweiligen Branches verfügbar.

## Technische Prüfungen

Die Python-Version ist in `.python-version` festgelegt.

Die folgenden Befehle werden aus dem Projektordner ausgeführt:

```bash
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest -q
uv run --locked --python 3.12.14 python scripts/run_python.py scripts/check_environment.py
uv run --locked --python 3.12.14 python scripts/check_julia_startup.py
uv run --locked --python 3.12.14 python scripts/run_python.py scripts/check_julia_loss.py
uv run --locked --python 3.12.14 python scripts/run_python.py scripts/check_symbolic_search.py
uv run --locked python scripts/check_symbolic_pilot.py --output results/ci-sr-controls-001
```

Der Umgebungscheck kontrolliert Bibliotheksimporte, Python- und
Julia-Versionen, das aktive Julia-Projekt sowie einen Julia-Rechentest.
Er prüft außerdem die tatsächliche PythonCall-Interpreterbindung und die
geladene PythonCall-Erweiterung. Der separate
[Startweg-Check](docs/julia_startup.md) prüft zwei gleichzeitige Starts bei
einer fremden aktiven CondaPkg-Sperre.
Der separate Julia-Check führt Verlustkern- und echte Konstantenoptimierer-Tests,
zehn Residualvergleiche mit dem Python-Kern sowie zwölf unabhängige
Optimierer-Nachrechnungen aus. Diese Prüfungen gehören
nicht zur pytest-Anzahl; Details stehen im
[Julia-Verlustkern](docs/julia_loss_kernel.md).

Mit `uv run --locked pytest -v` wird jeder Testfall mit seinem Ergebnis
angezeigt. Integrationstests erzeugen unter anderem temporäre Diagramme
im pytest-Verzeichnis. Für bewusst gespeicherte Ergebnisse und Diagramme
die obigen CLI-Kontrollläufe ausführen. Nur die Schema-3-Konfigurationen
starten dabei freie Formelsuchen.

Der [CI-Workflow](docs/ci.md) führt diese Prüfungen bei Code-, Test-,
Konfigurations-, Abhängigkeits- und CI-Änderungen auf Ubuntu aus.
Reine Dokumentationsänderungen erhalten schlanke Format- und lokale
Linkprüfungen; zur Laufzeit konsumierte Dokumente bleiben ausgenommen.
Manuelle und nicht eindeutig einordenbare Läufe prüfen vollständig.

Bisherige Prüfnachweise:

- Der [GitHub-Durchlauf auf `main` vom 15.10.2026](https://github.com/craexxn/ringdown-sr/actions/runs/38762123899)
  zu Commit `600e95b` ist erfolgreich abgeschlossen: Ruff-Codeprüfung,
  Formatprüfung, 121 Unit-Testfälle und Python-/Julia-Umgebungscheck.
  Dieser Nachweis stammt aus dem Stand vor Ergänzung des Referenzfits.
- Am 18.10.2026 wurden einschließlich konfiguriertem Pilot 237 Testfälle
  in der Codex-Umgebung erfolgreich ausgeführt.
- Am 19.10.2026 wurden nach Ergänzung der Build-/Laufzeitdiagnosen und
  weiterer Schutzprüfungen 244 Testfälle in der Codex-Umgebung bestanden.
- Am 19.10.2026 wurden nach Integration des AR(1)-Kontrollfalls 301 Testfälle
  in der Codex-Umgebung bestanden.
- Der Nutzer führte am 19.10.2026 auf Manjaro den weißen Kontrolllauf am
  sauberen Commit `3833a12` erfolgreich aus: 244 Tests bestanden, Diagramm
  geprüft. SHA-256 für Konfiguration, `samples.csv` und `result.json` waren
  mit dem Codex-Referenzlauf identisch. Dieser Nachweis gilt für den damaligen
  weißen Kontrollfall.
- Anschließend wurden auf Manjaro auch beide AR(1)-Beispiele erfolgreich
  ausgeführt, ihre Diagramme geöffnet und identische Eingabedaten und
  Kovarianzen innerhalb des Fit-Paars bestätigt. Die gewichteten Fehlerwerte
  wurden direkt aus den exportierten Residuen und Kovarianzen nachgerechnet.
- Auf Ubuntu unter WSL2 wurden am 19.10.2026 nach Aktualisierung auf
  `fbe9a60` 301 Tests bestanden sowie der weiße Kontrolllauf und beide
  AR(1)-Beispiele erfolgreich ausgeführt und ihre Diagramme geöffnet.
  Die ausgegebenen Kennzahlen stimmen mit Manjaro überein; bei AR(1)
  wurden Eingabegleichheit innerhalb des Paars und gewichtete Fehlerwerte
  erneut geprüft. Die abweichenden Weißrausch-Dateihashes wurden durch
  eine CPU-/OpenBLAS-Diagnose exakt nachgestellt. Umfang, Zahlenwerte
  und Grenzen stehen im [Portabilitätsprotokoll](docs/portability.md).

Bestandene Tests bestätigen die geprüften Formeln und Eingaberandfälle.
Am 20.10.2026 wurden nach Ergänzung des reinen Kovarianzschätzers und
den Korrekturen aus dem Implementierungsreview 396 Tests in der
Codex-Umgebung bestanden, davon 95 neue Tests für
Schätzung, Auswahl, Fehlerfälle und die statistische Kontrolle des rohen
Schätzers. Nach der Schema-2-Integration bestanden am selben Tag insgesamt
456 Tests, darunter 60 neue Tests für Schema, Zufallsströme und Integration.
Die Seed-Prüfung lehnt identische Anfangszustände der vier Generatoren
vor Datenerzeugung und Anlegen des Ausgabeordners ab. Beide vollständigen
Schema-2-Beispiele wurden in der Codex-Umgebung erfolgreich ausgeführt und
ihre Diagramme geprüft. Das separate Integrationsreview zu PR #16 fand
eine Seed-Überschneidung; deren Nachbesserung ist mit Commit `1fcf9fc`
übernommen. Am 20.10.2026 bestätigte der Nutzer an diesem sauberen Commit
auf Manjaro 456 bestandene Tests in 33,02 s, beide erfolgreichen
Schema-2-Beispiele und die Diagrammanzeige. Eine zusätzliche Nachrechnung
bestätigte Dateiprüfsummen, Kovarianzen, Kontroll-Scores und Fit-Verluste.
Umfang und Zahlen stehen im [Portabilitätsprotokoll](docs/portability.md).
Unter WSL2 wurden am selben Referenzcommit ebenfalls 456 Tests in 27,19 s
bestanden, beide Beispiele und alle vier Diagramme bestätigt sowie dieselben
Datei-, Kovarianz-, Kontroll-Score- und Verlustprüfungen ausgeführt.
Alpha und ausgegebene Kennzahlen stimmen mit Manjaro überein.
Ein vollständiger rechnerübergreifender Array- oder Bytevergleich ist
damit nicht belegt.
Die wissenschaftliche Validierung der Rekonstruktionsmethode benötigt
die noch ausstehenden methodischen Prüfungen und Experimente.

## Reproduzierbarkeit

- Python-Abhängigkeiten werden durch `pyproject.toml` und `uv.lock`
  beschrieben und festgelegt. Verwendet wird Python 3.12.14.
- `src/ringdown_sr/juliapkg.json` legt Julia auf Version 1.13.1 fest.
- `julia/Project.toml` und `julia/Manifest.toml` halten die direkten
  und indirekten Julia-Paketversionen fest.
- `scripts/run_python.py` ermittelt das lokale Julia-Programm,
  prüft die Pins und stellt ausschließlich die gespeicherte Paketumgebung
  bereit. PythonCall verwendet die aktuelle Python-Umgebung; CondaPkg
  läuft mit dem Null-Backend. Nur die Vorbereitung hält die
  Installationssperre; Details stehen im [Startweg](docs/julia_startup.md).
- Die lokale `.venv` wird nicht mit Git versioniert.

Die Rolle exakter Wiederholbarkeit gegenüber wissenschaftlicher Robustheit
und die vorläufige gemeinsame BLAS-Kontrolle sind im
[Entscheidungsvermerk](docs/reproducibility_decisions.md) festgehalten.
Der [wirkungsgeprüfte freie Suchlauf](docs/symbolic_repeatability.md#kontrollierte-freie-suche-mit-gemeinsamem-blas-kern)
wurde inzwischen zweimal je Rechner ausgeführt. Unter gemeinsamem Haswell-
Kern stimmen die vollständigen Fronten des eingefrorenen gewöhnlichen
Weißrauscharms auf Manjaro und WSL2 exakt überein. Der
[Befund mit Prüfgrenzen](docs/symbolic_core_results.md) dokumentiert sieben
Kandidaten je Lauf, die Nachrechnung und den historischen nativen Vergleich.
Diese Diagnose legt keine zusätzlichen Formelrestriktionen fest.

Python-Aufrufe mit PySR oder JuliaCall werden über das Startskript
ausgeführt. Beispiel aus dem Projektordner:

```bash
uv run --locked --python 3.12.14 python scripts/run_python.py -c "import pysr; print(pysr.__version__)"
```

Für eine Python-Datei wird anstelle von `-c "..."` deren Pfad angegeben.

Der Startweg wurde am 06.10.2026 auf Manjaro erfolgreich geprüft:
PySR 2.6.0, Julia 1.13.1, SymbolicRegression 2.5.1 und PythonCall 0.9.36.
Die oben verlinkte technische CI zu `600e95b` bestätigte ihn außerdem
auf Ubuntu; eine spätere reine Dokumentations-CI ist kein neuer Startwegnachweis.
Am 20.10.2026 bestätigte der Nutzer den Startweg außerdem lokal unter WSL2:
`Technical environment check passed.`, Python 3.12.14, PySR 2.6.0,
Julia 1.13.1, SymbolicRegression 2.5.1 und PythonCall 0.9.36;
geladen wurde `julia/Project.toml` im Projektordner.
Der separate Nachweis ist im [Portabilitätsprotokoll](docs/portability.md)
dokumentiert und bestätigt keinen bereits implementierten SR-Adapter.

Der frühere allgemeine PySR-Test rekonstruierte `y = x² + 2x + 1`
auf dem Manjaro-Laptop als `x(x + 2) + 1` mit einem mittleren
quadratischen Fehler von ungefähr `3,94 × 10⁻³³`. Dieser Test ist
eine Installationsprüfung und keine Ringdown-Rekonstruktion.
