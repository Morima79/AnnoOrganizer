# ANNO - Organizer for Windows x64

[English](README.md) · [Deutsch](README.de.md)

**Start here: [Step-by-step guide with pictures](https://morima79.github.io/AnnoOrganizer/guide/?lang=en).**

The **User guide** button opens the website in the selected language; an internet connection is required to view the guide.

Extract the entire ZIP, then open **AnnoOrganizer.exe**. Keep `_internal/` beside the executable. No Python installation, installer, runtime pip or administrator access is required. Anno 117 and 1800 still require their installed game resources; the Anno 1404 demo needs no game installation.

Select a game and check the detected installation and standard input folders. **Maps and Excel** is selected on first launch; press **Generate** to process your own saves, or select **Stamp gallery** for 117/1800 stamps. To try the examples instead, explicitly select **Bundled demo**; the startup notice identifies its separate output folder. Saves and stamps are read only.

New settings are created under `%LOCALAPPDATA%/AnnoOrganizer/<game>/settings.json`. New output goes to `AnnoOrganizer/Anno <number>/` under your Windows Documents folder, including redirection. Existing settings and paths are preserved when replacing the application folder. **Generate** uses displayed values without saving the personal settings file; use **Save** to retain edited paths. Existing configurations can be selected or imported.

The required **Root output folder** supplies the default report and stamp destinations. Internal working data, caches and demos use local AppData. Leaving **Logs** blank uses AppData too. Automatic settings backups are stored there, with the ten newest retained per configuration.

**Update all galleries** updates usable games with one click and lists skipped games or input folders at the end. **Open galleries** and its adjacent arrow open existing pages; **Open galleries after generation** optionally opens successful results automatically. This choice is saved.

The interface uses German for a German Windows display language, English otherwise. A saved DE/EN choice takes precedence. Open galleries after a successful run; inspect **Logs** if processing fails. Cancellation waits for the next safe boundary.

**ANNO - Save Manager** is a separate download in the [current release](https://github.com/Morima79/AnnoOrganizer/releases/latest). It copies/moves Anno 117 and 1800 saves, renames profile folders and edits praetor/player names, with verified backups. Extract its complete ZIP and start `AnnoSaveManager.exe`; its DE/EN language choice is saved. [Illustrated beginner guide](https://morima79.github.io/AnnoOrganizer/save-manager-guide/?lang=en).

This package is unsigned. Windows may show a SmartScreen reputation warning. Check the source and published SHA-256 checksum; signing is evaluated separately. No automatic updates are installed.

[Illustrated beginner guide](https://morima79.github.io/AnnoOrganizer/guide/?lang=en) · [Morima79 Software License 1.0](LICENSE) ([Deutsch](LICENSE.de.md)) · [Third-party notices](THIRD-PARTY-NOTICES.txt)

Unofficial project by **Morima79**, unaffiliated with Ubisoft. Use at your own risk without warranty under the Morima79 Software License 1.0. Redistribution of the software generally requires prior permission. Preserve author attribution and the [original repository](https://github.com/Morima79/AnnoOrganizer) when redistributing. The build identity and resource hashes are recorded in `BUILD.json`.
