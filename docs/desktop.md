# ANNO - Organizer: getting started

[English](desktop.md) · [Deutsch](desktop.de.md) · [Overview](../README.md)

**From your first demo to your own gallery, using Anno 117: Pax Romana.** You need Windows 10/11 (64-bit) and an installed copy of Anno 117. The pictures use example data; your folders may have different names. Click any picture to view it at full size.

## 1. Download and open

On the [download page](https://github.com/Morima79/AnnoOrganizer/releases/latest), download the file with **windows-x64.zip** in its name. In File Explorer, right-click the ZIP file and choose **Extract All…**. Open the extracted folder and double-click **AnnoOrganizer.exe**.

Keep the whole application folder together. You do not need Python or another installation. Use **DE** and **EN** at the top right to choose your language. **User guide** on the left opens this guide on the website in the selected language. An internet connection is required to view the guide.

## 2. Try the demo first

Select **Anno 117** on the left, choose **Bundled demo** at the bottom and press **Generate**. Confirm the demo notice with **OK** and wait until **Processing complete** appears.

[<img src="../site/guide/images/user-guide-117-demo-en.jpg" alt="Anno 117 is selected. The Bundled demo option and Generate button are visible at the bottom." width="800">](../site/guide/images/user-guide-117-demo-en.jpg)

The demo creates a map gallery and a stamp gallery from the included examples. Enable **Open gallery home after generation** to create and open a separate demo home page. Your personal galleries are preserved.

## 3. View the gallery

When processing finishes, click **Open galleries**. Your results open in the browser. The small **arrow beside it** lets you choose an individual gallery. Enable **Open galleries after generation** to open results automatically after future successful runs.

[<img src="../site/guide/images/user-guide-117-result-en.jpg" alt="Processing is complete. Open galleries is enabled on the right; the automatic-opening option is on the left." width="800">](../site/guide/images/user-guide-117-result-en.jpg)

Use search and filters in the gallery. Click a map or blueprint to open the enlarged view. **DE / EN** changes the language.

Generating again leaves unchanged images untouched. Updated maps and stamps use the same image files; only images no longer used are removed. This reduces deletions in synchronised output folders too.

**Open Excel report** opens reports for the selected game in the Windows default application. It finds reports after restarting the app and respects separate report folders. A single available report opens directly. When two reports are available, a menu offers the choice. Under **Gallery home**, use **Show demo galleries and demo reports** to show or hide demo results in the open controls. Demo results are visible there while **Bundled demo** is selected.

[<img src="../site/guide/images/user-guide-117-gallery-en.jpg" alt="The Anno 117 stamp gallery with search, filters and three blueprint previews." width="640">](../site/guide/images/user-guide-117-gallery-en.jpg)

## 4. Use your own saves and stamps

In the application, check the detected folders on the **Inputs** tab. Use **Browse…** to change them:

- **Game installation:** If it is missing, select the Anno 117 game application.
- **Save/account folder:** Choose the folder containing your saved games.
- **Stamp folder:** Choose the folder containing your stamps.

[<img src="../site/guide/images/user-guide-117-inputs-en.jpg" alt="The Anno 117 inputs show the game installation, save/account folder, stamp folder and optional save archive." width="800">](../site/guide/images/user-guide-117-inputs-en.jpg)

Press **Save** to keep changed folders. Then choose **Maps and Excel** or **Stamp gallery** at the bottom and press **Generate**. When it finishes, select **Open galleries** again.

**Bundled demo** is for trying the examples. Choose one of the other two actions for your own data. Saves and stamps are only read.

## 5. Choose where results are saved

Select the game on the left and open **Outputs and time zone**. Output folders determine where the Organizer saves its results. They are separate from the folders on **Inputs**, where it reads your saves and stamps.

[<img src="../site/guide/images/user-guide-117-outputs-en.jpg" alt="Anno 117 on Outputs and time zone: a root output folder with an example path, blank optional Reports, Stamp output and Logs fields, and the Europe/Zurich time zone." width="900">](../site/guide/images/user-guide-117-outputs-en.jpg)

| Field | Meaning |
|---|---|
| **Root output folder (required)** | The base folder for this game's results. Without separate destinations, it contains **reports** for maps and Excel and **stamps** for stamps. New GUI settings suggest **AnnoOrganizer/Anno 117**, or the selected game, inside your Documents folder. |
| **Reports (optional)** | A separate destination for **map-gallery.html**, the Excel report and the **map-images** subfolder. Leave blank to use **reports** inside the root output folder. |
| **Stamp output (optional)** | A separate destination for **stamp-gallery.html** and the blueprint images under **library**. Leave blank to use **stamps** inside the root output folder. Anno 1404 has no stamp gallery. |
| **Logs (blank = AppData)** | A separate folder for logs from your normal runs. Leave blank to store them in local Windows AppData. Use **Logs** in the application to view them. |

To get started, setting the **Root output folder** is enough; you can leave the three optional fields blank. For example, create **Anno-Ausgaben/Anno 117** inside Documents and select it as the root. Inside that folder, your map gallery is **reports/map-gallery.html** and your stamp gallery is **stamps/stamp-gallery.html**. If you enter a different **Reports** folder, that folder is used directly, without adding another **reports** subfolder.

Use **Browse…** to choose a writable output folder, with a separate folder for each game. Do not choose the game installation, a save or stamp source folder, or the program folder as an output destination. Press **Save** to keep the paths, then generate **Maps and Excel** or **Stamp gallery**. Changing an output path does not move or delete existing results; the next run creates results at the new destination.

Use **Output folder** to open the corresponding results folder in File Explorer. **Open galleries** and **Open Excel report** also find results when you use separate output destinations.

**Bundled demo** always uses its own area in local AppData and ignores your personal report, stamp and log destinations. The notice before generation shows the exact demo path. Your normal galleries are preserved.

## 6. Create a local gallery home page

Select **Gallery home** on the left. Choose the output folder and a light or dark appearance, then click **Save and create gallery home**. The **annoorganizer-start.html** file links to the personal map and stamp galleries already available for all three games. You can open it locally in your browser and return to it from the galleries.

[<img src="../site/guide/images/user-guide-local-gallery-settings-en.jpg" alt="Gallery home settings showing an example output folder, the Light and Dark options, and the Save and create gallery home button." width="900">](../site/guide/images/user-guide-local-gallery-settings-en.jpg)

[<img src="../site/guide/images/user-guide-local-gallery-home-en.jpg" alt="Dark local gallery home page with map and stamp galleries for Anno 117 and Anno 1800, and the map gallery for Anno 1404." width="900">](../site/guide/images/user-guide-local-gallery-home-en.jpg)

Use **Open home page** in the main window to open the overview. **Create desktop shortcut** gives you direct access from the Windows desktop. Enable **Also generate gallery home** to create or update the overview after successful gallery generation. Enable **Open gallery home after generation** to have it open in your browser as well.

The bundled examples have their own demo home page.

## Everyday use

After saving a new game or stamp, click **Update all galleries**. With **Bundled demo** selected, the button changes to **Update all demo galleries** and processes only the bundled examples. Missing games are skipped. Use **Cancel** to stop the run cleanly.

**Logs** shows the selected game's latest run, including after restarting the app. Switching games updates an open log window. Combined updates keep the map and stamp logs together for each game; games without a run show an empty state.

Anno 1404 skips unreadable saves and lists them with their error in the log. A save may still be in the middle of writing; every refresh checks skipped files again. Original saves are never changed. If none can be read, the existing gallery is kept.

| If something goes wrong | What to do |
|---|---|
| A folder cannot be found | On **Inputs**, use **Browse…** to select the correct folder, then press **Save**. |
| An Excel report cannot be updated | Close the existing file in Excel and press **Generate** again. |
| An error message appears | Open **Logs** and check the message. Keep the message text when asking for help. |

Anno 1800 works the same way. Anno 1404 provides a map gallery; it has no stamp gallery.

## Anno 1404: with and without game graphics

Normal exports automatically use the original island graphics when the installation is found. If needed, select the game EXE under **Inputs → Game installation** and save the setting. Without the game, or when a graphic is missing, the saved height raster remains available. The **bundled demo always uses the height raster**, even with the game installed.

Both images show the same bundled Demo-03 save (seed 75658). Island positions, map extent and markers are identical. Click an image for full resolution.

**With installed game graphics**

[<img src="../site/guide/images/user-guide-1404-map-game-graphics.jpg" alt="Anno 1404 seed 75658 with original island graphics" width="900">](../site/guide/images/user-guide-1404-map-game-graphics.jpg)

**Without game graphics / bundled demo**

[<img src="../site/guide/images/user-guide-1404-map-heightmap.jpg" alt="The same Anno 1404 map rendered from the saved height raster" width="900">](../site/guide/images/user-guide-1404-map-heightmap.jpg)

Game graphics are static previews. They can contain preset campaign buildings and do not represent current construction. Save analysis remains read-only.

[More settings and technical details](desktop-reference.md) · [Detailed settings](settings.de.md)

Unofficial fan project by Morima79, unaffiliated with Ubisoft. Use at your own risk under the [Morima79 Software License 1.0](../LICENSE).
