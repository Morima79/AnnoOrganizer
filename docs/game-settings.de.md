# Karten- und Spieleinstellungen: DE/EN-Bezeichnungen

[English](game-settings.md) · [Deutsch](game-settings.de.md)

Die Anno-1404-Galerie blendet das ungeklärte interne Feld `EnableTraderQuests` (Händleraufträge) aus. Der Rohwert bleibt erhalten. Zwei kontrollierte Grundspiel-Vergleiche mit identischem Seed 55316 und Auftragshäufigkeit aus/häufig speichern beide `EnableTraderQuests = 1`; nur `QuestFrequency` wechselt von 0 auf 2, die Schwierigkeitspunkte sinken von 330 auf 310. Auch das Einschalten der Siegbedingung «25 erfüllte Aufträge» im vierten Venedig-Vergleich ändert nur `VCQuestsFinished` von 0 auf 1, während das Händlerauftragsfeld 1 bleibt. Eine historische oder wirkungslose Funktion ist damit nicht bewiesen. Der Grundspielvergleich belegt zusätzlich Schwierigkeit `0 = leicht` und Startguthaben `2 = 50.000 Gold`.

Die Galerien verwenden eine geprüfte, spielbezogene Beschriftungstabelle. Die kanonischen Quellen sind `templates/game_settings.json`, `shared/anno_game_settings.py` und die zentralen Sprachressourcen. Das Python-Modul wird aus `shared/` importiert; die Laufzeitressourcen werden aus dem zentralen Ordner `templates/` gelesen. Es werden keine vollständigen Spieldateien mitgeliefert. Anno 1404 benötigt weiterhin keine Installation für den Demo- oder normalen Save-Export.

## Quellen und Wertzuordnung

Geprüfter lokaler Spieldatenstand: 24.11.2026, für Anno 1800 ergänzt durch die Menüprüfung und für Anno 1404 durch die Vergleiche und Szenarioprüfung bis 02.12.2026. Die Tabelle enthält Text-IDs, Enum-Namen, Datensatznamen und Prüfsummen der ausgewerteten Dataset-Dateien. Belegte Originalüberschriften sind mit `label_origin: game` gekennzeichnet. Wo keine eindeutige Originalüberschrift verfügbar ist, bleibt eine beschreibende Werkzeugbezeichnung mit `label_origin: tool` erhalten. Technische Schlüssel und unbekannte Werte werden nicht durch vermutete Spieltexte ersetzt.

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

Das in der Anno-1800-Galerie ausgeblendete Feld **Hafenarbeiter / Dockworkers** ist die originale Text-ID `11017` zum gespeicherten Einstellungsfeld `SetupDistributionWorkforce`. Das Dataset benennt die Werte als Reichlich/Mittel/Spärlich. Es handelt sich um eine gespeicherte Setup-Option, keine gezählte Arbeiterzahl oder Bevölkerungsstufe. Ihre praktische Wirkung im veröffentlichten Spiel ist nicht geprüft; die Bezeichnung allein belegt keine aktive Spielmechanik.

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

## Anno 1800: bestätigte Menübezeichnungen (02.12.2026)

Die sechs erweiterten Seiten des deutschen Einzelspieler-Menüs «Freies Spiel» wurden geprüft, ohne eine Partie zu starten. Einfluss bietet Hoch/Mittel/Gering; die Dataset-IDs lauten 1/2/0. Wolkenkratzer Unterhalt bietet Gering/Mittel/Hoch mit IDs 0/1/2. Der interne Wert 3 bedeutet bei beiden Feldern `Unspecified` und wird beschreibend als «Nicht festgelegt» angezeigt; er ist keine vierte beobachtete Menüoption. Die Preset-IDs 0/1/2 heissen im Menü Normal/Fortgeschritten/Experte, obwohl ihre Enums Easy/Normal/Hard lauten. Die bestätigten Szenariovoreinstellungen sind unten beschrieben; weitere ungeklärte Preset-IDs bleiben als unbekannte Zuordnung sichtbar. Englische Bezeichnungen stammen aus den passenden installierten Text-IDs; eine englische Menü-Sichtprüfung wurde nicht durchgeführt.

Siegziele zeigen die Zahlen aus `DifficultySettings/Amount`, statt allgemeiner ValueName-Texte wie «Spärlich». Für die Rohwerte 1/2/3 gelten: Monumente 1/2/3, Investoren 1/2500/5000, Bevölkerung 5000/10000/25000, Vermögen 250000/500000/1000000 und Bilanz 5000/10000/25000. Rohwert 0 bedeutet aus. Die jeweils erste aktive Zahl wurde im Menü geprüft; die weiteren Zahlen sind durch die installierten Definitionen belegt. Nur Piraten verwenden die Abstufungen des Datasets `DCThirdParty`: 0 Mittel, 1 Schwer, 2 Aus. Isabel Sarmento, Eli Bleakworth und Madame Kahina besitzen kein `HasDifficulty`-Merkmal; für sie wird 0 als Aktiv und 2 als Inaktiv angezeigt. Der für Händler nicht bestätigte Wert 1 bleibt unbekannt. Profile und Zustände werden pro Eintrag verbunden, auch wenn ein Zustand fehlt. Bekannte DLC-IDs in `ActiveDLCs/DLC` verwenden dieselben Namen wie die Zusammenfassung; unbekannte IDs bleiben roh sichtbar.

`SetupDistributionWorkforce` wird in den Einstellungsdetails von Spielständen und gespeicherten Vorlagen ausgeblendet. Scan-Rohdaten und Variantenbildung bleiben erhalten. Niederlagenbedingung und Inselgesundheits-Niederlagenoption wurden im freien Spiel nicht als Menüeinträge gefunden; daraus werden keine zusätzlichen Menütexte oder Wirkungen abgeleitet.

Der englische Text 11020 enthält nur einen Lokalisierungsplatzhalter. Die Überschrift verwendet deshalb die beschreibende Werkzeugbezeichnung «Loss condition». Die Werte von `DCLossCondition` werden beschreibend als Rettung mit langsamer Liquidation (0), Rettung mit schneller Liquidation (1) und Bankrott (2) angezeigt. Das sind Übersetzungen der technischen Enums, keine zusätzlich bestätigten Menütexte. Die Inselgesundheits-Niederlagenoption verwendet das belegte Dataset `DCLoseConditionIslandHealth`: 0 aus, 1 ein. Die praktische Wirkung beider Optionen bleibt ungeprüft.

`GameSeed` ist ein numerischer Kartenbezeichner, kein Enum. Die Galerie zeigt ihn als Kartenseed ohne Zuordnungswarnung und erhält die genaue rohe Zahlendarstellung.

Weitere bestätigte Datentypen: `EnableCampaign`, `EnableScenario`, `CreativeMode` und `Customizable` sind Boolean-Schalter (0 aus, 1 ein). `Maps/Asset` enthält Session-Assetreferenzen und zeigt bekannte Regionen; `SecondParties/Participant/value/id` verwendet das Dataset `ParticipantID` und zeigt die geprüften KI-Namen. Teilnehmer-IDs sind keine Profil-Asset-GUIDs. Aktive Mod-IDs sind Integer-, lokale Mod-IDs String-Bezeichner und werden unverändert angezeigt. Unbekannte Referenzen behalten ihre Warnung. Die Preset-IDs 11/13/15 werden als Szenariovoreinstellungen mit ihren technischen Enum-Namen ScenarioGGJ/Scenario02/Scenario03 angezeigt. Andere ungeklärte Werte, insbesondere `PeerCount`, bleiben unverändert.

Die Anno-1800-Einstellungsübersicht und die vollständigen Einstellungsdetails verwenden gemeinsame Gruppen: Die Reihenfolge Welt, Charaktere, Fraktionen, Merkmale, Startbedingungen und Siegbedingungen folgt den installierten erweiterten Menüseiten. Spielmodus und Inhalte sowie weitere gespeicherte Werte stehen in ergänzenden Gruppen. Jede Gruppe hat eine gemeinsame Box mit einer einfachen Liste in bis zu fünf Spalten; auf schmalen Ansichten reduziert sich die Spaltenzahl automatisch. Charakter- und DLC-Namen bleiben kompakte, kommagetrennte Listen. Die Gruppierung verändert weder gespeicherte Werte noch die Variantenkennung.

## Gruppierte Einstellungslisten in Anno 117 und Anno 1404

Alle drei Kartengalerien verwenden denselben Renderer für Einstellungsgruppen und dieselbe anpassbare Listenansicht mit bis zu fünf Spalten. Anno 117 folgt den vorhandenen Einträgen aus Balance, Spielstart und Welt der SettingsMenu-Assets 50976/51051/51052. Der Kaiser steht anschliessend wie in der erweiterten Kategorieabfolge; danach folgen Inhalte und Praetoren entsprechend den Navigationstabs aus Asset 153992. Kategorien ohne ausgelesene Einstellungen werden ausgelassen. Spielmodusangaben und zusätzliche Kartengeometrie bleiben getrennte Ergänzungen. Weitere interne oder unbekannte Felder bleiben unter weiteren gespeicherten Werten sichtbar. Identische doppelte Anno-117-Einträge aus Übersicht und Rohdaten werden einmal dargestellt; erzeugte und gewählte Inselgrössen bleiben getrennt.

Anno 1404 zeigt die Schwierigkeit der vorausgehenden Auswahl und anschliessend Diplomatie, Spielwelt, Allgemein und Startbedingungen in der Reihenfolge der geprüften Menüseiten. Die noch nicht ausgelesenen Siegbedingungen werden durch diese reine Anzeigeänderung nicht ergänzt. Die Modusfilter werden vor der Gruppierung angewendet: Kampagnen- und Szenariodaten erhalten keine zusätzlichen Endlosspiel-Standardwerte. KI-Namen, Kartenmasse und Inselanzahl bleiben sichtbar. Jede Gruppe verwendet eine Listenspalte. Beim Öffnen der Einstellungen bleiben Kartenbox und Kartenvorschau gleich breit. Zugeordnete Texte, unbekannte Werte, Rohdaten und Variantenkennungen bleiben erhalten.

## Anno 117: Prüfung weiterer Zuordnungswarnungen (02.12.2026)

Die Prüfung erfasst alle 1174 vorhandenen Scan-Metadaten und die aktuelle private Galerie. `GameSeed` ist laut `properties-meta.xml` ein Integer und wird als Kartenseed ohne Enum-Warnung angezeigt; die rohe Darstellung bleibt erhalten. `EnableCampaign` und `EnableScenario` sind Boolean-Schalter (0 aus, 1 ein). Das entfernt die falsche Warnung am gespeicherten Kampagnenflag.

Weitere gespeicherte Felder besitzen eindeutig deklarierte Enums: Niederlagenbedingung (`DCLossCondition`), erforderliche Siegbedingungen (`DCVictoryConditionAllOrOne`), Diplomatie-Siegbedingung sowie Obsidianvorkommen, Ausbruchsabstand und Ausbruchsdauer des Vulkans. Wo Originaltexte fehlen, verwendet die Galerie beschreibende Werkzeugtexte aus den Enum-Namen. Das bestätigt weder einen auswählbaren Menüeintrag noch eine praktische Wirkung dieser zusätzlichen Felder. Sie bleiben in der Gruppe weiterer gespeicherter Werte.

Die fünf gespeicherten numerischen Siegziele werden ausschliesslich für `None = 0` als aus angezeigt. Die aktiven IDs 1/2/3 benennen im Dataset zwar Easy/Medium/Hard, enthalten in Anno 117 aber keine bestätigten Zielmengen; sie bleiben unbekannt. Keine Investoren-, Monument- oder andere Zielzahlen aus Anno 1800 werden übernommen. Neue oder unbestätigte Werte behalten generell die Zuordnungswarnung. Die Zuordnung ändert weder Rohdaten noch Variantenkennung; neue Datentypen und Quellenprüfsummen stehen in der spielbezogenen Tabelle.

## Geprüfte Menüreihenfolge (02.12.2026)

Für Anno 117 dienen `UiConfigGameSetup` (153992), `GameSetupAdvancedDifficultiesScene` (51045) und die referenzierten `SettingsMenu/Elements` als Reihenfolgebeleg. Für Anno 1800 ist es `DifficultySettingsScene` (500679), `AdvancedPages/Options`: Die Welt beginnt mit der gewählten Schwierigkeit und dem Seed; die Kartenart steht am Ende. Fraktionen sind von KI-Charakteren getrennt, Merkmale stehen vor Startbedingungen. Nicht angebotene gespeicherte Felder wie Aufgabenbelohnungen, Aufgaben-Auszeit und feindliche Übernahme bleiben unter weiteren gespeicherten Werten. Händler und Piraten folgen der Reihenfolge aus `AvailableThirdParties`, wobei ihre eigenen gespeicherten Zustände verbunden bleiben.

Die fünf deutschen Endlosspiel-Menüseiten von Anno 1404 Venedig History Edition 4.00.4253 wurden vollständig angesehen: Diplomatie, Spielwelt, Allgemein, Startbedingungen, Siegbedingungen. Mehrspaltige Seiten werden zeilenweise von links nach rechts gelesen. Neutrale Kräfte gehören zur Spielwelt; Baukostenrückerstattung steht vor Aufträgen; Startruhm steht vor Startguthaben; Sabotage und Ratsversammlung stehen unter Startbedingungen. Die vorhandene Zusammenfassung der Katastrophen bleibt erhalten. Die ausdrücklich gewünschte Kartenabmessung direkt unter dem Kartengrössen-Auswahltext ist eine zusätzliche Galerieangabe; die Inselanzahl steht bei weiteren gespeicherten Werten. Rohdaten, Wertzuordnungen, Spielmodusfilter und Variantenkennung werden nicht geändert.

Der quellenbasierte Testdatensatz `tests/fixtures/setup_menu_order.json` prüft die Reihenfolge auch dann, wenn der Exporter Einträge in umgekehrter Reihenfolge liefert. Zusätzliche oder unbekannte Einträge bleiben erhalten.
