# Einstellungen

[Zur deutschen README](../README.de.md)

Jeder Anno-Ordner besitzt seine eigene `settings.example.json` und `settings.json`. Die lokale `settings.json` ist von Git ausgeschlossen. Im jeweiligen Spielordner `python launch.py --init-settings` ausführen oder die Vorlage kopieren und anschliessend die Pfade bearbeiten. Der Hauptstarter kann mit demselben Parameter die Einstellungen für alle drei Spiele anlegen. Vorhandene Dateien werden erhalten.

JSON erlaubt keine Kommentare. Windows-Pfade lassen sich mit `/` schreiben; Backslashes müssen verdoppelt werden. Relative Pfade beziehen sich immer auf den Ordner der verwendeten Konfigurationsdatei.

| Schlüssel | Bedeutung |
|---|---|
| `version` | Schema `1` mit englischen Schlüsseln |
| `game` | Feste Spielkennung: `anno117`, `anno1800` oder `anno1404` |
| `timezone` | IANA-Zeitzone für 117 und 1800, zum Beispiel `Europe/Zurich`; 1404 zeigt lokale Dateizeitstempel |
| `output` | Konsolen-Voreinstellung `./local-data`; neue GUI-Einstellungen verwenden `Dokumente/AnnoOrganizer/Anno <Nummer>/` |
| `game_data` | Spielordner oder `maindata`; für 117/1800 erforderlich, für 1404 optional für originale Inselgrafiken |
| `map_style` | Nur 1404: `auto` verwendet verfügbare Spielgrafiken; `heightmap` erzwingt das Höhenraster. Die Demo verwendet immer das Höhenraster. |
| `account` | Spielkonto oder übergeordneter `accounts`-Ordner bei 117 und 1800 |
| `stamps` | Lokale Stempelbibliothek bei 117 und 1800 |
| `archive` | Optionaler Ordner mit Save-Kopien bei 117 und 1800. Die Kartenauswertung durchsucht ihn zusätzlich zum Spielkonto. `""` deaktiviert ihn. |
| `save_folders` | Liste mit Anno-1404-Spielstandordnern; mindestens einer muss existieren |

Beispiel für Anno 1800:

```json
{
  "version": 1,
  "game": "anno1800",
  "timezone": "Europe/Zurich",
  "output": "./local-data",
  "game_data": "D:/Games/Anno 1800/maindata",
  "account": "${DOCUMENTS}/Anno 1800/accounts",
  "stamps": "${DOCUMENTS}/Anno 1800/stamps",
  "archive": ""
}
```

`${DOCUMENTS}` berücksichtigt die Windows-Dokumentenordner-Umleitung, `${HOME}` den Benutzerordner. Umgebungsvariablen wie `%USERPROFILE%` werden ebenfalls aufgelöst. Bei 117 erwartet `game_data` unter anderem `config.rda`, bei 1800 `data0.rda`. Für die Stempelgalerie ist `account` nicht erforderlich, für die Spielstandauswertung ist `stamps` nicht erforderlich.

Im jeweiligen Ausgabeordner entstehen:

```text
stamps/stamp-gallery.html    Stempelgalerie bei 117 und 1800
stamps/library/              Bauplan-PNGs mit den Stempelnamen
reports/map-gallery.html    Karten-/Spielstandgalerie
reports/map-images/         Rekonstruierte Karten
```

Die Galerieausgaben enthalten ausschliesslich HTML, Excel und die benötigten Bilder. Interne Scan-, Karten- und Statistikbestände, Sperrdateien sowie `inventory.json` und `footprints.json` liegen unter `%LOCALAPPDATA%/AnnoOrganizer/cache/<spiel>/`, getrennt nach Galerieart und Ausgabeziel. Die tatsächlichen Windows-AppData-Pfade werden über Windows ermittelt. Der Anno-117-Terrain-Cache liegt unter `%LOCALAPPDATA%/AnnoOrganizer/cache/anno117/terrain-cache/`. Bestehende interne Dateien in der Ausgabe werden bei erfolgreicher Aktualisierung übernommen. Automatische Einstellungsbackups liegen unter `%LOCALAPPDATA%/AnnoOrganizer/backups/settings/<konfiguration>/`; pro Konfiguration bleiben höchstens zehn Sicherungen erhalten. Nach erfolgreichem Speichern werden die ältesten überzähligen Sicherungen gelöscht. Für isolierte Tests kann `ANNOORGANIZER_CACHE_DIR` einen absoluten Cache-Ordner ausserhalb von OneDrive vorgeben.

`--check` prüft die Konfiguration ohne neue Ausgaben. `--no-open` unterdrückt den Browserstart. Eine Datei `settings.<name>.local.json` kann über `--config PFAD` verwendet werden und ist ebenfalls von Git ausgeschlossen.

Tatsächliche Berichts-, Stempel-, Log- und Cacheziele dürfen sich nicht mit Eingaben oder Codeordnern überschneiden. Der Root-Ausgabeordner darf daneben separate Eingabeordner wie ein Save-Archiv enthalten; er darf selbst nicht innerhalb einer Eingabe liegen. Verschiedene Anno-Versionen dürfen keinen gemeinsamen Ausgabeordner verwenden; eine Spielkennungsdatei schützt bereits verwendete Ausgaben. Ausgaben an externen Orten müssen bei Bedarf auch dort von Git ausgeschlossen werden.


## Demo ohne Pfadkonfiguration

`Launch.cmd` richtet fehlende Python-Pakete und Einstellungen automatisch ein. Die Beispielkonfiguration zeigt bereits auf `./demo/saves` und `./demo/stamps`; bei Anno 1404 steht `save_folders` auf `./demo/saves`. In der Auswahl zuerst **Demo** wählen. Die Demo verwendet diese mitgelieferten Eingaben unabhängig von vorhandenen persönlichen Quellpfaden und schreibt in den nach Spiel und Root-Ausgabeordner getrennten Demo-Bereich unter `%LOCALAPPDATA%/AnnoOrganizer/cache/<spiel>/demo/`. Persönliche Einstellungen werden dafür nicht umgeschrieben.

`game_data` darf leer bleiben, wenn Steam oder Ubisoft Connect die Installation auffindbar registriert haben. Ansonsten wird beim Start nur nach dem Spielpfad gefragt; akzeptiert werden der Spielordner und sein `maindata`-Unterordner. Die explizite Eingabe wird für spätere Starts gespeichert. Für 1404 ist der Spielpfad optional: Eine vorhandene Installation liefert bei normalen Exporten originale Inselgrafiken. In der GUI kann sie unter **Eingaben → Spielinstallation** über die Spiel-EXE angegeben werden. Ohne Spiel und in der mitgelieferten Demo bleibt das gespeicherte Höhenraster erhalten. [Bildvergleich](../anno1404/README.de.md#inselgrafiken). `--check` fragt nichts ab und legt weder Einstellungen noch Ausgaben an.

## Einzelne Anno-Version verwenden

Das vollständige Repository behalten. Alle Spielstarter verwenden die gemeinsame Python-Umgebung `.venv/` und `requirements.txt` im Hauptordner. Die eigene `settings.json` anpassen und `Launch.cmd` im gewünschten Spielordner öffnen. Dieser Starter verwendet `--action stamps` beziehungsweise `--action analyze`; nur der Hauptstarter benötigt zusätzlich `--game`. Relative Konfigurationspfade beziehen sich beim jeweiligen Spielstarter weiterhin auf dessen Spielordner.

## Externe Einstellungen und getrennte Ausgabeordner

Mit `--config "D:/Projekte/Anno 117/settings.json"` kann die persönliche Einstellungsdatei ausserhalb von AnnoOrganizer liegen. Relative Pfade beziehen sich auf diesen Ordner. Starter und Verknüpfungen müssen denselben `--config`-Pfad übergeben.

Optional lassen sich die Ausgaben getrennt festlegen:

```json
"output": "./.annoorganizer",
"report_output": "./Auswertung",
"stamp_output": "./Stempel",
"log_output": "./logs"
```

`output` ist der Root-Ausgabeordner und in der GUI ein Pflichtfeld. Ohne separate Ziele entstehen `reports` und `stamps` darunter. Arbeitsdaten und Demo-Ausgaben liegen in AppData. Ein fehlender, leerer oder nur aus Leerzeichen bestehender `log_output` verwendet den nach Spiel und Ausgabeziel getrennten Logbereich unter `%LOCALAPPDATA%/AnnoOrganizer/cache/<spiel>/logs/`. Ein expliziter Logpfad bleibt erhalten. Demoläufe ignorieren persönliche Bericht-, Stempel- und Logziele. Eingabepfade und vorhandene Anpassungen bleiben erhalten.

## Desktop-Vorschau

Beim ersten Öffnen eines Spiels erzeugt die GUI automatisch eine eigene Konfiguration mit erkannten Installationen, den üblichen Spielstand-/Stempelordnern und Ausgabezielen unter dem von Windows gemeldeten Dokumente-Ordner (`AnnoOrganizer/Anno 117/`, `Anno 1800/`, `Anno 1404/`). Die Erstaktion ist **Karten und Excel**. Vorhandene Konfigurationen werden erhalten. Die öffentlichen Beispielkonfigurationen und Konsolenstarter behalten ihren bisherigen Demo-Einstieg.

Die optionale Oberfläche (`Launch.cmd --gui` im Hauptordner) verwaltet neue Einstellungen unter `%LOCALAPPDATA%/AnnoOrganizer/<spiel>/settings.json`. **Datei verwenden** öffnet eine bestehende Konfiguration am bisherigen Ort; **Kopie importieren** erhält ihre aufgelösten Pfadziele in einer separaten Kopie. Spätere Eingabeänderungen werden nur mit **Speichern** in die persönliche Datei übernommen. **Erstellen** verwendet eine vorübergehende Konfigurationskopie. Die Konsolenstarter behalten ihre bisherigen Standardorte. [Bedienung und Grenzen](desktop.de.md).
