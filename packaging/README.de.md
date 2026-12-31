# ANNO - Organizer für Windows x64

[English](README.md) · [Deutsch](README.de.md)

**Zum Einstieg: [Schritt für Schritt mit Bildern](https://morima79.github.io/AnnoOrganizer/guide/?lang=de).**

**Anleitung** öffnet die Website in der gewählten Sprache; zum Lesen der Anleitung wird eine Internetverbindung benötigt.

Das ganze ZIP entpacken und **AnnoOrganizer.exe** öffnen. `_internal/` muss neben der EXE bleiben. Keine Python-Installation, kein Installer, kein pip zur Laufzeit und keine Administratorrechte erforderlich. Anno 117 und 1800 benötigen weiterhin ihre installierten Spielressourcen; die Anno-1404-Demo braucht keine Spielinstallation.

Spiel wählen und die erkannte Installation sowie die Standard-Eingabeordner prüfen. Beim ersten Start ist **Karten und Excel** ausgewählt; **Erstellen** wertet die eigenen Spielstände aus. Für Stempel bei 117/1800 **Stempelgalerie** wählen. Zum Ausprobieren stattdessen ausdrücklich **Mitgelieferte Demo** wählen; der Starthinweis nennt den getrennten Ausgabeordner. Spielstände und Stempel werden nur gelesen.

Neue Einstellungen entstehen unter `%LOCALAPPDATA%/AnnoOrganizer/<spiel>/settings.json`. Neue Ausgaben liegen im Windows-Dokumentenordner unter `AnnoOrganizer/Anno <Nummer>/`, auch bei umgeleiteten Dokumenten. Bestehende Einstellungen und Pfade bleiben beim Austausch des Programmordners erhalten. **Erstellen** verwendet die angezeigten Werte, ohne die persönliche Einstellungsdatei zu speichern; bearbeitete Pfade mit **Speichern** behalten. Vorhandene Konfigurationen lassen sich auswählen oder importieren.

Der **Root-Ausgabeordner (Pflicht)** bestimmt die Standardziele für Berichte und Stempel. Interne Arbeitsdaten, Caches und Demos liegen im lokalen AppData. Ein leeres Feld **Protokolle** verwendet ebenfalls AppData. Automatische Einstellungsbackups liegen dort; pro Konfiguration bleiben die zehn neuesten erhalten.

**Alle Galerien aktualisieren** verarbeitet nutzbare Spiele mit einem Klick und nennt übersprungene Spiele oder Eingabeordner am Ende. **Galerien öffnen** und der Pfeil daneben öffnen vorhandene Seiten; **Galerien nach dem Erstellen öffnen** öffnet erfolgreiche Ergebnisse auf Wunsch automatisch. Diese Auswahl bleibt gespeichert.

Bei deutscher Windows-Anzeigesprache startet die Oberfläche auf Deutsch, sonst auf Englisch. Eine gespeicherte DE/EN-Auswahl hat Vorrang. Galerien nach einem erfolgreichen Lauf öffnen; Fehler stehen unter **Protokolle**. Ein Abbruch wartet auf die nächste sichere Grenze.

**ANNO - Save Manager** ist ein separater Download im [aktuellen Release](https://github.com/Morima79/AnnoOrganizer/releases/latest). Er kopiert/verschiebt Saves von Anno 117 und 1800, benennt Profilordner um und ändert Prätor-/Spielernamen, jeweils mit geprüfter Sicherung. Sein vollständiges ZIP entpacken und `AnnoSaveManager.exe` starten; die DE/EN-Sprachwahl wird gespeichert. [Bebilderte Einsteigeranleitung](https://morima79.github.io/AnnoOrganizer/save-manager-guide/?lang=de).

Dieses Paket ist nicht signiert. Windows kann eine SmartScreen-Reputationswarnung anzeigen. Herkunft und veröffentlichte SHA-256-Prüfsumme prüfen; Signierung wird separat bewertet. Es werden keine automatischen Updates installiert.

[Bebilderte Einsteigeranleitung](https://morima79.github.io/AnnoOrganizer/guide/?lang=de) · [Morima79 Softwarelizenz 1.0](LICENSE.de.md) ([English](LICENSE)) · [Drittanbieter-Hinweise](THIRD-PARTY-NOTICES.txt)

Inoffizielles Projekt von **Morima79**, ohne Verbindung zu Ubisoft. Nutzung auf eigene Gefahr ohne Gewähr gemäss Morima79 Softwarelizenz 1.0. Die Weitergabe des Programms erfordert grundsätzlich eine vorherige Genehmigung. Bei erlaubter Weitergabe Urheberhinweis und [Original-Repository](https://github.com/Morima79/AnnoOrganizer) erhalten. Build-Identität und Ressourcen-Prüfsummen stehen in `BUILD.json`.
