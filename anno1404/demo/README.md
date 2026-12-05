# Anno 1404, Venice and History Edition: demo files

[English](README.md) · [Deutsch](README.de.md)

These examples were selected from the project owner's files for the bundled tool demo. Save files are unchanged binary copies. Anno 117 packages contain selected stamp records without layout changes; Anno 1800 stamps are unchanged copies. `manifest.json` lists paths, sizes and SHA-256 checksums. No game resources, account databases or extracted assets are included.

## Saves

The saves include settled islands with stored population and residence counts.

- `saves/Demo-01/demo-01.sww` – Anno 1404
- `saves/Demo-02/demo-02.sww` – Venedig
- `saves/Demo-03/demo-03.sww` – History Edition, sandbox seed 75658 with Hassan ben Sahid, Leif Jorgensen, Hildegard von Lewenstein and Willem van der Mark
- `saves/Demo-04/demo-04.sww` – History Edition, endless game with seed 73101 and all ten victory conditions enabled (30 metropolis quests).

## Stamps

A stamp gallery is not implemented for Anno 1404; this demo includes saves only.

Run **Launch.cmd** in the parent folder and choose **Demo**, or use `python launch.py --action demo`. The demo reads only the bundled inputs and writes to the configured output directory under `demo/`. It does not install the samples into the game or alter personal libraries. The files demonstrate analysis; loading saves in the game may depend on the corresponding game version and content.
