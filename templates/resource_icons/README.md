# Resource icon sources

Original Anno game artwork used by the island resource lists. Icons are read
directly from the shared template resources and embedded in offline HTML exports.

`../resource_icons.json` records the game-relative source texture for every icon.
Modern games use the saved fertility/deposit asset's original `IconFilename`.
Anno 1404 uses `ResourceIconGUID` / `FertilityIconGUID`, `icons.xml` and
`iconfilemap.xml`; its original Seeds item-type marker is GUID 1196, icon file 116,
index 335. `SeedsHemp` (8015) supplies the Hanf artwork; the item-type marker is a
separate element in the game's item presentation.

Artwork and alpha are preserved. Preparation only converts DDS to browser-readable
PNG, scales modern icons to at most 64 pixels, extracts atlas cells and removes
transparent margins from the small Seeds marker. No personal saves or machine paths
are included.
