# Gemeinsame Galerie-Vorlagen

[English](gallery-templates.md) · [Deutsch](gallery-templates.de.md) · [README](../README.de.md)

Anno-1404-Endlosspiele zeigen eine eigene Gruppe für Siegbedingungen in den gespeicherten Einstellungen. Die Auswahl wird aus der aktiven Siegquest (benutzerdefiniert oder Vorgabe) und ihren gepackten Laufzeit-Unterquest-IDs ermittelt und mit geprüften Quest-GUIDs und Zielmengen verknüpft. Blosse Auftragsvorlagen und unvollständige alte VC-Felder belegen keine Auswahl. Fehlende, widersprüchliche oder unbekannte Verknüpfungen bleiben als nicht verfügbar erkennbar. Kampagnen und Szenarien übernehmen keine Endlosspiel-Bedingungen. Die History-Edition-Demo enthält alle zehn Menübedingungen, einschliesslich 30 Metropolen-Aufträgen.

Anno 1404 verwendet optional die originalen Inselvorschau-PNGs einer erkannten Installation. Falls die automatische Erkennung scheitert, kann `game_data` auf den Spielordner oder `maindata` zeigen. Gespeicherte Positionen, Drehungen und Küsten bleiben massgebend; bei fehlenden oder nicht lesbaren Vorschauen bleiben die Höhenkartenfarben erhalten. Die festen Inselvorschauen können vorbereitete Kampagnengebäude enthalten und zeigen nicht den aktuellen Bebauungsstand. Die mitgelieferte Demo behält immer die Darstellung aus dem Höhenraster ohne Installation. `map_style: "heightmap"` erzwingt diesen Weg auch bei normalen Exporten; Standard ist `auto`. Archiv-Fingerabdrücke erneuern bei Grafik- oder Stilwechseln nur den Kartenrendering-Cache. [Vergleich mit und ohne Inselgrafiken](../anno1404/README.de.md#inselgrafiken).

## Inselzählung und verfügbare Ressourcen

Alle drei Kartengalerien behalten die kompakte Kartenbilderübersicht. Darunter liegt
der standardmässig eingeklappte Bereich «Inseln & Ressourcen» mit grossen interaktiven
Karten und jeweils anschliessender zweispaltiger Inselliste (einspaltig auf schmalen Ansichten).
Nur bestätigt bebaubare Inseln/Baugebiete erscheinen in Liste und Regionsübersicht;
Deko-, nicht bebaubare und offene Flächen sind ausgeschlossen. Ganze Inselboxen und
Kartenumrisse wählen einander aus. Die Regionsübersicht gibt es nur in Anno 117 und
1800; Anno 1404 zeigt die Ressourcen je Insel.

Eine Checkbox zwischen interaktiver Karte und Ressourcenliste begrenzt Liste,
Inselzahlen, Ressourcen-Mausover und Regionsübersicht auf eigene Inseln. In 1404
bleiben gemeinsam besetzte Inseln enthalten, wenn der gesteuerte Spieler dort ein
Hauptkontor hat. Massgebend sind gespeicherte Besitzer-IDs, keine Namensvergleiche.
Der Filter startet deaktiviert und bleibt beim Sprachwechsel und Vergrössern erhalten.

Eingeklappte Boxen zeigen links ausgerichtete
Ressourcen-Icons unter dem Titel. Beim Überfahren einer Insel erscheint eine
einspaltige Ressourcenliste neben dem Mauszeiger, mit Seitenwechsel am Kartenrand.
Jeder Ressourcenname trägt ein Original-Icon. Interaktive Karten zeigen unabhängig von den Markierungsschaltern
keine Spielerfähnchen. «Interaktive Karte vergrössern» erhält Inselzahlen, Auswahl und
Ressourcen-Mausover; beim Schliessen kehrt dieselbe Karte in den Ressourcenbereich zurück.
Normale Kartenbilder öffnen weiterhin die PNG-Grossansicht. Technische Pfade, IDs und Koordinaten
bleiben unsichtbar. Dies ersetzt keine Siedlungsstatistik oder Produktionsfreischaltung.

Sichtbare Kartenbeschriftungen und Ressourcen-Kopfzeilen zählen nur bebaubare Gebiete
und die davon aktuell freien Gebiete. Anzeigenamen belegen keine Belegung: Moderne
Saves verwenden die aktuelle Besitzerzuordnung, bei den mitgelieferten Demos gegen
bestehende Kontore geprüft; 1404 verwendet bestehende Hauptkontore. Leere Gebiete ohne
Objektanker gelten erst als frei, wenn alle belegten Gebiete zugeordnet sind. Die
gespeicherte Anno-117-Vulkanrolle 7 mit bestätigter regulärer Baufläche ist bebaubar
und behält ihre gespeicherten Ressourcen.

In allen drei Spielen stehen der erste gespeicherte Inselname und sein Spieler
mit der Inselnummer in der Titelzeile; weitere Angaben stehen darunter. Anno 1404 nennt
alle durch ein bestehendes Hauptkontor belegten Besitzer und einen Inselnamen
entsprechend der normalen Inselanzeige im Spiel: Der gespeicherte Name des
gesteuerten Spielers hat Vorrang. Sonst gewinnt die Siedlung mit den meisten
Einwohnern; sind alle Einwohnerzahlen null, zählt die grösste gespeicherte
Gebäudeliste. Bei Gleichstand gewinnt die kleinere numerische Spieler-ID.
Damit bleiben auch Namen rein fremder Inseln sichtbar. `m_CurPlayerID` und ein
aktiver menschlicher Teilnehmer identifizieren den gesteuerten Spieler. Inselname und
zugehöriger Spieler stehen mit der Inselnummer in der Titelzeile; weitere Besitzer
erscheinen darunter ohne ihre separaten Siedlungsnamen. Durch Saatgut
ergänzte Fruchtbarkeiten tragen in allen Ansichten den originalen Saatgutsack als
Itemtyp-Kennzeichen. Das Fragezeichen mit der Bezeichnung «Saatgutplatz» erscheint nur
bei aktueller Wildcard-Fruchtbarkeit (18); die ursprüngliche Wildcard allein genügt
nicht. Freie und belegte Saatgutplätze stehen in der Icon-Zeile, der aufgeklappten
Liste und der Karten-Mausover-Liste immer nach den natürlichen Fruchtbarkeiten.
Anno 117 ordnet umbenannte Inseln über den nativen Textschlüssel der
Laufzeit-Gebiets-ID dem gespeicherten DisplayText zu. Ohne passenden Anzeigetext
bleibt der ursprüngliche Inselname erhalten. Text- und Regionsreihenfolge sowie
der angezeigte ursprüngliche Name werden nicht zur Zuordnung verwendet.

Bei Anno 117 werden die zwei Little-Endian-Bytes der Laufzeit-Gebiets-ID mit
FNV-1a-64 gehasht und um `0x9e3779b9` ergänzt. Für Inseltext-Kontext 0 folgt
`(0xa8c7f832c651b37e + (seed << 6) + (seed >> 2)) ^ seed` mit UInt64-Überlauf.
Die Konstante enthält den nativen Hash des acht Byte grossen Null-Kontexts und
`0x9e3779b9`. Dies wurde am
05.12.2026 anhand der installierten EXE und unabhängiger Vorher-/Nachher-Umbenennungen
in Latium, Albion und Aegyptus geprüft. Angezeigt wird ausschliesslich `DisplayText`
aus `MetaGameManager/MetaUserGeneratedTextManager/UserGeneratedTexts`; ungefilterter
`RawText` ersetzt keinen fehlenden Anzeigetext.

`shared/anno_island_inventory.py` verbindet gespeicherte Zuweisungen mit den getrennten
Modellbelegen in `templates/island_rules.json` (Belegstand 05.12.2026). Der Katalog
enthält keine persönlichen Saves, Archivpfade oder Laufzeitbesitzer. Unbekannte Modelle
und unvollständige Zuweisungen bleiben intern offen. Er ersetzt weder die gesamte
Engine-Platzierungsprüfung noch sichert er beliebige Mods ab.

Anno 117 schliesst auf der Kontinentalinsel Caecilias festes Händlergebiet (Gebiet 2)
aus und behält das Spielergebiet (Gebiet 1). In Aegyptus zählt es tatsächliche Baugebiete, ohne Geländecontainer, Hintergrund
und die belegten verstreuten Restflächen. Das reine Lieferprojekt ist keine normale
Siedlung. Bergzugänge besitzen keine feste Erzart; gespeicherte Gebietsvorkommen
beschreiben die Ressourcenverfügbarkeit. Anno 1800 erhält Taborimes getrennte Spieler-
und NPC-Flächen sowie die Sondererschliessung der Arktisplateaus; bekannte Storyfreigaben
bleiben bezeichnet. Anno 1404 trennt exklusive NPC-Inseln von neutralen Orten auf
Spielerinseln und berücksichtigt die Vulkan-Gründungsbelege. Die Hexeninsel in
Szenario 21 bleibt offen; Mission 07 und Szenario 04 behalten ihre abweichenden Belege.

Kapitel 7 trennt Hildegards und Al Zahirs Händlerinseln von den bebaubaren Inseln
mit Alchemistenturm, Assassinenfestung und Altem Baum. Die gezielten Modellregeln
berücksichtigen Kampagnenrollen, originale Küstenbaulinien, feste Sperrflächen und
aktuelle Kontore. Resource_cave (602) bleibt ein Pelztiervorkommen, wenn ein
unberührter unbegrenzter Platz keine Objektüberschreibung speichert. Bestätigt leere
Ressourcenlisten werden ausdrücklich bezeichnet.

Die modernen Leser verwenden den belegten Normal-/0-Default nur bei vorhandener
Type-Hülle. Fehlende optionale Konfigurationen werden nicht pauschal ergänzt.
Alte Vorschaumetadaten werden um die neuen Angaben erneuert; die Kartengeometrie
bleibt erhalten. Ressourcen-GUIDs stammen aus den gespeicherten Ergebnissen, nicht
aus Generatorpools. Unvollständige Mehrgebietszuordnungen bleiben offen, statt
Ressourcen ungeprüft auf alle Gebiete zu kopieren.

Desktop-Pakete enthalten die drei aktiven Anno-1404-Editionslogos. Der Builder bereitet die Logos von Grundspiel und Venedig mit demselben Layout, denselben Pixeln und denselben Farbprofilen wie der Galerierenderer auf. Die hochauflösenden Quellen und das frühere einzelne `anno1404/docs/images/game-logo.png` bleiben im Repository erhalten.

Anno-1800-Varianten werden zuerst nach aktuellem Quellstamm und vollständigem relativem Save-Ordner getrennt; erst innerhalb dieses Ordners werden Partieverläufe und Kartenoptionen gruppiert. Gleiche Seeds oder Partie-IDs in unterschiedlichen Ordnern bleiben getrennt. Das Verschieben eines Saves kann Varianten erzeugen oder entfernen und ihre laufenden Galerienummern verändern. Kennzahlen und Save-Verläufe verwenden dieselbe Ordnergrenze.

Jede Anno-1800-Variante verwendet für sämtliche Kartenvorschauen ausschliesslich ihren neuesten lesbaren Save, geordnet nach dem gespeicherten Änderungszeitpunkt. Ein neuerer lesbarer Save gewinnt auch mit weniger Regionen oder ohne Kartendaten. Fehlende Regionen werden nicht aus älteren Saves, anderen Partien oder anderen Ordnern ergänzt. Nur eine unlesbare Datei erlaubt den Versuch mit dem nächstälteren Save. Geometriecaches sind an den tatsächlichen Dateifingerabdruck gebunden; die Kartenbildkennung enthält die Ordnergrenze.

Anno 1800 vergleicht zusätzlich die gespeicherte Geometrie jedes einzelnen Saves: regionale Kartenmasse sowie Inseldateien, Positionen und Vierteldrehungen, normalisiert hinsichtlich Windows-Pfaden und Elementreihenfolge. Besitzstände, Gebäude, Farben, Bevölkerung und Save-Dateinamen beeinflussen diesen Vergleich nicht. Widersprüche in einer gemeinsamen Region erzeugen getrennte Varianten, auch innerhalb derselben Partie. Später freigeschaltete Regionen allein teilen ein Layout nicht auf, wenn die bekannte Geometrie genau eine passende Alternative bestimmt. Weiterhin mehrdeutige Teilkarten, die zu mehreren widersprüchlichen Alternativen passen, und nicht verfügbare Geometrie bleiben getrennt, statt eine Zuordnung zu raten. Der Vergleich ergänzt keine Vorschauen: Dafür bleibt der einzelne neueste lesbare Save massgeblich. Die Dateifingerabdrücke werden intern zwischengespeichert; Kennzahlen und Kartenbildkennungen berücksichtigen die entstandene Geometriegruppe.

Historische Werte aus `CorporationProfile/SavegameHistory/[]/Changelist` liefern zusätzliche Belege für Teilstände derselben Partie im selben Ordner. Kompatible Gruppen dürfen zusammenfallen, wenn ein historischer Build bekannt ist, alle Saves jeder Gruppe denselben Aktivierungsstatus für Aufstieg der Neuen Welt aufweisen, sämtliche gemeinsamen regionalen Fingerabdrücke übereinstimmen und sich die Layouts überlappen. Bei ungeklärter Geometrie bleibt die bisherige Geometriegruppierung erhalten. Eine bestehende Geometriegruppe wird nie allein durch eine DLC-Aktivierung aufgeteilt. Der früheste bekannte historische Build gilt nicht automatisch als ursprüngliche Generatorversion. Alte Scan-Caches ergänzen diese Angaben beim nächsten normalen Scan durch Lesen der Save-Header; unveränderte Dateien verwenden danach den Cache. Fehlende Vorschauregionen, einschliesslich eines abgeschlossenen Kampagnenprologs, bleiben weiterhin ohne Ergänzung.

Nach erfolgreicher Aktualisierung löschen alle drei Kartenexporter PNGs direkt in `map-images/`, die die neue Galerie nicht mehr verlinkt, einschliesslich veralteter Besitzvarianten. Beide Stempelexporter löschen zuvor registrierte, nicht mehr verwendete PNGs und Vorschaubilder, statt sie zu archivieren. Bestehende Backups, fremde Dateien und Stempelquellen bleiben erhalten. Bei einem Fehler beim Übernehmen wird die vorherige Ausgabe wiederhergestellt; temporäre Rückfallkopien werden nach Erfolg entfernt.

Kartenbildnamen sind der logischen Kartenvariante und Region zugeordnet; Besitzansichten erhalten feste Namenszusätze. Save-Dateinamen, Besitzänderungen, Renderer-Versionen und die Katalogreihenfolge ändern diese Zuordnung nicht. Der lokale Berichtscache speichert sie in `map-image-names.json`; beim ersten Aktualisieren werden vorhandene passende PNG-Namen übernommen. Lässt sich kein altes Bild zuordnen, wird einmalig ein dauerhafter Name vergeben. Stempel-PNGs behalten ihre Pfade aus Region, Ordner und Name. Vorhandene Vorschaunamen bleiben erhalten; neue Vorschaubilder verwenden den PNG-Pfad statt der Bibliotheksposition. Identische Bilddateien werden nicht erneut übernommen; Zeitstempel und Dateiidentität bleiben erhalten. Geänderte Bilder aktualisieren denselben Pfad; OneDrive kann davon weiterhin Versionen behalten. Nur nicht mehr verwendete Bilder werden entfernt. Den lokalen Cache erhalten, damit übernommene Kartennamen bestehen bleiben.

Galerieausgaben enthalten nur HTML, Excel und die benötigten Bilder. Scan-, Karten- und Statistikbestände, `inventory.json`, `footprints.json`, Ressourcen-Caches und Sperrdateien liegen unter `%LOCALAPPDATA%/AnnoOrganizer/cache/<spiel>/`, getrennt nach Galerieart und Ausgabeziel. Bisherige interne Dateien werden nach erfolgreicher Erzeugung übernommen; fremde Benutzerdateien bleiben erhalten.

Reservierte Kartenbildnamen verwenden einen Prozessindex statt bei jeder Vergabe sämtliche gespeicherten Namen zu durchsuchen. Doppelte Cache-Zuordnungen, einschliesslich unterschiedlicher Windows-Schreibweisen, und belegte Ersatznamen erhalten getrennte stabile Namen. Alte Bildnamen werden nur übernommen, wenn sie eine Datei direkt in `map-images/` bezeichnen.

Die fünf Galerien verwenden zwei zentral gepflegte Seitenvorlagen:

| Galerie | HTML | Farben und Layout |
|---|---|---|
| Karten | [map_gallery.html](../templates/map_gallery.html) | [map_gallery.css](../templates/map_gallery.css) |
| Stempel | [stamp_gallery.html](../templates/stamp_gallery.html) | [stamp_gallery.css](../templates/stamp_gallery.css) |
| Demo-Startseite | [demo_index.html](../templates/demo_index.html) | Seitenstil in der Vorlage, gemeinsames Schalter-CSS |

Der gemeinsame Renderer [anno_gallery.py](../shared/anno_gallery.py) setzt den Seitenrahmen, das Logo und das Farbthema zusammen. Anno 117 und 1800 teilen zusätzlich den vollständigen Katalog in `templates/map_catalog.html`, die Laufzeit `map_catalog.js` und den Karten-/Seitenrenderer `anno_map_catalog.py`. Die Exporte liefern spielbezogene Karten und Detailwerte. Alle drei Kartengalerien verwenden nun `templates/map_catalog.js` für Suche, exakte Profilwahl, Sortierung, Trefferzahl und Verlauf; `templates/map_grid.html` und `map_grid.css` erhalten das 1404-Kartenraster. Die Profilranglisten teilen sich `templates/profile_ranking.html`. Anno 1404 behält sein Gelände-Kartenraster und den Editionsfilter und verwendet denselben Rahmen, dieselben Farbressourcen und Kennzahlengruppen. Bilder, CSS und Logo werden wie bisher lokal eingebunden; für die erzeugte Galerie ist kein Webserver erforderlich.

Karten- und Stempelgalerien verwenden einheitlich `system-ui, sans-serif`, einschliesslich Haupt- und Kartentiteln. Haupttitel teilen sich Schriftgrösse, Gewicht und Zeilenhöhe. Die README-Vorschauen stehen in einer gemeinsamen Tabelle mit einheitlich 360 Pixel breiten Bildern; neue Screenshots werden mit 1264 Pixel Bildbreite aufgenommen (1280 Pixel Browserbreite einschliesslich Scrollleiste).

Logo und DE/EN-Schalter stehen in einer gemeinsamen, oben bündigen Zeile. Der Renderer berechnet den sichtbaren Alphabereich des Logos und blendet transparente Ränder nur im Layout aus; die hochauflösenden Quelldateien bleiben unverändert. Sofern dies die Dateigrösse reduziert, werden eingebettete Logos mit Lanczos-Filterung auf höchstens die doppelte Anzeigeauflösung verkleinert und als verlustfrei komprimierte PNGs mit Alphakanal gespeichert; Transparenz und Offline-Nutzung bleiben erhalten. Auf schmalen Bildschirmen verkleinert sich das Logo, während die Sprachbuttons erreichbar bleiben. Anno 1404 zeigt drei Logos in der Reihenfolge Grundspiel, Venedig und History Edition. Für Venedig und die kompakte History Edition werden die mit Pillow bereinigten, zugeschnittenen Fassungen verwendet; auf schmalen Bildschirmen verkleinern sich alle drei Logos gemeinsam. [Vorschau des kompakten Kopfbereichs](images/gallery-header.jpg).

Beide Stempelgalerien verwenden gemeinsam `shared/anno_stamp_catalog.py`, `templates/stamp_catalog.html`, `stamp_card.html`, `stamp_filters.json` und `stamp_catalog.js`. Die JSON-Datei beschreibt die unterschiedlichen Filter: Ceres/CDLC für 117 sowie DLC, Traktoren, Silos, Strom, Rathaus/Handelskammer und Geometrie für 1800. Suche, Regions-/Ordnerwahl, Kartenaufbau und Dialogbedienung sind gemeinsam. `templates/gallery_catalog.js` stellt Textsuche, Sichtbarkeit und abgesicherten Verlaufszugriff für alle fünf Galerien bereit. Die Spielexporte liefern nur Fachdaten; ihre Werkzeugordner enthalten keine HTML-/CSS-/JavaScript-Vorlagen mehr.

Beide Stempel-Header zeigen die ungefilterte Gesamtzahl der exportierten Stempel und die Anzahl Regionen, aus denen diese Stempel stammen. Der gemeinsame Renderer ermittelt die Zahlen aus den Karten; gemeinsame `stamp-totals`-Stile geben jeder Anzeige genau einen Rahmen. Übersetzungsfelder erhalten keine eigenen Rahmen.

Stempel-PNGs verwenden für beide Spiele `shared/anno_stamp_blueprint.py`. Die explizite Spielkennung erhält die Bahn- und Feldfarben sowie Feldbeschriftungen von Anno 1800 und die jeweiligen Linienbreiten. Der Quell-Prüfwert des gemeinsamen Renderers gehört zu beiden Bildcache-Fingerprints. `shared/anno_stamp_export.py` prüft die Pfade der Stempelverarbeitung und entfernt veraltete registrierte Bilder nur innerhalb der erzeugten Bibliothek; Backups und fremde Dateien bleiben erhalten. Alle drei Kartenexporter verwenden `publish_map_report` in `shared/anno_output_transaction.py`; Anno 1800 behält sein separat einstellbares Excel-Ziel. Desktop-Pakete enthalten die Spiellogos, aber keine nur für die READMEs benötigten Galerie-Screenshots.

Galerie-Sprachkataloge werden je unterschiedlichem Dateiinhalts-Paar einmal eingelesen und geprüft; ein begrenzter Prozesscache hält das Ergebnis vor. Dateiänderungen werden beim nächsten Laden auch bei unveränderten Zeitstempeln erkannt. Jeder Aufrufer erhält eigene Wörterbücher und kann so keine Übersetzungen eines anderen Exports verändern.

Anno 1800 filtert Sitzungsfelder anhand numerischer Kennungen, bevor vollständige Pfade für Inselnamen und Gebäudemarkierungen entstehen. FileDB V1 und V2 erhalten dieselben ausgewählten Werte und Containermarkierungen. Gemeinsame Render-Abhängigkeiten werden pro Export einmal aufbereitet; die vorhandenen Bildsignaturen bleiben dabei gleich und gültige PNG-Caches weiter verwendbar. Beim Veröffentlichen werden die HTML-Bildreferenzen einmal ermittelt und für die Bereinigung der Arbeitskopie und der fertigen Ausgabe wiederverwendet. Byteprüfung und Wiederherstellung bei Fehlern bleiben erhalten.

Der Inselgrafik-Index von Anno 1800 wird erst beim ersten tatsächlich zu zeichnenden Kartenbild geladen. Bei vollständig geprüftem Bildcache entfällt das Durchsuchen der Spielarchive. Fehlende oder ungültige Bilder verwenden weiterhin denselben Index und den normalen Renderer.

Galerie-Textbindungen verwenden begrenzte Caches innerhalb des jeweiligen Exports. Geschützte Namen und bereits gebundene HTML-Abschnitte behalten Inhalt und Attribute; ihre Verschachtelung wird fortlaufend verfolgt. Zwischen verschiedenen Exporten oder Sprachressourcen werden keine Ergebnisse ausgetauscht.

Bei geprüften Anno-1800-Bildcache-Treffern bleiben die PNGs an ihrem bisherigen Ausgabeort; Zwischenkopien entfallen. Eine interne Liste im Arbeitsordner hält ihre Prüfsummen fest. Vor dem Austausch von Berichten werden die weiterhin verknüpften Dateien erneut geprüft. Veränderte oder fehlende wiederverwendete Bilder brechen das Veröffentlichen ab. Neu gezeichnete PNGs behalten den bisherigen abgesicherten Austausch samt Wiederherstellung bei Fehlern; die interne Liste wird nie veröffentlicht.

## Inselgrafiken

Die Bildköpfe aller drei Spiele zeigen `Titel - Seed - Save-Dateiname` mit der tatsächlichen Geometriequelle, auch bei Rückgriff auf einen älteren Save. Lange Titel werden passend verkleinert; Besitzvarianten verwenden denselben Bildkopf. Eigene Firmenfarben in Anno 1800 gelten nur bei aktiviertem optionalem Save-Wert. Inaktive Null-Platzhalter erhalten die Profilstandardfarben; eine aktiv gewählte Farb-ID null bleibt gültig.

Anno 117 und 1800 markieren eindeutig erkannte Pirateninseln mit roten Nummern und freie Händlerinseln mit goldenen Nummern. Eine PNG-Legende ordnet jede Nummer dem tatsächlichen Figurennamen und der Rolle zu. Die Namen stammen aus den installierten Figurenprofilen und Spieltexten. Beide Exporte verbinden `RandomIsland`-Inseltypen und Figurenverweise mit den Namen aus den installierten Spieldaten. Anno 117 löst die Namen für Latium, Albion und Aegyptus auf. In Aegyptus werden gespeicherte Hafenobjekte mit passenden Besitzerprofilen für Epistratege Heron, Valeria und Kandis von Kashta verwendet; die Namen stammen weiterhin aus den installierten Spieltexten. Die Pyramidenbaustelle erhält eine blaue Nummer zwischen den kleinen und grossen Pyramidengebäuden, auf die das gespeicherte Bauprojekt verweist. Bei fehlenden Objekten oder nicht aufgelösten Projektverweisen werden keine Positionen geraten. Bei fehlenden Figurenmetadaten liefern ausdrückliche Spezialinselpfade nur die Rolle als Ausweichlösung. Unbekannte Inselrollen bleiben unmarkiert. Die Zeichen beschreiben die Spezialinselrolle, nicht den aktuellen Besitz oder die Diplomatie. Sie folgen Albions Zentrierung und den regionalen Kartenausschnitten. PNG-Beschriftungen bleiben ausserhalb der HTML-Sprachumschaltung auf Deutsch.

Anno 117 und 1800 verwenden Kartenblätter im Querformat mit kompakten Querformatproportionen (1,3:1) und grösserer Legendenschrift. Die Welt bleibt quadratisch. Oben, unten und links gelten die bisherigen schmalen Ränder; rechts steht die nummerierte Legende untereinander im breiteren Rand. Rechteckige regionale Ausschnitte werden ohne Verzerrung in der quadratischen Weltfläche zentriert. Regionsvorschauen sind innerhalb jeder Box gleich gross und im Querformat; zwischen Boxen dürfen die Grössen variieren. Anno 1404 verwendet dasselbe Querformat mit braunem Rahmen und quadratischer Geländeansicht mit optionalen Spielgrafiken oder Höhenraster-Rückfall. Albion gleicht die äusseren Wasserränder um alle aufgelösten Inseln aus, ohne ihre Grösse oder Abstände zu ändern. Anno 117 schwächt nahezu schwarze DDS-Schatten römischer und keltischer Inseln ab, einschliesslich der deckenden schwarzen Flächen auf den Kampagneninseln von Seed 3087. Ägyptische Geländeplatzhalter behalten ihre bisherige Behandlung.

Anno 1800 reduziert die Deckkraft halbtransparenter, rein schwarzer Inselschatten vor dem Skalieren um 75 Prozent. Geländefarben, vollständig deckende Geländepixel, Inselpositionen und Abmessungen bleiben erhalten. Enbesa wird um alle Inselgelände mit 64 Feldern Wasserabstand eingerahmt. Die Arktis entfernt Wasser nur links und unten; ihre oberen und rechten Festlandkanten bleiben erhalten. Der Ausschnitt wird auf die übliche Bildbreite vergrössert und in der Bildfusszeile mit seinen Abmessungen gekennzeichnet. Gespeicherte Weltgrössen bleiben unverändert. Bei nicht aufgelösten Inselgrafiken bleibt die vollständige Karte erhalten.

Anno 117 verwendet für alle Inseln die Laufzeit-DDS ohne Rückgriff auf PNG-Vorschauen. Latium, Albion und Aegyptus erhalten regional abgestimmte Helligkeitsbereiche der Mitteltöne und eine leicht verringerte Sättigung. Dunkle römische Inseln werden weniger aufgehellt; Albions Grüntöne und der ägyptische Sand behalten ihren regionalen Charakter. Die Farbanpassung erhält Alphakanal, Küstenlinien und neutrale Felsfarben. Aegyptus wird bis zu den Aussenkanten seiner vier Geländeteile beschnitten (1920 × 1920 Felder). Der leere Wasserbereich oben und rechts entfällt, das Gelände erscheint bei gleicher Bildbreite um ein Drittel grösser. Die gespeicherte Kartengrösse bleibt erhalten; die Bildfusszeile kennzeichnet den Ausschnitt. Alle dekodierten und farblich angeglichenen Inselgrafiken werden über mehrere Exporte aus `%LOCALAPPDATA%/AnnoOrganizer/cache/anno117/terrain-cache/` im Windows-Benutzerprofil wiederverwendet. Der Cache-Schlüssel berücksichtigt Renderer-Version, Archiveintrag, Archivgrösse und Änderungszeit; beschädigte Einträge werden neu erzeugt. Überlappungen des Aegyptus-Geländes werden nur über vorhandenem Gelände weich überblendet. Küstenlinien bleiben erhalten und schwarze Platzhalterflächen der Quadranten abgedeckt. Unterschiede der Originaltexturen können weiterhin sichtbar bleiben.

Die Aegyptus-Markierungen verwenden die gespeicherten X/Z-Objektkoordinaten statt fest codierter Kartenpositionen. Die geprüften Hafenasset-/Profilpaare sind `153121/153067` (Heron), `155936/153068` (Valeria) und `153122/153069` (Kandis). Projektfigur `182192` liefert `SectorProject/SectorProjectBuildings/[]/ObjectID`; die passenden eigenen Objekte bestimmen die Pyramidenbaustelle. Die installierte Standardvorlage und zwei vorhandene lokale Karteneinträge verwenden dieselben drei Spezialinsel-Platzierungen. Demo und zwei lokale Saves stimmen auch bei den Hafen-/Projektpositionen überein. Die Prüfung belegt diese beobachteten Spielstände, nicht jede mögliche künftige Vorlage. Geometriecache-Format 6 liest ältere Einträge für Besitz-, Spezialort- und Ressourcenangaben erneut ein.

Anno 117 bietet zusätzlich **Eigene Inseln markieren** oberhalb des Katalogs und in der Grossansicht. Fahnen in der gespeicherten Spielerfarbe markieren je ein eigenes Gebäude nahe dem Siedlungszentrum auf jeder aktuell eigenen Insel beziehungsweise in jedem eigenen Aegyptus-Sektor. `AreaInfo/OwnerProfile` liefert den Gebietsbesitzer; der Objektbesitzer schliesst fremde Objekte aus. Das geprüfte Einzelspieler-Headerformat identifiziert Figur 41. Die aktuelle Farb-GUID wird über `ParticipantColor/ParticipantUIColor/None` aus den installierten Spieldaten aufgelöst. Uneindeutige Mehrspieleridentitäten oder fehlende Farben erhalten keine Besitzfahnen. Vorbereitete PNG-Varianten erhalten die bisherigen Spezialortmarkierungen. Der Schalter aktualisiert Vorschauen, Grossansicht und PNG-Download und bewahrt Zoom, Filter und Browsernavigation. Die Anzeige ist zunächst eingeschaltet und wird bei verfügbarem Browserspeicher gespeichert; gesperrter Speicher verhindert die Umschaltung nicht. PNG-Legendentexte bleiben Deutsch.

Anno 117 bietet zudem den unabhängigen Schalter **Andere Spieler markieren**, der zunächst ausgeschaltet ist. Besiedelte Gebiete der KI-Spieler erhalten dieselben Gebäudepositionen als Fahnenanker, jeweils in der aktuell gespeicherten Besitzerfarbe und mit dem tatsächlichen Spielnamen in der Legende. Vererbte `ConstructionAI`-Metadaten erkennen die KI-Spieler; vererbte `ThirdParty`- oder `Trader`-Profile werden ausgeschlossen. Aktuelle Teilnehmerfarben haben Vorrang vor vererbten Standardfarben. Alle vier Kombinationen besitzen passende Varianten für Vorschau, Grossansicht und Download. Beide Einstellungen werden bei verfügbarem Speicher unabhängig behalten. Demo-01 (Seed 6936) enthält besiedelte Inseln von Dorian und Licia Ma in Latium und Albion, sodass sich alle vier Kombinationen in der öffentlichen Demo prüfen lassen. Die Schalter stehen näher an der Trennlinie des Kopfbereichs.

## Farben

Kartentitel zeigen den Save-Dateinamen der Kartenvorschau direkt hinter Seed und Variante (bei Anno 1404 hinter Seed bzw. Szenariotitel). Angezeigt wird nur der Dateiname einschliesslich Endung; eigene Namen bleiben beim Sprachwechsel unverändert. Lange Dateinamen werden innerhalb der Karte umgebrochen. Bestehende Galerien müssen für diese Änderung neu erzeugt werden.

Die Farben orientieren sich an der jeweiligen Spieloberfläche. Die transparenten Logos fügen sich in diese Flächen ein. `THEMES` im gemeinsamen Renderer legt Hintergrund sowie lesbare Text-, Rahmen- und Linkfarben fest:

- Anno 117: Beige (`#f1e5cc`).
- Anno 1800: Dunkelblau (`#173345`).
- Anno 1404: Helle Pergamentoptik (`#f3ead8`) mit Braun- und Goldtönen.

Bei Kartengalerien gilt dieses Thema für die gesamte Seite. Bei Stempelgalerien gilt es für den Header-Banner; der Bereich mit Suche und Bauplänen bleibt hell. Das Logo selbst bekommt keine separate Hintergrundfläche. Beide Stempelgalerien zeigen den Aktualisierungszeitpunkt (`Stand:` / `Updated:`) im Kopfbereich und in der Fusszeile. Die Fusszeilen enthalten keine weiteren Statusmeldungen.

Beim Aktualisieren eines Karten-Snapshots wird auch der sichtbare deutsche Geländehinweis aus der gemeinsamen Sprachressource erneuert, damit der Fallback vor der JavaScript-Ausführung zu beiden eingebetteten Sprachen passt.

## Sprachen DE / EN

Alle fünf Galerien besitzen einen gemeinsamen Sprachschalter im Kopfbereich. In Stempelgalerien gibt es denselben Schalter zusätzlich in der modalen Grossansicht. Beim Umschalten bleiben Suche, Filterwerte, Sortierung, Profilwahl, aufgeklappte Details und die Bildansicht samt Zoom erhalten. `html.lang`, Seitentitel, Platzhalter und zugängliche Bild-/Schaltflächenbeschreibungen wechseln ebenfalls.

Die Demo-Startseite verwendet denselben DE/EN-Schalter und dieselbe gespeicherte Sprachwahl. Ein Wechsel zur Galerie und über den Demo-Rücklink zurück erhält die gewählte Sprache, sofern Browserspeicher verfügbar ist. Titel, Meta-Beschreibung, Einführung, Galerie-Links und Fusszeile stammen aus den zentralen `demo.*`-Ressourcen. Die Vorlage `templates/demo_index.html` wird mit `--refresh-site` nach `site/index.html` geschrieben; `--check` erkennt eine veraltete Startseite. [Deutsche Startseiten-Vorschau](images/demo-home.jpg) · [English](images/demo-home-en.jpg).

Die fünf Galerielinks öffnen eigene Tabs und kündigen dies in ihren übersetzten zugänglichen Beschreibungen an. Die Startseite bleibt geöffnet. Anno-1404-Kartenbilder verwenden eine einheitliche Wasserfarbe (`#366d7c`) für das offene Meer und das Wasser innerhalb der Inselbereiche, damit keine rechteckigen Flächen entstehen. Vorhandene zwischengespeicherte Bilder werden nach einer Änderung der Renderer-Version oder mit `--rescan` neu erzeugt.

Die zentralen Sprachressourcen liegen in [locales/de.json](../templates/locales/de.json) und [locales/en.json](../templates/locales/en.json). Beide Dateien verwenden dieselben stabilen Schlüssel und Platzhalter, beispielsweise `stamp.count` mit `{shown}` und `{total}`. `.one`-Varianten behandeln Einzahlformen. Fehlende Schlüssel oder abweichende Platzhalter führen beim Export zu einer verständlichen Fehlermeldung.

[anno_i18n.py](../shared/anno_i18n.py) bindet bekannte Oberflächentexte und erzeugte Anzeigen an Ressourcenschlüssel. Explizite Markierungen wie `<span data-i18n="filters.allRegions">Alle Regionen</span>` können direkt in Vorlagen stehen. Für dynamische Texte verwenden die Exporter `galleryI18n.t('stamp.count', {shown, total})` und reagieren auf `gallerylanguagechange`. Nur Text und Beschriftungen ändern sich; interne Optionswerte bleiben stabil. Eigene Namen und Pfade werden von der Bindung ausgeschlossen. Zusätzliche unveränderte Inhalte können mit `data-i18n-ignore` markiert werden.

Der Renderer bettet beide JSON-Ressourcen sowie [gallery_i18n.js](../templates/gallery_i18n.js) und das Schalter-CSS in jede erzeugte HTML-Datei ein. Es gibt keine Sprachdatei-Abrufe und keine neue Laufzeitabhängigkeit. Die Umschaltung funktioniert dadurch auch beim direkten Öffnen einer lokalen HTML-Datei. Deutsch ist die Vorgabe; die Auswahl wird unter `annoorganizer.gallery.language` im Browser gespeichert, sofern dessen Speicher verfügbar ist. Gesperrter Speicher verhindert die Umschaltung nicht. Ohne JavaScript bleibt die deutsche Oberfläche lesbar.

Eigene Profil-, Ordner- und Stempelnamen, Dateipfade, technische Rohwerte und aus dem Spiel übernommene Objekt-/DLC-Namen bleiben erhalten. Beschriftungen innerhalb der PNGs, Excel-Auswertungen, Startermenüs und Protokolle sind nicht Teil der HTML-Sprachumschaltung.

Neue oder geänderte Übersetzungen in beiden zentralen JSON-Dateien pflegen, danach die Vorlagen synchronisieren und die Demo-Seiten aktualisieren. Die Tests prüfen Ressourcen-/Platzhaltergleichheit, gültige Bindungen aller fünf Seiten, unveränderte Identitäten, sichere Einbettung, gemeinsame Anwendungsressourcen sowie das JavaScript-Verhalten bei gesperrtem oder ungültigem Browserspeicher. `node --test tests/gallery_i18n_runtime.cjs tests/map_catalog_runtime.cjs` führt die JavaScript-Tests separat aus; die Python-Tests rufen sie bei verfügbarem Node.js ebenfalls auf.

[Englische Galerie-Vorschau mit DE/EN-Schalter](../anno117/docs/images/stamp-gallery-en.jpg). Alle fünf Galerien besitzen passende deutsche (`*-gallery.jpg`) und englische (`*-gallery-en.jpg`) Aufnahmen. Jede README verwendet ihre eigene Sprache, mit anklickbaren 360-Pixel-Vorschauen und 1264 Pixel Bildbreite. Der geprüfte Aufnahmeweg über die Edge-DevTools steht in `AGENTS.md`. Vorhandene Aufnahmen haben dieselbe Bildbreite.

Anno 1800 verwendet dieselben unabhängigen Besitzschalter und grösseren, umrandeten Fahnen. Der Header identifiziert die menschliche Teilnehmer-ID; gespeicherte `MetaProfile`-Objekte ordnen Teilnehmer-IDs den Profil-GUIDs und aktuellen Firmenfarben zu. `AreaInfo/Owner/id` und Gebäudepositionen des Besitzers bestimmen die Fahnenanker. Spielpalette und Profilvorgaben lösen die Farben auf; gespeicherte Änderungen haben Vorrang, auch Farbindex null. Nur aufbauende KI-Profile erhalten weitere Besitzfahnen; Händler und Piraten behalten ihre Nummern. Besitzdaten gehören zum Bildcache-Schlüssel, ältere Geometrieeinträge werden erneut gelesen. Die mitgelieferten Saves enthalten bereits besiedelte KI-Inseln.

Anno 1800 löst gespeicherte Farb-IDs über den installierten Datensatz `ParticipantColors` auf: Die IDs sind nicht fortlaufend (beispielsweise bedeutet ID 17 `Color14`). Laufzeit-Teilnehmerprofile identifizieren Händler; gespeicherte Kontore liefern ihre Positionen unabhängig vom Inselbesitz. Dies umfasst Ketema auf der bebaubaren Insel Taborime, Nate am Kap Trelawney und Qumaq in der Arktis. Arktis-Nate erhält den Standort seines gespeicherten Werkstattgebäudes, erkannt über vererbte `ItemCrafterBuilding`-Assets. Häfen haben Vorrang vor Werkstätten; bestehende nummerierte Inselmarkierungen werden nicht verdoppelt. Figurennamen stammen aus dem deutschen GUID-Textexport und vererbten Profilnamen. Geometriecache-Format 5 und Renderer-Version 14 erneuern ältere Ergebnisse automatisch. Die Enbesa-Questprofile von Kidusi, Angereb und Waha Desher deaktivieren `Trader/GoodsTrader` ausdrücklich und erhalten violette nummerierte Markierungen mit dem Legendentyp `Quest` anstelle von Händlermarkierungen. Profile mit `ItemCrafter`-Angeboten bleiben berücksichtigt, damit Arktis-Nate erhalten bleibt.

Anno 1404 liest gesteuerten Spieler, aktive Spielertypen, ARGB-Farben und tatsächliche Figurennamen direkt aus dem Save; eine Spielinstallation ist dafür nicht nötig. Gestartete Kontormodule unter `Island_*/Warehouse*` bestimmen die besiedelten Besitzer-/Inselpaare. Ein eigenes Gebäude nahe dem Siedlungszentrum verankert jeweils die Fahne. Gespeicherte Positionen verwenden X/Y-Festkommawerte geteilt durch 4096 und liegen direkt auf dem Höhenraster. Konfigurierte menschliche und KI-Spieler erhalten schaltbare Fahnen; Neutrale und nicht konfigurierte Questteilnehmer erhalten keine Besitzfahnen. Aktive Drittparteien mit Nation-ID 1, 2 und 18 sind Händler, Nation 4 bezeichnet Korsaren. Sie erhalten dauerhafte goldene/rote Nummern und eine Legende rechts. Demo-03 ist ein History-Edition-Endlosspiel (Seed 75658) mit Hassan ben Sahid und besiedelten Inseln von Leif Jorgensen, Hildegard von Lewenstein und Willem van der Mark. Damit lassen sich Piraten- und Besitzmarkierungen direkt in der Demo prüfen. Die Kartenblätter im Querformat erhalten die quadratische Geländeansicht; alle vier Besitzansichten sind gleich gross. Besitz- und Spezialortpositionen gehören zum PNG-Schlüssel; die Partie-/Variantengruppierung richtet sich weiterhin nach Kartengeometrie und Einstellungen.

Beim Höhenraster-Rückfall unterscheidet Anno 1404 orientalisches Gelände über gespeicherte `Clime`-Werte (`Clime = 1`) und die Inselgrenzen `PositionX`/`PositionZ`/`Width`/`Height`. Orientalisches Land verwendet eine Höhenpalette in Sand- und Ockertönen; abendländisches Land und sämtliches Wasser behalten ihre bisherigen Farben. Bei überlappenden Grenzen mit abendländischem oder unbekanntem Klima bleibt vorsichtig die ursprüngliche Palette erhalten. Fehlende Klimadaten führen zu keiner geografischen Schätzung. Gelände und Besitz-/NPC-Koordinaten werden nach der korrigierten 180-Grad-Ausrichtung zusätzlich um 45 Grad gegen den Uhrzeigersinn gedreht und horizontal gespiegelt. Die Spiegelung entspricht der Handelsroutenkarte im Spiel: Hassan liegt in der Endlosspiel-Demo unten links. Leere äussere Wasserflächen werden bis zu den Geländegrenzen mit vier Prozent Abstand (mindestens 12 Pixel) beschnitten, sodass das gesamte Gelände in der quadratischen Ansicht sichtbar bleibt; Schrift, Fahnen und Legenden bleiben aufrecht. Renderer-Version 10 erneuert angezeigte Bilder automatisch und erhält passende historische Save-Metadaten.

Anno 1404 markiert zusätzlich neutrale Gebäude mit türkisgrünen Nummern und dem PNG-Typ `Tauschhandel`. Bekannte Gebäude-GUIDs werden aktiven Typ-4-Teilnehmern, ihren gespeicherten Namen und den tatsächlichen Positionen der `ThirdPartyObject`-Gebäude zugeordnet. Unterstützt sind Karawanserei (35320), Raubritterburg (35322), Grabungsstätte (35323), Bergkloster (35328), Akademie der Weisen (35329), Alter Baum (35330), Alchemistenturm (35331), Wallfahrtsort (35335) und Assassinenfestung (35339). Der Katalog wurde anhand installierter Grundspiel-/Venedig-Assets und der deutschen `guids.txt` geprüft; für den Export ist keine Spielinstallation nötig. Kaiser-/Sultansresidenzen, Schiffe, Tore, unbekannte Objekte und inaktive Teilnehmer sind ausgenommen. Die Orte erscheinen unabhängig von Besiedlung und Weganschluss; die Markierung bestätigt keine aktuelle Handelsverbindung oder verfügbare Angebote. Renderer-Version 11 erneuert bestehende Bilder. Lange Legenden verwenden die grösste passende Schrift, während Welt- und PNG-Abmessungen erhalten bleiben.

## Vorlagen ändern

1. HTML und CSS unter `templates/`, Python-Renderer und `THEMES` unter `shared/` bearbeiten.
2. `python scripts/sync_gallery_templates.py --refresh-site` ausführen. Das erzeugt die Website-Anleitungen samt Website-Bildern und aktualisiert die Demo-Startseite sowie den Seitenrahmen der fünf bestehenden Demo-Snapshots. Die Demo-Daten und Bildverweise bleiben erhalten; dafür sind keine Spieldaten nötig.
3. `python scripts/sync_gallery_templates.py --check`, `python scripts/validate_site.py` und `python -m unittest discover -s tests -v` ausführen.
4. Persönliche Galerien mit dem jeweiligen AnnoOrganizer-Starter aktualisieren. Bei geänderten Demo-Inhalten die Demos zusätzlich regulär neu erzeugen.

Python-Renderer liegen ausschliesslich unter `shared/` und lesen die zentralen Ressourcen unter `templates/`. Die Spiel-Exporter importieren dieses Paket direkt. Das Windows-Paket enthält das gemeinsame Paket und die zentralen Ressourcen. Gemeinsame Anleitungen liegen unter `docs/`, das Anwendungssymbol unter `desktop/assets/annoorganizer.ico`. Spiel-READMEs verlinken diese zentralen Anleitungen. Gemeinsame Ressourcen, Symbole und Anleitungen werden nicht mehr in die Spielordner kopiert; Spiel-Logos und Galerieaufnahmen bleiben spielbezogen.

Reine Betriebs- und Dateistatusmeldungen gehören in die Protokolle, nicht in die Galerien. Karten, Bauplan-Eigenschaften und die für ihre Verwendung nötigen Hinweise bleiben sichtbar.

## Spielstand-Gruppen

Die gemeinsame Darstellung liegt in `shared/anno_save_summary.py`, die konservative Auslesung in `shared/anno_save_statistics.py`. Beide Dateien werden direkt aus dem gemeinsamen Anwendungspaket importiert. Die Exporter liefern getrennte Zusammenfassungen pro Partie; Details werden mit nativen, zunächst geschlossenen `details`/`summary`-Elementen dargestellt. Labels und Bevölkerungsstufen liegen in beiden zentralen Sprachressourcen. [Kennzahlen und Grenzen](save-statistics.de.md).

## Navigation der Bildansichten

Alle fünf Galerien öffnen Bilder in einem Dialog mit Zoom und PNG-Download. Alle fünf Galerien teilen die Dialogstruktur in `templates/gallery_viewer.html`. Die drei Kartengalerien verwenden `map_viewer.js`, mit Originalgrösse/Einpassen, Zoom per Bildklick und DE/EN-Schalter im Dialog. Ohne JavaScript und bei modifizierten Klicks bleiben die normalen PNG-Links verfügbar. Öffnen, Download und Zoom der Stempeldialoge sowie die Verlaufslogik aller Dialoge liegen in `templates/stamp_viewer.js` mit getrennten Verlaufsschlüsseln. Beim Öffnen entsteht ein Eintrag mit unveränderter Galerieadresse. Browser-Zurück schliesst ihn; Vorwärts öffnet dasselbe Bild wieder. Schliessen, Escape und Hintergrundklick führen ebenfalls zum Galerieeintrag zurück. Filter bleiben auf der Seite erhalten; Sprachwechsel erhalten den Zoomzustand. Bei gesperrtem Verlauf bleibt der Dialog bedienbar, die Browsernavigation steht dann jedoch nicht zur Verfügung. `node --test tests/map_viewer_runtime.cjs tests/stamp_viewer_runtime.cjs tests/map_catalog_runtime.cjs tests/stamp_catalog_runtime.cjs` prüft Navigation und Bildansichten.

## Bedienung des Kartenkatalogs

Anno 1404 stellt ebenso Suche, Edition, Sortierung und Profilwahl aus dem jeweiligen Verlaufseintrag wieder her.

117/1800 speichern Suche, Spielmodus, Sortierung und die genaue Profilwahl im aktuellen Browser-Verlaufseintrag. Nach dem Öffnen eines Kartenbildes stellt «Zurück» diese Auswahl und die Trefferzahl wieder her, auch wenn der Browser die Seite neu lädt. Getrennte Galerieeinträge bleiben unabhängig. Gesperrter Zugriff auf den Verlauf verhindert das Filtern nicht; die Wiederherstellung ist dann jedoch nicht verfügbar.

117 und 1800 verwenden dieselbe Profilrangliste, aufklappbare Seed-Liste, Suche, Modusfilter, Sortierung, Trefferzahl und zwei Rücksprung-Schaltflächen. Die Seed-Liste zählt die unterschiedlichen Seeds des Exports. Profillinks wählen ein exaktes Profil und springen zu den Filtern; der Rücksprung setzt Profil-, Such- und Modusfilter zurück und stellt den Fokus auf den gewählten Ranglistenlink. Die Suche verwendet `data-profiles` unabhängig von sichtbaren Kennzahlengruppen; rein numerische Eingaben treffen einen exakten Seed. Die Bedienelemente stehen unten bündig und umbrechen bei wenig Platz. Sortieren und DE/EN-Wechsel verschieben bestehende Karten und erhalten geöffnete Gruppen. In allen drei Spielen steht Geld vor Bevölkerung, Wohnhäusern und Schiffen; dadurch bleiben Bevölkerung und Wohnhäuser benachbart. Regressionstests führen die gemeinsame Laufzeit auch mit Karten ohne optionalen `.profiles`-Absatz aus.

Das gemeinsame `anno_map_variants.py` gruppiert vollständige Partiehistorien nach verständlichen Kartenoptionen und vermeidet Aufteilungen durch Patch-Änderungen. Anno 117 hält jede Partie in einer Variante zusammen. Anno 1800 trennt zusätzlich aktuelle Quellordner und widersprüchliche gespeicherte Geometrie, auch innerhalb derselben Partie. Export und vorausgewählte Sortierung zeigen den neuesten Save zuerst. Alle fünf Galerien zeigen nach 300 Pixeln Scrollweg einen gemeinsamen, unten mittig fixierten «Nach oben»-Link zum Anker `gallery-top`. Oben verschwindet er wieder. Seine Sprache folgt der Galeriesprache; die bisherigen Links in jeder Kartenbox entfallen.

Spielbezogene Einstellungsbezeichnungen werden über `anno_game_settings.py`, `game_settings.json` und ausdrückliche `gameSetting.*`-Sprachbindungen erzeugt. Sie nehmen nicht an der allgemeinen Worterkennung teil, damit Normal/Regular/Medium nicht vermischt werden. [Quellen und Enum-Zuordnungen](game-settings.de.md).

## Geprüfte Ordnerzuordnungen

Anno 1800 speichert geprüfte Variantenzuordnungen pro aktuellem Quellordner zwischen. Bleiben der vollständige Save-Bestand, die Dateifingerabdrücke, historische Build-Angaben und die Save-Reihenfolge unverändert, übernimmt der Export diese Zuordnung ohne Geometrieauslesung oder -vergleich. Der Cache ist an aufgelöste Quellpfade und eine explizite Version der Gruppierungsregeln gebunden (`PARTITION_VERSION` im Exporter; bei Änderungen an Gruppierungsregeln oder eingelesenen Gruppierungsdaten erhöhen). Neue, geänderte, verschobene oder entfernte Saves lösen den regulären Geometrievergleich für die betroffenen Ordner aus. Dasselbe gilt für alte oder unvollständige Zuordnungen und fehlgeschlagene Geometrieauslesungen. Die Vorschauen stammen weiterhin ausschliesslich aus einem neuesten lesbaren Save pro Variante; fehlende Regionen werden nicht ergänzt.

## Caches der Kartenverarbeitung

Anno 1404 behält eine Mindestschriftgrösse von 12 für die Legende. Überschreitet
eine besonders lange Legende danach noch die Kartenhöhe, wächst der rechte Rand
für zwei Legendenspalten. Für diese Spalten wird erneut die grösste passende
Schrift gewählt. Extrem lange Listen können weitere Spalten erhalten, statt
Einträge abzuschneiden. Die Karte bleibt 1000 mal 1000 Pixel gross
und an denselben Koordinaten. Alle Besitzvarianten reservieren Platz für die
vollständige Spielerlegende und behalten gleiche Abmessungen; die interaktiven
Inselumrisse verwenden die resultierende Bildgrösse. Normal grosse Bilder behalten
die bisherige Anordnung. Renderer-Version 17 erneuert Bilder beim nächsten Export.

Die semantischen Versionen der Inselressourcen stehen pro Spiel getrennt in
`INVENTORY_VERSIONS`; nur den Wert des betroffenen Spiels erhöhen. Anno 1404 trennt
Metadaten/Gruppierung, Ressourcen des ausgewählten Saves und Renderer-Gültigkeit.
Historien werden ausdrücklich mit `metadata_only=True` gelesen; `render=False`
liefert weiterhin vollständige Details. Ressourcen und Siedlungen benötigen nur
die neuesten Saves je Variante. Eine auf den einzelnen Save begrenzte BIN-Projektion
teilt einen Durchlauf zwischen den Lesern und wird danach freigegeben. Kompatible
Caches der Version 18 bleiben verwendbar.
Beim Zeichnen einer Karte hält dieselbe Projektion auch Spielerfähnchen, bestehende
Kontore, stationäre Gebäudepositionen und Markierungen neutraler Orte fest. Für die
Kartenmarkierungen entfällt der erneute vollständige BIN-Durchlauf. Reine
Metadatenprüfungen der Historie speichern diese Zeilen nicht; Renderer- und
Ressourcenversionen bleiben wegen identischer Ergebnisse unverändert.

Anno 1404 überspringt Dateien, die beim Einlesen nicht lesbar sind. Das
Exportprotokoll nennt die Anzahl; `anno1404-errors.txt` im privaten Berichtscache
verzeichnet jede Datei mit Fehlergrund. Nur lesbare Eingaben zählen für Saves,
identische Kopien, Statistiken und Variantenauswahl. Übersprungene Dateien gelten
nicht als gültig zwischengespeichert und werden bei jeder Aktualisierung erneut
geprüft; überschriebene oder reparierte Autosaves werden automatisch wieder erfasst.
Sind alle Eingaben unlesbar, wird vor dem Ersetzen der bisherigen Galerie
abgebrochen. Dateien und Einstellungen werden nie geändert. Fehler beim Zeichnen
oder Veröffentlichen führen weiterhin zum Abbruch. Nach einem fehlerfreien Scan
wird die Diagnosedatei entfernt.

Anno 1800 liest globale Spielernamen einmal pro Save. Eine Projektion pro Region
teilt einen Objekt-Durchlauf zwischen Inselnamen und Besitz-/Spezialortmarkierungen.
FileDB-V1-Leser behalten ausserhalb des angefragten Teilbaums numerische Tags,
statt unbenötigte Feldpfade aufzubauen; Reihenfolge und leere Container bleiben
unverändert. Abgeleitete deutsche Namen- und Markertabellen liegen im spielbezogenen
`game-assets`-Cache. Archivpfad, Grösse, Zeitstempel und Dateiidentität sowie bei
Namen die Profiltext-Zuordnung machen geänderte Tabellen ungültig. Fehlende,
beschädigte oder nicht beschreibbare Caches verwenden die regulären Archivleser.
Ressourcen- und PNG-Cacheversionen bleiben wegen unveränderter Ergebnisse gültig.
Bei geänderter Tabelleninterpretation die zugehörige `cached_asset_table`-Version erhöhen.
`map-render-cache.json` ist privater Berichtszustand
und wird zusammen mit der Galerie transaktional veröffentlicht. Einträge umfassen
vollständige PNG-Sätze und projizierte Inselumrisse. Renderer-Version, Save-Titel,
Geometrie, Ressourcen, Besitz, Markierungen, Spielarchive, Umrisse, Schriften und
Pillow-Version bestimmen die Gültigkeit. Geänderte Eingaben oder fehlende/beschädigte
PNGs erfordern Neuzeichnen; unveränderte Sätze werden geprüft und direkt aus der
fertigen Ausgabe wiederverwendet. Bei geänderten Zeichenregeln oder anderen visuellen Code-Eingaben
`MAP_RENDER_VERSION` erhöhen. Der erste Export baut diesen Cache auf und übernimmt
keine ungeprüften älteren Bilder.

Anno 117 verwendet denselben Cache für vollständig per Prüfsumme geprüfte Bildsätze und stellt die interaktiven Inselprojektionen mit den PNG-Verweisen wieder her. Archividentitäten, Inselumrisse, Schriften, Pillow-Version, Render-Version, Quelltitel und gespeicherte sichtbare Eingaben bestimmen die Gültigkeit. Bei vollständigen Cache-Treffern entfallen Grafikindex und Markierungstabellen. Bestehende Bildnamen und Geometriecaches bleiben gültig; der erste Export baut den neuen Bildcache auf.

Anno 117 speichert abgeleitete Namens- und Markierungstabellen zusätzlich im Game-Assets-Cache. Namen berücksichtigen config.rda und Profiltext-Zuordnungen; Markierungen alle eingelesenen Archive. Fehlende, geänderte, beschädigte oder nicht beschreibbare Caches verwenden die regulären Leser. Eine Teilnehmerprojektion teilt Namen und Farben; eine spielbezogene Sitzungsprojektion teilt Inselidentitäten, Besitzer-Gebäudepositionen und Aegyptus-Hafen-/Projektmarkierungen. Sektorprojekt-Objektkennungen und OwnerProfile bleiben ausdrücklich erhalten. Präfixabfragen für Kartenvorlagen und Spielsitzungen vermeiden fremde Objektpfade. Bestehende Geometrie- und Ressourcencaches werden nicht invalidiert.

## Temporäre Arbeitsdateien

Karten- und Stempelexporte erzeugen Zwischenstände ausserhalb von OneDrive. Standard ist der Benutzer-Tempordner. Über die optionale Umgebungsvariable `ANNOORGANIZER_TEMP_DIR` lässt sich lokal ein vorhandener beschreibbarer absoluter Ordner vorgeben. Fehlende, unbenutzbare oder in OneDrive liegende Vorgaben fallen auf Benutzer-Temp zurück. Das Programm enthält keine rechnerspezifischen Vorgabepfade. Nach einer Änderung der Umgebung die Anwendung neu starten. Konfigurierte oder erkennbare OneDrive-Pfade werden abgewiesen. Fertige Galerien, Caches und Protokolle behalten ihre konfigurierten Ziele. Veröffentlichung und Rücksicherung unterstützen unterschiedliche Laufwerke für temporäre Dateien und Ausgaben. Scheitert die Wiederherstellung, bleiben Arbeitsordner und Rücksicherungen erhalten; die Fehlermeldung nennt ihren Ort und `RECOVERY.json` verzeichnet offene Dateien, sofern sie geschrieben werden kann. Diese Rücksicherungen erst nach erfolgreicher Wiederherstellung entfernen.

## Bebilderte Benutzeranleitung

Die Demo-Startseite verlinkt `site/guide/index.html`. Der Desktop-Button **Anleitung** öffnet die Website in der gewählten Sprache. Beide EXE-Pakete enthalten keine lokalen Anleitungen oder Anleitungsbilder; eine kurze README mit Website-Links und Lizenzhinweise bleiben erhalten. Die zweisprachige Website-Seite entsteht aus `docs/desktop.md` und `docs/desktop.de.md` mit `templates/user_guide.html`, `templates/user_guide.js` und den gemeinsamen Sprachressourcen. Die Markdown-Quellen bearbeiten und danach `scripts/sync_gallery_templates.py --refresh-site` ausführen; `--check` prüft auch beide Website-Anleitungen und ihre kopierten Bilder. `scripts/validate_site.py` prüft alle acht öffentlichen Seiten. Befehlszeilen- und erweiterte Konfigurationshinweise bleiben in den separaten `desktop-reference`-Anleitungen.
