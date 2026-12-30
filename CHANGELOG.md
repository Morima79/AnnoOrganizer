# Changelog

Notable changes to AnnoOrganizer. Each version includes English and German release notes.
Wichtige Änderungen an AnnoOrganizer. Jede Version enthält englische und deutsche Release-Hinweise.

## [Unreleased]

### English

- **Changed:** Changes to `main` go through pull requests. Local checks run before each commit and all planned checks must pass before merging.
- **Changed:** Release builds now require a successful check of repository instructions and skill references.
- **Added:** GitHub Actions checks the repository instructions, Markdown links and skill references on pushes and pull requests.
- **Changed:** Release notes are checked against the changelog before publication. Both languages use the same categories in the same order.

### Deutsch

- **Changed:** Änderungen an `main` erfolgen über Pull Requests. Vor jedem Commit wird lokal geprüft. Vor dem Merge müssen alle vorgesehenen Prüfungen erfolgreich sein.
- **Changed:** Release-Builds setzen eine erfolgreiche Prüfung der Projektregeln und Skill-Verweise voraus.
- **Added:** GitHub Actions prüft die Projektregeln, Markdown-Links und Skill-Verweise bei Pushes und Pull Requests.
- **Changed:** Die Release-Beschreibung wird vor der Veröffentlichung mit dem Changelog abgeglichen. Beide Sprachen verwenden dieselben Kategorien in derselben Reihenfolge.

## [v0.1.36] - 2026-12-19

### English

- Align the outer margins of map and stamp galleries. Add a local gallery home for all three games, with game logos, light and dark appearances, links in both directions, a global output folder and an optional Windows desktop shortcut.

- Update all bundled demo galleries in one run and open their own gallery home. The global visibility option hides demo galleries and Excel reports for personal work. Selecting the bundled demo temporarily shows both again.

- Include an optional Anno 117 save archive in map galleries and Excel reports. Anno 117 and 1800 count files within overlapping account and archive folders only once. Anno 1800 honours a blank archive setting in both full scans and report rebuilds.

- Check report caches and other gallery write paths for conflicts before a combined update starts. Rebuild unreadable or malformed Anno 117 scan and map caches automatically.

- Avoid an extra PNG read per reused Excel map link in Anno 117 and 1800. Verify reused images referenced by either HTML or Excel before publishing the reports together.

- Rebuild malformed Anno 1800 and Anno 1404 scan caches and shared statistics caches from readable saves.

- Validate public image references and demo ZIP contents. Share guide screenshots between Markdown and the website and embed just the required translations on the demo landing page and guide pages.

- Reduce the Windows package size with a prepared Anno 1404 base-game logo. Limit the desktop log window to reading the displayed tail of large logs.

- Rebuild malformed Anno 1800 geometry cache records while reusing valid ones. Validate the scan cache before a report-only run and compare offline ZIP images with matching public gallery files.

- Use one vector copy of each desktop proposal diagram, package a prepared Anno 1404 Venice logo and stop the desktop progress animation before destroying its widget.

- Retry failed Anno 1800 map reads on the next scan and regenerate damaged cached Anno 1404 map images.

- Verify the three Excel and offline ZIP pairs before replacing the demo downloads. Restore the previous downloads after a failed or interrupted update.

- If an Anno 117 map cannot be read, try the next save for that variant and retry the failed save on the next export.

- Require matching public gallery images for every offline ZIP map. Generate the same ZIP for unchanged workbook and image bytes.

- Omit duplicate project and dependency sources from the portable Windows package when the executable already contains those modules. Keep the project licence at the package root.

### Deutsch

- Die Aussenränder der Karten- und Stempelgalerien vereinheitlichen. Eine lokale Galerie-Startseite mit Spielelogos, hellem und dunklem Design, Links in beide Richtungen, globalem Ausgabeordner und optionaler Windows-Desktop-Verknüpfung ergänzen.

- Alle mitgelieferten Demo-Galerien in einem Lauf aktualisieren und ihre eigene Galerie-Startseite öffnen. Die globale Einstellung blendet Demo-Galerien und Excel-Berichte bei der persönlichen Arbeit aus. Bei ausgewählter mitgelieferter Demo werden beide vorübergehend wieder angezeigt.

- Ein optionales Anno-117-Save-Archiv in Kartengalerien und Excel-Berichte einbeziehen. Anno 117 und 1800 zählen Dateien aus überlappenden Konto- und Archivordnern nur einmal. Anno 1800 berücksichtigt ein leeres Archivfeld sowohl beim vollständigen Scan als auch beim Neuaufbau der Berichte.

- Berichtscaches und weitere Schreibziele vor einem Sammellauf auf Pfadkonflikte prüfen. Unlesbare oder fehlerhafte Anno-117-Scan- und Kartencaches automatisch neu aufbauen.

- Beim Excel-Export für Anno 117 und 1800 einen zusätzlichen PNG-Lesevorgang je wiederverwendetem Kartenlink einsparen. Wiederverwendete Bilder aus HTML und Excel vor dem gemeinsamen Veröffentlichen der Berichte prüfen.

- Fehlerhaft aufgebaute Anno-1800- und Anno-1404-Scancaches sowie gemeinsame Statistikcaches aus lesbaren Spielständen neu aufbauen.

- Öffentliche Bildverweise und den Inhalt der Demo-ZIPs prüfen. Dieselben Anleitungsbilder für Markdown und Website verwenden und auf der Demo-Startseite sowie in den Anleitungen nur die benötigten Übersetzungen einbetten.

- Das Windows-Paket mit einem vorbereiteten Anno-1404-Grundspiel-Logo verkleinern. Das Desktop-Protokollfenster liest bei grossen Dateien nur noch den angezeigten Schlussabschnitt.

- Fehlerhafte Anno-1800-Geometrie-Zwischendaten neu aufbauen und gültige Einträge weiterverwenden. Den Scancache vor einem reinen Berichtslauf prüfen und ZIP-Kartenbilder mit den entsprechenden öffentlichen Galeriedateien vergleichen.

- Je Desktop-Entwurfsgrafik eine SVG-Fassung verwenden, ein vorbereitetes Anno-1404-Venedig-Logo paketieren und die Fortschrittsanimation vor dem Abbau des Desktop-Elements stoppen.

- Fehlgeschlagene Kartenlesevorgänge in Anno 1800 beim nächsten Scan wiederholen und beschädigte Anno-1404-Kartenbilder neu erzeugen.

- Die drei Paare aus Excel-Datei und Offline-ZIP vor dem Austausch der Demo-Downloads prüfen. Nach einem fehlgeschlagenen oder unterbrochenen Austausch die bisherigen Downloads wiederherstellen.

- Wenn Anno 117 eine Karte nicht lesen kann, den nächsten Spielstand derselben Variante versuchen und den fehlgeschlagenen Spielstand beim nächsten Export erneut lesen.

- Für jede Karte im Offline-ZIP ein bytegleiches Bild in der öffentlichen Galerie verlangen. Aus unveränderten Arbeitsmappen und Bildern dasselbe ZIP erzeugen.

- Doppelte Python-Quelldateien des Projekts und seiner Abhängigkeiten aus dem portablen Windows-Paket weglassen, wenn dieselben Module bereits in der EXE enthalten sind. Die Projektlizenz liegt im Hauptordner des Pakets.

## [v0.1.35] - 2026-12-08

### English

- Update Windows package links and the bilingual guide for v0.1.35. Verify fresh exports of all five demos and retain their unchanged snapshots, offline downloads and current DE/EN screenshots.

- Skip unreadable Anno 1404 saves during gallery scans, record diagnostics and retry them on the next refresh. Exclude them from save/copy counts and preserve the existing gallery when no readable saves remain.

- Read Anno 1404 ownership flags and neutral-site markers from the shared save projection, avoiding another full BIN traversal during map rendering. Metadata-only history scans remain unchanged.

- Cache Anno 117 name and marker tables by archive fingerprints. Share saved participant fields and session object projections between names, ownership and Aegyptus markers without changing geometry or inventory cache versions.

- Reuse complete, checksum-verified Anno 117 map images and island projections without staging copies. Load graphics and marker data only when rendering is required.

### Deutsch

- Windows-Paketlinks und zweisprachige Anleitung für v0.1.35 aktualisieren. Frische Exporte aller fünf Demos prüfen und deren unveränderte Snapshots, Offline-Downloads und aktuelle DE/EN-Aufnahmen erhalten.

- Unlesbare Anno-1404-Saves bei Galerieprüfungen mit Diagnose überspringen und bei der nächsten Aktualisierung erneut prüfen. Sie zählen nicht als Saves oder identische Kopien; ohne lesbare Saves bleibt die vorhandene Galerie erhalten.

- Anno-1404-Besitzerfähnchen und Markierungen neutraler Orte aus der gemeinsamen Save-Projektion lesen; beim Zeichnen entfällt ein weiterer vollständiger BIN-Durchlauf. Reine Metadatenprüfungen der Save-Historie bleiben unverändert.

- Anno-117-Namens- und Markierungstabellen anhand der Archiv-Fingerprints zwischenspeichern. Gespeicherte Teilnehmerfelder und Sitzungsobjekte für Namen, Besitz und Aegyptus-Markierungen gemeinsam auslesen; Geometrie- und Ressourcencaches bleiben kompatibel.

- Vollständige, per Prüfsumme geprüfte Anno-117-Kartenbilder samt Inselprojektionen ohne Arbeitskopien wiederverwenden. Grafik- und Markierungsdaten erst beim erforderlichen Zeichnen laden.

## [v0.1.34] - 2026-12-08

### English

- Refresh the five public demo galleries, workbook downloads, DE/EN screenshots and Windows package links for v0.1.34.

- Reuse verified Anno 1800 PNGs directly from the final gallery instead of copying them to staging. Recheck all live reused image checksums before report publication; retain transactional replacement and rollback for newly rendered files.

- Cache repeated gallery message bindings within each export and track protected HTML sections without repeated ancestor scans, preserving DE/EN markup and personal names.

- Load the Anno 1800 island graphics archive index only when a map image needs rendering; complete warm image caches no longer scan the archive directories.

- Reduce Anno 1800 refresh work by selecting numeric session fields before constructing paths and encoding common render dependencies once without invalidating image caches. Reuse parsed HTML image references for staged and published cleanup.

### Deutsch

- Die fünf öffentlichen Demo-Galerien, Arbeitsmappen-Downloads, DE/EN-Aufnahmen und Windows-Paketlinks für v0.1.34 aktualisieren.

- Geprüfte Anno-1800-PNGs direkt aus der fertigen Galerie wiederverwenden, statt sie in den Arbeitsordner zu kopieren. Prüfsummen aller weiterhin verknüpften wiederverwendeten Bilder vor dem Veröffentlichen erneut prüfen; Austausch und Wiederherstellung neu gezeichneter Dateien erhalten.

- Wiederholte Galerie-Textbindungen innerhalb eines Exports wiederverwenden und geschützte HTML-Abschnitte ohne erneute Suche durch alle übergeordneten Elemente verfolgen; DE/EN-Markup und persönliche Namen erhalten.

- Den Archivindex der Anno-1800-Inselgrafiken erst beim tatsächlichen Zeichnen eines Kartenbildes laden; bei vollständig verwendbaren Bildcaches entfällt die erneute Suche in den Spielarchiven.

- Anno-1800-Aktualisierungen durch frühe Auswahl numerischer Sitzungsfelder und einmalige Aufbereitung gemeinsamer Render-Abhängigkeiten beschleunigen, ohne Bildcaches zu invalidieren. Eingelesene HTML-Bildreferenzen für die Bereinigung von Arbeitskopie und fertiger Ausgabe wiederverwenden.

## [v0.1.33] - 2026-12-06

### English

- Include the original resource icons and seed marker in the portable Windows package so offline resource galleries also work without the source checkout.

- Normalise equivalent Windows short and long paths in the installed-game detection regression check.

- Refresh all five demo galleries, workbook downloads and DE/EN screenshots for v0.1.33. Document optional Anno 1404 island graphics with a same-save comparison and align island/player title lines across all three games.

- Share Anno 1800 session object decoding, skip unused FileDB V1 paths and cache derived game names and marker tables with archive fingerprints; preserve island inventories and map output.

- Render Anno 1404 height maps with a native 16-bit lookup and shared terrain preparation; preserve identical PNGs and resource coordinates. Consolidate identical resource icons and remove unused duplicate demo images.

- Use optional installed Anno 1404 island previews for regular maps, preserving the height-map fallback and demo renderer. Filter all interactive resource maps and lists to the current player with a checkbox.

- Match the normal Anno 1404 island title: prefer the controlled player, otherwise select by residents and building counts; retain all island owners. Show the island name and its player on the title line, with additional owners underneath.

- Add a wider right margin with multiple legend columns to Anno 1404 maps when exceptionally long legends no longer fit. Preserve map coordinates and matching dimensions across ownership variants.

- Speed up map processing with game-specific inventory caches, metadata-only Anno 1404 history scans, shared/selective save decoding and verified reuse of unchanged Anno 1800 PNG sets and island projections.

- Place free and planted Anno 1404 seed slots after natural fertilities in compact icons, expanded resources and map hover lists.

- Resolve all Anno 1404 endless-game victory conditions through selected quest-instance links, including preset targets and metropolis quests. Refresh the History Edition demo with all ten conditions enabled.

- Resolve renamed Anno 117 islands from saved DisplayText using the native area text key, retaining original names as a fallback and leaving raw/pending user input undisplayed.

- Correct Anno 1404 Chapter 7 island roles, keeping its buildable player/native islands and excluding the fixed trader harbours. Read fur-animal caves without per-object overrides and label truly empty resource lists.

- Count only buildable and currently unclaimed islands in visible map captions and resource headers. Include Anno 117 volcanic islands and their saved resources, and mark Caecilia at her actual continental-island harbor.

- Keep island numbers, selection and resource hover lists when enlarging an interactive map. Omit player flags from interactive maps independently of the normal gallery marking switches.

- Restore the compact map overview and put large interactive maps with two-column island lists in a closed-by-default resource section. Exclude Caecilia's trader area on the Anno 117 continental island.

- Link collapsible island resource boxes to map outlines, with original icons, pointer resource lists and regional overviews. Hide engine metadata and exclude non-buildable islands. Show saved settlement identities and distinguish current Anno 1404 seed crops from free seed slots.

- Separate buildable, non-buildable and unresolved islands/construction areas in all three map galleries; show saved fertilities and resource types per area, preserving Aegyptus, Taborime, plateau and scenario exceptions. Keep the Scenario 21 witch island unresolved.

- Embed gallery logos at twice their display resolution with lossless PNG compression, reducing initial page downloads while retaining transparent edges and untouched high-resolution source assets.

- Show the preview source's save filename directly in the card heading of all three map galleries, preserving personal names across language switches and wrapping long filenames.

### Deutsch

- Originale Rohstoff-Icons und Saatgut-Kennzeichnung im portablen Windows-Paket mitliefern, damit die Offline-Ressourcengalerien auch ohne Quellordner funktionieren.

- Gleichwertige kurze und lange Windows-Pfade im Regressionstest der Spielinstallationserkennung normalisieren.

- Alle fünf Demo-Galerien, Arbeitsmappen-Downloads und DE/EN-Galerieaufnahmen für v0.1.33 aktualisieren. Optionale Anno-1404-Inselgrafiken mit einem Vergleich desselben Saves dokumentieren und Insel-/Spieler-Titelzeilen aller drei Spiele vereinheitlichen.

- Anno-1800-Sitzungsobjekte gemeinsam auslesen, unbenötigte FileDB-V1-Pfade überspringen und abgeleitete Spielnamen und Markertabellen über Archiv-Fingerabdrücke zwischenspeichern; Inselressourcen und Kartenausgaben erhalten.

- Anno-1404-Höhenkarten über eine native 16-Bit-Zuordnung und gemeinsame Geländeaufbereitung beschleunigen; identische PNGs und Ressourcenkoordinaten erhalten. Identische Rohstoff-Icons zusammenführen und unbenutzte doppelte Demo-Bilder entfernen.

- Bei normalen Anno-1404-Karten optional originale Inselgrafiken aus der Installation verwenden; Höhenraster als Rückfall und für die Demo erhalten. Interaktive Ressourcenkarten und Listen aller Spiele per Checkbox auf eigene Inseln begrenzen.

- In Anno 1404 den Namen der normalen Inselanzeige verwenden: eigener Name zuerst, sonst Auswahl nach Einwohnern und Gebäuden; alle Besitzer weiterhin nennen. Inselname und zugehörigen Spieler in der Titelzeile anzeigen, weitere Besitzer darunter.

- Anno-1404-Kartenbilder bei besonders langen Legenden um einen breiteren rechten Rand mit mehreren Legendenspalten ergänzen. Kartenkoordinaten und gleiche Abmessungen aller Besitzvarianten erhalten.

- Kartenverarbeitung durch spielbezogene Ressourcen-Caches, reine Metadaten-Scans der Anno-1404-Historie, gemeinsame/gezielte Save-Auswertung und geprüfte Wiederverwendung unveränderter Anno-1800-PNG-Sätze samt Inselprojektionen beschleunigen.

- Freie und belegte Saatgutplätze in Anno 1404 nach den natürlichen Fruchtbarkeiten anzeigen, auch in der Icon-Zeile und der Karten-Mausover-Liste.

- Alle Siegbedingungen in Anno-1404-Endlosspielen über die verknüpften ausgewählten Quest-Instanzen erkennen, einschliesslich Vorgaben und Metropolen-Aufträgen. History-Edition-Demo mit allen zehn eingeschalteten Bedingungen erneuern.

- Umbenannte Anno-117-Inseln über den nativen Gebiets-Textschlüssel aus dem gespeicherten DisplayText auflösen. Ursprüngliche Namen als Rückfall erhalten; rohe oder ausstehende Texteingaben nicht anzeigen.

- Inselrollen in Anno 1404 Kapitel 7 korrigieren: bebaubare Spielerinseln mit neutralen Orten einschliessen und feste Händlerhäfen ausschliessen. Pelztiervorkommen ohne Objektüberschreibung erkennen und tatsächlich leere Ressourcenlisten kennzeichnen.

- In sichtbaren Kartenbeschriftungen und Ressourcen-Kopfzeilen nur bebaubare und aktuell freie Inseln zählen. Vulkaninseln in Anno 117 mit ihren gespeicherten Ressourcen einschliessen und Caecilia an ihrem tatsächlichen Kontor auf der Kontinentalinsel markieren.

- Inselzahlen, Auswahl und Ressourcen-Mausover beim Vergrössern interaktiver Karten erhalten. Spielerfähnchen in interaktiven Karten unabhängig von den Markierungsschaltern der normalen Galerie weglassen.

- Kompakte Kartenübersicht wiederherstellen und grosse interaktive Karten mit zweispaltigen Insellisten in einen standardmässig eingeklappten Ressourcenbereich verschieben. Caecilias Händlergebiet auf der Kontinentalinsel in Anno 117 ausschliessen.

- Einklappbare Insel-Ressourcenboxen mit Kartenumrissen verbinden, mit Original-Icons, Ressourcenlisten am Mauszeiger und Regionsübersichten. Technische Angaben ausblenden und nicht bebaubare Inseln ausschliessen. Gespeicherte Siedlungsnamen anzeigen und in Anno 1404 eingesetztes Saatgut von freien Saatgutplätzen unterscheiden.

- In allen drei Kartengalerien bebaubare, nicht bebaubare und offene Inseln/Baugebiete trennen und gespeicherte Fruchtbarkeiten sowie Ressourcenarten je Gebiet anzeigen; Aegyptus-, Taborime-, Plateau- und Szenario-Sonderfälle erhalten. Die Hexeninsel in Szenario 21 bleibt offen.

- Galerielogos mit doppelter Anzeigeauflösung und verlustfreier PNG-Kompression einbetten; kleinere erste Seitenabrufe bei erhaltenen transparenten Kanten und unveränderten hochauflösenden Quelldateien.

- Den Save-Dateinamen der Kartenvorschau in allen drei Kartengalerien direkt im Kartentitel anzeigen; eigene Namen bleiben beim Sprachwechsel erhalten, lange Dateinamen werden umgebrochen.

## [v0.1.32] - 2026-12-04

### English

- Refresh all five public demos, workbook downloads and ten DE/EN README screenshots for v0.1.32; update download links and correct folder/geometry grouping and cache documentation.

- Check conflicting Anno 1800 partial layouts by accumulating regional fingerprints instead of comparing every candidate pair; preserve grouping and ambiguity rules. Omit the superseded single Anno 1404 logo from desktop packages while retaining the original source asset.

- Show the original base-game, Venice and compact History Edition logos in the Anno 1404 gallery header, in that order, with a responsive layout and embedded PNGs.

- Reuse verified Anno 1800 folder partitions without terrain extraction or comparison when all save fingerprints and historical evidence match. Recheck affected folders after additions, changes, moves or deletions, preserving strict newest-save previews.

- Join verified Anno 1800 partial histories using saved build evidence and New World Rising activation within the same campaign and folder. Preserve conflicting geometry, avoid DLC-only splits of existing layouts and keep previews tied to one newest readable save.

- Hide Anno 117's saved victory-condition fields from map gallery settings after checking the current setup menu; preserve raw metadata and variant grouping.

- Compare every Anno 1800 save's actual regional geometry when recognising folder-scoped variants. Separate conflicting layouts while handling unambiguous partial maps conservatively, cache file fingerprints and retain previews exclusively from the newest readable save.

- Separate Anno 1800 variants, histories and statistics by current save folder. Use only the newest readable save for regional previews, preserving absent regions without borrowing data from other saves.

- Match map-gallery setting order to installed Anno 117/1800 menu definitions and inspected Anno 1404 pages. Separate factions and emperor, correct diplomacy/world/general/start placement, retain supplemental metadata and the adjacent 1404 map-size pair.

- Display the Anno 117 numeric map seed without a false enum warning. Map verified campaign/scenario switches and saved loss, disabled victory, and volcano enums; retain unverified enabled victory targets and unknown values.

- Apply the shared grouped settings lists to Anno 117 and Anno 1404, with responsive columns and preserved mode filters. Keep Anno 1404 groups in one column without changing card width; display character and DLC names as compact comma-separated lists.

- Group Anno 1800 gallery settings into responsive menu sections with up to five list columns. Resolve verified switches, region and AI identities, mod ID types, loss-condition enums and scenario presets while retaining unresolved values.

- Resolve known Anno 1800 DLC IDs in setup details and show activation states for traders, reserving difficulty levels for pirates. Display the numeric map seed without an enum-mapping warning.
- Correct Anno 1800 setup labels, influence and skyscraper upkeep IDs, trader/pirate difficulty and numeric victory targets; hide Dockworkers in gallery details while retaining raw metadata.
- Hide the technical variant ID on Anno 1404 gallery cards while preserving internal grouping and the Excel variant column.
- Display verified Anno 1404 scenario and preset titles in map cards and Excel, with original German/English names, preserved custom titles and conservative handling of unknown identifiers.
- Resolve missing Anno 1404 AI profile names from matching runtime participants in the save, preserving explicit names and variant identities without requiring installed game data.
- Complete the observed Anno 1404 disaster, sabotage, council and hard-difficulty mappings. Show campaign starting difficulty separately; omit internal source flags and scripted scenario setup defaults, retaining raw metadata and variant identity. Add mode, cache and report regression coverage.
- Confirm three more Anno 1404 starting situations and the base game's tornado-only, sandstorm-only and thunderstorm-only bitsets through controlled saves Basis_03 to Basis_05; preserve unobserved disaster patterns as unmapped.
- Omit the unresolved Anno 1404 trader-quests field from gallery rows while retaining raw metadata; verify easy difficulty and 50,000 starting gold against controlled base-game saves.
- Add the third verified Anno 1404 setup: full warehouse, alliance, plentiful neutral forces, 30,000 starting gold, 200 honour and plague-only disasters; retain conservative handling of packed council values and the unresolved trader-quests field.
- Extend verified Anno 1404 mappings with a second controlled save; read nested disaster bitsets without losing leading zeros and distinguish fire-only setups in map variants.
- Compare Anno 1404 settings with an in-game Venice History Edition save: resolve observed values, show exact starting gold/honour, distinguish combined starting situations and actual starting treaties, and recognise explicitly disabled disasters while retaining raw variant identity and unknown masks.

### Deutsch

- Alle fünf öffentlichen Demos, Excel-Downloads und zehn DE/EN-README-Aufnahmen für v0.1.32 erneuern; Downloadlinks aktualisieren sowie Ordner-/Geometriegruppierung und Cache-Dokumentation korrigieren.

- Widersprüche zwischen Anno-1800-Teilkarten durch Sammeln regionaler Fingerabdrücke statt durch Vergleich aller Kandidatenpaare prüfen; Gruppierung und Mehrdeutigkeitsregeln erhalten. Das abgelöste einzelne Anno-1404-Logo aus Desktop-Paketen ausschliessen und als Originalasset im Quellrepository erhalten.

- Im Kopf der Anno-1404-Galerie die Logos von Grundspiel, Venedig und kompakter History Edition in dieser Reihenfolge anzeigen, mit responsivem Layout und eingebetteten PNGs.

- Geprüfte Anno-1800-Ordnerzuordnungen bei unveränderten Dateifingerabdrücken und historischen Angaben ohne Geometrieauslesung oder -vergleich übernehmen. Betroffene Ordner nach neuen, geänderten, verschobenen oder entfernten Saves erneut prüfen; Vorschauen bleiben beim neuesten lesbaren Save.

- Bestätigte Anno-1800-Teilstände anhand historischer Builds und der Aktivierung von Aufstieg der Neuen Welt innerhalb derselben Partie und desselben Ordners zusammenführen. Widersprüchliche Geometrie getrennt halten, bestehende Layouts nicht allein wegen DLC-Aktivierungen aufteilen und Vorschauen weiterhin aus genau einem neuesten lesbaren Save erzeugen.

- Gespeicherte Anno-117-Siegbedingungsfelder nach Prüfung des aktuellen Spielmenüs in den Kartengalerie-Einstellungen ausblenden; Rohdaten und Variantengruppierung erhalten.

- Tatsächliche regionale Kartengeometrie jedes Anno-1800-Saves in die ordnergebundene Variantenerkennung aufnehmen. Widersprüchliche Layouts trennen, eindeutige Teilkarten vorsichtig zuordnen, Dateifingerabdrücke zwischenspeichern und Vorschauen weiterhin ausschliesslich aus dem neuesten lesbaren Save erzeugen.

- Anno-1800-Varianten, Verläufe und Kennzahlen nach aktuellem Save-Ordner trennen. Regionsvorschauen ausschliesslich aus dem neuesten lesbaren Save erzeugen; fehlende Regionen bleiben ohne Ergänzung aus anderen Saves.

- Einstellungsreihenfolge der Kartengalerien mit den installierten Anno-117-/1800-Menüdefinitionen und geprüften Anno-1404-Seiten abgleichen. Fraktionen und Kaiser trennen, Diplomatie/Spielwelt/Allgemein/Startbedingungen korrigieren sowie Zusatzangaben und das benachbarte 1404-Kartengrössenpaar erhalten.

- Numerischen Anno-117-Kartenseed ohne falsche Enum-Warnung anzeigen. Bestätigte Kampagnen-/Szenarioschalter sowie gespeicherte Niederlagen-, deaktivierte Sieg- und Vulkanwerte zuordnen; ungeprüfte aktive Siegzielmengen und unbekannte Werte erhalten.

- Gemeinsame gruppierte Einstellungslisten auch für Anno 117 und Anno 1404 verwenden, mit anpassbaren Spalten und erhaltenen Modusfiltern. Anno-1404-Gruppen einspaltig bei unveränderter Kartenbreite anzeigen; Charakter- und DLC-Namen kompakt kommagetrennt darstellen.

- Anno-1800-Galerieeinstellungen nach Menüseiten mit bis zu fünf Listenspalten gruppieren. Bestätigte Schalter, Regionen, KI-Namen, Mod-ID-Typen, Niederlagen-Enums und Szenariovoreinstellungen zuordnen; ungeklärte Werte erhalten.

- Bekannte Anno-1800-DLC-IDs auch in Einstellungsdetails auflösen; bei Händlern aktiv/inaktiv anzeigen und Abstufungen auf Piraten begrenzen. Numerischen Kartenseed ohne Enum-Zuordnungswarnung anzeigen.
- Anno-1800-Einstellungsnamen, Einfluss, Wolkenkratzer-Unterhalt, Händler-/Piratenstufen und numerische Siegziele korrigieren; Hafenarbeiter in Galeriedetails ausblenden und Rohdaten erhalten.
- Technische Variantenkennung auf Anno-1404-Galeriekarten ausblenden; interne Gruppierung und Excel-Variantenspalte bleiben erhalten.
- Geprüfte Anno-1404-Szenario- und Vorlagennamen in Karten und Excel anzeigen, mit deutschen/englischen Originalnamen, unveränderten eigenen Titeln und vorsichtiger Behandlung unbekannter Kennungen.
- Fehlende Namen von Anno-1404-KI-Profilen aus den passenden Laufzeitteilnehmern im Spielstand auflösen; vorhandene Namen und Variantenkennungen bleiben erhalten, eine Spielinstallation ist nicht erforderlich.
- Beobachtete Anno-1404-Zuordnungen für Katastrophen, Sabotage, Ratsversammlung und schwere Schwierigkeit vervollständigen. Kampagnenstartbedingungen getrennt anzeigen; interne Quellenflags und allgemeine Setup-Standardwerte geskripteter Szenarien ausblenden, Rohdaten und Variantenkennung erhalten. Regressionstests für Spielmodi, Caches und Berichte ergänzen.
- Drei weitere Anno-1404-Startsituationen und die Grundspiel-Bitfolgen für ausschliesslich Wirbelsturm, Sandsturm und Gewitter anhand der Vergleichsspielstände Basis_03 bis Basis_05 bestätigen; ungeprüfte Katastrophenmuster bleiben unbekannt.
- Ungeklärtes Anno-1404-Händlerauftragsfeld in der Galerie ausblenden und Rohdaten erhalten; leichte Schwierigkeit und 50.000 Startgold anhand kontrollierter Grundspiel-Spielstände bestätigen.
- Dritte geprüfte Anno-1404-Konfiguration ergänzen: volles Kontor, Bündnis, viele neutrale Kräfte, 30.000 Startgold, 200 Ruhm und ausschliesslich Pest; gepackte Ratsversammlungswerte und das ungeklärte Händlerauftragsfeld weiterhin vorsichtig behandeln.
- Geprüfte Anno-1404-Zuordnungen mit einem zweiten Vergleichsspielstand erweitern; verschachtelte Katastrophen-Bitfolgen mit führenden Nullen lesen und reine Feuereinstellungen bei Kartenvarianten unterscheiden.
- Anno-1404-Einstellungen mit einem im Spiel geprüften Venedig-History-Spielstand abgleichen: belegte Werte zuordnen, Startgold und Startruhm konkret anzeigen, zusammengesetzte Startsituationen und tatsächliche Startverträge unterscheiden sowie ausdrücklich deaktivierte Katastrophen erkennen; rohe Variantenkennung und ungeprüfte Bitmasken erhalten.

## [v0.1.31] - 2026-12-01

### English

- Explain Organizer output folders with German/English screenshots in the bilingual website guide, including optional destinations, default subfolders, logs and separate demo output.
- Remove redundant per-game Git ignore files; retain the central exclusions for private data and exceptions for approved demos.
- Reuse parsed and validated gallery language catalogues by content; edits are detected immediately and callers cannot mutate cached translations.
- Index reserved map image names for direct lookup; repair duplicate cached names, avoid occupied fallback names and reject legacy paths outside the image directory.

### Deutsch

- Ausgabeordner des Organizers mit deutschen und englischen Screenshots in der zweisprachigen Website-Anleitung erklären, einschliesslich optionaler Ziele, Standardunterordner, Protokolle und getrennter Demo-Ausgabe.
- Redundante Git-Ignore-Dateien der Spielordner entfernen; zentrale Ausschlüsse für private Daten und Ausnahmen für freigegebene Demos erhalten.
- Eingelesene und geprüfte Galerie-Sprachkataloge anhand ihres Inhalts wiederverwenden; Änderungen sofort erkennen und zwischengespeicherte Übersetzungen vor Änderungen durch Aufrufer schützen.
- Reservierte Kartenbildnamen für direkte Abfragen indizieren; doppelte Cache-Zuordnungen korrigieren, belegte Ersatznamen vermeiden und alte Pfade ausserhalb des Bildordners ablehnen.

## [v0.1.30] - 2026-11-30

### English

- Share stamp PNG drawing, worker path validation and generated-image cleanup between Anno 117 and 1800 while preserving game-specific rendering and including shared renderer changes in cache fingerprints.
- Share map report publication across all three games, retaining Anno 1800's configurable workbook destination and transactional recovery.
- Omit README gallery screenshots from the Organizer EXE package; retain runtime game logos.

### Deutsch

- Stempel-PNG-Zeichnung, Pfadprüfung und Bereinigung erzeugter Bilder für Anno 117 und 1800 gemeinsam verwenden; spielbezogene Darstellung erhalten und Änderungen am gemeinsamen Renderer in den Cache-Prüfwert aufnehmen.
- Kartenberichte aller drei Spiele gemeinsam übernehmen und das einstellbare Excel-Ziel von Anno 1800 sowie die Wiederherstellung bei Fehlern erhalten.
- README-Galerie-Screenshots aus dem Organizer-EXE-Paket entfernen; benötigte Spiellogos bleiben enthalten.

## [v0.1.29] - 2026-11-30

### English

- Centralize stamp cards, filters, search and viewer controls; share map catalogue behavior and profile-ranking markup across all three games while retaining game-specific filters and layouts.
- Open both application guides on the website in the selected language and omit local manuals and guide images from the EXE packages.
- Centralize source batch startup and dependencies, remove redundant licence and Git-attribute copies, cache the statistics language catalog once, and support empty map/profile workbooks.
- Reuse the common Anno 1800 file parsers and share widget styles, window-state and Windows language helpers between both applications.

### Deutsch

- Stempelkarten, Filter, Suche und Bilddialog-Bedienung zentralisieren; Kartenkatalog-Verhalten und Profilranglisten für alle drei Spiele gemeinsam verwenden und spielbezogene Filter und Layouts erhalten.
- Beide Anleitungen in der gewählten Sprache auf der Website öffnen und lokale Anleitungen samt Anleitungsbildern aus den EXE-Paketen entfernen.
- Batch-Start und Abhängigkeiten zentralisieren, überflüssige Lizenz- und Git-Attributkopien entfernen, den Statistik-Sprachkatalog einmal laden und leere Karten-/Profilberichte unterstützen.
- Gemeinsame Dateiparser in Anno 1800 verwenden sowie Widget-Stile, Fenster- und Windows-Sprachhilfen für beide Programme zusammenführen.

## [v0.1.28] - 2026-11-30

### English

- Share the three game launchers and the Anno 117/1800 Excel writer while preserving game-specific actions, regions and workbook output.
- Remove redundant game resource/icon copies, centralise manuals in `docs/`, and use one generator for online/offline guides.
- Centralise shared Python modules in `shared/`, update imports and Windows packaging, and require the complete source repository for game launchers.

- Add the seed and source save filename to map image headers in all three games, including ownership views.
- Respect the enabled flag of Anno 1800 custom company colours; inactive zero placeholders now retain each participant's default colour.
- Keep stable map image filenames across save, ownership and renderer updates. Adopt existing names where possible, retain stamp thumbnail names when the library order changes, and leave identical published files untouched to reduce OneDrive churn.

### Deutsch

- Die drei Spielstarter und den Excel-Exporter für Anno 117/1800 gemeinsam implementieren; spielbezogene Aktionen, Regionen und Excel-Ausgaben erhalten.
- Überflüssige Ressourcen-/Symbolkopien in den Spielordnern entfernen, Anleitungen unter `docs/` zentralisieren und Online-/Offline-Anleitungen gemeinsam erzeugen.
- Gemeinsame Python-Module unter `shared/` zusammenlegen, Imports und Windows-Paketierung anpassen und für Spielstarter das vollständige Quellrepository voraussetzen.

- Seed und Dateinamen des verwendeten Spielstands in den Bildkopf aller drei Kartengalerien aufnehmen, einschliesslich Besitzansichten.
- Den Aktivierungsstatus eigener Firmenfarben in Anno 1800 beachten; inaktive Null-Platzhalter erhalten nun die Standardfarbe des jeweiligen Teilnehmers.
- Kartenbildnamen bei Save-, Besitz- und Rendereränderungen beibehalten. Bestehende Namen nach Möglichkeit übernehmen, Stempelvorschaunamen bei geänderter Bibliotheksreihenfolge erhalten und identische Ausgabedateien unangetastet lassen, um OneDrive-Aktivität zu reduzieren.

## [v0.1.27] - 2026-11-29

### English

- Refresh download links, portable beginner-guide screenshots and English/German output-path documentation. Isolate portable smoke-test caches from personal AppData.
- Clear text selection and place the cursor at the end after choosing a path in the desktop interface.
- Allow the root output container to include a separate save archive; continue rejecting actual report, stamp and log destinations that overlap inputs.
- Use local AppData for blank log paths, internal root locks/markers and demo outputs. Label the required desktop field as the root output folder and keep demo navigation aligned with its AppData location.
- Store the Anno 117 terrain cache in the user's local AppData instead of the report output. Reserve the shared cache across map jobs with different output directories.
- Keep gallery outputs limited to HTML, Excel and required images. Store internal scan/map/statistic state, stamp inventories, footprints, resource caches and locks in local AppData, isolated by game, gallery kind and output target. Migrate existing output-local metadata after successful generation.
- Store automatic settings backups in local AppData and retain the ten newest backups per configuration. Retain the ten newest verified automatic Save Manager backups per game and backup folder; delete older backups in each series.
- Delete unlinked map PNGs when refreshing any of the three map galleries. Delete obsolete generated stamp images and thumbnails instead of archiving them; preserve existing backups and restore previous output if publication fails.

### Deutsch

- Download-Verweise, portable Einsteigeraufnahmen und deutsche/englische Dokumentation der Ausgabewege aktualisieren. Caches portabler Smoke-Tests von persönlichen AppData-Daten trennen.
- Nach der Pfadauswahl in der Desktop-Oberfläche die Textmarkierung entfernen und den Cursor ans Pfadende setzen.
- Einen separaten Save-Archivordner innerhalb des Root-Ausgabeordners erlauben; tatsächliche Berichts-, Stempel- und Logziele mit Überschneidungen zu Eingaben weiterhin ablehnen.
- Leere Logpfade, interne Root-Sperren und Spielkennungen sowie Demo-Ausgaben im lokalen AppData ablegen. Das Pflichtfeld der GUI als Root-Ausgabeordner beschriften und die Demo-Navigation an den AppData-Ort anpassen.
- Den Anno-117-Terrain-Cache im lokalen Benutzer-AppData statt in der Berichtsausgabe speichern. Den gemeinsamen Cache auch bei Kartenaufträgen mit unterschiedlichen Ausgabeordnern reservieren.
- Galerieausgaben auf HTML, Excel und benötigte Bilder beschränken. Interne Scan-, Karten- und Statistikbestände, Stempelbestände, Grundflächen, Ressourcen-Caches und Sperrdateien im lokalen AppData getrennt nach Spiel, Galerieart und Ausgabeziel ablegen. Bisherige interne Dateien nach erfolgreicher Erzeugung übernehmen.
- Automatische Einstellungsbackups im lokalen AppData ablegen und die zehn neuesten Sicherungen pro Konfiguration behalten. Die zehn neuesten geprüften automatischen Save-Manager-Sicherungen pro Spiel und Sicherungsordner behalten; ältere Sicherungen der jeweiligen Reihe löschen.
- Nicht mehr verlinkte Karten-PNGs beim Aktualisieren aller drei Kartengalerien löschen. Veraltete generierte Stempelbilder und Vorschaubilder löschen statt archivieren; bestehende Backups erhalten und bei Übernahmefehlern die vorherige Ausgabe wiederherstellen.

## [v0.1.26] - 2026-11-29

### English

- Correct outdated map limitations in German and English: document switchable own/rival island flags and numbered special-site markers, while retaining the limits on building detail and barter availability. Synchronise gallery hints, game documentation, public demos and offline guides. Refresh the visible German fallback when reusing gallery snapshots and renew all ten German/English README gallery screenshots.

### Deutsch

- Veraltete Kartenhinweise auf Deutsch und Englisch korrigieren: schaltbare Besitzfahnen und nummerierte Spezialortmarkierungen beschreiben und die Grenzen bei Gebäudedetails und Tauschhandelsangeboten erhalten. Galeriehinweise, Spielanleitungen, öffentliche Demos und Offline-Anleitungen synchronisieren. Beim Wiederverwenden von Galerie-Snapshots auch den sichtbaren deutschen Fallback erneuern und alle zehn deutschen/englischen README-Galerieaufnahmen aktualisieren.

## [v0.1.25] - 2026-11-29

### English

- Mark saved Anno 1404 neutral service buildings with teal barter badges, building names and their actual occupants, including robber baron castles and mountain monasteries. Fit crowded legends within the existing map-sheet dimensions without changing terrain or ownership flags.
- Mirror Anno 1404 terrain and all marker positions horizontally to match the in-game trade-route map; preserve upright flags, numbers and legends, and refresh existing map images automatically.
- Render oriental Anno 1404 islands in sand and ochre tones using saved climate bounds, preserving northern terrain and water. Rotate terrain and all ownership/NPC positions by 180 degrees and another 45 degrees counterclockwise, without cropping the world; keep flags, labels and legends upright. Refresh displayed PNGs after renderer changes while reusing historical save metadata.
- Show a wait cursor while desktop generation jobs run and restore the normal pointer when they finish.
- Keep Enbesa's three quest islands marked with violet numbers and the legend type Quest; retain gold trader markers for Ketema and Nate's crafting services.
- Recover Anno 1800 wealth from player-specific economy storage when older saves lack profile totals; preserve negative balances and refresh statistic caches automatically.
- Resolve Anno 1800 saved player colours through the game's sparse palette IDs, restoring ownership flags such as colour ID 17 in the Arctic, Enbesa and Cape Trelawney. Mark regional traders from their saved harbours or crafting buildings, including Ketema on a player-owned island, and use the installed character names.
- Show phase-specific save, map, statistics and stamp counters with determinate progress bars in the desktop interface. Render only displayed Anno 1404 map variants while preserving all historical metadata and repairing missing images; index owned buildings once in all three games.
- Replace the Anno 1404 History Edition scenario demo with sandbox seed 75658, including Hassan ben Sahid and three settled AI rivals; refresh the gallery, screenshots and offline downloads.
- Add Anno 1404 ownership flags with independent human/rival switches, saved colours and names. Mark traders and corsairs from saved participants and kontors; provide matching landscape maps and downloads without requiring a game installation.
- Add independently switchable Anno 1800 human and rival island flags in saved player colours, with actual rival names in the legend and matching PNG downloads.
- Add an independent Anno 117 rival-island switch with saved player colours and actual game names in the legend. Reduce the gap between the map controls and header divider. Replace Demo-01 with seed 6936, including settled Dorian and Licia Ma islands. Enlarge player flags and add light/dark outlines to make their colours easier to distinguish.
- Add switchable Anno 117 flags for owned islands and Aegyptus sectors in the saved player colour. Keep gallery/viewer controls in sync and include the selected view in PNG downloads; preserve zoom, filters and navigation.
- Mark Aegyptus traders and pirates from their saved harbours and owner profiles. Add a blue marker for the pyramid construction site using the sector project's referenced buildings; refresh older map caches automatically.
- Mark explicitly identified pirate and free-trader islands in Anno 117 and 1800 maps with numbered badges and a legend containing the actual in-game character names.
- Keep worlds square on landscape Anno 117/1800 map sheets with a numbered legend in the wider right margin; retain the original narrow margins on the other three sides. Keep region previews equally sized within each card. Centre Albion's outer water margins and soften opaque near-black Anno 117 island shadows, including the two affected campaign islands at seed 3087.
- Show stamp update timestamps in the header as well as the footer. Replace per-card return links with one shared, centred return-to-top control that appears after scrolling in all five galleries.

### Deutsch

- Gespeicherte neutrale Anno-1404-Gebäude mit türkisgrünen Tauschhandelsnummern, Gebäudenamen und tatsächlichen Bewohnern markieren, einschliesslich Raubritterburg und Bergkloster. Umfangreiche Legenden innerhalb der bestehenden Kartenblattgrösse einpassen; Gelände und Besitzfahnen erhalten.
- Anno-1404-Gelände und sämtliche Markierungspositionen passend zur Handelsroutenkarte im Spiel horizontal spiegeln; Fahnen, Nummern und Legenden aufrecht erhalten und vorhandene Kartenbilder automatisch erneuern.
- Orientalische Anno-1404-Inseln anhand gespeicherter Klimazonen in Sand- und Ockertönen darstellen; abendländisches Gelände und Wasser erhalten. Gelände und sämtliche Besitz-/NPC-Positionen um 180 Grad sowie weitere 45 Grad gegen den Uhrzeigersinn drehen, ohne die Welt zu beschneiden; Fahnen, Schrift und Legenden bleiben aufrecht. Angezeigte PNGs bei Rendereränderungen erneuern und historische Save-Metadaten wiederverwenden.
- Während der Generierung in der Desktop-Oberfläche einen Sanduhr-Mauszeiger anzeigen und nach Ende des Auftrags den normalen Zeiger wiederherstellen.
- Die drei Enbesa-Questinseln mit violetten Nummern und dem Legendentyp Quest markieren; goldene Händlermarkierungen für Ketema und Nates Werkstattangebote erhalten.
- Anno-1800-Vermögen aus dem Wirtschaftslager des jeweiligen Spielers lesen, wenn älteren Saves die Profilsumme fehlt; negative Beträge erhalten und Kennzahlencaches automatisch erneuern.
- Gespeicherte Anno-1800-Spielerfarben über die nicht fortlaufenden IDs der Spielpalette auflösen; damit erscheinen beispielsweise bei Farb-ID 17 die Besitzfahnen in Arktis, Enbesa und Kap Trelawney wieder. Regionale Händler über gespeicherte Häfen oder Werkstattgebäude markieren, einschliesslich Ketema auf einer spielereigenen Insel, und die Figurennamen aus den Spieldaten verwenden.
- Phasenbezogene Save-, Karten-, Kennzahlen- und Stempelzähler mit bestimmtem Fortschrittsbalken in der Desktop-Oberfläche anzeigen. Nur angezeigte Anno-1404-Kartenvarianten rendern, historische Metadaten erhalten und fehlende Bilder erneuern; eigene Gebäude in allen drei Spielen einmalig indizieren.
- Das History-Edition-Szenariobeispiel der Anno-1404-Demo durch Endlosspiel-Seed 75658 mit Hassan ben Sahid und drei besiedelten KI-Gegnern ersetzen; Galerie, Vorschauen und Offline-Downloads aktualisieren.
- Anno-1404-Besitzfahnen mit unabhängigen Schaltern für eigene/fremde Inseln, gespeicherten Farben und Namen ergänzen. Händler und Korsaren über gespeicherte Teilnehmer und Kontore markieren; passende Karten im Querformat und Downloads ohne Spielinstallation bereitstellen.
- Eigene und fremde Anno-1800-Inseln unabhängig mit Fahnen in gespeicherten Spielerfarben markieren, mit tatsächlichen KI-Namen in der Legende und passenden PNG-Downloads.
- Andere Anno-117-Spieler unabhängig einblenden, mit gespeicherten Spielerfarben und tatsächlichen Spielnamen in der Legende. Abstand zwischen Kartenschaltern und Kopf-Trennlinie verkleinern. Demo-01 durch Seed 6936 mit besiedelten Inseln von Dorian und Licia Ma ersetzen. Spielerfahnen mit grösserer Farbfläche und heller/dunkler Kontur besser erkennbar machen.
- Eigene Anno-117-Inseln und Aegyptus-Sektoren mit einblendbaren Fahnen in der gespeicherten Spielerfarbe markieren. Schalter in Galerie und Grossansicht synchron halten und die gewählte Ansicht als PNG herunterladen; Zoom, Filter und Navigation erhalten.
- Aegyptus-Händler und -Piraten anhand gespeicherter Häfen und Besitzerprofile markieren. Die Pyramidenbaustelle über die Gebäudezuordnung des Bauprojekts mit einer blauen Nummer kennzeichnen; ältere Kartencaches automatisch erneuern.
- Eindeutig erkannte Piraten- und freie Händlerinseln in Anno-117- und Anno-1800-Karten mit nummerierten Markierungen und einer Legende mit den tatsächlichen Figurennamen aus dem Spiel kennzeichnen.
- Quadratische Welten auf Anno-117/1800-Kartenblättern im Querformat mit nummerierter Legende im breiteren rechten Rand anzeigen; die anderen drei Ränder behalten ihre bisherige schmale Breite. Regionsvorschauen innerhalb jeder Box gleich gross anzeigen. Albions äussere Wasserränder ausgleichen und deckende, nahezu schwarze Anno-117-Inselschatten abschwächen, einschliesslich der zwei betroffenen Kampagneninseln bei Seed 3087.
- Aktualisierungsdatum der Stempelgalerien zusätzlich oben anzeigen. Einzelne Rücksprunglinks durch einen gemeinsamen, zentrierten «Nach oben»-Button ersetzen, der in allen fünf Galerien nach dem Scrollen erscheint.

## [v0.1.23] - 2026-11-28

### English

- Refresh the five public demo galleries, offline map workbook downloads and DE/EN gallery screenshots.
- Zoom Enbesa around its islands and trim empty sea from the Arctic's left and bottom edges, preserving a margin around all terrain and identifying cropped views in the image footer.
- Reduce the opacity of black Anno 1800 island shadows while preserving terrain colours and coast placement.
- Use runtime DDS terrain graphics for all Anno 117 islands, removing the vertical streaks in the Latium continental island. Match island brightness and saturation in all three Anno 117 regions, with gentler brightening of dark terrain. Crop Aegyptus to its terrain boundaries, removing excess water above and to the right and enlarging the view. Cache all processed island images locally and refresh them when game resources change. Soften overlapping Aegyptus terrain edges while preserving coastlines.
- Fix Anno 1800 map placement and scale using saved island origins and terrain metadata, including Crown Falls and Manola in the upper right corner.
- Add a Save Manager Guide button that opens the bundled offline manual in the selected DE/EN language, with the same online fallback as the Organizer.

### Deutsch

- Die fünf öffentlichen Demo-Galerien, Offline-Kartenarbeitsmappen und DE/EN-Galerie-Screenshots aktualisieren.
- Enbesa näher um die Inseln einrahmen und leeres Wasser in der Arktis links und unten entfernen; Abstand zu allen Geländeflächen erhalten und Ausschnitte in der Bildfusszeile kennzeichnen.
- Deckkraft der schwarzen Anno-1800-Inselschatten reduzieren; Geländefarben und Küstenpositionen erhalten.
- Für alle Anno-117-Inseln Laufzeit-DDS verwenden und damit vertikale Striemen der Latium-Kontinentalinsel entfernen. Helligkeit und Sättigung in allen drei Anno-117-Regionen angleichen und dunkles Gelände dezenter aufhellen. Aegyptus bis zu den Geländekanten beschneiden: überschüssiges Wasser oben und rechts entfernen und die Ansicht vergrössern. Alle aufbereiteten Inselbilder lokal zwischenspeichern und bei geänderten Spieldaten erneuern. Überlappende Geländeränder in Aegyptus bei erhaltenen Küstenlinien glätten.
- Position und Massstab der Anno-1800-Karten anhand gespeicherter Inselursprünge und Geländedaten korrigieren, einschliesslich Crown Falls und Manola in der oberen rechten Ecke.
- Anleitung-Button im Save Manager ergänzen: öffnet die mitgelieferte Offline-Anleitung in der gewählten DE/EN-Sprache, mit derselben Online-Ausweichlösung wie beim Organizer.

## [v0.1.22] - 2026-11-28

### English

- Match the Organizer and Save Manager download-card structure and refresh Save Manager guide screenshots in both interface languages.
- Add a persistent DE/EN switch to the Save Manager, preserving selected saves and edits and translating dialogs and application diagnostics.
- Add a separate illustrated Save Manager beginner guide in English and German, with online/offline HTML included in the Windows package.
- Add clear Windows downloads and guides for ANNO - Save Manager to the main/game READMEs and bilingual demo landing page; refresh outdated Organizer download links.

### Deutsch

- Downloadboxen von Organizer und Save Manager gleich aufbauen und Save-Manager-Anleitungsbilder in beiden Oberflächensprachen aktualisieren.
- Gespeicherten DE/EN-Schalter im Save Manager ergänzen; Save-Auswahl und Eingaben erhalten sowie Dialoge und Anwendungsmeldungen übersetzen.
- Eigene bebilderte Save-Manager-Einsteigeranleitung auf Deutsch und Englisch ergänzen, mit Online-/Offline-HTML im Windows-Paket.
- Windows-Downloads und Anleitungen für ANNO - Save Manager in Haupt-/Spiel-READMEs und zweisprachiger Demo-Startseite hervorheben; veraltete Organizer-Downloadlinks aktualisieren.

## [v0.1.21] - 2026-11-28

### English

- Version Save Manager Windows ZIP/checksum filenames like the Organizer packages and publish only the two executable packages; retain GitHub-provided source downloads.
- Remove the deferred Anno 1404 entry from the Save Manager game selector; an older saved selection falls back to a supported game while retaining account preferences.

### Deutsch

- Save-Manager-ZIP und Prüfsumme wie die Organizer-Pakete mit Versionsnummer benennen und nur die beiden EXE-Pakete veröffentlichen; GitHub-Quellcode-Downloads bleiben verfügbar.
- Den zurückgestellten Anno-1404-Eintrag aus der Spielauswahl des Save Managers entfernen; eine früher gespeicherte Auswahl fällt unter Erhalt der Konto-Einstellungen auf ein unterstütztes Spiel zurück.

## [v0.1.20] - 2026-11-28

### English

- Publish the standalone `AnnoSaveManager.zip` with a SHA-256 checksum alongside the source and Organizer Windows packages through the existing tested release workflow.
- Preserve Windows save creation times on Python 3.11 as well as newer versions; make window-restoration tests respect the CI monitor work area.
- Block Save Manager edits while the selected Anno game is running, with a clear message and a second process check before writing.
- Enable Anno 1800 save transfers, profile renaming and player-name edits using its confirmed fields, including legacy FileDB V1 and current V2. Add name editing for every direct save in a profile folder for both games, separate remembered account roots, and canonical shared sources with independent game copies.
- Document successful EXE and in-game Anno 1800 checks for individual transfers, profile renaming, individual player names and folder-wide name edits. Record player-name save suggestions and correct output folders, with original/control checksums unchanged.

- Prepare a persistent game-selection ComboBox for Anno 117, 1800 and 1404. Clear pending selections on switching and keep unimplemented game operations disabled.

- Add a separate experimental Anno 117 Save Manager for backed-up save transfers, profile-folder renaming, optional praetor changes in all three confirmed fields, and enforced direct account/profile paths that reject nested saves and destinations. Preserve all other game-state fields and reject ambiguous player mappings. Rename profile directories directly to preserve Windows/OneDrive read-only folder attributes; use the prefilled destination name without a second input dialog. Explain nested-profile rejection in plain language, reset praetor controls after success, and open file/folder dialogs at the remembered account root discovered through Windows Documents. Match the Organizer dark/gold appearance and icon, and retain reachable window bounds and maximised state without losing the remembered account root. Include a standalone Windows development builder and bilingual test instructions.

### Deutsch

- Das eigenständige `AnnoSaveManager.zip` samt SHA-256-Prüfsumme im bestehenden geprüften Release-Workflow zusätzlich zu Quellcode- und Organizer-Windows-Paket veröffentlichen.
- Windows-Erstelldaten von Saves auch unter Python 3.11 erhalten; Fensterwiederherstellung auf der verfügbaren CI-Bildschirmfläche prüfen.
- Bearbeitung im Spielstand-Manager bei laufendem ausgewähltem Anno-Spiel mit verständlicher Meldung sperren und unmittelbar vor dem Schreiben nochmals prüfen.
- Anno-1800-Saves anhand der ermittelten Felder übertragen, Profilordner umbenennen und Spielernamen ändern; FileDB V1 und V2 unterstützen. Für beide Spiele Namen in allen direkten Saves eines Profilordners ändern, Kontoordner getrennt merken und gemeinsame Quellen mit unabhängig nutzbaren Spielkopien pflegen.
- Erfolgreiche EXE- und Anno-1800-Spieltests für einzelne Übertragungen, Profilumbenennung sowie einzelne und ordnerweite Spielernamenänderungen dokumentieren. Spielernamen als Speichervorschläge und korrekte Zielordner festhalten; Original und Kontrollkopie bleiben anhand ihrer Prüfsummen unverändert.

- Dauerhaft gespeicherte Spielauswahl per ComboBox für Anno 117, 1800 und 1404 vorbereiten. Beim Wechsel ausstehende Auswahlen leeren und noch nicht umgesetzte Spielaktionen sperren.

- Separaten experimentellen Anno-117-Spielstand-Manager zum Übertragen mit Sicherung und Umbenennen von Profilordnern ergänzen, mit optionaler Prätoränderung an allen drei bestätigten Stellen und verbindlicher Konto-/Profilstruktur. Verschachtelte Quellen und Ziele ablehnen, übrige Spielzustandsfelder erhalten und mehrdeutige Spielerzuordnungen zurückweisen. Profilordner direkt umbenennen und damit Windows-/OneDrive-Ordnerattribute erhalten; den vorausgefüllten Zielnamen ohne zweiten Eingabedialog verwenden. Unterordner-Sperre verständlich erklären, Prätorfelder nach Erfolg zurücksetzen und Datei-/Ordnerdialoge im erkannten bzw. gespeicherten Kontoordner öffnen. Dunkel-goldene Organizer-Gestaltung und Anwendungssymbol übernehmen sowie erreichbare Fensterposition, Grösse und Maximiertzustand zusammen mit dem gemerkten Kontoordner speichern. Eigenständigen Windows-Testbuild und zweisprachige Testanleitung bereitstellen.

## [v0.1.19] - 2026-11-27

### English

- Open a single available desktop Excel report directly; show a regular/demo selection only when both exist.

### Deutsch

- Einen einzelnen vorhandenen Excel-Bericht direkt aus der Desktop-App öffnen; nur bei regulärem und Demo-Bericht eine Auswahl zeigen.

## [v0.1.18] - 2026-11-27

### English

- Add direct opening of regular and demo Excel reports from the desktop app. Restore logs per game after restart, update the log window on game changes, and retain both map and stamp logs from combined updates. Use one bundled application icon for the Windows executable and main window ([#2](https://github.com/Morima79/AnnoOrganizer/issues/2)).

### Deutsch

- Reguläre und Demo-Excel-Berichte direkt aus der Desktop-App öffnen. Protokolle pro Spiel nach einem Neustart wieder anzeigen, beim Spielwechsel aktualisieren und Karten-/Stempelprotokolle gemeinsamer Aktualisierungen erhalten. Ein gemeinsames Anwendungssymbol für die Windows-EXE und das Hauptfenster verwenden ([#2](https://github.com/Morima79/AnnoOrganizer/issues/2)).

## [v0.1.17] - 2026-11-26

### English

- Replace the desktop guide with a compact illustrated beginner walkthrough using Anno 117, with matching German/English screenshots and a separate technical reference. Provide it as a bilingual HTML page linked from the demo home page and desktop app, including an offline copy in the Windows package.

- Open demo galleries from the landing page in separate tabs, with bilingual accessible link descriptions.
- Use the same sea colour inside and outside island areas in Anno 1404 maps; refresh cached maps, demo images and previews.

- Preserve the active-language highlight in the enlarged map viewer for all three map galleries.

- Avoid the artifact downloader's deprecated Node Buffer constructor by downloading the raw archive with digest validation and extracting the desktop ZIP/checksum pair with Python.

### Deutsch

- Die Desktop-Anleitung durch einen kompakten bebilderten Einstieg mit Anno 117 ersetzen, mit passenden deutschen/englischen Screenshots und einer separaten technischen Referenz. Die zweisprachige HTML-Seite ist auf der Demo-Startseite und im Programm verlinkt und liegt dem Windows-Paket auch offline bei.

- Demo-Galerien von der Startseite in eigenen Tabs öffnen und dies in zweisprachigen zugänglichen Linkbeschreibungen ankündigen.
- Innerhalb und ausserhalb der Inselbereiche in Anno-1404-Karten dieselbe Wasserfarbe verwenden; Karten-Caches, Demo-Bilder und Vorschauen erneuern.

- Die aktive Sprache in der grossen Kartenansicht aller drei Kartengalerien sichtbar hervorheben.

- Den veralteten Node-Buffer-Konstruktor beim Artefaktdownload umgehen: das Archiv mit Digest-Prüfung unverändert herunterladen und das Desktop-ZIP samt Prüfsumme mit Python entpacken.

## [v0.1.16] - 2026-11-26

### English

- Refresh all five README gallery screenshots in German and English and normalize Windows temporary paths in output-protection regression tests.

- Display the product name as ANNO - Organizer in the desktop, launchers, demo pages and package headings while retaining AnnoOrganizer technical paths and filenames.

- Use AnnoOrganizer names for configuration variables, output markers, locks, temporary folders and gallery language storage without legacy aliases.

- Stage map and stamp exports outside OneDrive, default to user temp with an optional local ANNOORGANIZER_TEMP_DIR override, and retain recovery data when cross-volume publication or rollback fails.

- Refresh bilingual README and package instructions for the published Windows app, detected first-run paths, real-data default action and optional automatic gallery opening.

### Deutsch

- Alle fünf README-Galerieaufnahmen auf Deutsch und Englisch aktualisieren und temporäre Windows-Pfade in den Regressionstests für den Ausgabeschutz normalisieren.

- Den Anzeigenamen ANNO - Organizer in Desktop-Oberfläche, Startern, Demo-Seiten und Paketüberschriften verwenden; technische Pfade und Dateinamen bleiben AnnoOrganizer.

- Konfigurationsvariablen, Spielkennungen, Sperrdateien, temporäre Ordner und Sprachspeicher der Galerien durchgehend auf AnnoOrganizer umstellen, ohne veraltete Aliase.

- Zwischenstände der Karten- und Stempelexporte ausserhalb von OneDrive erzeugen, standardmässig Benutzer-Temp mit einer optionalen lokalen ANNOORGANIZER_TEMP_DIR-Vorgabe verwenden und Rücksicherungen bei fehlgeschlagener laufwerksübergreifender Veröffentlichung erhalten.

- Zweisprachige README- und Paketanleitungen für die veröffentlichte Windows-App, erkannte Erststartpfade, echte Eingaben als Standardaktion und optionales automatisches Öffnen aktualisieren.

## [v0.1.15] - 2026-11-26

### English

- Normalize Windows short and long paths in the desktop batch regression test. Release v0.1.14 was blocked by this CI assertion; its public tag is retained without published packages.

- Add a prominent bilingual Windows package download with extraction/start instructions on the demo landing page.

- Add a saved option to open newly generated galleries after a successful desktop run or batch.

- Update usable games even when others are absent, and report skipped games and completed galleries at the end. Show setup information when none are available; retain errors for invalid configurations and failed jobs.

- Show a demo-only startup notice with the isolated destination and label demo processing explicitly in the desktop status.

- Exclude Anno 1800 account metadata at every directory depth when analysing the standard parent accounts folder.

- Create first-run desktop settings from detected installations and standard user folders, default to map generation and place new outputs under Documents/AnnoOrganizer per game. Preserve existing settings and demo isolation. Make owned stamp working copies writable so copied Windows/OneDrive read-only directory attributes do not fail generation or cleanup.

- Add one-click updates for all five galleries across all three games, with complete preflight, snapshot configurations, sequential workers, cancellation, retained partial results and a combined job report.

- Move the bundled demo action to the end and remember the selected action per game across switches and restarts.

- Match the expanded gallery menu to the dark desktop interface with light text and gold highlighting.

- Centre the arrow in a narrower gallery selector, prevent competing GUI sessions for the same preferences directory, retain last-job diagnostics and report failed browser launches.

- Join gallery opening and individual selection into one visually unified split button.

- Brighten desktop entry cursors, start browsing at resolved field paths, select installations through visible EXEs, explain time zones, lock the interface during jobs and preserve unsaved settings on cancellation/close. Add individual gallery selection and discover existing pages independently of the last run.

- Remember desktop window positions, sizes and maximized states with monitor recovery; keep About/Logs above their owner, use single-line Anno 1404 folder fields, and highlight selected tabs/language in gold without shrinking tabs.

- Build a portable Windows x64 GUI/worker package with pinned dependencies, licenses, source/resource manifests, SHA-256 checksums and extracted-EXE smoke tests; integrate it into the existing release workflow and protect internal resources against writes.

- Reserve actual output/log/cache trees across desktop and CLI processes, recover crash-stale reservations, and stage stamp galleries/caches with publication rollback and retained recovery data if rollback is blocked.

- Add a Tkinter desktop preview via `Launch.cmd --gui`, with saved/system DE/EN selection, game-specific settings/imports, temporary job configurations, responsive worker execution, cancellation, logs and output navigation. Verify worker completion against its exit code before enabling successful results.

- Add desktop settings management with LocalAppData defaults, external-file selection, path-preserving imports, unknown-key retention, backups and conflict-aware atomic saves; share CLI path resolution for unsaved settings.

- Add an isolated source-worker entry point with JSON-line events, explicit exit codes and matching-job cancellation requests; check cancellation between actions, saves, map variants and stamps, and before publication.

- Expose explicit settings-based services for all five generators; remove configuration reads on import and script subprocesses from shared execution while retaining direct CLI entry points.

- Prepare shared non-interactive execution for all three game launchers, including validated demo plans, structured stage/completion callbacks and output results. Add `--non-interactive`; retain the transitional Python script backend and document remaining GUI/worker work.

### Deutsch

- Kurze und lange Windows-Pfade im Desktop-Gesamtlauftest normalisieren. Diese CI-Prüfung verhinderte Release v0.1.14; der öffentliche Tag bleibt ohne veröffentlichte Pakete erhalten.

- Gut sichtbaren Windows-Paketdownload mit Anleitung zum Entpacken und Starten auf der zweisprachigen Demo-Startseite ergänzt.

- Gespeicherte Option zum automatischen Öffnen neu erzeugter Galerien nach erfolgreichem GUI-Lauf oder Gesamtlauf ergänzen.

- Nutzbare Spiele auch bei fehlenden anderen Spielen aktualisieren und übersprungene Spiele sowie aktualisierte Galerien abschliessend melden. Bei keinem verfügbaren Spiel einen Einrichtungshinweis anzeigen; ungültige Konfigurationen und fehlgeschlagene Aufträge bleiben Fehler.

- Nur beim Demo-Start einen Hinweis mit getrenntem Ausgabeziel anzeigen und die laufende Demo im GUI-Status eindeutig kennzeichnen.

- Anno-1800-Kontometadaten beim Auswerten des Standard-`accounts`-Ordners in jeder Verzeichnistiefe von Spielständen unterschieden.

- GUI-Ersteinstellungen aus erkannten Installationen und Standard-Benutzerordnern automatisch angelegt, Karten als Erstaktion gewählt und neue Ausgaben unter Dokumente/AnnoOrganizer pro Spiel abgelegt. Bestehende Einstellungen und getrennte Demos erhalten. Eigene Stempel-Arbeitskopien beschreibbar gemacht, damit kopierte Windows-/OneDrive-Schreibschutzattribute Verarbeitung und Bereinigung nicht verhindern.

- Aktualisierung aller fünf Galerien über alle drei Spiele mit einem Klick ergänzt: vollständige Vorprüfung, vorübergehende Konfigurationskopien, aufeinanderfolgende Worker, Abbruch, erhaltene Teilergebnisse und gemeinsamer Auftragsbericht.

- Demo-Aktion ans Ende verschoben und gewählte Aktion pro Spiel über Spielwechsel und Neustarts hinweg gespeichert.

- Aufgeklapptes Galeriemenü mit dunklem Hintergrund, heller Schrift und goldgelber Hervorhebung an die Desktop-Oberfläche angepasst.

- Pfeil im schmaleren Galerie-Auswahlbereich zentriert, konkurrierende GUI-Instanzen pro Einstellungsordner verhindert, letzte Auftragsdiagnosen gespeichert und fehlgeschlagene Browserstarts gemeldet.

- Galerieöffnung und Einzelauswahl zu einem optisch zusammengehörigen Button mit Auswahlpfeil verbunden.

- Helle Eingabecursor, Pfadauswahl ab dem aufgelösten Feldwert, Spielsuche mit sichtbaren EXEs und Zeitzonenhinweis ergänzt. Oberfläche während Aufträgen gesperrt und ungespeicherte Einstellungen beim Abbrechen/Schliessen erhalten. Einzelne Galerien auswählbar und vorhandene Seiten unabhängig vom letzten Lauf erreichbar gemacht.

- Fensterpositionen, Grössen und Maximierung mit Monitorwiederherstellung speichern; Info/Protokolle über ihrem Hauptfenster halten, einzeilige Anno-1404-Pfadfelder verwenden und gewählte Tabs/Sprache goldgelb markieren, ohne Tabs zu verkleinern.

- Portables Windows-x64-Paket für GUI und Worker mit fixierten Abhängigkeiten, Lizenzen, Quell-/Ressourcenmanifest, SHA-256-Prüfsummen und Tests der entpackten EXE ergänzt; in den vorhandenen Release-Workflow integriert und interne Ressourcen gegen Schreibzugriffe geschützt.

- Tatsächliche Ausgabe-/Log-/Cacheziele über Desktop- und CLI-Prozesse reserviert, verwaiste Reservierungen nach Abstürzen freigegeben und Stempelgalerien/-Caches mit Rücknahme fehlgeschlagener Veröffentlichungen sowie erhaltenen Wiederherstellungsdaten abgesichert.

- Tkinter-Desktop-Vorschau über `Launch.cmd --gui` mit gespeicherter/systembasierter DE/EN-Auswahl, spielspezifischen Einstellungen und Importen, temporären Auftragskonfigurationen, bedienbarer Worker-Ausführung, Abbruch, Logs und Ausgabe-Navigation ergänzt. Ergebnisse erst nach übereinstimmendem Worker-Abschluss und Exitcode als erfolgreich freigeben.

- Desktop-Einstellungsverwaltung mit LocalAppData-Standardorten, externer Dateiauswahl, Import mit unveränderten Pfadzielen, Erhalt unbekannter Schlüssel, Sicherungen und konfliktgeprüftem atomarem Speichern ergänzt; CLI-Pfadauflösung auch für ungespeicherte Werte nutzen.

- Isolierten Quellcode-Worker mit JSON-Zeilen-Ereignissen, definierten Exitcodes und auftragsbezogenem Abbruch ergänzt; Abbruch zwischen Aktionen, Saves, Kartenvarianten und Stempeln sowie vor Veröffentlichung prüfen.

- Dienste mit expliziter Konfiguration für alle fünf Generatoren ergänzt; Konfigurationszugriffe beim Import und Skript-Unterprozesse aus der gemeinsamen Ausführung entfernt. Direkte CLI-Einstiege bleiben erhalten.

- Gemeinsame nicht interaktive Ausführung für alle drei Spielstarter vorbereitet: validierte Demo-Pläne, strukturierte Schritt-/Abschlussereignisse und Ausgabeergebnisse. `--non-interactive` ergänzt; vorläufigen Python-Skript-Backend und offene GUI-/Worker-Arbeiten dokumentiert.

## [v0.1.13] - 2026-11-24

### English

- Unify enlarged map images across all three games with a shared zoom/download dialog, DE/EN controls and the same Back/Forward behaviour as stamp viewers. Preserve filters and native PNG links; add viewer regressions.

### Deutsch

- Karten-Grossansichten aller drei Spiele durch einen gemeinsamen Zoom-/Download-Dialog mit DE/EN und derselben Zurück-/Vorwärts-Navigation wie bei Stempeln vereinheitlicht. Filter und normale PNG-Links erhalten; Laufzeittests ergänzt.

## [v0.1.12] - 2026-11-24

### English

- Display Excel statistics as grouped integers and seeds without grouping. Add three downloadable demo workbooks and offline ZIPs with linked map images, bilingual demo links and README documentation.

- Make both stamp image dialogs participate in browser Back/Forward navigation without changing gallery URLs or filters.

- Preserve map search, filters, sorting and profile selection when returning from a map image in all three games. Document the unverified gameplay meaning of Anno 1800's stored Dockworkers setting.

### Deutsch

- Excel-Kennzahlen als Ganzzahlen mit Tausendertrennzeichen und Seeds ohne Trennzeichen formatiert. Drei Demo-Arbeitsmappen und Offline-ZIPs mit verknüpften Kartenbildern, zweisprachigen Demo-Links und README-Hinweisen ergänzt.

- Bilddialoge beider Stempelgalerien mit Browser-Zurück/Vorwärts bedienbar gemacht; Galerieadresse und Filter bleiben erhalten.

- Suche, Filter, Sortierung und Profilwahl beim Zurückkehren vom Kartenbild in allen drei Spielen erhalten. Nicht bestätigte Spielwirkung der gespeicherten Anno-1800-Einstellung Hafenarbeiter dokumentiert.

## [v0.1.11] - 2026-11-24

### English

- Capture all five demo galleries in German and English in the background; use matching screenshot languages and uniform 360-pixel previews throughout the eight READMEs.

- Unify stamp-header totals for Anno 117 and 1800, counting exported stamps and represented regions with one border per badge in both languages.

- Select demo saves with settled campaigns containing population and residences for all three games; refresh all five README screenshots and document the verified capture workflow. Read Anno 1800 residence population independently of missing or differing profile totals, with explicit source labels and discrepancy notes.

- Use verified game-specific DE/EN setting headings and enum labels for all three games, preserving contextual meanings and unknown raw values. Correct Anno 117 setup island-size IDs separately from generated geometry and Anno 1800 mainly-small/medium/large island labels. Document text IDs, datasets and limitations.

- Scope save counts, dates, playtime records and older-save warnings to individual campaigns in all three games. Variant summaries and Excel map sheets show campaign/file totals and summed campaign playtime, avoiding cross-campaign comparisons.

- Keep 117/1800 campaign histories in one map variant based on readable map options, eliminating repeated current dates/statistics across patch-driven variants. Default to newest save first and add an unconditional back-to-top link to every map card.

- Unified the 117/1800 map catalogue, cards, seed lists and controls. Fixed statistics-card search, mode filters, counts and profile return navigation; aligned controls and placed finances before population/residences in all three games. Documented map-variant grouping and added catalogue runtime regressions.
- Added latest-save population, wealth, supported balance, residence, ship and settled-island statistics for all three games. Compact, initially collapsed bilingual groups keep details and save history out of the summary; uncertain values show “not available”. Excel includes a current-campaign worksheet. Added source/limitation documentation and regression coverage.

### Deutsch

- Alle fünf Demo-Galerien im Hintergrund auf Deutsch und Englisch aufgenommen; passende Bildsprachen und einheitliche 360-Pixel-Vorschauen in allen acht READMEs eingebunden.

- Stempel-Header für Anno 117 und 1800 vereinheitlicht: Gesamtzahl der Stempel und vertretenen Regionen mit genau einem Rahmen pro Anzeige in beiden Sprachen.

- Für alle drei Spiele Demo-Saves mit besiedelten Partien, Bevölkerung und Wohnhäusern ausgewählt, alle fünf README-Screenshots erneuert und den geprüften Aufnahmeweg dokumentiert. Anno-1800-Wohnhausbevölkerung unabhängig von fehlenden oder abweichenden Profil-Gesamtzählern ausgelesen, mit klarer Quellenbezeichnung und Abweichungshinweis.

- Geprüfte spielbezogene DE/EN-Einstellungsnamen und Enum-Texte für alle drei Spiele eingebunden; kontextabhängige Bedeutungen und unbekannte Rohwerte bleiben getrennt. Anno-117-Setup-Inselgrössen separat von erzeugter Geometrie und Anno-1800-Inselgrössen mit «Mehrheitlich …» korrigiert. Text-IDs, Datasets und Grenzen dokumentiert.

- Save-Anzahl, Zeitpunkte, Spielzeitrekorde und Hinweise auf ältere längere Saves in allen drei Spielen pro Partie zugeordnet. Varianten und Excel-Kartenblätter zeigen Gesamtsummen statt irreführender Vergleiche unterschiedlicher Partien.

- Partiehistorien in 117/1800 anhand verständlicher Kartenoptionen zusammengefasst; dadurch keine mehrfach kopierten aktuellen Daten/Kennzahlen in technischen Patch-Varianten. Neueste Saves standardmässig zuerst und sichtbaren Nach-oben-Link in jeder Kartenkachel ergänzt.

- Kartenkatalog, Kartenaufbau, Seed-Listen und Bedienung von 117/1800 vereinheitlicht. Suche, Modusfilter, Trefferzahlen und Profilrücksprung bei Kennzahlenkarten repariert; Bedienelemente bündig ausgerichtet und Geld in allen drei Spielen vor Bevölkerung/Wohnhäusern angeordnet. Variantenbildung dokumentiert und Laufzeittests für den Katalog ergänzt.
- Spielstandauswertung aller drei Spiele um Bevölkerung, Vermögen, unterstützte Bilanzwerte sowie Wohnhaus-, Schiffs- und Inselzahlen des neuesten Saves erweitert. Kompakte, zunächst geschlossene zweisprachige Gruppen bündeln Details und Save-Historie; unsichere Werte erscheinen als «nicht verfügbar». Excel enthält ein Blatt mit aktuellen Partieständen. Datenquellen, Grenzen und Regressionstests ergänzt.

## [v0.1.10] - 2026-11-23

### English

- Renamed the project to AnnoOrganizer and updated repository, release and GitHub Pages links, launcher labels and all five demo galleries. Future release archives use `AnnoOrganizer-<version>.zip`; existing settings, output markers and stored language preferences remain compatible.

### Deutsch

- Projekt in AnnoOrganizer umbenannt und Repository-, Release- und GitHub-Pages-Links, Startertexte sowie alle fünf Demo-Galerien angepasst. Künftige Release-Archive heissen `AnnoOrganizer-<Version>.zip`; bestehende Einstellungen, Ausgabekennungen und gespeicherte Sprachwahl bleiben kompatibel.

## [v0.1.9] - 2026-11-22

### English

- Anno 117 stamp CDLC detection now preserves cosmetic asset-group provenance. Ambrosian and Celtic forest floors are correctly identified as CDLC02, even with base-game graphics paths; regression tests cover both floors, selected skins and base-game replacements.

### Deutsch

- CDLC-Erkennung der Anno-117-Stempel um die Herkunft aus kosmetischen Assetgruppen ergänzt. Ambrosianischer und Keltischer Wald werden trotz Grundspiel-Grafikpfaden korrekt als Blütezeit (CDLC02) erkannt; Regressionstests decken beide Waldflächen, gewählte Skins und Grundspiel-Ersatzflächen ab.

## [v0.1.8] - 2026-11-22

### English

- Removed the separate rectangular background from the collapsible profile playtime section in map galleries and refreshed the Anno 117 and Anno 1800 preview screenshots at a consistent width.

### Deutsch

- Separate rechteckige Hintergrundfläche des einklappbaren Bereichs «Spielzeit pro Profil» in den Kartengalerien entfernt und die Vorschau-Screenshots für Anno 117 und Anno 1800 mit einheitlicher Breite aktualisiert.

## [v0.1.7] - 2026-11-22

### English

- Aligned visible logo tops with DE/EN buttons in a compact shared header row across all five galleries, including narrow screens; original logo assets are preserved.
- Localised the demo landing page using the shared DE/EN resources and stored language choice, including navigation links, footer and metadata.
- Added a step-local Pages runtime adapter that replaces the deprecated built-in `punycode` import with the unchanged MIT-licensed userland implementation; checksums and regression tests keep other warnings visible.

### Deutsch

- Sichtbare Logo-Oberkanten und DE/EN-Buttons in allen fünf Galerien in einer kompakten gemeinsamen Kopfzeile bündig ausgerichtet, auch auf schmalen Bildschirmen; Original-Logos bleiben erhalten.
- Demo-Startseite einschliesslich Navigationslinks, Fusszeile und Metadaten an die gemeinsamen DE/EN-Ressourcen und gespeicherte Sprachwahl angebunden.
- Auf den Pages-Deploy-Schritt begrenzten Laufzeitadapter ergänzt: Die veralteten `punycode`-Imports verwenden die unveränderte Userland-Implementierung mit MIT-Lizenz; Prüfsummen und Regressionstests sichern die Korrektur ab, andere Warnungen bleiben sichtbar.

## [v0.1.6] - 2026-11-22

### English

- Added DE/EN switching to all five galleries, with embedded central language resources, preserved filters and image views, bilingual demo snapshots, documentation and localisation tests.
- Updated Pages, release and test actions to versions using Node.js 24, including the nested Pages artifact upload, to remove Node.js 20 deprecation warnings.

### Deutsch

- DE/EN-Umschaltung für alle fünf Galerien mit eingebetteten zentralen Sprachressourcen, erhaltenen Filtern und Bildansichten, zweisprachigen Demo-Seiten, Dokumentation und Übersetzungstests ergänzt.
- Pages-, Release- und Test-Actions auf Versionen mit Node.js 24 aktualisiert, einschliesslich des indirekten Pages-Artefakt-Uploads, um die Node.js-20-Abkündigungswarnungen zu beheben.

## [v0.1.5] - 2026-11-22

### English

- Unified map and stamp gallery typography, including page and card headings, through the shared templates.
- Refreshed all five screenshots and aligned their preview widths in both READMEs.

### Deutsch

- Schriftbild der Karten- und Stempelgalerien einschliesslich Haupt- und Kartentiteln über die gemeinsamen Vorlagen vereinheitlicht.
- Alle fünf Screenshots erneuert und ihre Vorschaubreiten in beiden Readmes angeglichen.

## [v0.1.4] - 2026-11-21

### English

- Fixed Windows temporary-path comparisons in configuration tests for GitHub runners using short user directory names.
- Added optional separate report, stamp and log output directories for external per-game settings; demo outputs remain isolated.
- Refreshed all five gallery screenshots in the German and English READMEs to show the shared layout, game logos and current colour themes.

### Deutsch

- Windows-Pfadvergleiche in Konfigurationstests für GitHub-Runner mit kurzen Benutzerordnernamen korrigiert.
- Optionale getrennte Ausgabeordner für Auswertungen, Stempel und Protokolle bei externen Spieleinstellungen ergänzt; Demo-Ausgaben bleiben getrennt.
- Alle fünf Galerie-Screenshots in den deutschen und englischen Readmes auf das gemeinsame Layout mit Spiel-Logos und aktuellen Farbthemen aktualisiert.

## [v0.1.3] - 2026-11-21

### English

- Simplified both stamp gallery footers to show only the last update date and time.
- Added shared map and stamp page templates with backgrounds inspired by each game's interface. Each game remains independently usable through synchronised template copies.
- Changed Anno 1404 to a light parchment theme and removed operational file-status messages from gallery pages.
- Removed separate logo panels so logos blend into map backgrounds and stamp gallery headers. Added template maintenance guides and a command to synchronise standalone copies and refresh existing demo frames.

### Deutsch

- Beide Stempelgalerie-Fusszeilen zeigen nur noch den Stand mit Datum und Uhrzeit.
- Gemeinsame Karten- und Stempelvorlagen mit an die Spieloberflächen angelehnten Hintergründen ergänzt. Synchronisierte Vorlagenkopien erhalten die eigenständige Nutzbarkeit jedes Anno-Ordners.
- Anno 1404 auf eine helle Pergamentoptik umgestellt und technische Dateistatusmeldungen aus den Galerien entfernt.
- Separate Logo-Flächen entfernt: Logos fügen sich in Kartenhintergründe und Stempel-Banner ein. Vorlagenpflege dokumentiert und einen Befehl zum Synchronisieren der eigenständigen Kopien sowie Aktualisieren der Demo-Seiten ergänzt.

## [v0.1.2] - 2026-11-21

### English

- Restored the game logos for Anno 117, Anno 1800 and Anno 1404 in the gallery exporters and all five online demo galleries. The logos are now bundled with the tools and included in the release ZIP.
- Added linked test, latest-release and demo badges to all German and English READMEs.
- Moved detailed publishing instructions into separate English and German guides under `docs/`.
- Added this bilingual changelog. Tagged releases now use the matching changelog entry as their release description, with checks for missing or ambiguous entries.

### Deutsch

- Die Spiel-Logos für Anno 117, Anno 1800 und Anno 1404 sind in den Galerie-Werkzeugen und allen fünf Online-Demos wieder enthalten. Die Logos werden mit den Werkzeugen und in der Release-ZIP mitgeliefert.
- Verlinkte Badges für Tests, die aktuelle Release-Version und die Demo-Seite in allen deutschen und englischen Readmes ergänzt.
- Ausführliche Veröffentlichungsanleitungen in separate deutsche und englische Anleitungen unter `docs/` verschoben.
- Dieses zweisprachige Changelog ergänzt. Getaggte Releases verwenden jetzt den passenden Changelog-Eintrag als Beschreibung; fehlende oder mehrdeutige Einträge werden erkannt.

## [v0.1.1] - 2026-11-21

### English

- Added automatic release ZIP creation and SHA-256 checksums after successful Windows tests on Python 3.11 and 3.14.
- Published a GitHub Pages landing page with three map galleries and two stamp galleries from the bundled demos.
- Added validation for public demo image links and local machine paths, plus online demo links in the READMEs.

### Deutsch

- Automatische Release-ZIPs und SHA-256-Prüfsummen nach erfolgreichen Windows-Tests mit Python 3.11 und 3.14 ergänzt.
- GitHub-Pages-Startseite mit drei Karten- und zwei Stempelgalerien aus den mitgelieferten Demos veröffentlicht.
- Prüfungen für Bildverweise und lokale Rechnerpfade sowie Online-Demo-Links in den Readmes ergänzt.

## [v0.1.0] - 2026-11-21

### English

- First public release: independent Windows tools for Anno 117, Anno 1800 and Anno 1404, including Venice and History Edition.
- Map galleries and Excel savegame reports for all three games; stamp galleries and blueprint PNGs for Anno 117 and Anno 1800.
- Bundled demo saves and stamps, configurable paths, automatic installation detection, screenshots, and German/English READMEs.

### Deutsch

- Erste öffentliche Version: eigenständig verwendbare Windows-Werkzeuge für Anno 117, Anno 1800 und Anno 1404 einschliesslich Venedig und History Edition.
- Kartengalerien und Excel-Spielstandauswertungen für alle drei Spiele; Stempelgalerien und Bauplan-PNGs für Anno 117 und Anno 1800.
- Demo-Spielstände und Stempel, einstellbare Pfade, automatische Installationserkennung, Screenshots und deutsche/englische Readmes.
