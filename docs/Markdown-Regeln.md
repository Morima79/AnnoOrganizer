<!-- Generated from Markdown rules: BC99C741DE374E96D3AB09E843C05D3497FCC58EDD830CE399120A9315A3D091 -->
# Markdown-Dokumentation

## Arbeitsumfang

Diese Regeln gelten für Markdown-Dokumente. Bei generierter Dokumentation die Quelle ändern und den vorgesehenen Generator verwenden. Die Kodierung und Zeilenenden des Zielprojekts beachten.

- Bei einer ausdrücklich genannten Markdown-Datei standardmässig nur diese Datei bearbeiten.
- Direkt verlinkte lokale Bilder dürfen angepasst oder umbenannt werden, wenn dies verlangt oder sachlich notwendig ist.
- Mehrere Dateien, Dokumentationsordner oder Querverweise nur bearbeiten, wenn der Auftrag diesen Umfang einschliesst.
- Keine fachlichen Inhalte erfinden.

## Sprache und Struktur

- Für deutschsprachige Dokumentation Schweizer Hochdeutsch verwenden.
- Rechtschreibung, Grammatik und Satzstellung korrigieren, ohne die fachliche Aussage zu verändern.
- Genau einen H1-Titel verwenden, sofern der Haupttitel eindeutig bestimmbar ist.
- Weitere Überschriften logisch unterordnen und Ebenensprünge korrigieren.
- Codeblöcke, Inline-Code, technische Namen, Pfade und Dateinamen nur bei eindeutigem Fehler ändern.
- Markdown-Struktur und Tabellen erhalten, sofern keine konkrete Korrektur nötig ist.

## YAML-Frontmatter

Für SKILL.md und andere Dateien mit festem Schema nur die dort vorgesehenen Felder verwenden.

Vorhandenes Frontmatter prüfen, insbesondere:

- `tags`
- `subject`
- `description`
- `category`

Regeln:

- Bestehende fachlich passende Werte erhalten.
- Fehlende Werte nur ergänzen, wenn sie aus Titel und Inhalt eindeutig ableitbar sind.
- `tags` als YAML-Liste führen, zum Beispiel:

```yaml
tags: ["Dokumentation", "Anleitung"]
```

- Fehlt das gesamte Frontmatter, keinen Block erfinden, sofern der Auftrag oder die Repository-Konvention dies nicht verlangt.

## Bilder

- Fehlende oder nichtssagende Alt-Texte verbessern, wenn eine eindeutige Beschreibung ableitbar ist.
- Fehlende lokale Bilddateien nicht durch erfundene Pfade ersetzen; stattdessen einen konkreten TODO-Kommentar setzen.
- Externe Bild-URLs nicht eigenmächtig ändern.
- Getrackte lokale Bilder mit `git mv` umbenennen und alle betroffenen Markdown-Links anpassen.

Für neue oder ausdrücklich umzubenennende Bilder gelten die folgenden Regeln, sofern das Projekt keine eigenen Namensvorgaben hat. Bestehende Screenshot-Pfade, generierte Namen und externe Verweise erhalten. Bilddateinamen sollen

- mit einer zweistelligen Nummer beginnen,
- danach PascalCase verwenden,
- keine Umlaute, Sonderzeichen, Bindestriche oder Leerzeichen enthalten,
- ohne Dateiendung höchstens 37 Zeichen lang sein,
- die bestehende Dateiendung behalten.

Beispiel für einen Bildnamen ist `01EditorSetup.png`.

## Tabellen

- Gültige Markdown-Standardsyntax sicherstellen.
- Kopfzeile, Trennzeile und Spaltenanzahl konsistent halten.
- Technische Werte, Parameter, Pfade und Code in Tabellen nicht verändern.
- Bei unklarer Spaltenzuordnung keine Inhalte verschieben, sondern einen TODO-Kommentar setzen.

### Tabellen und Spaltenbreiten (Pandoc-Verhalten)

Bei einem Pandoc-Export können unterschiedlich lange Trennlinien die relativen Spaltenbreiten beeinflussen. Das hängt vom Tabellenformat, der Zeilenbreite und dem Ausgabeformat ab. GitHub-Markdown garantiert keine festen Breiten.

#### Steuerung der Spaltenbreiten im Markdown

Für zwei ähnlich breite Spalten gleich lange Trenner verwenden.

```markdown
| Eingabefeld  | Beschreibung |
| ------------ | ------------ |
```

Für eine breitere Beschreibung die zweite Trennlinie verlängern.

```markdown
| Eingabefeld  | Beschreibung                                                  |
| ------------ | ------------------------------------------------------------- |
```

#### Empfehlung

- Die exportierte Darstellung im gewünschten Zielformat prüfen. Prozentwerte nicht allein aus den Trennlinien ableiten.
- Beim HTML-Export ein von Pandoc erzeugtes `<colgroup>` erhalten und das Zusammenspiel mit `table-layout: auto` prüfen.
- Bei PDF- oder Word-Ausgabe Zeilenumbrüche und Spaltenbreiten im jeweiligen Ergebnis kontrollieren.
