# ANNO - Organizer

[![Tests](https://github.com/Morima79/AnnoOrganizer/actions/workflows/tests.yml/badge.svg?branch=main&event=push)](https://github.com/Morima79/AnnoOrganizer/actions/workflows/tests.yml)
[![Aktuelle Version](https://img.shields.io/github/v/release/Morima79/AnnoOrganizer?sort=semver&label=Release)](https://github.com/Morima79/AnnoOrganizer/releases/latest)
[![Demo-Galerien](https://img.shields.io/badge/Demo-Galleries-2ea44f)](https://morima79.github.io/AnnoOrganizer/)

[English](README.md) · [Deutsch](README.de.md) · [Changelog](CHANGELOG.md)

**Neu dabei? [Bebilderte Einsteigeranleitung für die Windows-App](https://morima79.github.io/AnnoOrganizer/guide/?lang=de)** – am Beispiel von Anno 117, ohne Kommandozeilenbefehle.

Lokale Windows-Werkzeuge für **Anno 117: Pax Romana**, **Anno 1800** und **Anno 1404** einschliesslich Venedig und History Edition. Sie erstellen HTML-Galerien, Bauplan-PNGs, rekonstruierte Karten und Excel-Auswertungen aus deinen lokalen Dateien. Ein laufendes Spiel oder Codex wird nicht benötigt.

| Funktion | Anno 117 | Anno 1800 | Anno 1404 |
|---|---|---|---|
| Spielstände nach Seed und Kartenvariante auswerten | Ja | Ja | Ja |
| Kartengalerie und Excel-Ausgabe | Ja | Ja | Ja |
| Stempelgalerie mit Bauplan-PNGs | Ja | Ja | Noch nicht implementiert |
| Zusätzliche Stempelfilter | Ceres-Feldgrössen, kosmetische DLCs | DLCs, Traktoren, Silos, Strom, Rathaus, Handelskammer | — |
| Saves verschieben, Profile und Spielernamen ändern (Save Manager) | Ja | Ja | — |

**Analyse- und Galeriewerkzeuge lesen Quelldateien ausschliesslich.** Konsolenausgaben liegen standardmässig in `<spiel>/local-data/`; neue Desktop-Konfigurationen verwenden `Dokumente/AnnoOrganizer/Anno <Nummer>/`. Der Ausgabeordner ist konfigurierbar. Die Windows-EXE ist der Haupteinstieg. Quellinstallationen verwenden das vollständige Repository einschliesslich der gemeinsamen Python-Laufzeit unter `shared/`; der Hauptstarter bietet ein gemeinsames Auswahlmenü. Der separate experimentelle [ANNO - Save Manager](docs/save-manager.de.md) bearbeitet ausgewählte Saves nur bei ausdrücklich bestätigter Aktion.

## Online-Demos und Releases

[Alle fünf Galerien im Browser ausprobieren](https://morima79.github.io/AnnoOrganizer/) · [Windows-Paket herunterladen (ZIP)](https://github.com/Morima79/AnnoOrganizer/releases/download/v0.1.36/AnnoOrganizer-v0.1.36-windows-x64.zip) · [Alle Versionen und Quellcode](https://github.com/Morima79/AnnoOrganizer/releases/latest)

| Spiel | Kartengalerie | Stempelgalerie |
|---|---|---|
| Anno 117 | [Demo](https://morima79.github.io/AnnoOrganizer/anno117/maps/) | [Demo](https://morima79.github.io/AnnoOrganizer/anno117/stamps/) |
| Anno 1800 | [Demo](https://morima79.github.io/AnnoOrganizer/anno1800/maps/) | [Demo](https://morima79.github.io/AnnoOrganizer/anno1800/stamps/) |
| Anno 1404 | [Demo](https://morima79.github.io/AnnoOrganizer/anno1404/maps/) | — |

Die Online-Demos benötigen keine Installation. Sie sind geprüfte Momentaufnahmen der mitgelieferten Beispiele mit interaktiven Filtern und Bildvorschauen. Die Veröffentlichung erfolgt über GitHub Pages; persönliche Einstellungen und lokale Ausgaben werden nicht hochgeladen.

Demo-Startseite und Galerien verwenden denselben **DE/EN-Schalter**. Die gespeicherte Sprachwahl wird beim Wechsel zwischen diesen Seiten übernommen, sofern Browserspeicher verfügbar ist.

Demo-Excel herunterladen (deutsche Arbeitsmappen): [Anno 117](site/downloads/anno117-map-demo.xlsx) / [ZIP](site/downloads/anno117-map-demo.zip) · [Anno 1800](site/downloads/anno1800-map-demo.xlsx) / [ZIP](site/downloads/anno1800-map-demo.zip) · [Anno 1404](site/downloads/anno1404-map-demo.xlsx) / [ZIP](site/downloads/anno1404-map-demo.zip). Das ZIP enthält die Kartenbilder; für funktionierende Bildlinks vollständig entpacken. Kennzahlen und Geld erscheinen als Ganzzahlen mit Tausendertrennzeichen, Seeds ohne Trennzeichen. Datum und Spielzeit behalten ihre bisherigen Formate.

Kartenbilder öffnen in allen drei Spielen einen Dialog mit Originalgrösse/Einpassen, PNG-Download und DE/EN-Schalter. Browser-Zurück schliesst das Bild und erhält die Galeriefilter; Vorwärts öffnet es wieder. Eigene und fremde Inseln lassen sich unabhängig in Spielerfarben markieren. Anno 1404 kennzeichnet zudem gespeicherte Händler und Korsaren mit Nummern und ihren tatsächlichen Namen in der Legende.

Kartenbilder zeigen im Kopf Region bzw. Spiel, Seed und Quelldateiname. Karten-, Stempel- und Vorschaubilder behalten feste Dateinamen; unveränderte Dateien werden beim Aktualisieren nicht neu geschrieben. Das reduziert Löschungen und Synchronisierungen in OneDrive-Ausgabeordnern.

Unter der Kartenübersicht verbindet der aufklappbare Bereich **Inseln & Ressourcen** die interaktive Karte mit Inselnamen, Spielern, Fruchtbarkeiten und Rohstoffen. Die Inselboxen sind zunächst eingeklappt; **Nur meine Inseln** filtert Karte und Liste gemeinsam. Beim Vergrössern bleiben Inselnummern und Ressourcen-Mausover erhalten.

Anno 1404 verwendet bei vorhandener Spielinstallation die originalen Inselgrafiken. Die Installation ist optional: Ohne Spiel und immer in der mitgelieferten Demo entstehen Karten aus dem gespeicherten Höhenraster. [Beide Kartendarstellungen vergleichen](anno1404/README.de.md#inselgrafiken).

## Galerie-Vorschau

Die Vorschauen zeigen alle fünf mitgelieferten Demo-Galerien auf Deutsch; ein Klick öffnet das Bild in voller Auflösung. Die englische README verwendet die entsprechenden englischen Aufnahmen. Die Kartendemos enthalten Einwohner- und Wohnhauszahlen in kompakten aufklappbaren Gruppen. Alle Galerien verwenden Spiel-Logos und passende Farben; Anno 1404 eine helle Pergamentoptik.

| Galerie | Anno 117 | Anno 1800 | Anno 1404 |
|---|---|---|---|
| Stempel | [<img src="anno117/docs/images/stamp-gallery.jpg" alt="Anno-117-Demo mit Stadtbauplänen, Ceres-Filtern und Lavendel-Ausbaureserve" width="360">](anno117/docs/images/stamp-gallery.jpg) | [<img src="anno1800/docs/images/stamp-gallery.jpg" alt="Anno-1800-Demo mit Filtern für Traktoren, Silos, Strom, Rathaus und Handelskammer" width="360">](anno1800/docs/images/stamp-gallery.jpg) | Nicht implementiert |
| Karten | [<img src="anno117/docs/images/map-gallery.jpg" alt="Anno 117 Demo-Kartengalerie mit Bevölkerung und Wohnhäusern" width="360">](anno117/docs/images/map-gallery.jpg) | [<img src="anno1800/docs/images/map-gallery.jpg" alt="Anno 1800 Demo-Kartengalerie mit Bevölkerung und Wohnhäusern" width="360">](anno1800/docs/images/map-gallery.jpg) | [<img src="anno1404/docs/images/map-gallery.jpg" alt="Anno 1404 Demo-Kartengalerie mit Bevölkerung und Wohnhäusern" width="360">](anno1404/docs/images/map-gallery.jpg) |

## Schnellstart: Windows-App

1. Das [Windows-x64-Paket (ZIP)](https://github.com/Morima79/AnnoOrganizer/releases/download/v0.1.36/AnnoOrganizer-v0.1.36-windows-x64.zip) für **Windows 10/11 (64 Bit)** herunterladen.
2. Das **gesamte ZIP entpacken** und **AnnoOrganizer.exe** öffnen. `_internal/` muss neben der EXE bleiben. Python und ein Installer werden nicht benötigt.
3. Spiel wählen und die erkannte Installation sowie die Standardordner für Spielstände/Stempel prüfen. Beim ersten Start ist **Karten und Excel** ausgewählt; **Erstellen** wertet die eigenen Spielstände aus. Für Stempel bei 117/1800 stattdessen **Stempelgalerie** wählen. Eine bereits geöffnete Auswertung vor dem Aktualisieren in Excel schliessen.
4. Das Ergebnis über **Galerien öffnen** aufrufen oder **Galerien nach dem Erstellen öffnen** aktivieren. Der Pfeil daneben öffnet gezielt eine Galerie. Die Checkbox-Auswahl bleibt gespeichert.

Neue Einstellungen entstehen automatisch unter `%LOCALAPPDATA%/AnnoOrganizer/<spiel>/settings.json`. Die Ausgaben liegen im tatsächlichen Windows-Dokumentenordner unter `AnnoOrganizer/Anno <Nummer>/`, auch bei umgeleiteten Dokumenten. Bestehende Einstellungen und Ausgabeziele bleiben erhalten. Bei deutscher Windows-Anzeigesprache startet die Oberfläche auf Deutsch, sonst auf Englisch. Die manuelle **DE/EN**-Auswahl wird gespeichert.

**Alle Galerien aktualisieren** verarbeitet die nutzbaren Spiele mit einem Klick. Dafür müssen nicht alle drei Spiele vorhanden sein: Fehlende Spiele oder Eingabeordner werden übersprungen und in der Abschlussmeldung genannt. Ungültige Einstellungen oder fehlgeschlagene Exporte bleiben Fehler. Das Paket ist nicht signiert; Windows kann einen Sicherheitshinweis anzeigen. Versionsdetails und SHA-256-Prüfsummen stehen auf der [Versionsseite](https://github.com/Morima79/AnnoOrganizer/releases/tag/v0.1.36).

### Mitgelieferte Demo ausprobieren

**Mitgelieferte Demo** ausdrücklich wählen und **Erstellen** drücken. Beim Start nennt ein Hinweis die Demo und ihr getrenntes Ausgabeziel. Die Demo liest nur die mitgelieferten Beispiele und aktualisiert keine persönlichen Galerien. Anno 117 und 1800 benötigen auch für Demos die installierten Spielressourcen; die Anno-1404-Demo benötigt keine Spielinstallation.

| Mitgelieferte Beispiele | Spielstände | Stempel |
|---|---:|---:|
| Anno 117 | 3 unterschiedliche Seeds | 5 Layouts, darunter angepasste Städte und Lavendelvarianten |
| Anno 1800 | 3 unterschiedliche Seeds | 5 Layouts aus allen vier Regionen |
| Anno 1404 | 4 Saves: Grundspiel, Venedig, History Edition | Nicht implementiert |

Die Beispiele umfassen zusammen rund **38,5 MB** und wurden aus den Dateien des Projektinhabers kopiert. Ein Demo-Lauf liest nur diese Beispiele und schreibt in einen getrennten Demo-Bereich im lokalen AppData; persönliche Spielordner werden nicht ausgewertet. Details: [117](anno117/demo/README.de.md), [1800](anno1800/demo/README.de.md), [1404](anno1404/demo/README.de.md).

## Desktop-Oberfläche

Die Windows-App bietet Spielauswahl, bearbeitbare Pfade, Auswahl/Import vorhandener Einstellungen, gespeicherte Aktionswahl, Fortschritt, Abbruch und Protokolle. **Erstellen** verwendet die angezeigten Werte, ohne die persönliche Einstellungsdatei zu speichern; bearbeitete Pfade bleiben mit **Speichern** erhalten. Einstellungen liegen ausserhalb des entpackten Programmordners und bleiben beim Austausch des Programmordners bestehen. [Bebilderte Einsteigeranleitung](https://morima79.github.io/AnnoOrganizer/guide/?lang=de).

## ANNO - Save Manager

Das eigenständige [Windows-Paket herunterladen (ZIP)](https://github.com/Morima79/AnnoOrganizer/releases/download/v0.1.36/AnnoSaveManager-v0.1.36-windows-x64.zip) und vollständig entpacken, dann **AnnoSaveManager.exe** starten. Python wird nicht benötigt; die DE/EN-Sprachwahl wird gespeichert.

Für **Anno 117 und Anno 1800**: einzelne Saves kopieren oder verschieben, ganze Profilordner umbenennen und Prätor-/Spielernamen in einzelnen oder allen Saves eines Ordners ändern. Vor Änderungen entstehen geprüfte ZIP-Sicherungen; bei laufendem Spiel wird die Bearbeitung gesperrt. [Bebilderte Einsteigeranleitung](https://morima79.github.io/AnnoOrganizer/save-manager-guide/?lang=de) · [Technische Dokumentation und geprüfte Save-Felder](docs/save-manager.de.md).

## Start aus dem Quellcode

Für das Quellcode-ZIP oder einen Checkout **Python 3.11 oder neuer** einschliesslich Tkinter installieren. **Launch.cmd** öffnet das Konsolenmenü, `Launch.cmd --gui` die Desktop-Oberfläche. Der Starter richtet beim ersten Start eine lokale Python-Umgebung und die Abhängigkeiten ein; dafür wird eine Internetverbindung benötigt. Die Konsolenstarter behalten ihre mitgelieferten Demo-Voreinstellungen und `<spiel>/local-data/` als Ausgabeziel. Den vollständigen Quellordner zusammenhalten; die Spielstarter verwenden `shared/` im Hauptordner.

## Kommandozeile

```powershell
.\.venv\Scripts\python.exe launch.py --game anno117 --action demo
.\.venv\Scripts\python.exe launch.py --game anno1800 --action demo
.\.venv\Scripts\python.exe launch.py --game anno1404 --action demo
```

`--action analyze` erstellt die Karten-/Excel-Auswertung der konfigurierten Eingaben. `--action stamps` erzeugt die Stempelgalerie für 117 und 1800. Vor einer Aktualisierung die bisherige Arbeitsmappe in Excel schliessen. Für eigene Dateien später `account`, `stamps` beziehungsweise `save_folders` in der jeweiligen `settings.json` anpassen. Für den Demo-Einstieg sind diese Änderungen nicht nötig.

Die Installation kann alternativ manuell erfolgen:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Optionen und Einstellungen

Die folgenden Optionen gelten für die Quellcode-Starter.

- `--check`: Pfade und Python-Pakete prüfen, ohne Ausgaben anzulegen.
- `--non-interactive`: mit explizitem `--game` und `--action` ohne Abfragen oder automatische Einstellungsanlage starten; vorhandene Konfiguration verwenden. Mit `--no-open` auch den Browserstart unterdrücken.
- `--no-open`: aktualisieren, ohne den Browser zu öffnen.
- `--rescan`: bei `--action analyze` den Metadaten-Zwischenspeicher ignorieren.
- `--config PFAD`: eine andere lokale Einstellungsdatei verwenden.
- `--init-settings`: fehlende Einstellungen anlegen; vorhandene erhalten.
- `--help`: alle Kommandozeilenoptionen anzeigen.

Beim regulären Konsolenstart werden fehlende Einstellungen automatisch angelegt. Jeder Spielordner besitzt eine eigene `settings.json` mit englischen Schlüsseln und Schemaversion 1. `settings.example.json` dient als Vorlage. `${DOCUMENTS}` berücksichtigt den tatsächlichen Windows-Dokumentenordner samt OneDrive-Umleitung; `${HOME}` verweist auf den Benutzerordner. Relative Pfade beziehen sich auf den Ordner der Konfigurationsdatei.

Die technische Benennung und der Code sind Englisch. **Alle fünf Galerien bieten einen DE/EN-Schalter**, auch beim direkten Offline-Öffnen. Die Auswahl wird nach Möglichkeit im Browser gespeichert. Startermenüs und Protokollmeldungen bleiben Deutsch. Ausführliche Anleitungen: [Einstellungen](docs/settings.de.md), [Formate und Grenzen](docs/formats-and-limitations.de.md). Einzelne Werkzeuge: [Anno 117](anno117/README.de.md), [Anno 1800](anno1800/README.de.md), [Anno 1404](anno1404/README.de.md).

## Struktur und Ausgaben

```text
launch.py                 Gemeinsames Auswahlmenü
anno117/                  Eigenständig nutzbare Anno-117-Werkzeuge
anno1800/                 Eigenständig nutzbare Anno-1800-Werkzeuge
anno1404/                 Eigenständig nutzbare Anno-1404-Werkzeuge
  Launch.cmd              Windows-Starter dieses Spiels
  launch.py               Einstiegspunkt dieses Spiels
  settings.example.json   Öffentliche Beispielkonfiguration
  settings.json           Persönliche Einstellungen, von Git ausgeschlossen
  tools/                  Leser, Exporte und HTML-Vorlagen
  demo/                   Beispiel-Saves, Stempel und Dateimanifeste
  local-data/             Erzeugte Ausgaben, von Git ausgeschlossen
tests/                    Automatisierte Regressionstests
desktop/                  Gemeinsame Oberfläche und Einstellungsverwaltung
packaging/                Anleitungen für das Windows-Paket
docs/                     Ausführliche Dokumentation auf Deutsch/Englisch
```

Die Galerien liegen unter `stamps/stamp-gallery.html` und `reports/map-gallery.html` im eingestellten Ausgabeordner. Ohne expliziten Logpfad liegen Protokolle im lokalen AppData. Stempelnamen und Spielordner behalten ihre vorhandenen Bezeichnungen. Alte Ausgaben mit deutschen Dateinamen bleiben erhalten; neue Ausgaben verwenden die englischen Pfade.

## Entwicklung und Veröffentlichung

Vorgemerkte Erweiterungen stehen in der [Wunschliste](docs/wishlist.de.md).

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Der GitHub-Actions-Workflow testet unter Windows mit synthetischen Daten. Nur die ausdrücklich ausgewählten Demo-Saves und Demo-Stempel gehören ins Repository. Andere persönliche Einstellungen, Stempel, Spielstände, Galerien ausserhalb der freigegebenen `site/`-Momentaufnahmen, Spieldaten, Caches und Sicherungen bleiben ausgeschlossen. `.gitignore` berücksichtigt neue und bisherige lokale Dateinamen. Beim Quellcode-Start werden Python-Abhängigkeiten über pip installiert; das Windows-Paket enthält seine Laufzeitabhängigkeiten. Die Spiel-Logos sind zur Kennzeichnung enthalten. Spieldatenarchive werden nicht mitgeliefert.

Inoffizielles Projekt ohne Verbindung zu Ubisoft. Die Ausgaben sind Rekonstruktionen und keine Zusage über Bauplatz, Versorgung, Reichweite oder Spielbetrieb. Der Werkzeugcode steht unter der [Morima79 Softwarelizenz 1.0](LICENSE.de.md) ([English](LICENSE)).

## Aktuelle Spielstand-Kennzahlen

Die Kartengalerie zeigt pro Partie den neuesten Save mit Bevölkerung, Vermögen, Bilanz, Wohnhäusern und Schiffen. Jede Kennzahlengruppe bleibt zunächst geschlossen; Stufen, Baupläne und weitere Details erscheinen erst beim Anklicken. Frühere Save- und Spielzeitangaben stehen unter **Save-Details**. Nicht zuverlässig auslesbare Werte werden als **nicht verfügbar** angezeigt. Excel erhält das zusätzliche Blatt **Aktuelle Spielstände**. [Datenquellen und Grenzen](docs/save-statistics.de.md).

## Nutzung und Weiterveröffentlichung

Die Verwendung dieser Skripte erfolgt auf eigene Gefahr. Sie werden ohne Gewähr bereitgestellt. Es gilt der Gewährleistungs- und Haftungsausschluss in der [Lizenz](LICENSE).

Eigene Galerien und Berichte darfst du gemäss der AnnoOrganizer-Ergänzung veröffentlichen. Für die Weitergabe der Software selbst, auch in geänderter Form, brauchst du grundsätzlich eine vorherige Genehmigung. Erhalte die Urheberhinweise auf **Morima79**, den Link zum [Original-Repository](https://github.com/Morima79/AnnoOrganizer) und die geltenden Lizenzhinweise. Prüfe Rechte an eingebetteten Spielinhalten gesondert.

## Galerie-Vorlagen

Karten- und Stempelgalerien verwenden jeweils eine gemeinsame Seitenvorlage mit an die Spieloberfläche angelehnten Farben. Die Exporte verwenden die gemeinsame Python-Laufzeit unter `shared/`. Pflege und Synchronisation sind in der [Vorlagen-Anleitung](docs/gallery-templates.de.md) beschrieben.

## Automatische Veröffentlichung

Release-ZIPs und die Demo-Seite werden über GitHub Actions veröffentlicht. Details zur Release-Erstellung, GitHub-Pages-Einrichtung und Demo-Aktualisierung stehen in der [Veröffentlichungsanleitung](docs/publishing.de.md).

Save-Anzahl und Spielzeitangaben stehen pro Partie in deren Save-Details. Kartenvarianten zeigen nur die Gesamtsummen; Spielzeitvergleiche bleiben innerhalb derselben Partie.

Karten- und Spieleinstellungen verwenden geprüfte DE/EN-Spieltexte und kontextbezogene Wertzuordnungen. Unbekannte Werte bleiben erkennbar. [Originalbezeichnungen und Grenzen](docs/game-settings.de.md).
