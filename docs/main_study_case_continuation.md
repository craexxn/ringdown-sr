# Fallweise Fortsetzung der Hauptserie Manjaro 002

Festgelegt am 30.11.2026 nach dem Uhrabbruch von Lauf 002 und vor der
ersten Fortsetzungssuche. Für beide Signalabschnitte gelten der
[Hauptplan](main_study_plan.md), die [v2-Breitenregel](main_study_reference_width_v2.md)
und der wissenschaftliche Ausführungscommit
`b13a8eef308959bffcca4cf4ffa5cc11feebf781`. Die neue Steuerung hat einen
eigenen Git-Commit und bindet die Prüfsumme dieser Entscheidung in der
Fortsetzungsregistrierung.

## Übernahme und feste Reihenfolge

1. Der Quelllauf ist `main-study-manjaro-002`. Vor jeder Ausführung prüft die
   Steuerung die ursprünglichen Eingaben, technischen Belege, Abschnittsregistrierung,
   Fallberichte, Aufrufkosten und den dokumentierten Abbruch. Übernommen werden
   genau die ersten 24 abgeschlossenen Fälle des 200-Hz-Abschnitts in
   registrierter Reihenfolge. Die geordnete Folge aus Fall-ID und
   Berichtshash des am 30.11. lokal geprüften Bestands trägt die
   SHA-256 `273db3def3471816b7c1e0c2f876411be2b7cd3dafb9aa091dcf582847273e66`.
   Herkunft und Grenze des
   übermittelten Nachweises stehen im [Ergebnisindex](results_index.md#hauptserie-manjaro-002).
2. Der 25. Fall `signal_200_4ms-ar1-15` beginnt vollständig neu, mit allen
   geplanten Armen in ihrer ursprünglichen Reihenfolge und mit den
   ursprünglichen Seeds. Die Teilergebnisse aus seinem abgebrochenen
   Erstversuch dienen als Abbruch- und Kostenbelege. Zusammen mit den
   folgenden 15 Fällen vervollständigt dieser Fall den Abschnitt 200 Hz / 4 ms.
3. Vor der ersten Suche für 250 Hz / 6 ms prüft die Steuerung alle 40
   registrierten Fälle des ersten Abschnitts und veröffentlicht deren
   gebundenen Abschluss in `section-200.json`. Danach folgen die 40
   registrierten Fälle des zweiten Abschnitts. Jeder Fall trägt genau einmal
   zur wissenschaftlichen Auswertung bei.

## Weitere Unterbrechungen

Ein erneuter manueller Aufruf prüft die bereits abgeschlossenen Fälle und
setzt beim ersten offenen Fall an. Jeder Versuch hat ein eigenes Verzeichnis
im Fortsetzungsziel. Wiederholbar ist der ganze unterbrochene Fall bei
nachgewiesenem nativem Uhrabbruch im Replay, belegter Unterbrechung durch
SIGINT oder SIGTERM oder einem Systemneustart mit offenem Versuch ohne
widersprechenden Fehlerbeleg. Der ursprüngliche Uhrabbruch muss bis zum
betroffenen Worker `estimated_64s/member-02` nachvollziehbar sein. Die
Uhrprüfung und das Zeitbudget gelten auch bei jedem neuen Versuch. Ein
ungeklärter Fehler, ein offener Versuch aus demselben Systemstart ohne
Abbruchbeleg oder ein Widerspruch in den Quellen sperrt den Start weiterer
Suchen. Für die Wiederholung eines abgebrochenen Falls ist ein neuer
manueller Aufruf erforderlich.

## Kosten und Nachprüfung

Jeder Signalabschnitt hat weiterhin eine eigene Obergrenze von
1.334.400 s. Bei 200 Hz wird die gesamte gemessene Dauer des ursprünglichen
abgebrochenen Abschnitts angerechnet. Bei 250 Hz beginnt die Belastung bei
null. Für den Abschluss bleiben je Abschnitt 14.400 s reserviert. Ein
neuer Versuch darf nur beginnen, wenn darüber hinaus das volle Fallbudget
von 33.000 s verfügbar ist. Seine vorab gebundene Reservierung für Fall
und Steuerung beträgt höchstens 47.400 s und passt in die verbleibende Zeit
dieses Abschnitts. Die beiden Abschnitte können keine Zeit übertragen.

Ein abgeschlossener Zeitbeleg belastet das Budget mit der gemessenen
monotonen Versuchsdauer einschließlich Steuerung bis zur Messgrenze.
Fehlt dieser Beleg bei einem prüfbaren Versuch, etwa nach einem
Systemneustart, wird die gesamte reservierte Zeit belastet. Die tatsächlich
verbrauchte Zeit ist dann nur so weit bekannt,
wie sie in erhaltenen Teilmessungen belegt ist. Die anfängliche lesende
Nachrechnung und ein eigener `verify`-Aufruf haben jeweils eine Grenze von
14.400 s.

Die Kosten beendeter Fälle, gemessene Kosten verworfener Versuche und der
abgebrochene ursprüngliche Abschnittsaufruf sind anhand ihres jeweiligen
Messumfangs auszuweisen. Die Abschnittsmessung enthält die darin
ausgeführten Fälle. Ein Bericht darf deren Zeiten nur einmal in dieselbe
Summe einrechnen. Bei unvollständiger CPU-Erfassung oder fehlender
Abschlussmessung bleiben diese Grenzen sichtbar.

Die Steuerung gibt Messungen für ihre Aufrufe und Arbeitsschritte als
JSON-Zeilen im Terminal aus. `scope` bezeichnet den Messbereich,
`wall_seconds` die monotone Dauer, `cpu_user_seconds` und
`cpu_system_seconds` die erfassten CPU-Anteile. Die Aufrufdauer umfasst
die darin ausgeführten Replays, Fallversuche und die Abschlussprüfung
beziehungsweise Publikation. Diese verschachtelten Zeiten sind bei
derselben Gesamtsumme nur einmal zu berücksichtigen.

Die lesende Abschlussprüfung verbindet die ursprünglichen Fallverzeichnisse
mit den neuen Versuchen, Abschnittsbelegen und veröffentlichten Ausgaben.
Zur späteren Prüfung sind der ursprüngliche Lauf, beide gebundenen
Programmstände und das Fortsetzungsziel aufzubewahren. Die Wiederholung
eines Falls reproduziert seine Eingaben und das feste Suchprofil.
Zeitbegrenzte Suchpfade und gemessene Rechnerzeiten können zwischen
Ausführungen variieren.
