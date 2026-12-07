# Änderungsverlauf

Alle veröffentlichten Änderungen dieses Projekts werden hier zusammengefasst.

## 0.4.5 – in Vorbereitung

- Abfall-Termine und Kalender bei ausgefallenem ICS-Dienst als nicht verfügbar
  markieren; Diagnose-Entitäten bleiben für die Fehlersuche sichtbar
- optionale Stadtdaten bei Quellfehlern als nicht verfügbar anzeigen und
  Ausfall/Wiederherstellung jeweils nur einmal protokollieren
- Einrichtung automatisch erneut versuchen, wenn sämtliche eingerichteten
  Datenquellen beim Start ausfallen
- alle gespeicherten Abfuhrbereiche in herunterladbaren Diagnosen verbergen
- Dokumentation zu Ausfällen, Einrichtung und Entfernung anhand der
  Home-Assistant-Qualitätsskala ergänzt

## 0.4.4 – 2026-11-18

- die bisherigen Mülltonnenbilder durch vier vom Projektinhaber bereitgestellte
  PNGs ersetzt; Zuordnung Schwarz = Restmüll und Singletonne, Grün = Bio,
  Gelb = Kunststoff, Blau = Papier
- neue Bilddateinamen verhindern die Anzeige alter Browser-Cache-Versionen

## 0.4.3 – 2026-11-18

- Bildsymbole für Baustellen, Spielplätze und Wetterstationen auf der Karte
  ergänzt; Wetterstationen als eigene Kartenpunkte verfügbar gemacht
- Abfall-Terminsensoren mit schwarzen, gelben, blauen und grünen
  Mülltonnenbildern nach Abfallart versehen
- Bilddateien lokal über die Integration bereitgestellt

## 0.4.2 – 2026-11-17

- Ja/Nein-Zustand des Abfallkalenders von der Geräteseite entfernt; bestehende
  Kalenderentitäten bleiben für Kalender-Karten und Automationen verfügbar
- alle Bushaltestellen, Spielplätze und aktiven Baustellen im Stadtgebiet als
  Kartenpunkte hinzugefügt, unabhängig von der Heimposition
- vollständige Ortslisten in den Übersichts-Sensoren und Anzahl der
  Bushaltestellen ergänzt
- öffentliche Ortsdaten anhand der Stadtgrenze Forchheims gefiltert

- automatische oder manuelle Straßenauswahl im Einrichtungs- und Optionsdialog
  unter Geräte & Dienste ausdrücklich auswählbar gemacht
- bei manueller Auswahl keine Abfrage der Heimkoordinaten bei Photon
- Auswahl von „Forchheim - Im Grund“ anhand des öffentlichen ICS-Kalenders
  geprüft und dokumentiert
- unabhängigen Abfallkalender-Abgleich ergänzt; Ausfälle der Messdatenabfrage
  unterbrechen bereits geladene Abfalltermine nicht
- überlappende ganztägige Termine bei Kalenderabfragen korrigiert
- Abrufstatus und Zeitpunkt des letzten erfolgreichen Abrufs als Diagnose-Sensoren
  ergänzt
- Vorlage für Erinnerungen vor der Abholung hinzugefügt
- mehrere Straßen oder Ortschaften mit eigenem Kalender und Terminsensoren
  auswählbar gemacht; bestehende Entitäts-IDs bleiben erhalten

## 0.4.1 – 2026-10-27

- eindeutige Straßentreffer bei der Abfallkalender-Einrichtung automatisch
  zugeordnet und den zugehörigen ICS-Kalender vorher geprüft
- bei unklarer Straße weiterhin eine manuelle Auswahl angeboten
- Aktivierung in bestehenden Installationen und Kalenderanzeige dokumentiert
- Datumssensor für die Singletonne ergänzt und die Gelbe Tonne als
  Kunststoffsammlung bezeichnet; bestehende Entitäts-ID bleibt erhalten

## 0.4.0 – 2026-10-27

- Messstationen im Einrichtungsdialog und später in den Optionen auswählbar;
  alle Sensoren einer Station bleiben zusammen
- bestehende Installationen behalten ihre Stationsauswahl und Entitäts-IDs
- dynamische Dashboard-Karte für die Anzeige ausgewählter Stationen dokumentiert
- optionalen Abfallkalender mit Straßenvorschlag, manueller Auswahl,
  Kalender-Entität und vier Termin-Sensoren ergänzt
- gewählten Abfuhrbereich in den Integrationsoptionen änderbar gemacht

## 0.3.0 – 2026-10-01

- E-Ladestationen vollständig aus Datenabruf und Entitäten entfernt
- automatische Migration für alte Ladestations-Entitäten und -Geräte ergänzt
- Zustandsklassen aller verbleibenden numerischen Sensoren vereinheitlicht,
  damit Recorder-Verläufe und Langzeitstatistiken genutzt werden können
- Migration und Sensorverhalten mit zusätzlichen Tests abgesichert

## 0.2.0 – 2026-09-30

- alle öffentlichen Wetter-, Temperatur- und Feuchtestationen eingebunden
- Fahrbahnsensor der Lila Brücke ergänzt
- Verkehrsprofile, Baustellen, Parkmöglichkeiten, Fahrradständer und
  Spielplätze ergänzt
- Entfernungssensoren für Bus, Bahn, Baustellen und Spielplätze ergänzt
- Datenabrufe gebündelt und große Datensätze zwischengespeichert

## 0.1.1 – 2026-09-30

- HACS-Branding ergänzt
- Abhängigkeiten der GitHub-Actions-Prüfungen korrigiert

## 0.1.0 – 2026-09-30

- erste Veröffentlichung mit Forchheimer Wetterstationsdaten
