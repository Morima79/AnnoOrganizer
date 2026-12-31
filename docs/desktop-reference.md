# Desktop reference

[English](desktop-reference.md) · [Deutsch](desktop-reference.de.md) · [Illustrated beginner guide](desktop.md) · [README](../README.md)

The desktop interface configures and runs the existing Anno 117, 1800 and 1404 tools. It can run as a portable Windows x64 package or from source with Python 3.11 or later including Tkinter. Console launchers remain available in the complete repository; game folders use the shared modules in its root.

While a job is running, the application uses a wait cursor and restores the normal cursor after completion, cancellation or failure. During generation the status shows the current phase and its completed/total count, for example **Processing saves · 123 of 353**. The progress bar refers to that phase rather than the whole batch. Reading map data, creating map variants, reading statistics and processing stamps have separate counters; preparation and writing reports remain indeterminate when no useful total exists. Anno 1404 reads all save metadata but renders only the newest save per displayed map variant. Historical saves still contribute to filtering, campaign history and statistics. Compatible metadata from cache version 5 is reused; version 6 also permits historical entries without PNGs, and missing displayed images are regenerated.

Gallery outputs contain only HTML, Excel and required images. Internal metadata, caches and locks are stored in local AppData, separately for each game and output target. Automatic settings backups are stored under `%LOCALAPPDATA%/AnnoOrganizer/backups/settings/<configuration>/`; only the ten newest backups per configuration are kept, with older backups deleted after a successful save.

The required **Root output folder** supplies the default `reports` and `stamps` destinations. It may also contain a separate input folder such as a save archive, provided actual write destinations do not overlap any inputs. Internal working data and demos use local AppData. Leaving **Logs** blank uses the per-game/per-output log directory in AppData; an explicit log path is preserved.

## Portable Windows package

Download the Windows x64 ZIP from the [releases](https://github.com/Morima79/AnnoOrganizer/releases/latest), extract the entire archive and open **AnnoOrganizer.exe**. Keep `_internal/` beside it. Python and runtime packages are included; the target machine needs neither Python, pip nor an installer. The package targets Windows 10/11 x64. It is unsigned, so Windows may show a SmartScreen reputation warning. Check the source and SHA-256 checksum; signing is a separate step. No security barriers are bypassed and no automatic updates are installed.

The executable uses the same worker through `--worker --game ...` and stores personal data outside internal resources. `BUILD.json` records the source commit, package version and resource hashes; `THIRD-PARTY-NOTICES.txt` and `licenses/` provide license texts. The Windows package has been published since v0.1.15 through the [existing release workflow](publishing.md). Local builds remain separate from published release assets.

## Source launch and first run

Run from the repository root:

```powershell
.\Launch.cmd --gui
```

The launcher prepares the Python environment and required packages as before. With an existing environment, you can also run:

```powershell
.\.venv\Scripts\python.exe launch.py --gui
```

Opening a game for the first time automatically creates its `settings.json`. Windows supplies the actual Documents folder, including folder redirection; Steam/Ubisoft registrations supply the 117/1800 installation where available. Standard save and stamp folders under Documents are configured. For 1404, existing `Savegames` folders for the base game and Venice are included. New outputs go to `Documents/AnnoOrganizer/Anno 117/`, `Anno 1800/` or `Anno 1404/`, with `reports/`, `stamps/` and `logs/` subdirectories. Input folders are never created or modified.

Choose the desired game on the left, review detected paths and press **Generate**. **Maps and Excel** is selected without a saved choice. Missing installations or input folders must be supplied in the fields; the error identifies the affected path. Existing settings and selected external files remain unchanged.

**Bundled demo** remains a separate action that reads bundled examples only. Starting it shows a notice with the demo output folder and explains that personal galleries will not be updated. Status explicitly says **Generating demo** during the run. Normal exports and **Update all galleries** do not show this notice. Anno 117 and 1800 require their game resources for demos too. The Anno 1404 demo requires no game installation. Demo outputs stay in local AppData, separately for each game and root output folder.

The absolute output destination is displayed before starting. The window stays responsive while processing; inputs, game/language selection, tabs and other action buttons are disabled. **Cancel** and read-only access to existing galleries remain available. Galleries open in the default browser. No private data is uploaded.

**Open galleries** opens all existing map and stamp galleries for this game in the displayed output destinations, including separate demo outputs by default. The small arrow beside it offers individual selection. Existing pages are available immediately after restarting and after failed or cancelled jobs. Availability is checked periodically; it does not indicate that the current job succeeded.

Under **Gallery home**, turn off **Show demo galleries and demo reports** to hide demo results from **Open galleries** and **Open Excel report** across all games. The preference is saved immediately. Both controls show demo results while **Bundled demo** is selected and follow the saved preference again when you switch actions. The demo files remain available. **Open galleries after generation** can still open demo galleries automatically after a demo run.

The gallery button and selection arrow share one outline with a subtle inner divider. The left side opens all visible galleries; the right side selects an individual gallery. The arrow area is compact with a centred arrow. If Windows cannot open a gallery in the default browser, the GUI shows its path for opening the file directly.

The expanded gallery selector uses the same dark background and light text as the interface. Its highlighted entry is gold.

The **Open galleries after generation** checkbox opens newly generated galleries in the default browser after a successful run, including demos. For **Update all galleries**, pages open after the entire successful batch finishes. Failure, cancellation or closing the GUI prevents automatic opening. The option is initially disabled and is saved in `gui.json` for the next launch.

## Edit and reuse settings

**Open home page** next to **Open galleries** opens the personal gallery overview in the browser. Choose **Gallery home** in the left navigation for its settings. **Save and create gallery home** creates `annoorganizer-start.html` in the selected folder. Leave the folder blank to use `%LOCALAPPDATA%/AnnoOrganizer/gallery-home/`. The folder is saved in `gui.json`.

**Also generate gallery home** sits next to **Open galleries after generation**. Enable it to create or refresh the home page after a successful gallery export. The option is saved and is off by default. An export preserves an existing back link when its home page is available.

**Open gallery home after generation** opens the existing or newly generated home page after a successful gallery export. Turn off **Open galleries after generation** to open only the home page. If the home page is missing, enable **Also generate gallery home** to create it in the same run. The opening option is saved independently and is off by default.

A demo run uses `annoorganizer-demo-start.html` in the selected home page folder. It links only the available demo galleries. When **Open gallery home after generation** is enabled, a demo run creates and opens this page even if **Also generate gallery home** is off.

Under **Gallery home appearance**, choose **Light (Anno 117)** or **Dark (Anno 1800)**. The overview displays the game logos and opens galleries in new tabs. **Gallery home** at the top of each linked gallery takes you back to the overview.

**Create desktop shortcut** saves the output folder and appearance, creates the home page and adds `ANNO - Galerien` to the Windows desktop. Use the button again after changing the output folder to point the shortcut at the new location.

With **Maps and Excel** or **Stamp gallery** selected, **Update all galleries** updates the personal galleries for all usable games in one click, covering up to three map and two stamp galleries. Selecting **Bundled demo** changes the button to **Update all demo galleries**. This run uses the bundled examples and separate demo output folders. Anno 117 and 1800 require their installed game resources. The Anno 1404 demo needs no installation. The automatic opening options also apply to the demo home page.

Loaded unsaved drafts are included, and saved configurations are read for games that have not been opened yet. A combined update preserves personal configuration files.

Before the first job in a personal batch, the GUI checks every required input, game resource and output destination. Missing installations, missing 1404 save folders or games without input folders are skipped. If only the save or stamp folder is missing for 117/1800, the other gallery can still be updated. A completion notice lists successfully updated galleries and games or individual galleries that are absent or not configured, with reasons. If no game is usable, setup information appears without starting a worker. This supports users who only use one game.

Other configuration errors or overlapping destinations prevent startup and are listed with game identifiers. Planned jobs run sequentially; status shows the job number, game and action. Failure or **Cancel** stops remaining jobs. Already published galleries are retained; the sequence is not one transaction. Summaries are stored in `<GUI data directory>/logs/all-games-last-run.json` for personal galleries and `<GUI data directory>/logs/all-demos-last-run.json` for demo galleries. Galleries remain accessible through their respective game views.

Actions appear in this order: **Maps and Excel**, **Stamp gallery**, **Bundled demo**. The last selected action is saved immediately per game in `gui.json` and restored when switching games or restarting. Saving the personal configuration is not required. Without a valid saved choice, **Maps and Excel** is selected; Anno 1404 has no stamp gallery.

- **Use file**: Select an existing `settings.json` and review resolved destinations. The file stays in place; only **Save** modifies it. Relative paths remain relative to its directory.
- **Import copy**: Select the source and review the import destination and resolved paths. Confirming saves the copy. Known relative paths and implicit output defaults retain their original destinations. Unknown keys are preserved. The source remains unchanged; source and destination must be different files. Replacing an existing destination requires additional confirmation and creates a backup.
- **Default file**: Return to this game's saved GUI configuration or create a missing default file with automatically detected values. An external file selection is replaced only when the selected default file is saved.
- **Reload**: Read the current file again. Discarding unsaved changes requires confirmation.
- **Save**: Write displayed values to the file shown under **Settings file**. Previous content is backed up under `backups/` beside that file. If another application changed it since loading, reload instead of overwriting.

The **Inputs** and **Outputs and time zone** tabs contain game-specific fields. Anno 1404 also has an optional **Game installation** field for original island graphics; without it, and in the bundled demo, maps retain the saved height raster. [Map comparison](../anno1404/README.md#island-graphics). For Anno 1404, each save folder has its own single-line path field without wrapping; **Add folder** and **Remove** manage multiple folders. Empty optional output fields use existing default subdirectories. Scrollbars keep fields accessible in small windows. For keys and placeholders, see [settings documentation](settings.de.md) (German).

**Browse** opens the resolved path from that field. Relative paths use the configuration directory; placeholders such as `${DOCUMENTS}` are expanded. For destinations that do not exist yet, the nearest existing parent opens. Game installation browsing displays EXE files: select the game's executable, including one inside a `Bin` subdirectory. The GUI locates and checks its matching `maindata` folder and enters that path. Game or `maindata` folders can still be entered directly.

**Time zone** controls report timestamps and normally needs no changes. `Europe/Zurich` suits Switzerland, including daylight saving time. Other IANA time zones remain configurable for other regions or existing configurations. Anno 1404 map galleries use local Windows time for file timestamps; statistics use the configured time zone.

**Generate uses displayed values without saving the personal configuration.** Each job receives a temporary configuration copy with the same resolved path destinations. That copy is removed after the process exits. Demo runs stay under the separate demo area in local AppData and ignore separate personal report, stamp and log destinations.

New GUI files are created under `%LOCALAPPDATA%/AnnoOrganizer/<game>/settings.json`, with new outputs in `AnnoOrganizer/Anno <number>/` under the detected Documents folder. GUI preferences are stored in `gui.json` alongside game directories. Upgrades never overwrite existing settings or personal paths. Console launchers retain their existing defaults. To explicitly choose another GUI data directory:

```powershell
.\Launch.cmd --gui --gui-data-dir "D:/AnnoOrganizer Data"
```

Only one interface runs per GUI data directory. A second launch shows a notice instead of writing competing preferences. The OS-owned lock is released after a process crash too. Separate GUI data directories remain possible; existing output locks still protect shared destinations.

You can also open an external configuration directly:

```powershell
.\Launch.cmd --gui --game anno1404 --config "D:/My Annos/1404/settings.json"
```

## Language, status and cancellation

Main, About and Logs window positions, sizes and maximized states are saved in `gui.json` and restored when reopened. Minimized states are not restored; windows are moved into a reachable screen area after monitor changes. About and Logs belong to the main window and stay above it. The selected tab and active language are highlighted in gold; tab sizes remain unchanged when switching.

On first launch, the preferred Windows display language selects the interface: `de`, `de-DE`, `de-CH` or `de-AT` selects German; other languages or detection failures select English. **DE/EN** can be changed when no job is running; the saved manual choice takes precedence on subsequent launches. Inputs, game, action and selected tab survive language changes. HTML galleries keep their independent language choice; raw data, paths and logs are not translated.

Status names the current processing step. The moving indicator shows activity rather than an estimated percentage. **Cancel** requests cooperative cancellation. An active parser or publication may finish before the next safe boundary. Closing during processing asks whether to cancel. **No** lets the job continue; **Yes** requests cancellation and waits for process completion before closing. Unsaved settings are then offered for saving as during normal closing. Force quitting through Task Manager is not an orderly cancellation.

Success is displayed only when the worker completion and process exit code agree. Failure or cancellation reports possible partial output. **Logs** shows diagnostics and action logs. **About** shows development version, license information and a link to GitHub releases; no automatic update takes place.

Each game's latest job and error details are saved to `<GUI data directory>/logs/<game>-last-run.json`. Errors that occur before generator logs start remain readable after closing the GUI. These files may contain personal paths and stay local.

The log window follows the selected game and restores its saved diagnostics and log files after restart. Combined updates retain both map and stamp logs per game. **Open Excel report** opens a single available workbook directly in the Windows default application, including after restart. A selection menu appears when the regular workbook and a visible demo workbook are both available.

## Current limitations

The published package remains unsigned. The extracted executable was locally tested with all five demo galleries and installed 117/1800 game resources, from a different working directory with unusable Python search paths. DE/EN, state transitions, configuration import and a 1404 GUI demo were checked separately. Independent acceptance on a fresh Windows system without development tools remains outstanding; altered Python search paths do not fully replace that check. GUI, CLI and direct generator calls now reserve their actual output trees, including nested paths, logs and stamp caches, across processes. OS-owned locks release reservations after a process crash too. Stamp galleries and resource caches are generated in working copies and published only after successful processing. Cancellation before publication preserves existing contents; publication failure triggers rollback. If another application blocks rollback too, backup copies and `RECOVERY.json` are retained at the location reported in the log. Original saves and stamps remain read only. Overlapping stamp/cache destinations and links inside these output trees are rejected. Multiple demo actions do not form one transaction; actions completed before a later failure may remain published.

Unofficial project by Morima79, unaffiliated with Ubisoft. Use at your own risk under the [Morima79 Software License 1.0](../LICENSE). Further architecture and acceptance details: [GUI proposal](desktop-gui.md).
