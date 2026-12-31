# Anno 1404, Venedig und History Edition

[![Tests](https://github.com/Morima79/AnnoOrganizer/actions/workflows/tests.yml/badge.svg?branch=main&event=push)](https://github.com/Morima79/AnnoOrganizer/actions/workflows/tests.yml)
[![Aktuelle Version](https://img.shields.io/github/v/release/Morima79/AnnoOrganizer?sort=semver&label=Release)](https://github.com/Morima79/AnnoOrganizer/releases/latest)
[![Demo-Galerien](https://img.shields.io/badge/Demo-Galleries-2ea44f)](https://morima79.github.io/AnnoOrganizer/)

[English](README.md) · [Deutsch](README.de.md)

Dieser Spielordner gehört zu AnnoOrganizer. Die Windows-EXE verwenden oder das vollständige Quellrepository zusammenhalten: Der Spielstarter benötigt die gemeinsame Python-Laufzeit unter `../shared/`. Quelldateien werden ausschliesslich gelesen. Die technische Benennung ist Englisch; Menüs und Protokollmeldungen bleiben Deutsch. Die HTML-Galerien bieten einen DE/EN-Schalter.

Die Quellfassung benötigt das vollständige Repository. Alle `Launch.cmd`-Starter verwenden die zentrale `.venv/` und `requirements.txt` im Hauptordner.

Optional vorhandene Spieldaten liefern bei normalen Kartenexporten die originalen Inselgrafiken. Ohne Spiel und immer in der mitgelieferten Demo bleibt die Darstellung aus dem gespeicherten Höhenraster erhalten. Feste Vorschauen können vorbereitete Kampagnengebäude enthalten; sie zeigen nicht die aktuelle Bebauung. Siehe [Kartendarstellung](../docs/gallery-templates.de.md).

## Vorschau

Unlesbare Saves werden mit einem Hinweis im Exportprotokoll übersprungen und bei der nächsten Aktualisierung erneut geprüft. Das gilt auch für noch nicht fertig geschriebene Autosaves. Original-Saves bleiben unverändert. Ohne lesbare Saves bleibt die bisherige Galerie erhalten. Zeichen- und Ausgabefehler führen weiterhin zum Abbruch.

Einheitlicher Galerie-Kopfbereich und drei Kartenvarianten aus Anno 1404, Venedig und der History Edition.

[<img src="docs/images/map-gallery.jpg" alt="Kartengalerie mit Bevölkerung und Wohnhäusern" width="360">](docs/images/map-gallery.jpg)

[Kompakte Kartengalerie als HTML-Demo öffnen](https://morima79.github.io/AnnoOrganizer/anno1404/maps/)

Demo-Excel: [Arbeitsmappe](https://morima79.github.io/AnnoOrganizer/downloads/anno1404-map-demo.xlsx) · [ZIP mit Kartenbildern](https://morima79.github.io/AnnoOrganizer/downloads/anno1404-map-demo.zip). Die Arbeitsmappen sind auf Deutsch. Für funktionierende Bildlinks das ZIP vollständig entpacken. Kennzahlen und Geld erscheinen als Ganzzahlen mit Tausendertrennzeichen, Seeds ohne Trennzeichen.

Kartenbilder öffnen in allen drei Spielen einen Dialog mit Originalgrösse/Einpassen, PNG-Download und DE/EN-Schalter. Browser-Zurück schliesst das Bild und erhält die Galeriefilter; Vorwärts öffnet es wieder. Eigene und fremde Inseln lassen sich unabhängig in Spielerfarben markieren. Anno 1404 kennzeichnet zudem gespeicherte Händler und Korsaren mit Nummern und ihren tatsächlichen Namen in der Legende. Neutrale Orte wie Raubritterburg und Bergkloster erhalten türkisgrüne Markierungen der neutralen Kräfte mit Gebäude- und Bewohnernamen; Weganschlüsse und aktuelle Angebote werden nicht ausgewertet.

Kartenbilder zeigen im Kopf Region bzw. Spiel, Seed und Quelldateiname. Karten-, Stempel- und Vorschaubilder behalten feste Dateinamen; unveränderte Dateien werden beim Aktualisieren nicht neu geschrieben. Das reduziert Löschungen und Synchronisierungen in OneDrive-Ausgabeordnern.

Unter der Kartenübersicht verbindet der aufklappbare Bereich **Inseln & Ressourcen** die interaktive Karte mit Inselnamen, Spielern, Fruchtbarkeiten und Rohstoffen. Die Inselboxen sind zunächst eingeklappt; **Nur meine Inseln** filtert Karte und Liste gemeinsam. Beim Vergrössern bleiben Inselnummern und Ressourcen-Mausover erhalten.

## Inselgrafiken

Normale Exporte verwenden automatisch die originalen Inselgrafiken, wenn die Installation gefunden wird. Bei Bedarf unter **Eingaben → Spielinstallation** die Spiel-EXE auswählen und die Einstellung speichern. Ohne Spiel oder bei einer fehlenden Grafik bleibt das gespeicherte Höhenraster verfügbar. Die **mitgelieferte Demo verwendet immer das Höhenraster**, auch bei installiertem Spiel.

Beide Bilder zeigen denselben mitgelieferten Spielstand Demo-03 (Seed 75658). Inselpositionen, Kartenausschnitt und Markierungen sind identisch. Ein Klick öffnet die volle Auflösung.

| Mit installierten Spielgrafiken | Ohne Spielgrafiken / mitgelieferte Demo |
|---|---|
| [<img src="../site/guide/images/user-guide-1404-map-game-graphics.jpg" alt="Anno-1404-Karte mit Seed 75658 und originalen Inselgrafiken" width="360">](../site/guide/images/user-guide-1404-map-game-graphics.jpg) | [<img src="../site/guide/images/user-guide-1404-map-heightmap.jpg" alt="Dieselbe Anno-1404-Karte aus dem gespeicherten Höhenraster" width="360">](../site/guide/images/user-guide-1404-map-heightmap.jpg) |

Spielgrafiken sind feste Vorschauen. Sie können vorbereitete Kampagnengebäude enthalten und zeigen nicht die aktuelle Bebauung. Die Save-Auswertung liest weiterhin ausschliesslich.

## Schnellstart

Falls nötig Python 3.11 oder neuer installieren. Danach **Launch.cmd** doppelklicken und **Demo** wählen oder Enter drücken. Die Python-Umgebung und benötigten Pakete werden beim ersten Start automatisch eingerichtet; dafür wird eine Internetverbindung benötigt. Fehlende Einstellungen legt der Starter selbst an.

Dieser Ordner enthält **4 Spielstände und 0 Stempel**. Die Demo verwendet diese Dateien, ohne persönliche Einstellungen zu verändern. Für 117 und 1800 wird die Installation nach Möglichkeit automatisch erkannt; andernfalls wird nur der Spielpfad abgefragt. Für 1404 ist keine Spielinstallation nötig. Save-/Stempelpfade müssen nicht bearbeitet und keine Dateien ins Spiel importiert werden. Die Ergebnisse öffnen sich im Browser und liegen in einem getrennten Demo-Bereich im lokalen AppData.

[Mitgelieferte Beispiele](demo/README.de.md). Nach der Einrichtung geht auch:

```powershell
.\.venv\Scripts\python.exe launch.py --action demo
```

## Starten

Karten-/Spielstandgalerie mit Excel-Ausgabe:

```powershell
.\.venv\Scripts\python.exe launch.py --action analyze
```

Eine Stempelgalerie ist für Anno 1404 noch nicht implementiert.

`--non-interactive` verlangt `--action` und eine vorhandene Konfiguration; Abfragen und automatische Einstellungsanlage entfallen. Mit `--no-open` bleibt auch der Browser geschlossen.

`--check` prüft Pfade ohne neue Ausgaben. `--no-open` unterdrückt den Browserstart. `--config PFAD` wählt eine andere Einstellungsdatei. `--rescan` ignoriert den Metadaten-Zwischenspeicher der Spielstandauswertung. Die bestehende Excel-Arbeitsmappe vor dem Aktualisieren schliessen.

Neue Ausgaben liegen standardmässig in `local-data/` neben dem Starter; übernommene Ausgabeordner bleiben erhalten. Die Galeriepfade sind `reports/map-gallery.html` und bei unterstützten Spielen `stamps/stamp-gallery.html`. Ohne expliziten Logpfad liegen Protokolle im lokalen AppData. Stempelnamen, eigene Layouts und Quelldateien werden nicht umbenannt oder verändert.

- [Einstellungen](../docs/settings.de.md)
- [Formate und Grenzen](../docs/formats-and-limitations.de.md)
- [Morima79 Softwarelizenz 1.0](../LICENSE.de.md) ([English](../LICENSE))

Inoffizielles Projekt ohne Verbindung zu Ubisoft. Spiel-Logos sind zur Kennzeichnung enthalten und nicht Teil der Softwarelizenz des Werkzeugcodes; Spieldatenarchive werden nicht mitgeliefert; Python-Abhängigkeiten stehen in `../requirements.txt`.

Galerien lassen sich oben rechts mit **DE / EN** umschalten, auch in der Grossansicht. Suche, Filter und offene Ansichten bleiben erhalten. Die Sprachwahl wird nach Möglichkeit im Browser gespeichert. Beide Sprachen sind in der HTML-Datei enthalten und funktionieren offline. Eigene Namen, Dateipfade, Beschriftungen in PNGs und Excel-Auswertungen behalten ihre bisherige Sprache.

## Aktuelle Spielstand-Kennzahlen

Die Kartengalerie zeigt pro Partie den neuesten Save mit Bevölkerung, Vermögen, Bilanz, Wohnhäusern und Schiffen. Jede Kennzahlengruppe bleibt zunächst geschlossen; Stufen, Baupläne und weitere Details erscheinen erst beim Anklicken. Frühere Save- und Spielzeitangaben stehen unter **Save-Details**. Nicht zuverlässig auslesbare Werte werden als **nicht verfügbar** angezeigt. Excel erhält das zusätzliche Blatt **Aktuelle Spielstände**. [Datenquellen und Grenzen](../docs/save-statistics.de.md).

## Nutzung und Weiterveröffentlichung

Die Verwendung dieser Skripte erfolgt auf eigene Gefahr. Sie werden ohne Gewähr bereitgestellt. Es gilt der Gewährleistungs- und Haftungsausschluss in der [Lizenz](../LICENSE).

Eigene Galerien und Berichte darfst du gemäss der AnnoOrganizer-Ergänzung veröffentlichen. Für die Weitergabe der Software selbst, auch in geänderter Form, brauchst du grundsätzlich eine vorherige Genehmigung. Erhalte die Urheberhinweise auf **Morima79**, den Link zum [Original-Repository](https://github.com/Morima79/AnnoOrganizer) und die geltenden Lizenzhinweise. Prüfe Rechte an eingebetteten Spielinhalten gesondert.

## Online-Demos

[Map gallery / Kartengalerie](https://morima79.github.io/AnnoOrganizer/anno1404/maps/) · [All demos / Alle Demos](https://morima79.github.io/AnnoOrganizer/)

Die Online-Galerien zeigen die mitgelieferten Beispiele ohne Installation. Automatische Releases und GitHub Pages sind in der [Veröffentlichungsanleitung](../docs/publishing.de.md) beschrieben.

Save-Anzahl und Spielzeitangaben stehen pro Partie in deren Save-Details. Kartenvarianten zeigen nur die Gesamtsummen; Spielzeitvergleiche bleiben innerhalb derselben Partie.

Karten- und Spieleinstellungen verwenden geprüfte DE/EN-Spieltexte und kontextbezogene Wertzuordnungen. Unbekannte Werte bleiben erkennbar. [Originalbezeichnungen und Grenzen](../docs/game-settings.de.md).
