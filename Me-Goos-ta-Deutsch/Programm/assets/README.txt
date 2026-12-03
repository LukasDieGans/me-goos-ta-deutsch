PROGRAMMSYMBOL
--------------
me-goosta-symbol.svg / .png / -96.png / .ico / .icns   Symbol von „Me Goos-ta Deutsch“ (Gans mit Sombrero und
Sarape). Wird von Oberfläche, Anleitung, Desktop-Symbol (Windows) und Mac-App benutzt – nicht auf den Karten.
Alle fünf Dateien entstehen aus der Gänse-Figur (gans_figur.py) mit  werkstatt/zeichne_symbol.py  (nur im Quellbaum;
16–32 px im .ico als vereinfachtes Kopfmotiv) – nicht von Hand ändern.

EIGENE GANS FÜR DIE RÜCKSEITE (optional)
----------------------------------------
Am einfachsten in der Oberfläche: Erzeugen → „Ausrichtung und Rückseite“ → „Gänse-Bild laden …“
(oder ein Bild auf das Feld ziehen). Das Programm prüft das Bild, verkleinert es auf höchstens
2400 Pixel, entfernt die Metadaten und legt es hier als  gans_hintergrund.jpg  ab (mit Transparenz
als  gans_hintergrund.png). Ein vorheriges Bild kommt nach  _alt/  und lässt sich mit
„Vorheriges Bild“ zurückholen; „Gezeichnete Gans verwenden“ schaltet zurück.

Das Bild füllt die Gestaltungsfläche (mittig zugeschnitten). Empfehlung: Querformat ca. 81:56,
mindestens 960 x 660 Pixel, eher hell, damit das Wort lesbar bleibt.
Befehlszeile:  --gans-bild pfad/zum/bild.png  (ohne Angabe gilt gans_hintergrund.png bzw. .jpg hier)
