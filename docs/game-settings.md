# Map and game settings: DE/EN labels

[English](game-settings.md) · [Deutsch](game-settings.de.md)

The Anno 1404 gallery omits the unresolved internal `EnableTraderQuests` field (trader quests), retaining its raw metadata. Two controlled base-game comparisons with identical seed 55316 and quest frequency off/often both store `EnableTraderQuests = 1`; only `QuestFrequency` changes from 0 to 2 and difficulty points fall from 330 to 310. Enabling the 25-completed-quests victory condition in the fourth Venice comparison likewise changes `VCQuestsFinished` from 0 to 1 while the trader-quests field remains 1. This does not prove that the field is historical or ineffective. The base-game comparison additionally confirms difficulty `0 = easy` and starting balance `2 = 50,000 gold`.

Galleries use a verified game-specific label table. Canonical sources are `templates/game_settings.json`, `shared/anno_game_settings.py` and the shared language resources. The Python module is imported from `shared/`; runtime resources are read from the central `templates/` folder. Full game files are not distributed. Anno 1404 still needs no game installation for its demo or regular save export.

## Sources and value mappings

Local game data inspected on 2026-11-24, supplemented for Anno 1404 by comparisons and scenario analysis through 2026-12-02. The table records text IDs, enum names, dataset names and SHA-256 hashes of inspected dataset files. Confirmed original headings have `label_origin: game`; descriptive tool headings have `label_origin: tool` where an original heading could not be confirmed. Technical keys and unknown values are not replaced with guessed game terms.

| Game | Evidence |
|---|---|
| 117 | `config.rda`: `data/base/config/export/assets.xml`, `properties-meta.xml`, `data/base/config/game/datasets.xml`, `data/base/config/gui/texts_german.xml` and `texts_english.xml`. `DifficultySettings` asset `2002450`, `SettingsMenu` headings and `MapTemplateType` text references. |
| 1800 | `data/config/export/main/asset/assets.xml`, `properties-toolone.xml`, `datasets.xml`, `data/config/gui/texts_german.xml` and `texts_english.xml`. Asset `2002450`: `DifficultySettings/Descriptions` and enum `ValueName` references. |
| 1404 | `data/config/game/properties.xml` and `datasets.xml`, plus DE/EN texts in `data/loca/{ger,eng}/txt/interface.txt`. Named `Choice` datasets use their declared zero-based order. Base/Venice language files were inspected; this does not replace checking every option in every edition in-game. |

Messages use `gameSetting.<game>.<key>.*` in both language files. Exporters bind these keys explicitly in HTML; they are **excluded** from global word matching. Identical words can have different translations for different options. Custom names, raw values and unmapped content remain unchanged.

## Corrected contexts

- **117:** `SetupRawMaterial` is **Bauplätze / Building Slots**; `SetupFertility` is **Fruchtbarkeiten und Vorkommen / Fertilities and Lodes**. Saved setup island size uses `DCStartSessionIslandSize`: `0 = Large`, `1 = Medium`, `2 = Small`. Generated geometry uses `IslandSize`: `0 = Small`, `1 = Medium`, `2 = Large`. Generated sizes therefore have separate descriptive labels. The previously shared size dictionary was incorrect for raw setup values.
- **117:** Non-sequential IDs follow the datasets, including research `7 = Medium` and relocation `2 = PayCredits`. Visible menu order is not used as a numeric scale.
- **1800:** Original labels include **Art der Karte / Map Type**, **Startweltgröße / Starting World Size** and **Erzvorkommen / Mineral Deposits**. Island sizes are **Mainly Small/Medium/Large** and do not share starting-world size labels.
- **1404:** Original labels include **Kartengröße / Map size**, **Inselgrößen / Island size** and **Startguthaben / Start balance**. Confirmed Choice values use contextual translations: German “normal” can mean “medium” here without changing other “Normal” messages.

Original game spelling, case and `ß` are preserved in imported text. German documentation and tool-authored messages retain Swiss spelling.

## Limitations

Anno 1800's hidden **Hafenarbeiter / Dockworkers** is the original text ID `11017` associated with the saved setup field `SetupDistributionWorkforce`. Its dataset labels are Plenty/Medium/Sparse. This is a stored setup option, not a count of dockworkers or a population tier. Its practical effect in the released game has not been verified; the label alone does not establish an active gameplay mechanic.

Unknown values retain the raw value with **unbekannte Zuordnung / unmapped value**. Missing values show **nicht verfügbar / not available**. Unconfirmed bitmasks, composite starting conditions and internal setup fields are not guessed. In particular, “Start situation” is a 1404 menu group, not a confirmed label for each individual starting field.

Current game data does not prove unchanged historical semantics. Presentation labels leave saved raw values intact. For Anno 1404, nested disaster bitsets are additionally read and included in variant identity as described below. Display uses the bundled verified table; future game updates need comparison against text IDs and datasets. PNG labels and custom object/profile names are outside the HTML switch. Excel uses German labels.

Regression tests cover opposite size scales, non-sequential IDs, contextual translations, unknown raw values, both languages and offline exports. File inspection does not replace an in-game visual check.

## Anno 1404: confirmed comparisons and mode boundaries (2026-12-02)

Mappings combine installed game-data definitions with controlled menu/save comparisons in the base game and Venice History Edition. Not every combination or game version was tested. Raw settings and variant identity are retained; display values are filtered separately by game mode. Older metadata caches are reread on the next requested export.

**Continuous game:** Confirmed setup values are displayed. Difficulty `0/1/2` means easy/medium/hard. Starting situations use the `StartWithWarehouse:StartShips` pair: `0:1` flagship, `0:2` with escort, `0:3` with armada, `1:0` warehouse, `2:0` full warehouse and `3:0` overflowing warehouse. Starting balance `0/1/2/3` means 10,000/30,000/50,000/80,000 gold; starting honour `0/1/2/3` means off/100/200/300 honour. Starting treaties read `m_InitialTreaty`: `0` war, `1` peace, `2` trade, `3` alliance. Zero is established by the installed dataset, not by a normally offered war option in the continuous-game menu.

| Espionage | Sabotage | Council |
| --- | --- | --- |
| 0 | off | off |
| 1 | on | off |
| 256 | off | on |
| 257 | on | on |

`TownAcquisition` additionally reflects the warehouse starting situation. Off/on is confirmed for pairs `0/1`, `16777216/16777217`, `33554432/33554433` and `50331648/50331649`. Only these eight values and the four observed sabotage values are translated; no decoder for arbitrary integers is inferred.

**Disasters:** The base game and Venice store five and six bits respectively. Single options are `00100/000100` tornado, `01000/001000` sandstorm and `10000/010000` thunderstorm; Venice additionally confirms `000001` fire, `000010` plague and `100000` volcano. Confirmed combinations are base `11011` (fire, plague, sandstorm, thunderstorm) and `11111` (all five), Venice `011011` (fire, plague, sandstorm, thunderstorm) and `111111` (all six). Leading zeros are preserved. Other patterns remain unmapped. An explicitly present empty element means off; a missing element remains unavailable.

**Campaign:** Only `MissionDifficulty` is displayed as campaign starting conditions: `0` easy, `1` medium, `2` hard. Three separate chapter-I starts confirm the mapping. `Difficulty` stayed 0; `StartCredit` stayed 1 although actual gold was 12,000/6,000/2,000. Generic continuous-game setup parameters are therefore not displayed as actual campaign conditions.

**Scenarios:** Generic setup defaults are not presented as actual scenario settings. Map dimensions and AI participants remain visible. In The Fall of di Mercante, ScenarioID 6 loads Scenario_15.www. Trigger 62 in Scenario_15.abl sets the alliance between the human (slot 0) and Giovanni (slot 1, profile 1645026); trigger 119 sets and locks it. The scenario preset omits an explicit InitialTreaties choice, whose War/0 default remains stored as `m_InitialTreaty=0`. The actual treaty list nevertheless contains AllianceTreaty in both directions. The display claims neither a war nor a universal treaty rule for other scenarios. Current diplomacy is not reconstructed from the setup field.

**Internal and unresolved fields:** `RandomMap` is omitted from setup displays: loading and resaving the same generated world changed only this setup field from 1 to 0. The legacy `InitialPeaceTreaty` field remains separate from the treaty enum and hidden. `EnableTraderQuests` remains unresolved and hidden; quest frequency and the tested 25-completed-quests victory condition did not change it. Complete difficulty-point formulas, thresholds, further bit patterns and other game versions are not confirmed.

**Scenario titles:** Six base-game presets (GameType 5) and 15 named Venice scenarios (GameType 1) use verified original German/English titles. Presets resolve through zero-based GameTypeVariation; Venice scenarios through the title ID referenced by their Custom preset or the exact known level path. ScenarioID alone and save filenames are not name evidence. In particular, Scenario_15 is The di Mercante Case, whereas GameType 5 with variation 3 is Guild master. Explicit saved LevelName titles take priority and are not translated. Unknown or conflicting identifiers retain the generic Scenario label. Titles appear in map card headings and the Excel game-mode column without changing variant identity.

## Anno 1800: verified menu labels (2026-12-02)

All six advanced pages of the German single-player sandbox setup were inspected without starting a game. Influence offers High/Medium/Low, with dataset IDs 1/2/0. Skyscraper Upkeep offers Low/Medium/High, with IDs 0/1/2. Internal value 3 means `Unspecified` for both fields; it is descriptive tool text, not a fourth observed menu choice. Preset IDs 0/1/2 have the menu titles Normal/Advanced/Expert despite their Easy/Normal/Hard enum names. Verified scenario presets are described below; other unresolved preset IDs remain visibly unmapped. English labels come from matching installed text IDs; the English menu was not visually inspected.

Victory targets display `DifficultySettings/Amount` numbers instead of generic ValueName quantities such as “Sparse”. Raw values 1/2/3 mean: monuments 1/2/3, investors 1/2500/5000, population 5000/10000/25000, wealth 250000/500000/1000000 and income 5000/10000/25000. Raw value 0 means off. The first enabled target of each condition was checked in the menu; the remaining amounts are verified from installed definitions. Only pirates use `DCThirdParty` difficulty levels: 0 Medium, 1 Hard, 2 Off. Isabel Sarmento, Eli Bleakworth and Madame Kahina have no `HasDifficulty` flag; their states are displayed as Active for 0 and Inactive for 2. Unverified trader value 1 remains unmapped. Profiles and states are paired per entry, including missing states. Known `ActiveDLCs/DLC` IDs reuse the summary names; unknown IDs remain visible as raw values.

`SetupDistributionWorkforce` is omitted from save and saved-preset gallery details. Raw scan metadata and variant grouping are preserved. Loss condition and island-health loss condition were not offered in the sandbox menu; no additional menu wording or gameplay effects are inferred for them.

English text 11020 contains only a missing-localisation marker. Its heading therefore uses the descriptive tool fallback “Loss condition”. The `DCLossCondition` values use descriptive translations: bailout with slow liquidation (0), bailout with fast liquidation (1), and bankrupt (2). These translate technical enums rather than additionally verified menu texts. The island-health loss condition uses the verified `DCLoseConditionIslandHealth` dataset: 0 off, 1 on. Runtime effects of both options remain untested.

`GameSeed` is a numeric map identifier, not an enum. The gallery displays it as Map seed without an unmapped-value warning, preserving its exact raw numeric representation.

Further verified types: `EnableCampaign`, `EnableScenario`, `CreativeMode`, and `Customizable` are Boolean switches (0 off, 1 on). `Maps/Asset` holds session asset references and displays known regions; `SecondParties/Participant/value/id` uses the `ParticipantID` dataset and displays verified AI names. Participant IDs are not profile asset GUIDs. Active mod IDs are integer identities, while local mod IDs are strings; both remain unchanged. Unknown references retain their warnings. Preset IDs 11/13/15 are displayed as scenario presets with their technical enum names ScenarioGGJ/Scenario02/Scenario03. Other unresolved values, especially `PeerCount`, remain unchanged.

The Anno 1800 settings overview and full details share grouped lists. The order World, Characters, Faction Customisation, Features, Starting Conditions, and Victory Conditions follows the installed advanced menu pages; Game mode and content and Other saved values provide additional groups. Each group uses one box with a simple list of up to five columns, reducing the column count automatically on narrower screens. Character and DLC names remain compact comma-separated lists. Grouping changes neither saved values nor variant identity.

## Grouped settings lists in Anno 117 and Anno 1404

All three map galleries share one settings-group renderer and the same responsive list layout with up to five columns. Anno 117 follows the available entries from Game Balance, Game Start, and World in SettingsMenu assets 50976/51051/51052. Emperor follows the advanced category order; Content and Governors then follow navigation tabs from asset 153992. Categories with no exported settings are omitted. Game mode metadata and additional map geometry remain separate supplements. Other internal or unknown fields remain visible under Other saved values. Identical duplicate Anno 117 entries from the overview and raw setup are displayed once; generated and selected island sizes remain separate.

Anno 1404 shows the preceding difficulty choice, then Diplomacy, Game world, General, and Starting Conditions in verified menu-page order. This display-only change does not add decoding for the currently unexported victory conditions. Mode filters run before grouping: campaign and scenario data gain no additional sandbox defaults. AI names, map dimensions, and island counts remain visible. Each group uses one list column. Opening settings preserves the card width and map preview size. Existing labels, unknown values, raw metadata, and variant identities are preserved.

## Anno 117: audit of further mapping warnings (2026-12-02)

The audit covers all 1174 existing scan records and the current private gallery. `GameSeed` is an Integer in `properties-meta.xml` and is displayed as Map seed without an enum warning, preserving its raw representation. `EnableCampaign` and `EnableScenario` are Boolean switches (0 off, 1 on), removing the false warning on the saved campaign flag.

Other saved fields have explicitly declared enums: loss condition (`DCLossCondition`), required victory conditions (`DCVictoryConditionAllOrOne`), diplomacy victory condition, and volcano obsidian deposits, eruption interval, and eruption duration. Where original texts are absent, descriptive tool texts translate the enum names. This establishes neither a selectable menu item nor a runtime effect for these additional fields. Except for the hidden victory-condition fields described below, they remain under Other saved values.

An in-game inspection on 2026-12-03 found no configurable victory conditions in the current setup: all six advanced categories and their full lists were checked, together with the party overview. The Anno 117 map gallery therefore omits all saved `SetupVictoryCondition*` fields, including the five numeric targets, the all/one switch and diplomacy. Raw scan metadata and variant grouping are preserved. The five target datasets define `None = 0` and Easy/Medium/Hard for IDs 1/2/3, but the installed balancing asset contains no target tables, and no target amounts were established. This does not prove that the engine ignores these fields in every context. No amounts are copied from Anno 1800; that game's configurable victory conditions remain visible.

## Verified menu order (2026-12-02)

Anno 117 ordering comes from `UiConfigGameSetup` (153992), `GameSetupAdvancedDifficultiesScene` (51045), and referenced `SettingsMenu/Elements`. Anno 1800 ordering comes from `DifficultySettingsScene` (500679), `AdvancedPages/Options`: World begins with the selected difficulty and seed, with map type last. Factions are separate from AI characters, and Features precedes Starting Conditions. Saved fields not offered there, such as quest rewards, quest timeout, and hostile takeover, remain under Other saved values. Traders and pirates follow `AvailableThirdParties` order, retaining each profile's own saved state.

All five German continuous-game setup pages in Anno 1404 Venice History Edition 4.00.4253 were inspected: Diplomacy, Game world, General, Starting Conditions, Victory Conditions. Multi-column pages are read row by row from left to right. Neutral powers belong to Game world; demolition refunds precede quests; starting honour precedes starting balance; sabotage and the council belong to Starting Conditions. The existing combined disaster text is preserved. Map dimensions directly beneath the selected map size remain an explicitly requested gallery addition; island count belongs to Other saved values. Raw metadata, value mappings, mode filters, and variant identity are unchanged.

The source-based fixture `tests/fixtures/setup_menu_order.json` checks order even when exporter input is reversed. Additional or unknown entries remain visible.
