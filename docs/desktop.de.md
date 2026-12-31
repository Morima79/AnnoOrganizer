# ANNO - Organizer: die ersten Schritte

[English](desktop.md) · [Deutsch](desktop.de.md) · [Zur Übersicht](../README.de.md)

**Von der ersten Demo zur eigenen Galerie – am Beispiel von Anno 117: Pax Romana.** Du brauchst Windows 10/11 (64 Bit) und eine installierte Ausgabe von Anno 117. Die Bilder zeigen Beispieldaten; deine Ordner können anders heissen. Ein Klick auf ein Bild öffnet es in voller Grösse.

## 1. Herunterladen und öffnen

Auf der [Downloadseite](https://github.com/Morima79/AnnoOrganizer/releases/latest) die Datei mit **windows-x64.zip** im Namen herunterladen. Im Explorer mit der rechten Maustaste auf die ZIP-Datei klicken und **Alle extrahieren…** wählen. Im entpackten Ordner **AnnoOrganizer.exe** doppelt anklicken.

Den vollständigen Programmordner zusammenlassen. Python oder eine weitere Installation brauchst du nicht. Über **DE** und **EN** oben rechts wählst du deine Sprache. Über **Anleitung** links im Programm öffnest du diese Hilfe auf der Website in der gewählten Sprache. Zum Lesen der Anleitung wird eine Internetverbindung benötigt.

## 2. Zuerst die Demo ausprobieren

Links **Anno 117** wählen, unten **Mitgelieferte Demo** anklicken und **Erstellen** drücken. Den Demo-Hinweis mit **OK** bestätigen und warten, bis **Auswertung abgeschlossen** erscheint.

[<img src="../site/guide/images/user-guide-117-demo-de.jpg" alt="Anno 117 ist ausgewählt. Unten ist die Aktion Mitgelieferte Demo ausgewählt." width="800">](../site/guide/images/user-guide-117-demo-de.jpg)

Die Demo erstellt eine Karten- und eine Stempelgalerie aus den mitgelieferten Beispielen. Deine persönlichen Galerien bleiben dabei erhalten. Mit **Startseite nach dem Erstellen öffnen** wird eine eigene Demo-Startseite erstellt und geöffnet.

## 3. Die Galerie ansehen

Nach Abschluss auf **Galerien öffnen** klicken. Die Ergebnisse öffnen sich im Browser. Mit dem kleinen **Pfeil daneben** lässt sich eine einzelne Galerie auswählen. Wenn du **Galerien nach dem Erstellen öffnen** anhakst, geschieht das künftig automatisch nach einem erfolgreichen Durchlauf.

[<img src="../site/guide/images/user-guide-117-result-de.jpg" alt="Der Durchlauf ist abgeschlossen. Rechts ist Galerien öffnen aktiv; links befindet sich die Option zum automatischen Öffnen." width="800">](../site/guide/images/user-guide-117-result-de.jpg)

In der Galerie kannst du suchen und filtern. Ein Klick auf eine Karte oder einen Bauplan öffnet die Grossansicht. **DE / EN** wechselt die Sprache.

Beim erneuten Erstellen bleiben unveränderte Bilder unangetastet. Geänderte Karten und Stempel aktualisieren dieselben Bilddateien; nur nicht mehr verwendete Bilder werden entfernt. So entstehen auch in synchronisierten Ausgabeordnern weniger Löschungen.

**Excel-Bericht öffnen** öffnet Berichte des gewählten Spiels in der Windows-Standardanwendung. Die Anwendung findet die Berichte auch nach einem Neustart und berücksichtigt separate Berichtsordner. Ein einzelner verfügbarer Bericht öffnet sich direkt. Sind zwei Berichte verfügbar, erscheint eine Auswahl. Unter **Galerie-Startseite** kannst du mit **Demo-Galerien und Demo-Berichte anzeigen** die Demo-Ergebnisse in den Öffnen-Buttons aus- und einblenden. Solange **Mitgelieferte Demo** ausgewählt ist, sind die Demo-Ergebnisse dort sichtbar.

[<img src="../site/guide/images/user-guide-117-gallery-de.jpg" alt="Die Anno-117-Stempelgalerie mit Suchfeld, Filtern und drei Bauplan-Vorschauen." width="640">](../site/guide/images/user-guide-117-gallery-de.jpg)

## 4. Deine eigenen Spielstände und Stempel verwenden

Im Programm beim Tab **Eingaben** die erkannten Ordner prüfen. Über **Durchsuchen…** kannst du sie ändern:

- **Spielinstallation:** Falls sie fehlt, die Anno-117-Spielanwendung auswählen.
- **Spielstand-/Account-Ordner:** Den Ordner mit deinen gespeicherten Partien wählen.
- **Stempelordner:** Den Ordner mit deinen Stempeln wählen.

[<img src="../site/guide/images/user-guide-117-inputs-de.jpg" alt="Die Anno-117-Eingaben zeigen Spielinstallation, Spielstand-/Account-Ordner, Stempelordner und das optionale Save-Archiv." width="800">](../site/guide/images/user-guide-117-inputs-de.jpg)

Geänderte Ordner mit **Speichern** behalten. Dann unten **Karten und Excel** oder **Stempelgalerie** auswählen und **Erstellen** drücken. Nach Abschluss wieder **Galerien öffnen** wählen.

**Mitgelieferte Demo** ist nur zum Ausprobieren. Für deine eigenen Daten eine der beiden anderen Aktionen wählen. Spielstände und Stempel werden ausschliesslich gelesen.

## 5. Festlegen, wo die Ergebnisse gespeichert werden

Wähle links das gewünschte Spiel und öffne den Tab **Ausgaben und Zeitzone**. Die Ausgabeordner legen fest, wo der Organizer seine Ergebnisse ablegt. Sie sind von den Ordnern bei **Eingaben** getrennt: Dort liest er deine Spielstände und Stempel ein.

[<img src="../site/guide/images/user-guide-117-outputs-de.jpg" alt="Anno 117 im Tab Ausgaben und Zeitzone: Root-Ausgabeordner mit Beispielpfad, leere optionale Felder für Berichte, Stempel-Ausgabe und Protokolle sowie die Zeitzone Europe/Zurich." width="900">](../site/guide/images/user-guide-117-outputs-de.jpg)

| Feld | Bedeutung |
|---|---|
| **Root-Ausgabeordner (Pflicht)** | Der gemeinsame Basisordner für die Ergebnisse dieses Spiels. Ohne separate Ziele entstehen darunter die Unterordner **reports** für Karten und Excel sowie **stamps** für Stempel. Bei neuen GUI-Einstellungen wird der Dokumente-Ordner mit **AnnoOrganizer/Anno 117** beziehungsweise dem gewählten Spiel vorgeschlagen. |
| **Berichte (optional)** | Ein eigener Zielordner für die Kartengalerie **map-gallery.html**, den Excel-Bericht und den Unterordner **map-images**. Leer lassen, um **reports** im Root-Ausgabeordner zu verwenden. |
| **Stempel-Ausgabe (optional)** | Ein eigener Zielordner für **stamp-gallery.html** und die Bauplanbilder unter **library**. Leer lassen, um **stamps** im Root-Ausgabeordner zu verwenden. Anno 1404 hat keine Stempelgalerie. |
| **Protokolle (leer = AppData)** | Ein eigener Ordner für die Protokolle deiner normalen Durchläufe. Leer lassen, um sie im lokalen Windows-AppData-Bereich abzulegen. Über **Protokolle** im Programm kannst du sie ansehen. |

Für den Einstieg genügt der **Root-Ausgabeordner**; die drei optionalen Felder kannst du leer lassen. Beispiel: Lege in deinem Dokumente-Ordner **Anno-Ausgaben/Anno 117** an und wähle ihn als Root aus. Darin findest du deine Kartengalerie unter **reports/map-gallery.html** und die Stempelgalerie unter **stamps/stamp-gallery.html**. Wenn du unter **Berichte** einen anderen Ordner einträgst, wird dieser direkt verwendet, ohne einen zusätzlichen Unterordner **reports** anzuhängen.

Über **Durchsuchen…** einen beschreibbaren Ausgabeordner wählen und für jedes Spiel einen eigenen Ordner verwenden. Keine Spielinstallation, Spielstand- oder Stempelquelle und keinen Programmordner als Ausgabeziel wählen. Mit **Speichern** die Pfade behalten und anschliessend **Karten und Excel** oder **Stempelgalerie** erstellen. Ein geänderter Ausgabepfad verschiebt oder löscht keine bisherigen Ergebnisse; beim nächsten Durchlauf entstehen die Ergebnisse am neuen Ziel.

Mit **Ausgabeordner** öffnest du den jeweiligen Ergebnisordner im Explorer. **Galerien öffnen** und **Excel-Bericht öffnen** finden die Ergebnisse auch dann, wenn du separate Ausgabeziele eingerichtet hast.

Die **Mitgelieferte Demo** verwendet immer einen eigenen Bereich im lokalen AppData und ignoriert deine persönlichen Berichts-, Stempel- und Protokollziele. Den genauen Demo-Pfad zeigt der Hinweis vor dem Start. Deine normalen Galerien bleiben unverändert.

## 6. Eine lokale Galerie-Startseite erstellen

Wähle links **Galerie-Startseite**. Lege den Ausgabeordner fest und wähle ein helles oder dunkles Design. Klicke auf **Speichern und Startseite erstellen**. Die Datei **annoorganizer-start.html** verlinkt die bereits vorhandenen persönlichen Karten- und Stempelgalerien aller drei Spiele. Du kannst sie lokal im Browser öffnen und von den Galerien zur Startseite zurückkehren.

[<img src="../site/guide/images/user-guide-local-gallery-settings-de.jpg" alt="Einstellungen der Galerie-Startseite mit Beispiel-Ausgabeordner, den Designoptionen Hell und Dunkel und der Schaltfläche Speichern und Startseite erstellen." width="900">](../site/guide/images/user-guide-local-gallery-settings-de.jpg)

[<img src="../site/guide/images/user-guide-local-gallery-home-de.jpg" alt="Dunkle lokale Galerie-Startseite mit Karten- und Stempelgalerien für Anno 117 und Anno 1800 sowie der Kartengalerie für Anno 1404." width="900">](../site/guide/images/user-guide-local-gallery-home-de.jpg)

Mit **Startseite öffnen** im Hauptfenster rufst du die Übersicht auf. Über **Desktop-Verknüpfung erstellen** kannst du sie auch direkt vom Windows-Desktop öffnen. Wenn du **Startseite miterstellen** anhakst, wird die Übersicht bei erfolgreichen Galerieläufen automatisch erstellt oder aktualisiert. Mit **Startseite nach dem Erstellen öffnen** kannst du sie dabei automatisch im Browser anzeigen lassen.

Für die mitgelieferten Beispiele gibt es eine eigene Demo-Startseite.

## Danach im Alltag

Nach einem neuen Spielstand oder Stempel auf **Alle Galerien aktualisieren** klicken. Wenn **Mitgelieferte Demo** ausgewählt ist, heisst der Button **Alle Demo-Galerien aktualisieren** und verarbeitet ausschliesslich die mitgelieferten Beispiele. Fehlende Spiele werden übersprungen. Mit **Abbrechen** kannst du den Lauf geordnet stoppen.

**Protokolle** zeigt den letzten Lauf des gewählten Spiels auch nach einem Neustart an. Beim Spielwechsel aktualisiert sich ein offenes Protokollfenster. Gemeinsame Aktualisierungen behalten Karten- und Stempelprotokolle pro Spiel zusammen; für Spiele ohne Lauf erscheint ein Leerzustand.

Anno 1404 überspringt unlesbare Saves und nennt sie mit Fehlergrund im Protokoll. Ein Save kann noch mitten im Schreibvorgang sein; bei jeder Aktualisierung werden übersprungene Dateien erneut geprüft. Original-Saves bleiben unverändert. Ist kein Save lesbar, bleibt die bisherige Galerie erhalten.

| Wenn etwas nicht klappt | Das hilft |
|---|---|
| Ein Ordner wird nicht gefunden | Bei **Eingaben** über **Durchsuchen…** den richtigen Ordner wählen und **Speichern** drücken. |
| Eine Excel-Auswertung lässt sich nicht aktualisieren | Die bisherige Datei in Excel schliessen und erneut **Erstellen** drücken. |
| Es erscheint eine Fehlermeldung | **Protokolle** öffnen und die Meldung prüfen. Für eine Rückfrage den Meldungstext bereithalten. |

Anno 1800 wird auf dieselbe Weise bedient. Anno 1404 bietet eine Kartengalerie; eine Stempelgalerie gibt es dort nicht.

## Anno 1404: mit und ohne Spielgrafiken

Normale Exporte verwenden automatisch die originalen Inselgrafiken, wenn die Installation gefunden wird. Bei Bedarf unter **Eingaben → Spielinstallation** die Spiel-EXE auswählen und die Einstellung speichern. Ohne Spiel oder bei einer fehlenden Grafik bleibt das gespeicherte Höhenraster verfügbar. Die **mitgelieferte Demo verwendet immer das Höhenraster**, auch bei installiertem Spiel.

Beide Bilder zeigen denselben mitgelieferten Spielstand Demo-03 (Seed 75658). Inselpositionen, Kartenausschnitt und Markierungen sind identisch. Ein Klick öffnet die volle Auflösung.

**Mit installierten Spielgrafiken**

[<img src="../site/guide/images/user-guide-1404-map-game-graphics.jpg" alt="Anno-1404-Karte mit Seed 75658 und originalen Inselgrafiken" width="900">](../site/guide/images/user-guide-1404-map-game-graphics.jpg)

**Ohne Spielgrafiken / mitgelieferte Demo**

[<img src="../site/guide/images/user-guide-1404-map-heightmap.jpg" alt="Dieselbe Anno-1404-Karte aus dem gespeicherten Höhenraster" width="900">](../site/guide/images/user-guide-1404-map-heightmap.jpg)

Spielgrafiken sind feste Vorschauen. Sie können vorbereitete Kampagnengebäude enthalten und zeigen nicht die aktuelle Bebauung. Die Save-Auswertung liest weiterhin ausschliesslich.

[Weitere Einstellungen und technische Details](desktop-reference.de.md) · [Einstellungen im Detail](settings.de.md)

Inoffizielles Fan-Projekt von Morima79, ohne Verbindung zu Ubisoft. Nutzung auf eigene Gefahr gemäss [Morima79 Softwarelizenz 1.0](../LICENSE.de.md).
