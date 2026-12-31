# Anno 1404, Venice and History Edition

[![Tests](https://github.com/Morima79/AnnoOrganizer/actions/workflows/tests.yml/badge.svg?branch=main&event=push)](https://github.com/Morima79/AnnoOrganizer/actions/workflows/tests.yml)
[![Latest release](https://img.shields.io/github/v/release/Morima79/AnnoOrganizer?sort=semver&label=Release)](https://github.com/Morima79/AnnoOrganizer/releases/latest)
[![Demo galleries](https://img.shields.io/badge/Demo-Galleries-2ea44f)](https://morima79.github.io/AnnoOrganizer/)

[English](README.md) · [Deutsch](README.de.md)

This game folder is part of AnnoOrganizer. Use the Windows EXE or keep the complete source repository together: the game launcher uses the shared Python runtime in `../shared/`. Source game files are read only. Menus and log messages remain German; HTML galleries provide a DE/EN switch.

The source edition requires the complete repository. All `Launch.cmd` entry points use the central `.venv/` and `requirements.txt` in the repository root.

Optional installed game data supplies the original island graphics for regular map exports. Without the game, and always in the bundled demo, maps retain the saved-height renderer. Static previews can include preset campaign buildings; they do not show current construction. See [gallery rendering](../docs/gallery-templates.md).

## Preview

Unreadable saves are skipped with a diagnostic in the export log and retried on the next refresh. This includes autosaves that are still being written. Original saves are never changed. If no readable saves remain, the existing gallery is kept. Rendering and output errors still stop the export.

Standardised gallery header and three map variants from Anno 1404, Venice and the History Edition.

[<img src="docs/images/map-gallery-en.jpg" alt="Map gallery with population and residences" width="360">](docs/images/map-gallery-en.jpg)

[Open the compact map gallery HTML demo](https://morima79.github.io/AnnoOrganizer/anno1404/maps/)

Demo Excel: [workbook](https://morima79.github.io/AnnoOrganizer/downloads/anno1404-map-demo.xlsx) · [ZIP with map images](https://morima79.github.io/AnnoOrganizer/downloads/anno1404-map-demo.zip). Workbooks are in German. Extract the ZIP completely to use the map links. Counts and money use integer display with grouping; seeds have no grouping.

Map images in all three games open in a dialog with original-size/fit zoom, PNG download and DE/EN controls. Browser Back closes the image and preserves gallery filters; Forward reopens it. Own and rival islands can be marked independently in player colours. Anno 1404 also marks saved traders and corsairs with numbers and their actual names in the legend. Neutral service buildings such as robber baron castles and mountain monasteries receive teal neutral-faction markers with their building and occupant names; road connections and current offers are not evaluated.

Map image headers show the region or game, seed and source save filename. Map, stamp and thumbnail images keep stable filenames; unchanged files are not rewritten during updates. This reduces deletions and syncing in OneDrive output folders.

Below the map overview, expand **Islands & resources** to link the interactive map with island names, players, fertilities and resources. The island boxes start collapsed; **Only my islands** filters the map and list together. Enlarging the interactive map retains island numbers and resource hover lists.

## Island graphics

Normal exports automatically use the original island graphics when the installation is found. If needed, select the game EXE under **Inputs → Game installation** and save the setting. Without the game, or when a graphic is missing, the saved height raster remains available. The **bundled demo always uses the height raster**, even with the game installed.

Both images show the same bundled Demo-03 save (seed 75658). Island positions, map extent and markers are identical. Click an image for full resolution.

| With installed game graphics | Without game graphics / bundled demo |
|---|---|
| [<img src="../site/guide/images/user-guide-1404-map-game-graphics.jpg" alt="Anno 1404 seed 75658 with original island graphics" width="360">](../site/guide/images/user-guide-1404-map-game-graphics.jpg) | [<img src="../site/guide/images/user-guide-1404-map-heightmap.jpg" alt="The same Anno 1404 map rendered from the saved height raster" width="360">](../site/guide/images/user-guide-1404-map-heightmap.jpg) |

Game graphics are static previews. They can contain preset campaign buildings and do not represent current construction. Save analysis remains read-only.

## Quick start

Install Python 3.11 or later if needed, then double-click **Launch.cmd** and choose **Demo** (or press Enter). The launcher sets up the Python environment and packages automatically on first use; this requires an internet connection. Missing settings are created automatically.

This folder includes **4 saves and 0 stamps**. The demo uses these files without changing personal settings. For 117 and 1800, the game installation is detected automatically where possible; otherwise only the installation path is requested. Anno 1404 needs no game installation. No manual save/stamp path changes or game imports are needed. Results open in the browser and are written to a separate demo area in local AppData.

[Included examples](demo/README.md). For command-line use after setup:

```powershell
.\.venv\Scripts\python.exe launch.py --action demo
```

## Commands

Build the map gallery and Excel report:

```powershell
.\.venv\Scripts\python.exe launch.py --action analyze
```

A stamp gallery is not implemented for Anno 1404.

`--non-interactive` requires `--action` and an existing configuration; it disables prompts and automatic settings creation. Add `--no-open` to keep the browser closed.

Use `--check` to validate paths without generating output, `--no-open` to suppress the browser, `--config PATH` for an alternative settings file, or `--rescan` to ignore save-metadata caches during analysis. Close the report in Excel before updating it.

New output defaults to `local-data/` next to this launcher. Gallery files are `reports/map-gallery.html` and, where supported, `stamps/stamp-gallery.html`. With no explicit log path, logs are stored in local AppData. Stamp names, custom layouts and source files are not renamed or edited.

Detailed documentation is currently in German: [Settings](../docs/settings.de.md), [Formats and limitations](../docs/formats-and-limitations.de.md). This is an unofficial project with no affiliation to Ubisoft. Game logos are included for identification and are not covered by the tool code's licence; game resource archives are not bundled. Tool code: [Morima79 Software License 1.0](../LICENSE) ([Deutsch](../LICENSE.de.md)).

Use **DE / EN** at the top right to switch gallery language; all galleries also offer the switch in the image viewer. Search, filters and open views are preserved. The browser remembers your choice when storage is available. Both languages are embedded in the HTML and work offline. Custom names, paths, labels inside PNGs and Excel reports retain their original language.

## Current save statistics

The map gallery shows each campaign’s latest save with population, wealth, balance, residences and ships. Statistic groups start collapsed; tiers, blueprints and other details appear only when opened. Previous save and playtime information is grouped under **Save details**. Values that cannot be read reliably show **not available**. Excel adds an **Aktuelle Spielstände** worksheet. [Data sources and limitations](../docs/save-statistics.md).

## Use and redistribution

Use these scripts at your own risk. They are supplied without warranty. The warranty disclaimer and liability terms in [LICENSE](../LICENSE) apply.

You may share your exported galleries and reports under the AnnoOrganizer supplement. Redistributing the software itself, including modified versions, generally requires prior permission. Preserve the copyright notice naming **Morima79**, the link to the [original repository](https://github.com/Morima79/AnnoOrganizer) and the applicable licence notices. Check rights to embedded game content separately.

## Online demos

[Map gallery / Kartengalerie](https://morima79.github.io/AnnoOrganizer/anno1404/maps/) · [All demos / Alle Demos](https://morima79.github.io/AnnoOrganizer/)

The online galleries show the bundled examples without installation. Automated releases and GitHub Pages are documented in the [publishing guide](../docs/publishing.md).

Save counts and playtime are listed in each campaign’s save details. Map variants show only totals; playtime comparisons stay within one campaign.

Map and game settings use verified DE/EN game labels with contextual value mappings. Unknown values remain explicit. [Original labels and limitations](../docs/game-settings.md).
