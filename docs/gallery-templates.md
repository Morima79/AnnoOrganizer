# Shared gallery templates

[English](gallery-templates.md) · [Deutsch](gallery-templates.de.md) · [README](../README.md)

Anno 1404 endless games show a separate victory-conditions group in the saved settings. Selection is resolved from the active end quest (custom or preset) and its packed runtime subquest IDs, joined to verified quest GUIDs and target amounts. Merely present quest templates and incomplete legacy VC fields do not establish selection. Missing, conflicting or unsupported links remain unavailable. Campaign and scenario scripts do not inherit endless-game conditions. The History Edition demo includes all ten menu conditions, including 30 metropolis quests.


Anno 1404 optionally uses the original island preview PNGs from a detected installation. Set `game_data` to the game folder or `maindata` if automatic detection fails. The saved positions, rotations and coast remain authoritative; missing or unreadable previews retain the height-map colours. These are static island previews and can contain preset campaign buildings, not the current construction state. The bundled demo always keeps the installation-free height-map renderer. Set `map_style` to `heightmap` to force that renderer for regular exports; `auto` is the default. Archive fingerprints invalidate only the map rendering cache when assets or styles change. [Compare maps with and without island graphics](../anno1404/README.md#island-graphics).

## Island counts and available resources

All three map galleries retain the compact map image overview. A closed-by-default
"Islands & resources" section below it contains large interactive maps, each followed
by a two-column island resource list (one column on narrow screens). Only confirmed
buildable islands/construction areas enter the list and regional resource overview;
decoration, non-buildable and unresolved areas are excluded. Whole island boxes and
map outlines select each other. Regional resource summaries are shown only in Anno
117 and 1800; Anno 1404 shows resources per island.
A checkbox between each interactive map and its resource list restricts the list,
map numbers, resource hover lists and regional resource summary to islands owned by
the current player. Shared 1404 islands remain included when the current player
has a main kontor. Ownership uses saved IDs, never matching player names. The
filter starts unchecked and survives language switches and map enlargement.

Boxes collapse to left-aligned resource icons below
the title. Hovering an island shows a single-column resource list beside the pointer,
flipping at the map edges. Original game icons accompany every resource name.
Interactive maps omit player flags independently of the gallery marking switches.
"Enlarge interactive map" retains island numbers, selection and resource hover lists;
closing returns the same map to its resource section. Normal image links retain the PNG viewer.
Engine paths, IDs and coordinates are not displayed. The classification does not
replace settlement statistics or promise production unlocks.

Visible map captions and resource headers count only buildable areas and the subset
currently unclaimed. Display names are not occupancy evidence: modern saves use the
current ownership ledger, checked against extant kontors in the bundled demos; 1404
uses extant main kontors. Empty areas without object anchors are counted as free only
after every claimed area has been located. Saved Anno 117 volcanic role 7 with verified
ordinary construction geometry is buildable and retains its saved resources.

In all three games, the first saved island name and its owner share the title line
with the island number; additional identities appear below. Anno 1404 lists
every owner established by an extant main kontor, with one island name matching
its normal in-game title: the controlled player's saved name takes priority;
otherwise the name with the most residents is selected. If all resident counts
are zero, the largest saved building-list total wins. Equal counts keep the lower
numeric player ID. This also retains names on islands belonging only to another
player. `m_CurPlayerID` and an active human participant identify the controlled
player. The island name and its player share the title line with the island number;
additional owners appear below, without their separate settlement names.
Current seed fertilities carry the original seed-sack item-type marker in all views. The question
mark appears only while the current saved fertility is Wildcard (18), labelled
"Seed slot"; native Wildcard alone does not establish a free slot. Free and planted seed slots always follow the natural fertilities in compact icons, expanded lists and map hover lists. Anno 117 resolves
renamed islands through the native runtime-area text key and the saved user text
table's DisplayText. Original city names remain the fallback. Text table order,
region order and the displayed default name do not establish the join.

For Anno 117 the native key hashes the runtime area's two little-endian bytes with
FNV-1a-64, adds `0x9e3779b9`, then combines island-text context 0 using
`(0xa8c7f832c651b37e + (seed << 6) + (seed >> 2)) ^ seed`, with UInt64 wrapping.
The constant includes the native hash of the eight-byte zero context plus
`0x9e3779b9`. This was checked against the
installed executable and independent before/after renames in Latium, Albion and
Aegyptus on 2026-12-05. Only `DisplayText` from
`MetaGameManager/MetaUserGeneratedTextManager/UserGeneratedTexts` is shown;
unfiltered `RawText` is not used when a displayed text is unavailable.

`shared/anno_island_inventory.py` reads saved assignments and combines them with the
derived, game-specific model facts in `templates/island_rules.json` (evidence date
2026-12-05). The catalogue contains no personal saves, source archive paths or runtime
ownership. Unknown models and incomplete assignments remain unresolved internally.
It is not a complete engine placement simulator or a promise for arbitrary mods.

Anno 117 excludes Caecilia's fixed trader area (area 2) on the continental island while
retaining the player area (area 1). It counts actual Aegyptus construction areas,
excluding terrain containers, background and the verified fragmented remnants. The delivery-only project is not
a normal settlement. Mountain entrances do not each have a fixed ore type; saved
area deposits describe resource availability. Anno 1800 retains Taborime's separate
player/NPC areas and Arctic plateau access; known story releases remain annotated.
Anno 1404 distinguishes exclusive NPC islands from native sites on normal islands
and preserves volcanic settlement evidence. Chapter 7 keeps Hildegard/Al Zahir's
harbour islands separate from the buildable islands with the alchemist, assassins
and old tree. Its scoped model rules use campaign roles, original coastal lines,
fixed blockers and current kontors. Resource_cave (602) retains its fur-animal
meaning when an untouched infinite site has no per-object override. Verified empty
resource lists are labelled explicitly. The witch island in Scenario 21 stays
unresolved; Mission 07 and Scenario 04 retain their different evidence.

Both modern readers accept the verified Normal/0 default only for a present Type
wrapper. Missing optional configurations do not silently become Normal. New inventory
data invalidates older preview metadata; map images keep their original geometry.
Resource assignment GUIDs come from the saved result, not generator pools. Incomplete
multi-area joins are marked unresolved rather than copying resources to every area.

The five galleries use two centrally maintained page templates:

Desktop packages include the three active Anno 1404 edition logos. The builder embeds prepared versions of the base-game and Venice logos using the same layout, pixels and colour profiles as the source renderer. The high-resolution sources and the former single `anno1404/docs/images/game-logo.png` are retained in the repository.

Anno 1800 variants are separated by the current source root and full relative save folder, before campaign histories and map options are grouped. Identical seeds or campaign IDs in different folders remain separate. Moving a save can create or remove variants and change their displayed running numbers. Statistics and save histories use the same folder boundary.

Each Anno 1800 variant uses only its newest readable save for all map previews, ordered by the saved modification timestamp. A newer readable save wins even if it has fewer regions or no map data. Missing regions are never borrowed from older saves, other campaigns or other folders. Only an unreadable file permits trying the next older save. Geometry caches are tied to each actual file fingerprint; map-image identities include the folder boundary.

Anno 1800 also compares the saved geometry of every individual save: regional dimensions and the island-file references, positions and quarter-turn rotations, normalised for Windows paths and element order. Ownership, buildings, colours, population and source filenames do not affect this comparison. Conflicting geometry in any shared region creates separate variants, including within one campaign. Later unlocked regions alone do not split a layout when the known geometry identifies exactly one compatible alternative. Unresolved partial layouts that match several conflicting alternatives, and unavailable geometry, remain separate rather than being guessed. This comparison does not add maps to the preview: its single newest readable source remains authoritative. Per-file fingerprints are cached internally; statistics and map-image identities include the resulting geometry group.

Historical `CorporationProfile/SavegameHistory/[]/Changelist` values provide additional evidence for partial histories inside the same campaign and folder. Compatible groups may be joined when a known historical build is available, every save in each group agrees on New World Rising activation, all shared regional fingerprints agree, and the layouts overlap. Conflicting or unresolved terrain retains the geometry grouping. An existing geometry group is never split by DLC activation alone. The earliest known historical build is not assumed to be the original generator version. Old scan caches acquire this evidence by reading only their save headers during the next normal scan; unchanged saves then reuse the cache. Missing preview regions, including a completed campaign prologue, remain absent.

| Gallery | HTML | Colours and layout |
|---|---|---|
| Maps | [map_gallery.html](../templates/map_gallery.html) | [map_gallery.css](../templates/map_gallery.css) |
| Stamps | [stamp_gallery.html](../templates/stamp_gallery.html) | [stamp_gallery.css](../templates/stamp_gallery.css) |
| Demo landing page | [demo_index.html](../templates/demo_index.html) | Page styles in the template, shared switch CSS |

The shared [anno_gallery.py](../shared/anno_gallery.py) renderer assembles the page frame, logo and colour theme. Anno 117 and 1800 additionally share the complete catalogue in `templates/map_catalog.html`, its `map_catalog.js` runtime and the card/page renderer `anno_map_catalog.py`. Their exporters supply game-specific maps and detail values. All three map galleries now use `templates/map_catalog.js` for searching, exact profile selection, sorting, counts and history; `templates/map_grid.html` and `map_grid.css` retain the 1404 grid layout. Profile rankings share `templates/profile_ranking.html`. Anno 1404 retains its terrain-card grid and edition filter, using the same frame, theme resources and statistic groups. Images, CSS and logos remain local or embedded; generated galleries do not require a web server.

Map and stamp galleries consistently use `system-ui, sans-serif`, including page and card headings. Page headings share their font size, weight and line height. README previews use one shared table with images set to 360 pixels wide; capture new screenshots at an image width of 1264 pixels (1280-pixel browser width including the scrollbar).

The logo and DE/EN switch share a top-aligned row. The renderer measures the logo's visible alpha bounds and hides transparent margins in layout while leaving the high-resolution source assets unchanged. When this reduces file size, embedded logos are resized with Lanczos filtering to at most twice their display dimensions and saved as losslessly compressed PNGs with alpha; transparency and offline use are preserved. On narrow screens the logo shrinks and the language buttons remain accessible. Anno 1404 displays three logos in order: the original base game, Venice and History Edition. The cropped Venice and compact History Edition logos use the versions cleaned with Pillow; all three logos shrink together on narrow screens. [Compact header preview](images/gallery-header.jpg).

Both stamp galleries share `shared/anno_stamp_catalog.py`, `templates/stamp_catalog.html`, `stamp_card.html`, `stamp_filters.json` and `stamp_catalog.js`. The JSON describes the distinct filters: Ceres/CDLC for 117 and DLC, tractor, silo, electricity, civic and geometry filters for 1800. Search, region/folder selection, card markup and dialog controls are common. `templates/gallery_catalog.js` supplies shared text matching, visibility and protected history access for all five galleries. Game exporters only supply domain data; no HTML/CSS/JavaScript templates remain in their tool folders.

Both stamp headers show the unfiltered number of exported stamps and the number of regions represented by those stamps. The shared renderer derives these totals from the cards; shared `stamp-totals` styles give each badge one border. Translation spans do not receive badge styling.

Stamp PNGs use `shared/anno_stamp_blueprint.py` for both games. The explicit game identifier preserves Anno 1800 railway colours, field colours and labels, and each game's connection widths. The common renderer's source hash is part of both image-cache fingerprints. `shared/anno_stamp_export.py` validates stamp-worker paths and removes obsolete registered images only inside the generated library, preserving backups and unrelated files. All three map exporters share `publish_map_report` in `shared/anno_output_transaction.py`; Anno 1800 retains its separately configurable workbook destination. Desktop packages include game logos but omit the gallery screenshots used only by the READMEs.

After a successful refresh, all three map exporters delete PNGs directly in `map-images/` that are no longer linked by the new gallery, including obsolete ownership variants. Both stamp exporters delete previously registered PNGs and thumbnails that are no longer used instead of archiving them. Existing backups, unrelated files and stamp source libraries are preserved. Publication failures restore the previous output; temporary recovery copies are removed after success.

Map filenames are assigned to the logical map variant and region, with fixed suffixes for ownership views. Save filenames, ownership changes, renderer versions and catalogue order do not change that assignment. The local report cache stores it in `map-image-names.json`; existing matching PNG names are adopted on the first refresh. If no matching old image can be identified, a stable name is allocated once. Stamp PNGs retain their region/folder/name paths. Existing thumbnail names are retained; new thumbnails use the PNG path rather than the library position. Identical image bytes are never republished, preserving file timestamps and identities. Changed images update the same path; OneDrive may still retain versions of these updates. Only images no longer used by the gallery are removed. Keep the local cache to preserve adopted map names.

Gallery outputs contain only HTML, Excel and the images they use. Scan/map/statistic state, stamp `inventory.json` and `footprints.json`, resource caches and locks live under `%LOCALAPPDATA%/AnnoOrganizer/cache/<game>/`, isolated by gallery kind and output target. Existing output-local metadata is migrated after successful generation; unknown user files are preserved. `ANNOORGANIZER_CACHE_DIR` can select an absolute cache root outside OneDrive for isolated tests.

Reserved map image names use a process-local index instead of scanning every cached name on allocation. Duplicate cached names (including Windows case variants) and occupied fallback names receive distinct stable replacements. Legacy image names are adopted only when they name a file directly inside `map-images/`.

Gallery language catalogues are parsed and checked once per distinct pair of file contents in a bounded process cache. File edits are detected on the next load, even with unchanged timestamps; each caller receives separate dictionaries so it cannot change another export's translations.

Anno 1800 filters session fields by numeric tag IDs before constructing paths for island identities and building markers. FileDB V1 and V2 retain the same selected leaves and container markers. Common rendering dependencies are encoded once per export while preserving the existing image signatures, so valid PNG caches remain reusable. Map publication collects HTML image references once and reuses the set for staged and published image cleanup; byte verification and rollback behaviour remain unchanged.

The Anno 1800 island graphics index is loaded lazily on the first image that needs rendering. A complete verified image cache avoids scanning the game archives; missing or invalid images still load the same index and use the regular renderer.

Gallery message bindings use bounded caches local to each export. Protected identity and already bound HTML sections retain their content and attributes while the adapter tracks nesting incrementally. No message results are shared between exports or resource versions.

Verified Anno 1800 image-cache hits keep the existing PNGs in the final output instead of writing intermediate copies. An internal staging manifest records their checksums; publication verifies the still-linked files again before replacing any reports. Changed or missing reused images abort publication. Newly rendered PNGs retain the existing transactional replacement and rollback, and the staging-only manifest is never published.

## Colours

Map card headings show the preview source's save filename directly after the seed and variant (or the Anno 1404 seed/scenario title). Only the filename is shown, including its extension; personal names remain unchanged when switching languages. Long filenames wrap within the card. Refresh existing galleries to apply this change.

Colours are inspired by each game's interface. Transparent logos blend into those surfaces. `THEMES` in the shared renderer defines the background and readable text, border and link colours:

- Anno 117: beige (`#f1e5cc`).
- Anno 1800: dark blue (`#173345`).
- Anno 1404: light parchment (`#f3ead8`) with brown and gold accents.

Map galleries use this theme throughout the page. Stamp galleries use it for the header banner, keeping the search and blueprint area light. The logo has no separate background panel. Both stamp headers and footers show the update timestamp (`Stand:` / `Updated:`); footers contain no other status messages.

Refreshing a map snapshot also updates its visible German geometry hint from the shared locale, so the fallback shown before JavaScript runs stays consistent with both embedded languages.

## DE / EN languages

All five galleries share a language switch in their header. All galleries also provide it inside the modal image viewer. Switching preserves search, filter values, sorting, selected profiles, expanded details and the open image with its zoom state. The HTML language, page title, placeholders and accessible image/button descriptions also change.

The demo landing page uses the same DE/EN switch and stored language choice. Navigation to a gallery and back through its demo link retains the selected language when browser storage is available. Its title, meta description, introduction, gallery links and footer use the central `demo.*` resources. `--refresh-site` renders `templates/demo_index.html` into `site/index.html`; `--check` detects a stale landing page. [English landing-page preview](images/demo-home-en.jpg).

The five gallery links open separate tabs and announce this in their translated accessible labels. The landing page remains open. Anno 1404 terrain images use one sea colour (`#366d7c`) for both open water and the water within island bounds, avoiding rectangular patches. Existing cached images are regenerated after a renderer version change or `--rescan`.

The canonical resources are [locales/de.json](../templates/locales/de.json) and [locales/en.json](../templates/locales/en.json). Both use matching stable keys and placeholders, for example `stamp.count` with `{shown}` and `{total}`. `.one` variants handle singular forms. Missing keys or mismatched placeholders stop the export with an explanatory error.

[anno_i18n.py](../shared/anno_i18n.py) binds known interface messages and generated labels to resource keys. Templates can contain explicit bindings such as `<span data-i18n="filters.allRegions">Alle Regionen</span>`. Dynamic exporter scripts use `galleryI18n.t('stamp.count', {shown, total})` and listen for `gallerylanguagechange`. Only text and labels change; option values stay stable. Identity text and paths are excluded. Use `data-i18n-ignore` for additional content that must remain unchanged.

The renderer embeds both JSON resources, [gallery_i18n.js](../templates/gallery_i18n.js) and switch CSS into each generated HTML file. There are no language-file requests or new runtime dependencies, so switching also works when opening a local HTML file directly. German is the default. The browser stores the choice under `annoorganizer.gallery.language` when storage is available; blocked storage does not prevent switching. With JavaScript disabled the German interface remains readable.

Custom profile, folder and stamp names, paths, raw technical values and object/DLC names read from game data remain unchanged. Labels inside PNGs, Excel reports, launcher menus and logs are outside the HTML language switch.

Maintain both canonical JSON files, then synchronise the templates and refresh the demos. Tests cover matching keys/placeholders, valid bindings on all five pages, identity preservation, safe embedding, shared application resources and JavaScript behaviour with blocked or invalid browser storage. Run `node --test tests/gallery_i18n_runtime.cjs tests/map_catalog_runtime.cjs` for the JavaScript tests alone; Python tests also run them when Node.js is available.

[English gallery preview with the DE/EN switch](../anno117/docs/images/stamp-gallery-en.jpg). All five galleries have matching German (`*-gallery.jpg`) and English (`*-gallery-en.jpg`) screenshots. Each README uses its own language, with clickable 360-pixel previews and a source image width of 1264 pixels. The verified Edge DevTools capture workflow is documented in `AGENTS.md`.

## Island graphics

Map image headers in all three games show `Title - Seed - Save filename`, using the actual geometry source, including fallback saves. Long headers shrink to fit; ownership variants share the same header. Anno 1800 custom company colours apply only when the saved optional value is enabled. Disabled zero placeholders retain profile defaults; an enabled colour ID zero remains valid.

Anno 117 and 1800 mark explicitly identified pirate islands with red numbers and free-trader islands with gold numbers. A PNG legend joins each number to the actual character name and role. Names come from the installed participant profiles and game texts. Both exporters join `RandomIsland` island types and participant references to names from the installed game assets. Anno 117 resolves names for Latium, Albion and Aegyptus. Aegyptus uses saved harbour objects with matching owner profiles for Epistratege Heron, Valeria and Kandis von Kashta; names still come from the installed game texts. Its pyramid construction site receives a blue numbered marker at the centre of the small and large pyramid buildings referenced by the saved sector project. Missing objects or unresolved project references produce no guessed positions. Explicit third-party asset paths provide role-only fallback if participant metadata is missing. Unknown island roles remain unmarked. The markers describe special island roles, not current ownership or diplomacy. Markers follow Albion centring and the cropped regional views. PNG labels remain German, outside the HTML language switch.

Anno 117 and 1800 use landscape map sheets with compact landscape proportions (1.3:1) and larger legend text. The world remains square, with the original narrow top, bottom and left margins and a wider right margin for the vertically arranged numbered legend. Rectangular regional crops are centred in the square world area without distortion. Region previews have equal landscape dimensions within each card; sizes may differ between cards. Anno 1404 uses the same landscape proportions, a brown frame and a square terrain view using optional game graphics or the height-map fallback. Albion balances the outer water margins around all resolved islands while preserving their sizes and distances. Anno 117 softens near-black DDS shadows in Roman and Celtic islands, including opaque black areas on the seed 3087 campaign islands; Egyptian terrain placeholders retain their original treatment.

Anno 1800 reduces the opacity of translucent pure-black island shadows by 75% before scaling the graphics. Terrain colours, opaque terrain pixels, island positions and dimensions are preserved. Enbesa is framed around all island terrain with a 64-tile water margin. The Arctic trims water only from the left and bottom, retaining its top and right mainland edges. The displayed area is enlarged to the usual image width; the footer identifies the cropped dimensions. Saved world sizes remain unchanged. If island graphics are unresolved, the full map is retained.

Anno 117 uses runtime DDS graphics for every island, without falling back to PNG previews. Latium, Albion and Aegyptus use region-specific midtone brightness ranges and gently reduced saturation. Dark Roman islands receive less brightening, while Albion greens and Egyptian sand retain their regional character. The colour adjustment preserves alpha, coastlines and neutral rock colours. Aegyptus is framed at the outer edges of its four terrain quadrants (1920 × 1920 tiles), removing the empty water above and to the right and enlarging the terrain by one third within the same image width. Saved map dimensions are preserved; the image footer identifies the cropped view. All decoded and colour-adjusted island graphics are reused across exports from `%LOCALAPPDATA%/AnnoOrganizer/cache/anno117/terrain-cache/` in the Windows user profile. The cache key includes the renderer version, archive entry, archive size and modification time; damaged entries are regenerated. Aegyptus terrain overlaps are feathered only over existing terrain, preserving coastlines and covering the quadrants' black placeholder areas. Differences in the source textures can still remain visible.

Aegyptus marker positions use the saved objects' X/Z coordinates, not hard-coded map coordinates. The known harbour asset/profile pairs are `153121/153067` (Heron), `155936/153068` (Valeria) and `153122/153069` (Kandis). Project participant `182192` supplies `SectorProject/SectorProjectBuildings/[]/ObjectID`; the matching owned objects determine the pyramid site. The installed default template and two existing local map entries use the same three special-island placements; the demo and two local saves also agree on the harbour/project positions. This verification covers those observed saves, not every possible future template. Geometry cache format 6 rereads older entries to include ownership, special-place markers and the island inventory.

Anno 117 additionally offers **Show my islands** above the catalogue and in the image viewer. Flags use the saved human player's UI colour and mark one owned building near the settlement centre in each currently owned island or Aegyptus sector. `AreaInfo/OwnerProfile` provides area ownership; object ownership excludes foreign objects. The verified single-human header format identifies participant 41. The current participant colour GUID is resolved through the installed `ParticipantColor/ParticipantUIColor/None` values. Ambiguous multiplayer identities or missing colours do not receive ownership flags. Prepared PNG variants keep the original special-place markers. Switching updates previews, the open viewer and PNG downloads without resetting zoom, filters or browser history. Visibility starts enabled and is saved when browser storage is available; blocked storage does not prevent switching. PNG legend labels remain German.

Anno 117 also offers an independent **Show other players** switch, initially off. Settled rival areas use the same building anchors and flags in each owner's current saved UI colour, with the actual game names in the legend. Rival profiles are identified through inherited `ConstructionAI` metadata; inherited `ThirdParty` or `Trader` profiles are excluded. Current participant colours override inherited defaults. All four combinations have matching preview, viewer and download variants. Both choices persist independently when storage is available. Demo-01 (seed 6936) includes settled islands belonging to Dorian and Licia Ma in Latium and Albion, so all four combinations can be checked in the public demo. The controls sit closer to the header divider.

Anno 1800 uses the same independent ownership switches and larger outlined flags. The header identifies the human runtime participant; saved `MetaProfile` objects map runtime IDs to profile GUIDs and current company colours. `AreaInfo/Owner/id` and owned stationary building positions anchor the flags. The installed game palette and profile defaults resolve colours; saved overrides take precedence, including colour index zero. Only construction AI profiles receive rival flags; traders and pirates retain their numbered badges. Ownership is part of each image cache key, and older geometry entries are reread. The bundled saves already include settled rivals.

Anno 1800 resolves saved colour IDs through the installed `ParticipantColors` dataset: IDs are sparse (for example, ID 17 means `Color14`). Runtime participant profiles identify traders; saved warehouses provide their positions independently of island ownership. This includes Ketema on the player-buildable island of Taborime, Nate at Cape Trelawney, and Qumaq in the Arctic. Arctic Nate is anchored at his saved crafting building, identified through inherited `ItemCrafterBuilding` assets. Harbour positions take precedence over workshops, and existing numbered island markers are not duplicated. Character names use the German GUID text export and inherited profile names. Geometry cache format 5 and renderer version 14 refresh older results automatically. Enbesa's Kidusi, Angereb and Waha Desher quest profiles explicitly disable `Trader/GoodsTrader` and receive violet numbered markers with the legend type `Quest` instead of trader badges. Profiles with `ItemCrafter` services remain eligible, preserving Arctic Nate.

Anno 1404 resolves the controlled player, active player types, ARGB colours and actual character names directly from the save, without requiring a game installation. Started `Island_*/Warehouse*` kontor modules identify each settled owner/island pair; the nearest owned stationary building to the settlement centre anchors its flag. Saved positions use X/Y fixed-point coordinates divided by 4096, aligned directly with the height raster. The configured human/AI participants receive switchable flags; neutral and unconfigured quest participants receive no ownership flags. Active third-party nation IDs 1, 2 and 18 identify traders, while nation 4 identifies corsairs. They receive permanent gold/red numbers and a right-hand legend. Bundled Demo-03 is a History Edition sandbox (seed 75658) with Hassan ben Sahid and settled islands belonging to Leif Jorgensen, Hildegard von Lewenstein and Willem van der Mark, allowing direct checks of pirate and ownership markers. Prepared landscape images retain the square terrain view; all four ownership modes share dimensions. Ownership and special-place positions affect PNG keys, while campaign/variant grouping remains based on map geometry and settings.

For the height-map fallback, Anno 1404 uses saved island `Clime` values and `PositionX`/`PositionZ`/`Width`/`Height` bounds to distinguish oriental terrain (`Clime = 1`). Oriental land uses a sand/ochre height palette; northern land and all water retain their previous colours. Overlapping bounds with northern or unknown climates conservatively retain the original palette. Missing climate metadata does not trigger a geographical guess. Terrain and ownership/NPC coordinates use the corrected half-turn followed by 45 degrees counterclockwise and a horizontal mirror. The mirror matches the in-game trade-route map: Hassan appears in the lower-left corner of the sandbox demo. Empty outer water is cropped to the terrain bounds with a four-percent margin (at least 12 pixels), keeping all terrain visible within the square view; text, flags and legends remain upright. Renderer version 10 refreshes displayed images automatically while retaining compatible historical save metadata.

Anno 1404 also marks neutral service buildings with teal numbers and the PNG type `Tauschhandel`. Known building GUIDs are joined to active type-4 participants, their saved names and the actual `ThirdPartyObject` building positions. Supported sites are caravanserais (35320), robber baron castles (35322), excavation sites (35323), mountain monasteries (35328), academies of the wise (35329), ancient trees (35330), alchemist towers (35331), places of pilgrimage (35335) and assassin fortresses (35339). The catalogue was checked against installed base/Venice assets and German `guids.txt`; no game installation is needed at export time. Royal residences, ships, gates, unknown objects and inactive participants are excluded. Locations are shown independently of settlement or road access; the marker does not establish a current trade connection or available offer. Renderer version 11 refreshes existing images. Long legends use the largest fitting font while preserving the world and all PNG dimensions.

## Changing templates

1. Edit HTML and CSS in `templates/`, and Python renderers and `THEMES` in `shared/`.
2. Run `python scripts/sync_gallery_templates.py --refresh-site`. This generates the website guides and their website images, updates the demo landing page and refreshes the frames of the five existing demo snapshots. Demo data and image references are preserved; game data is not needed for this operation.
3. Run `python scripts/sync_gallery_templates.py --check`, `python scripts/validate_site.py` and `python -m unittest discover -s tests -v`.
4. Refresh personal galleries using the relevant AnnoOrganizer launcher. If demo contents changed, regenerate the demos through the regular exporters as well.

Python renderers live only in `shared/` and read the central assets in `templates/`. The game exporters import this package directly. The Windows build includes the shared package and central assets. Shared manuals live in `docs/` and the application icon in `desktop/assets/annoorganizer.ico`. Game READMEs link to these central manuals. No shared resource, icon or manual copies are maintained in game folders; game logos and gallery screenshots remain game-specific.

Operational and file-status messages belong in logs rather than galleries. Maps, blueprint properties and information needed to use them remain visible.

## Save statistic groups

Shared presentation lives in `shared/anno_save_summary.py`; conservative readers live in `shared/anno_save_statistics.py`. Both are imported directly from the shared application package. Exporters supply separate campaign summaries; native `details`/`summary` elements keep details collapsed initially. Labels and population tiers are maintained in both central language resources. [Statistics and limitations](save-statistics.md).

## Image navigation

All five galleries open images in a dialog with zoom and PNG download. All five galleries share the dialog structure in `templates/gallery_viewer.html`. The three map galleries use `map_viewer.js`, with original-size/fit controls, image-click zoom and an in-dialog DE/EN switch. Native PNG links remain available without JavaScript and for modified clicks. Stamp dialog opening, download and zoom controls and all dialog history handling live in `templates/stamp_viewer.js`, using separate history keys. Opening a dialog adds one entry with the unchanged gallery URL. Browser Back closes it; Forward reopens the same image. Close, Escape and backdrop clicks also return to the gallery entry. Filters stay on the page; language changes retain the zoom state. Blocked history access leaves the dialog usable, but cannot provide browser navigation. Run `node --test tests/map_viewer_runtime.cjs tests/stamp_viewer_runtime.cjs tests/map_catalog_runtime.cjs tests/stamp_catalog_runtime.cjs` for navigation and viewer regressions.

## Map catalogue controls

Anno 1404 likewise restores search, edition, sorting and profile selection on its own history entry.

117/1800 store search, mode, sorting and exact profile selection on the current browser history entry. Opening a map image and returning with Back restores those controls and the result count, including when the browser reloads the page instead of using its page cache. Separate gallery entries remain independent. Blocked history access does not prevent filtering, but restoration is then unavailable.

117 and 1800 use the same profile ranking, collapsed seed list, search, mode filter, sorting, result count and two return buttons. The seed list counts distinct seeds in the export. Profile links select an exact profile and scroll to the filters; returning clears the profile/search/mode filters and restores focus to the selected ranking link. Search uses `data-profiles`, independent of visible statistic groups, and numeric queries match an exact seed. The controls align along their bottom edge and wrap on narrow screens. Sorting and DE/EN changes move existing cards and preserve their open groups. Finances precede population, residences and ships in all three games, keeping population and residences adjacent. Regression tests execute the shared runtime, including cards without the optional `.profiles` paragraph.

The shared `anno_map_variants.py` groups full campaign histories by player-facing map options, excluding patch drift. Anno 117 keeps each campaign in one variant. Anno 1800 additionally separates current source folders and conflicting saved geometry, including within one campaign. Exports and the initial sort control use newest save first. All five galleries share one horizontally centred fixed return-to-top link that appears after scrolling 300 pixels and disappears again at the top. It targets the native `gallery-top` anchor and follows the selected language.

Game-specific setting labels are rendered by `anno_game_settings.py` from `game_settings.json` and explicit `gameSetting.*` locale bindings. They are excluded from generic text matching to avoid ambiguous translations such as Normal/Regular/Medium. [Setting sources and enum mappings](game-settings.md).

## Verified folder partitions

Anno 1800 caches verified variant partitions for each current source folder. When the complete save membership, file fingerprints, historical build evidence and save ordering remain unchanged, the exporter restores that partition without reading or comparing terrain. The cache is bound to resolved source roots and an explicit grouping-rule version (`PARTITION_VERSION` in the exporter; increment it when grouping rules or parsed grouping inputs change). New, changed, moved or deleted saves invalidate the affected folders; these folders use the regular geometry comparison. Legacy or incomplete partitions and failed geometry reads also require that comparison. Preview selection still uses exactly one newest readable save per variant, without supplementing missing regions.

## Map processing caches

Anno 1404 keeps a minimum legend font size of 12. If an unusually long legend
still exceeds the map height, its right margin grows to fit two legend columns.
The largest fitting font is selected again for these columns. Extremely long lists
may use additional columns instead of clipping entries.
The terrain remains 1000 by 1000 pixels at the same coordinates. All ownership
variants reserve space for the complete player legend and retain equal dimensions;
interactive island projections use the resulting image size. Normal-sized images
keep their previous layout. Renderer version 17 refreshes images on the next export.

Island-inventory semantic versions are independent per game in `INVENTORY_VERSIONS`;
increment only the affected game's value. Anno 1404 separates metadata/grouping,
selected-save inventory and renderer validity. History scans use the explicit
`metadata_only=True` API; `render=False` still returns full details. Only the newest
save per variant needs resource and settlement decoding. A save-scoped BIN
projection shares one traversal between readers and is released after that save.
Compatible version-18 caches remain usable.
When rendering a map, the same projection also retains player flags, live kontors,
stationary building positions and neutral-site markers. Map annotations no longer
walk the full BIN tree again. Metadata-only history scans do not retain these rows;
renderer and inventory versions remain unchanged because output is identical.

Anno 1404 skips files that cannot be read during the input scan. The export log
reports the skipped count; `anno1404-errors.txt` in the private report cache lists
each file and its error. Only readable inputs enter save/copy counts, statistics
and variant selection. Skipped files are not cached as valid and are retried on
every refresh, so an overwritten or repaired autosave returns automatically.
A fully unreadable input set aborts before replacing existing gallery outputs.
Files and settings are never changed. Rendering or publication failures still
abort normally. The diagnostics file is cleared after a scan without input errors.

Anno 1800 reads global player names once per save. A session-scoped projection
shares one object traversal between island identities and ownership/service
markers. FileDB V1 prefix reads retain numeric tags outside the requested subtree
instead of creating unused field paths; leaf order and empty-container semantics
remain unchanged. Derived German name and marker tables live in the game's
`game-assets` cache. Archive path, size, timestamps and file identity, plus the
profile-text mapping for names, invalidate these tables when sources change.
Missing, damaged or unwritable caches use the normal archive readers. Save
inventories and PNG cache versions remain compatible because results are unchanged.
Increment the corresponding `cached_asset_table` version when changing table interpretation.
Its `map-render-cache.json` is private report state, published
transactionally with the gallery. Entries cover complete PNG sets and projected
island polygons. Renderer version, source caption, geometry, inventory, ownership,
markers, game archives, shapes, fonts and Pillow version participate in validity.
Changed inputs or missing/damaged PNGs require rendering; unchanged sets are
verified and reused directly from the final output. Bump `MAP_RENDER_VERSION` when changing rendering
rules or other visual code inputs. The first export builds this cache and does
not reuse unverified older images.

Anno 117 uses the same verified complete-set cache and restores interactive island projections with the PNG references. Archive identities, shapes, fonts, Pillow version, render version, source caption and saved visual inputs determine validity. Complete cache hits do not build the graphics index or marker tables. Existing image names and geometry caches remain valid; the first export creates the new image cache.

Anno 117 also persists derived name and marker tables in its game-assets cache. Names track config.rda and profile-text mappings; markers track all indexed archives. Missing, changed, damaged or unwritable caches retain the normal readers. A save-scoped participant projection shares names and colours; a game-specific session projection shares area identities, owner building anchors and Aegyptus harbour/project markers. Sector-project object IDs and OwnerProfile are retained explicitly. Map-template and game-session prefix reads avoid constructing unrelated object paths. These shortcuts do not invalidate existing geometry or island-inventory caches.

## Temporary working files

Map and stamp exports stage intermediate files outside OneDrive. The user temporary directory is the default. Set the optional `ANNOORGANIZER_TEMP_DIR` environment variable to an existing writable absolute directory to override it locally. Missing, unusable or OneDrive-based overrides fall back to user temp. No machine-specific path is bundled. Restart the application after changing its environment. Configured or recognisable OneDrive locations are rejected. Final galleries, caches and logs retain their configured destinations. Publication supports separate temporary/output volumes and restores existing files if copying fails. If restoration fails, the working directory and its rollback files are retained; the error names their location and `RECOVERY.json` records unresolved files when writable. Do not delete these recovery files before restoring the output.

## Illustrated user guide

The demo home page links to `site/guide/index.html`. The desktop **User guide** button opens the website in the selected language. Neither EXE package includes local manuals or guide images; both retain a short README with website links and licence notices. The bilingual website page is generated from `docs/desktop.md` and `docs/desktop.de.md` using `templates/user_guide.html`, `templates/user_guide.js` and the shared language resources. Edit the Markdown sources, then run `scripts/sync_gallery_templates.py --refresh-site`; `--check` also verifies both website guides and their copied screenshots. `scripts/validate_site.py` checks all eight public pages. Keep command-line and advanced configuration instructions in the separate `desktop-reference` guides.
