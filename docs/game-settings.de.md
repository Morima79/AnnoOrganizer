# Karten- und Spieleinstellungen: DE/EN-Bezeichnungen

[English](game-settings.md) · [Deutsch](game-settings.de.md)

Die Anno-1404-Galerie blendet das ungeklärte interne Feld `EnableTraderQuests` (Händleraufträge) aus. Der Rohwert bleibt erhalten. Zwei kontrollierte Grundspiel-Vergleiche mit identischem Seed 55316 und Auftragshäufigkeit aus/häufig speichern beide `EnableTraderQuests = 1`; nur `QuestFrequency` wechselt von 0 auf 2, die Schwierigkeitspunkte sinken von 330 auf 310. Auch das Einschalten der Siegbedingung «25 erfüllte Aufträge» im vierten Venedig-Vergleich ändert nur `VCQuestsFinished` von 0 auf 1, während das Händlerauftragsfeld 1 bleibt. Eine historische oder wirkungslose Funktion ist damit nicht bewiesen. Der Grundspielvergleich belegt zusätzlich Schwierigkeit `0 = leicht` und Startguthaben `2 = 50.000 Gold`.

Die Galerien verwenden eine geprüfte, spielbezogene Beschriftungstabelle. Die kanonischen Quellen sind `templates/game_settings.json`, `shared/anno_game_settings.py` und die zentralen Sprachressourcen. Das Python-Modul wird aus `shared/` importiert; die Laufzeitressourcen werden aus dem zentralen Ordner `templates/` gelesen. Es werden keine vollständigen Spieldateien mitgeliefert. Anno 1404 benötigt weiterhin keine Installation für den Demo- oder normalen Save-Export.

## Quellen und Wertzuordnung

Geprüfter lokaler Spieldatenstand: 24.11.2026, für Anno 1404 ergänzt durch die Vergleiche und Szenarioprüfung bis 02.12.2026. Die Tabelle enthält Text-IDs, Enum-Namen, Datensatznamen und Prüfsummen der ausgewerteten Dataset-Dateien. Belegte Originalüberschriften sind mit `label_origin: game` gekennzeichnet. Wo keine eindeutige Originalüberschrift verfügbar ist, bleibt eine beschreibende Werkzeugbezeichnung mit `label_origin: tool` erhalten. Technische Schlüssel und unbekannte Werte werden nicht durch vermutete Spieltexte ersetzt.

| Spiel | Nachweis |
|---|---|
| 117 | `config.rda`: `data/base/config/export/assets.xml`, `properties-meta.xml`, `data/base/config/game/datasets.xml`, `data/base/config/gui/texts_german.xml` und `texts_english.xml`. `DifficultySettings`-Asset `2002450`, `SettingsMenu`-Überschriften und `MapTemplateType`-Textverweise. |
| 1800 | `data/config/export/main/asset/assets.xml`, `properties-toolone.xml`, `datasets.xml`, `data/config/gui/texts_german.xml` und `texts_english.xml`. Asset `2002450`: `DifficultySettings/Descriptions` und Enum-`ValueName`-Verweise. |
| 1404 | `data/config/game/properties.xml` und `datasets.xml`, dazu DE-/EN-Texte aus `data/loca/{ger,eng}/txt/interface.txt`. Benannte `Choice`-Datensätze verwenden die deklarierte nullbasierte Reihenfolge. Grundspiel/Venedig-Sprachdateien wurden gelesen; eine Sichtprüfung jeder Option in jeder Edition ist damit nicht ersetzt. |

Die Label- und Wertetexte stehen in beiden Sprachdateien unter `gameSetting.<Spiel>.<Schlüssel>.*`. Diese Schlüssel werden ausdrücklich im erzeugten HTML gebunden und nehmen **nicht** an der globalen Worterkennung teil. Gleichlautende Wörter dürfen je nach Einstellung andere Übersetzungen besitzen. Eigene Namen, Rohwerte und nicht zugeordnete Inhalte bleiben unverändert.

## Korrigierte Kontexte

- **117:** `SetupRawMaterial` bezeichnet **Bauplätze / Building Slots**, `SetupFertility` **Fruchtbarkeiten und Vorkommen / Fertilities and Lodes**. Die gespeicherte Setup-Inselgrösse verwendet `DCStartSessionIslandSize`: `0 = Large`, `1 = Medium`, `2 = Small`. Die erzeugte Kartengeometrie verwendet dagegen `IslandSize`: `0 = Small`, `1 = Medium`, `2 = Large`. Daher werden erzeugte Grössen separat als solche beschriftet. Das bisher gemeinsam verwendete Grössenwörterbuch war für die rohen Setup-Werte falsch.
- **117:** Weitere nicht fortlaufend angeordnete IDs werden anhand der Datasets zugeordnet, zum Beispiel Forschungsstufe `7 = Medium` und Gebäude-Neupositionierung `2 = PayCredits`. Die Reihenfolge sichtbarer Menüeinträge wird nicht als Zahlenskala benutzt.
- **1800:** **Art der Karte / Map Type**, **Startweltgröße / Starting World Size** und **Erzvorkommen / Mineral Deposits** verwenden Originaltexte. Inselgrössen heissen **Mehrheitlich klein/mittel/gross / Mainly Small/Medium/Large** und teilen sich nicht das Grössenwörterbuch der Startwelt.
- **1404:** Unter anderem **Kartengröße / Map size**, **Inselgrößen / Island size** und **Startguthaben / Start balance**. Die zugeordneten Choice-Werte werden kontextbezogen übersetzt. «normal» kann hier «medium» bedeuten, ohne andere «Normal»-Angaben zu verändern.

Originalschreibweisen, einschliesslich Gross-/Kleinschreibung und `ß`, bleiben in übernommenen Spieltexten erhalten. Die Dokumentation und eigene Werkzeugtexte verwenden weiterhin Schweizer Schreibweise.

## Grenzen

Anno 1800s **Hafenarbeiter / Dockworkers** ist die originale Text-ID `11017` zum gespeicherten Einstellungsfeld `SetupDistributionWorkforce`. Das Dataset benennt die Werte als Reichlich/Mittel/Spärlich. Es handelt sich um eine gespeicherte Setup-Option, keine gezählte Arbeiterzahl oder Bevölkerungsstufe. Ihre praktische Wirkung im veröffentlichten Spiel ist nicht geprüft; die Bezeichnung allein belegt keine aktive Spielmechanik.

Unbekannte Werte erscheinen mit dem unveränderten Rohwert und **unbekannte Zuordnung / unmapped value**. Fehlende Werte erscheinen als **nicht verfügbar / not available**. Für nicht eindeutig zugeordnete Bitmasken, zusammengesetzte Startbedingungen oder interne Setup-Felder werden keine Bezeichnungen geraten. Insbesondere ist «Startsituation» bei 1404 eine Menügruppe und keine belegte Übersetzung jedes einzelnen Startfelds.

Die aktuellen Spieldaten beweisen keine unveränderte historische Bedeutung aller Felder. Die Anzeigebezeichnungen lassen gespeicherte Rohwerte unverändert. Bei Anno 1404 werden zusätzlich verschachtelte Katastrophen-Bitfolgen eingelesen und wie unten beschrieben in der Variantenkennung berücksichtigt. Die Anzeige basiert auf der mitgelieferten geprüften Tabelle; ein späteres Spielupdate muss gegen Text-IDs und Datasets geprüft werden. PNG-Beschriftungen und eigene Objekt-/Profilnamen werden durch den HTML-Sprachwechsel nicht übersetzt. Excel verwendet die deutschen Bezeichnungen.

Regressionstests prüfen die gegensätzlichen Grössenskalen, nicht fortlaufende IDs, kontextbezogene Übersetzungen, unbekannte Rohwerte, beide Sprachen sowie den Offline-Export. Die Dateiprüfung ersetzt keine Sichtprüfung im Spiel.

## Anno 1404: bestätigte Vergleiche und Modusgrenzen (02.12.2026)

Die Zuordnungen verbinden installierte Spieldatendefinitionen mit kontrollierten Menü-/Spielstandvergleichen in Grundspiel und Venedig History Edition. Nicht jede Kombination und Spielversion wurde getestet. Rohwerte und Variantenkennung bleiben erhalten; die Anzeige wird getrennt nach Spielmodus gefiltert. Ältere Metadaten-Caches werden beim nächsten beauftragten Export neu eingelesen.

**Endlosspiel:** Die bestätigten Setup-Werte werden angezeigt. Schwierigkeit `0/1/2` bedeutet leicht/mittel/schwer. Startsituationen verwenden das Paar `StartWithWarehouse:StartShips`: `0:1` Flaggschiff, `0:2` mit Eskorte, `0:3` mit Armada, `1:0` Kontor, `2:0` volles Kontor und `3:0` berstend volles Kontor. Startguthaben `0/1/2/3` bedeutet 10.000/30.000/50.000/80.000 Gold; Startruhm `0/1/2/3` bedeutet aus/100/200/300 Ruhm. Startverträge lesen `m_InitialTreaty`: `0` Krieg, `1` Frieden, `2` Handel, `3` Bündnis. Die Bedeutung von 0 ist durch das installierte Dataset belegt, nicht durch eine regulär angebotene Kriegsoption im Endlosspielmenü.

| Espionage | Sabotage | Ratsversammlung |
| --- | --- | --- |
| 0 | aus | aus |
| 1 | an | aus |
| 256 | aus | an |
| 257 | an | an |

`TownAcquisition` bildet zusätzlich die Kontorstartsituation ab. Aus/an ist für die Paare `0/1`, `16777216/16777217`, `33554432/33554433` und `50331648/50331649` bestätigt. Nur diese acht Werte und die vier geprüften Sabotagewerte werden übersetzt; daraus wird kein Decoder für beliebige Zahlen abgeleitet.

**Katastrophen:** Grundspiel und Venedig speichern fünf bzw. sechs Stellen. Einzeloptionen sind `00100/000100` Wirbelsturm, `01000/001000` Sandsturm und `10000/010000` Gewitter; zusätzlich in Venedig `000001` Feuer, `000010` Pest und `100000` Vulkan. Bestätigte Kombinationen sind Grundspiel `11011` (Feuer, Pest, Sandsturm, Gewitter) und `11111` (alle fünf), Venedig `011011` (Feuer, Pest, Sandsturm, Gewitter) und `111111` (alle sechs). Führende Nullen bleiben erhalten. Andere Muster bleiben unbekannt. Ein ausdrücklich vorhandenes leeres Element bedeutet aus; ein fehlendes Element bleibt nicht verfügbar.

**Kampagne:** Nur `MissionDifficulty` wird als Kampagnenstartbedingung angezeigt: `0` leicht, `1` mittel, `2` schwer. Drei getrennte Starts von Kapitel I bestätigen die Zuordnung. Dabei blieb `Difficulty=0`; auch `StartCredit=1` blieb gleich, obwohl die tatsächlichen Goldbeträge 12.000/6.000/2.000 waren. Allgemeine Endlosspiel-Setupwerte werden deshalb nicht als tatsächliche Kampagnenbedingungen angezeigt.

**Szenarien:** Allgemeine Setup-Standardwerte werden nicht als tatsächliche Szenarioeinstellungen ausgegeben. Kartenmasse und KI-Teilnehmer bleiben sichtbar. Beispiel «Der Fall di Mercante»: ScenarioID 6 lädt Scenario_15.www. Trigger 62 in Scenario_15.abl setzt das Bündnis zwischen Mensch (Slot 0) und Giovanni (Slot 1, Profil 1645026); Trigger 119 setzt und sperrt es. Das Szenariopreset enthält keine explizite InitialTreaties-Vorgabe, deren Standard War/0 bleibt als `m_InitialTreaty=0` gespeichert. Die tatsächliche Vertragsliste enthält dennoch AllianceTreaty in beiden Richtungen. Die Anzeige behauptet weder einen Krieg noch eine universelle Vertragsregel für andere Szenarien. Aktuelle Diplomatie wird nicht aus dem Setup-Feld rekonstruiert.

**Interne und offene Felder:** `RandomMap` wird in keiner Setup-Anzeige verwendet: Laden und erneutes Speichern derselben generierten Welt änderte nur diesen Setup-Wert von 1 auf 0. Das ältere `InitialPeaceTreaty` bleibt vom Vertragsenum getrennt und ausgeblendet. `EnableTraderQuests` bleibt ungeklärt und ausgeblendet; Auftragshäufigkeit und die getestete Siegbedingung «25 erfüllte Aufträge» änderten dieses Feld nicht. Vollständige Schwierigkeitspunktformeln, Schwellen, weitere Bitmuster und andere Spielversionen sind nicht bestätigt.

**Szenarionamen:** Sechs Grundspiel-Vorlagen (GameType 5) und 15 benannte Venedig-Szenarien (GameType 1) verwenden geprüfte deutsche/englische Originaltitel. Vorlagen werden über die nullbasierte GameTypeVariation, Venedig-Szenarien über die im Custom-Preset referenzierte Titel-ID oder den exakten bekannten Levelpfad erkannt. ScenarioID allein und Save-Dateinamen sind kein Namensbeleg. Insbesondere hat Scenario_15 den Titel «Der Fall di Mercante», während GameType 5 mit Variation 3 «Gildenmeister» bezeichnet. Gespeicherte eigene LevelName-Titel behalten Vorrang und werden nicht übersetzt. Ohne eindeutige Zuordnung bleibt die allgemeine Anzeige «Szenario». Die Titel erscheinen in der Kartenkopfzeile und in der Excel-Spalte Spielmodus; sie verändern die Variantenkennung nicht.
