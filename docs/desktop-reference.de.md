# Desktop-Referenz

[English](desktop-reference.md) · [Deutsch](desktop-reference.de.md) · [Bebilderte Einsteigeranleitung](desktop.de.md) · [README](../README.de.md)

Die Desktop-Oberfläche konfiguriert und startet die vorhandenen Werkzeuge für Anno 117, 1800 und 1404. Sie lässt sich als portables Windows-x64-Paket oder aus dem Quellcode mit Python 3.11 oder neuer einschliesslich Tkinter starten. Die Konsolenstarter bleiben im vollständigen Repository verfügbar; die Spielordner verwenden dessen gemeinsame Module im Hauptordner.

Während eines laufenden Auftrags zeigt die Anwendung einen Sanduhr-Mauszeiger. Nach Abschluss, Abbruch oder Fehler erscheint wieder der normale Zeiger. Während der Generierung zeigt der Status die aktuelle Phase mit erledigter und gesamter Anzahl, etwa **Spielstände verarbeiten · 123 von 353**. Der Balken bezieht sich auf diese Phase, nicht auf den gesamten Sammellauf. Kartendaten, Kartenvarianten, Kennzahlen und Stempel besitzen getrennte Zähler; Vorbereitung und Berichtsausgabe bleiben ohne sinnvolle Gesamtzahl unbestimmt. Anno 1404 liest die Metadaten aller Saves, rendert aber nur den neuesten Stand je angezeigter Kartenvariante. Historische Saves zählen weiterhin für Filter, Partieverlauf und Kennzahlen. Passende Metadaten aus Cache-Version 5 bleiben nutzbar; Version 6 erlaubt zusätzlich historische Einträge ohne PNG. Fehlende angezeigte Kartenbilder werden erneut erzeugt.

Die Galerieausgaben enthalten ausschliesslich HTML, Excel und die benötigten Bilder. Interne Scan-, Karten- und Statistikbestände, Sperrdateien sowie `inventory.json` und `footprints.json` liegen unter `%LOCALAPPDATA%/AnnoOrganizer/cache/<spiel>/`, getrennt nach Galerieart und Ausgabeziel. Die tatsächlichen Windows-AppData-Pfade werden über Windows ermittelt. Der Anno-117-Terrain-Cache liegt unter `%LOCALAPPDATA%/AnnoOrganizer/cache/anno117/terrain-cache/`. Bestehende interne Dateien in der Ausgabe werden bei erfolgreicher Aktualisierung übernommen. Automatische Einstellungsbackups liegen unter `%LOCALAPPDATA%/AnnoOrganizer/backups/settings/<konfiguration>/`; pro Konfiguration bleiben höchstens zehn Sicherungen erhalten. Nach erfolgreichem Speichern werden die ältesten überzähligen Sicherungen gelöscht. Für isolierte Tests kann `ANNOORGANIZER_CACHE_DIR` einen absoluten Cache-Ordner ausserhalb von OneDrive vorgeben.

Der **Root-Ausgabeordner (Pflicht)** bestimmt die Standardziele `reports` und `stamps`. Er darf auch einen separaten Eingabeordner wie ein Save-Archiv enthalten, solange sich tatsächliche Schreibziele und Eingaben nicht überschneiden. Interne Arbeitsdaten und Demos liegen im lokalen AppData. Ein leeres Feld **Protokolle** verwendet den nach Spiel und Ausgabeziel getrennten AppData-Logordner; explizite Logpfade bleiben erhalten.

## Portables Windows-Paket

Das Windows-x64-ZIP von den [Releases](https://github.com/Morima79/AnnoOrganizer/releases/latest) herunterladen, vollständig entpacken und **AnnoOrganizer.exe** öffnen. `_internal/` bleibt neben der EXE. Python und Laufzeitpakete sind enthalten; auf dem Zielrechner werden weder Python noch pip oder ein Installer benötigt. Das Paket ist für Windows 10/11 x64 vorgesehen. Es ist nicht signiert; Windows kann eine SmartScreen-Reputationswarnung anzeigen. Herkunft und SHA-256-Prüfsumme prüfen; Signierung ist ein separater Schritt. Es werden keine Sicherheitsmechanismen umgangen oder automatischen Updates installiert.

Die EXE benutzt denselben Worker mit `--worker --game ...` und speichert persönliche Daten ausserhalb ihrer internen Ressourcen. `BUILD.json` enthält Quellcommit, Paketversion und Ressourcen-Prüfsummen; `THIRD-PARTY-NOTICES.txt` und `licenses/` enthalten Lizenznachweise. Das Windows-Paket wird seit v0.1.15 über den [vorhandenen Release-Workflow](publishing.de.md) veröffentlicht. Lokale Builds sind von den veröffentlichten Release-Dateien getrennt.

## Start aus dem Quellcode und Erstausführung

Im Hauptordner starten:

```powershell
.\Launch.cmd --gui
```

Der Starter richtet wie bisher die Python-Umgebung und benötigten Pakete ein. Mit einer bereits vorbereiteten Umgebung geht auch:

```powershell
.\.venv\Scripts\python.exe launch.py --gui
```

Beim ersten Öffnen eines Spiels erstellt die GUI automatisch dessen `settings.json`. Windows liefert den tatsächlichen, gegebenenfalls umgeleiteten Dokumente-Ordner; Steam-/Ubisoft-Registrierungen liefern nach Möglichkeit die 117-/1800-Spielinstallation. Die üblichen Spielstand- und Stempelordner unter Dokumente werden eingetragen. Für 1404 werden vorhandene `Savegames`-Ordner von Grundspiel und Venedig berücksichtigt. Neue Ausgaben liegen unter `Dokumente/AnnoOrganizer/Anno 117/`, `Anno 1800/` bzw. `Anno 1404/`, mit `reports/`, `stamps/` und `logs/` als Unterordnern. Eingabeordner werden nicht angelegt oder geändert.

Links das gewünschte Spiel wählen, die erkannten Pfade prüfen und **Erstellen** drücken. Ohne gespeicherte Auswahl ist **Karten und Excel** aktiv. Fehlende Installationen oder Eingabeordner müssen in den Feldern ergänzt werden; die Meldung nennt den betroffenen Pfad. Bestehende Einstellungen und ausgewählte externe Dateien bleiben unverändert.

**Mitgelieferte Demo** ist als separate Aktion verfügbar und liest ausschliesslich die Beispiele. Beim Start erscheint nur für diese Aktion ein Hinweis mit dem Demo-Ausgabeordner und der Information, dass persönliche Galerien dabei nicht aktualisiert werden. Während des Laufs steht im Status ausdrücklich **Demo wird erstellt**. Normale Exporte und **Alle Galerien aktualisieren** zeigen diesen Hinweis nicht. Anno 117 und 1800 benötigen auch für Demos ihre Spielressourcen. Die Anno-1404-Demo benötigt keine Spielinstallation. Demo-Ausgaben liegen im lokalen AppData, getrennt nach Spiel und Root-Ausgabeordner.

Das absolute Ausgabeziel steht vor dem Start unter den Eingaben. Während der Verarbeitung bleibt das Fenster reaktionsfähig; Eingaben, Spiel-/Sprachwechsel, Tabs und die übrigen Aktionsbuttons sind gesperrt. **Abbrechen** und das lesende Öffnen bereits vorhandener Galerien bleiben verfügbar. Die Galerien öffnen im Standardbrowser. Es werden keine privaten Daten hochgeladen.

**Galerien öffnen** öffnet alle vorhandenen Karten- und Stempelgalerien dieses Spiels aus den aktuell angezeigten Ausgabezielen, standardmässig einschliesslich der getrennten Demo-Ausgaben. Der kleine Pfeil daneben bietet die einzelne Auswahl. Vorhandene Seiten sind auch direkt nach einem Neustart und nach einem fehlgeschlagenen oder abgebrochenen Lauf erreichbar. Die Verfügbarkeit wird regelmässig geprüft; sie sagt nichts über den Erfolg des laufenden Auftrags aus.

Unter **Galerie-Startseite** kannst du **Demo-Galerien und Demo-Berichte anzeigen** ausschalten. Die Einstellung wird sofort für alle Spiele gespeichert und blendet Demo-Ergebnisse bei **Galerien öffnen** und **Excel-Bericht öffnen** aus. Solange **Mitgelieferte Demo** ausgewählt ist, zeigen beide Bedienelemente die Demo-Ergebnisse vorübergehend an. Beim Wechsel zu einer anderen Aktion gilt wieder die gespeicherte Einstellung. Die Demo-Ausgaben bleiben erhalten. Mit **Galerien nach dem Erstellen öffnen** kannst du Demo-Galerien nach einem Demo-Lauf weiterhin automatisch öffnen.

Galeriebutton und Auswahlpfeil bilden ein gemeinsames Bedienelement mit einer dezenten inneren Trennlinie. Links werden alle eingeblendeten Galerien geöffnet, rechts lässt sich eine einzelne wählen. Der Pfeilbereich ist kompakt und der Pfeil darin zentriert. Kann Windows die Galerie nicht im Standardbrowser öffnen, zeigt die GUI den Dateipfad zum direkten Öffnen an.

Die aufgeklappte Galerieauswahl verwendet dieselben dunklen Hintergrundfarben und hellen Texte wie die Oberfläche. Der hervorgehobene Eintrag ist goldgelb.

Die Checkbox **Galerien nach dem Erstellen öffnen** öffnet nach einem erfolgreichen Lauf die neu erstellten Galerien im Standardbrowser, auch bei der Demo. Bei **Alle Galerien aktualisieren** werden die Galerien nach Abschluss des gesamten erfolgreichen Laufs geöffnet. Bei Fehlern, Abbruch oder beim Schliessen der GUI erfolgt kein automatisches Öffnen. Die Option ist zunächst ausgeschaltet und wird in `gui.json` für den nächsten Start gespeichert.

## Einstellungen bearbeiten und übernehmen

**Startseite öffnen** neben **Galerien öffnen** zeigt die persönliche Galerieübersicht im Browser. Über **Galerie-Startseite** in der linken Navigation erreichst du ihre Einstellungen. Dort legt **Speichern und Startseite erstellen** die Datei `annoorganizer-start.html` im gewählten Ordner an. Bei leerem Feld gilt `%LOCALAPPDATA%/AnnoOrganizer/gallery-home/`. Der Ordner wird in `gui.json` gespeichert.

**Startseite miterstellen** steht neben **Galerien nach dem Erstellen öffnen**. Aktiviere die Option, damit der Organizer die Startseite nach einem erfolgreichen Galerieexport erstellt oder aktualisiert. Die Option wird gespeichert und ist standardmässig ausgeschaltet. Beim Export bleibt ein vorhandener Rücklink erhalten, wenn seine Startseite erreichbar ist.

**Startseite nach dem Erstellen öffnen** öffnet die vorhandene oder gerade erstellte Startseite nach einem erfolgreichen Galerieexport. Schalte **Galerien nach dem Erstellen öffnen** aus, wenn der Browser nur die Startseite öffnen soll. Fehlt die Startseite noch, kannst du sie mit **Startseite miterstellen** im gleichen Lauf erstellen lassen. Die Öffnen-Option wird getrennt gespeichert und ist standardmässig ausgeschaltet.

Beim Erstellen einer Demo nutzt der Organizer die separate Datei `annoorganizer-demo-start.html` im gewählten Startseitenordner. Sie verlinkt ausschliesslich vorhandene Demo-Galerien. Ist **Startseite nach dem Erstellen öffnen** aktiv, wird die Demo-Startseite auch ohne **Startseite miterstellen** erstellt und geöffnet.

Unter **Design der Startseite** wählst du **Hell (Anno 117)** oder **Dunkel (Anno 1800)**. Die Übersicht zeigt die Spielelogos und öffnet Galerien in neuen Tabs. Oben in jeder verlinkten Galerie führt **Galerie-Startseite** zurück zur Übersicht.

**Desktop-Verknüpfung erstellen** speichert den Ausgabeordner und das Design, erstellt die Startseite und legt `ANNO - Galerien` auf dem von Windows verwendeten Desktop an. Verwende diese Schaltfläche erneut, wenn du den Ausgabeordner änderst und die Verknüpfung auf das neue Ziel zeigen soll.

Bei **Karten und Excel** oder **Stempelgalerie** aktualisiert **Alle Galerien aktualisieren** mit einem Klick die persönlichen Galerien aller nutzbaren Spiele: bis zu drei Karten- und zwei Stempelgalerien. Sobald **Mitgelieferte Demo** ausgewählt ist, wechselt der Button zu **Alle Demo-Galerien aktualisieren**. Dieser Lauf verwendet die mitgelieferten Beispieldaten und die getrennten Demo-Ausgabeordner. Für Anno 117 und 1800 sind die installierten Spielressourcen erforderlich. Anno 1404 benötigt für die Demo keine Installation. Die Optionen zum automatischen Öffnen gelten auch für die Demo-Startseite.

Bereits geladene, ungespeicherte Eingaben werden übernommen; für noch nicht geöffnete Spiele werden deren gespeicherte Konfigurationen gelesen. Persönliche Einstellungen werden beim Sammellauf nicht überschrieben.

Für einen persönlichen Sammellauf prüft die GUI vor dem ersten Auftrag sämtliche benötigten Eingaben, Spielressourcen und Ausgabeziele. Nicht gefundene Installationen, fehlende 1404-Spielstandordner oder Spiele ohne Eingabeordner werden übersprungen. Fehlt bei 117/1800 nur der Spielstand- oder Stempelordner, kann die andere Galerie trotzdem aktualisiert werden. Am Ende nennt eine Meldung die erfolgreich aktualisierten Galerien und die nicht vorhandenen bzw. nicht eingerichteten Spiele oder einzelnen Galerien mit Grund. Bei keinem nutzbaren Spiel erscheint ein Einrichtungshinweis, ohne einen Worker zu starten. So lässt sich die Funktion auch mit nur einem Spiel verwenden.

Andere Konfigurationsfehler oder überlappende Ziele verhindern den Start und werden mit Spielkennung angezeigt. Die geplanten Aufträge laufen nacheinander; der Status nennt Nummer, Spiel und Aktion. Fehler oder **Abbrechen** stoppen die verbleibenden Aufträge. Bereits veröffentlichte Galerien bleiben erhalten; der Gesamtlauf ist keine gemeinsame Transaktion. Die Zusammenfassungen stehen unter `<GUI-Datenordner>/logs/all-games-last-run.json` für persönliche Galerien und `<GUI-Datenordner>/logs/all-demos-last-run.json` für Demo-Galerien. Galerien lassen sich wie bisher beim jeweiligen Spiel öffnen.

Die Aktionen stehen in der Reihenfolge **Karten und Excel**, **Stempelgalerie**, **Mitgelieferte Demo**. Die zuletzt gewählte Aktion wird pro Spiel sofort in `gui.json` gespeichert und bei Spielwechsel sowie beim nächsten Start wieder ausgewählt. Dafür muss die persönliche Einstellungsdatei nicht gespeichert werden. Ohne gültige gespeicherte Auswahl ist **Karten und Excel** aktiv; bei Anno 1404 ist die Stempelgalerie nicht verfügbar.

- **Datei verwenden**: Eine bestehende `settings.json` auswählen und die aufgelösten Ziele prüfen. Die Datei bleibt am bisherigen Ort; erst **Speichern** ändert sie. Relative Pfade bleiben auf ihren Ordner bezogen.
- **Kopie importieren**: Die Quelle auswählen und Importziel sowie aufgelöste Pfade prüfen. Die Kopie wird beim Bestätigen gespeichert. Bekannte relative Pfade und implizite Ausgabeziele werden so übernommen, dass sie auf dieselben Orte zeigen. Unbekannte Schlüssel bleiben erhalten. Die Quelle bleibt unverändert; Quelle und Ziel dürfen nicht dieselbe Datei sein. Eine bestehende Zieldatei wird nur nach zusätzlicher Bestätigung mit Sicherung ersetzt.
- **Standarddatei**: Zur gespeicherten GUI-Konfiguration dieses Spiels zurückkehren oder eine fehlende Standarddatei mit automatisch erkannten Werten anlegen. Eine externe Dateiauswahl wird erst beim Speichern der gewählten Standarddatei ersetzt.
- **Neu laden**: Die aktuelle Datei erneut lesen. Ungespeicherte Änderungen werden nur nach Bestätigung verworfen.
- **Speichern**: Die angezeigten Werte in die unter **Einstellungsdatei** genannte Datei schreiben. Der bisherige Inhalt wird unter `backups/` neben der Datei gesichert. Wenn eine andere Anwendung die Datei seit dem Laden geändert hat, neu laden statt überschreiben.

Die Tabs **Eingaben** und **Ausgaben und Zeitzone** enthalten die spielspezifischen Felder. Anno 1404 bietet zusätzlich die optionale **Spielinstallation** für originale Inselgrafiken; ohne Spiel und in der mitgelieferten Demo bleibt das gespeicherte Höhenraster erhalten. [Bildvergleich](../anno1404/README.de.md#inselgrafiken). Bei Anno 1404 hat jeder Spielstandordner ein eigenes einzeiliges Pfadfeld ohne Zeilenumbruch; **Ordner hinzufügen** und **Entfernen** verwalten mehrere Ordner. Leere optionale Ausgabeziele verwenden die bisherigen Standardunterordner. Auch bei kleinen Fenstern bleiben die Felder über die Scrollleisten erreichbar. Details zu Schlüsseln und Platzhaltern: [Einstellungen](settings.de.md).

**Durchsuchen** öffnet den aufgelösten Pfad des jeweiligen Feldes. Relative Pfade beziehen sich auf die Einstellungsdatei; Platzhalter wie `${DOCUMENTS}` werden berücksichtigt. Bei noch nicht vorhandenen Zielen öffnet sich der nächste vorhandene Oberordner. Für die Spielinstallation werden EXE-Dateien angezeigt: Die Spiel-EXE auswählen, auch in einem `Bin`-Unterordner. Die GUI ermittelt und prüft den passenden `maindata`-Ordner und trägt ihn ein. Spiel- oder `maindata`-Ordner können weiterhin direkt eingegeben werden.

**Zeitzone** steuert die Zeitangaben in Auswertungen und muss normalerweise nicht geändert werden. Für die Schweiz passt `Europe/Zurich`, inklusive Sommer-/Winterzeit. Andere IANA-Zeitzonen bleiben für andere Regionen oder bestehende Konfigurationen einstellbar. Die Anno-1404-Kartengalerie verwendet für Dateizeitstempel die lokale Windows-Zeit; die Statistik-Auswertung berücksichtigt die konfigurierte Zeitzone.

**Erstellen verwendet die angezeigten Werte, ohne die persönliche Einstellungsdatei zu speichern.** Jeder Auftrag bekommt eine vorübergehende Konfigurationskopie mit denselben aufgelösten Pfadzielen. Diese Kopie wird nach Prozessende entfernt. Demoläufe bleiben unter dem getrennten Demo-Bereich im lokalen AppData und ignorieren getrennte persönliche Berichts-, Stempel- und Logziele.

Neue GUI-Dateien werden unter `%LOCALAPPDATA%/AnnoOrganizer/<spiel>/settings.json` angelegt, neue Ausgaben unter dem ermittelten Dokumente-Ordner in `AnnoOrganizer/Anno <Nummer>/`. GUI-Präferenzen stehen daneben in `gui.json`. Updates überschreiben keine vorhandenen Einstellungen oder persönlichen Pfade. Die Konsolenstarter behalten ihre bisherigen Standardorte. Für einen ausdrücklich gewählten anderen GUI-Datenordner:

```powershell
.\Launch.cmd --gui --gui-data-dir "D:/AnnoOrganizer Data"
```

Pro GUI-Datenordner läuft nur eine Oberfläche gleichzeitig. Ein weiterer Start zeigt einen Hinweis, statt konkurrierende Einstellungen zu speichern. Die Betriebssystemsperre wird auch nach einem Prozessabsturz freigegeben. Unabhängige GUI-Datenordner bleiben möglich; die bestehenden Sperren schützen weiterhin gemeinsame Ausgabeziele.

Eine externe Konfiguration lässt sich auch direkt öffnen:

```powershell
.\Launch.cmd --gui --game anno1404 --config "D:/Meine Annos/1404/settings.json"
```

## Sprache, Status und Abbruch

Position, Grösse und Maximierungszustand von Hauptfenster, Info und Protokollen werden in `gui.json` gespeichert und beim nächsten Öffnen wiederhergestellt. Minimiert wird nicht wiederhergestellt; nach einem Monitorwechsel werden Fenster in einen erreichbaren Bildschirmbereich verschoben. Info und Protokolle gehören zum Hauptfenster und bleiben über ihm. Der gewählte Tab und die aktive Sprache sind goldgelb markiert; die Tab-Grösse bleibt beim Wechsel gleich.

Beim ersten Start bestimmt die bevorzugte Windows-Anzeigesprache die Oberfläche: `de`, `de-DE`, `de-CH` oder `de-AT` ergeben Deutsch, alle anderen Sprachen und Erkennungsfehler Englisch. **DE/EN** kann ausserhalb laufender Aufträge umgeschaltet werden; die manuelle Auswahl wird gespeichert und hat künftig Vorrang. Eingaben, Spiel, Aktion und gewählter Tab bleiben beim Umschalten erhalten. Die Sprachwahl der HTML-Galerien bleibt unabhängig; Rohdaten, Pfade und Logs werden nicht übersetzt.

Die Statusanzeige nennt den aktuellen Verarbeitungsschritt. Die bewegte Anzeige zeigt Aktivität und keinen geschätzten Prozentwert. **Abbrechen** fordert einen kooperativen Abbruch an. Ein laufender Parser oder eine Veröffentlichung darf bis zur nächsten sicheren Grenze fertiglaufen. Beim Schliessen während einer Verarbeitung fragt die GUI nach einem Abbruch. **Nein** lässt den Auftrag weiterlaufen; **Ja** fordert den Abbruch an und wartet vor dem Schliessen auf das Prozessende. Anschliessend werden ungespeicherte Einstellungen wie beim normalen Schliessen angeboten. Erzwungenes Beenden über den Task-Manager ist kein geordneter Abbruch.

Erfolg wird erst angezeigt, wenn Worker-Abschluss und Prozess-Exitcode zusammenpassen. Bei Fehler oder Abbruch werden mögliche Teilergebnisse genannt. **Protokolle** zeigt Diagnosen und die Aktionslogs. **Info** zeigt den Entwicklungsstand, Lizenzhinweise und einen Link zu den GitHub-Releases; es erfolgt kein automatisches Update.

Der letzte Auftrag jedes Spiels wird samt Fehlerdetails unter `<GUI-Datenordner>/logs/<spiel>-last-run.json` gespeichert. Dadurch bleiben auch Fehler vor dem Start eines Generatorlogs nach dem Schliessen lesbar. Diese Dateien können persönliche Pfade enthalten und bleiben lokal.

Das Protokollfenster folgt dem gewählten Spiel und zeigt dessen gespeicherte Diagnosen und Logdateien nach einem Neustart wieder an. Gemeinsame Aktualisierungen behalten Karten- und Stempelprotokolle pro Spiel. **Excel-Bericht öffnen** öffnet einen einzelnen verfügbaren Bericht direkt in der Windows-Standardanwendung, auch nach einem Neustart. Sind der reguläre Bericht und der eingeblendete Demo-Bericht vorhanden, erscheint eine Auswahl.

## Aktuelle Grenzen

Das veröffentlichte Paket bleibt unsigniert. Lokal wurde die entpackte EXE mit allen fünf Demo-Galerien und den installierten 117-/1800-Spielressourcen geprüft; der Prozess lief aus einem anderen Arbeitsordner mit unbrauchbaren Python-Suchpfaden. DE/EN, Zustandswechsel, Konfigurationsimport und ein GUI-Demolauf für 1404 wurden separat geprüft. Eine unabhängige Abnahme auf einem frischen Windows-System ohne installierte Entwicklungswerkzeuge steht weiterhin aus; diese wird durch manipulierte Python-Suchpfade nicht vollständig ersetzt. GUI, CLI und direkte Generatoraufrufe reservieren nun ihre tatsächlichen Ausgabeziele einschliesslich verschachtelter Ordner, Logs und Stempel-Caches prozessübergreifend. Betriebssystemsperren geben Reservierungen auch nach einem Prozessabsturz frei. Stempelgalerien und Ressourcen-Caches werden in Arbeitskopien erzeugt und erst nach erfolgreicher Verarbeitung veröffentlicht. Abbruch vorher erhält bestehende Inhalte; ein Veröffentlichungsfehler löst eine Wiederherstellung aus. Falls ein externes Programm auch diese blockiert, bleiben die Sicherungskopien samt `RECOVERY.json` am im Log genannten Ort erhalten. Originalspielstände und Stempel werden weiterhin nur gelesen. Überlappende Stempel-/Cacheziele und Verknüpfungen innerhalb dieser Ausgabebäume werden abgewiesen. Mehrere Demo-Aktionen bilden keine gemeinsame Transaktion; bereits abgeschlossene Aktionen können bei späterem Fehler bestehen bleiben.

Inoffizielles Projekt von Morima79, ohne Verbindung zu Ubisoft. Nutzung auf eigene Gefahr gemäss [Morima79 Softwarelizenz 1.0](../LICENSE.de.md). Weitere Architektur- und Abnahmepunkte: [GUI-Vorschlag](desktop-gui.de.md).
