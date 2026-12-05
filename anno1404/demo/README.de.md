# Anno 1404, Venice and History Edition: Demodateien

[English](README.md) · [Deutsch](README.de.md)

Diese Beispiele wurden aus den Dateien des Projektinhabers für die Werkzeug-Demo ausgewählt. Spielstände sind unveränderte Binärkopien. Anno-117-Pakete enthalten ausgewählte Stempeldatensätze ohne Layoutänderung; Anno-1800-Stempel sind unverändert kopiert. `manifest.json` enthält Pfade, Grössen und SHA-256-Prüfsummen. Spieldatenarchive, Kontodatenbanken und extrahierte Spielgrafiken werden nicht mitgeliefert.

## Spielstände

Die Saves enthalten besiedelte Inseln mit gespeicherten Einwohner- und Wohnhauszahlen.

- `saves/Demo-01/demo-01.sww` – Anno 1404
- `saves/Demo-02/demo-02.sww` – Venedig
- `saves/Demo-03/demo-03.sww` – History Edition, Endlosspiel mit Seed 75658, Hassan ben Sahid, Leif Jorgensen, Hildegard von Lewenstein und Willem van der Mark
- `saves/Demo-04/demo-04.sww` – History Edition, Endlosspiel mit Seed 73101 und allen zehn eingeschalteten Siegbedingungen (30 Metropolen-Aufträge).

## Stempel

Für Anno 1404 ist keine Stempelgalerie implementiert; die Demo enthält dort Spielstände.

Im übergeordneten Ordner **Launch.cmd** öffnen und **Demo** wählen oder `python launch.py --action demo` ausführen. Die Demo liest nur die mitgelieferten Eingaben und schreibt in den Ausgabeunterordner `demo/`. Sie installiert keine Beispiele im Spiel und verändert keine persönlichen Bibliotheken. Die Dateien dienen der Auswertung; zum Laden im Spiel können die passende Spielversion und Inhalte erforderlich sein.
