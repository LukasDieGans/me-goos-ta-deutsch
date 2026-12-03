#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zeichnet das Programmsymbol aus der Gänse-Figur (Programm/gans_figur.py): Kachel 512 in #BFDDF2, Brustbild der Gans mit
Sombrero und Sarape. Schreibt in Programm/assets: me-goosta-symbol.svg, .png (512), -96.png, .ico (16, 24, 32, 48, 64, 128,
256; 16–32 als vereinfachtes Kopfmotiv) und .icns (wie bisher, über Pillow). Reproduzierbar: gleiche Eingabe → gleiche Bytes.

Aufruf:  python werkstatt\\zeichne_symbol.py [--pruefen] [Zielordner]
         --pruefen  schreibt nichts, meldet nur, ob die SVG-Datei der Ausgabe entspricht (Rückgabe 0/1)"""
from __future__ import annotations

import io
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
PROGRAMM = HIER.parent / "Me-Goos-ta-Deutsch" / "Programm"
sys.path.insert(0, str(PROGRAMM))

import gans_figur  # noqa: E402

KACHEL = "#BFDDF2"
N = 512
RADIUS = 112                      # Ecken der Kachel (bei 512)
ICO = (16, 24, 32, 48, 64, 128, 256)
KLEIN = (16, 24, 32)              # Kopfmotiv statt Brustbild
TITEL = "Me Goos-ta Deutsch"


def zeichne_symbol(c, n=N):
    """Kachel n × n mit Brustbild (Kopf, Hals, Rücken mit Sarape), Sombrero auf dem Kopf."""
    k = n / N
    c.setFillColor(KACHEL)
    c.roundRect(0, 0, n, n, RADIUS * k, stroke=0, fill=1)
    c.saveState()
    p = c.beginPath()
    p.roundRect(0, 0, n, n, RADIUS * k)
    c.clipPath(p, stroke=0, fill=0)
    gans_figur.zeichne(c, 178 * k, -150 * k, 570 * k, "stehen", "froh", ("sombrero", "sarape"), blick=(0.2, 0.05))
    c.restoreState()


def zeichne_klein(c, n):
    """Vereinfachtes Kopfmotiv für 16–32 px: Kopf mit Schnabel, Auge und Sombrero, kräftige Kontur."""
    c.setFillColor(KACHEL)
    c.roundRect(0, 0, n, n, RADIUS * n / N, stroke=0, fill=1)
    s = n * 0.97 / 520                                    # Kopfmotiv: Breite ≈ 520 Kopf-Einheiten (Krempe bis Schnabel)
    gans_figur.zeichne_kopf(c, n * 0.015 + 250 * s, n * 0.5 - 70 * s, 280 * s, "froh", ("sombrero",),
                            kontur=1.9 if n <= 16 else 1.5)


def symbol_svg():
    svg = gans_figur.SVG(N, N, "mgd")
    zeichne_symbol(svg)
    return svg.text(TITEL, f' role="img" aria-label="{TITEL}"')


def _maske(n, ueber):
    from PIL import Image, ImageDraw
    m = Image.new("L", (n * ueber, n * ueber), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, n * ueber - 1, n * ueber - 1], RADIUS * n / N * ueber, fill=255)
    return m.resize((n, n), Image.LANCZOS)


def symbol_bild(n):
    """Symbol als RGBA-Bild n × n (Pillow-Leinwand, Ecken durchsichtig)."""
    import leinwand
    ueber = 8 if n <= 64 else 4
    lw = leinwand.Leinwand(n, n, dpi=72, ueber=ueber)
    (zeichne_klein if n in KLEIN else zeichne_symbol)(lw, n)
    im = lw.bild_fertig().convert("RGBA")
    im.putalpha(_maske(n, ueber))
    return im


def _png(im):
    aus = io.BytesIO()
    im.save(aus, "PNG", optimize=False, compress_level=9)
    return aus.getvalue()


def dateien():
    """{Dateiname: Bytes} aller Symboldateien."""
    gross = symbol_bild(512)
    aus = {"me-goosta-symbol.svg": symbol_svg().encode("utf-8"), "me-goosta-symbol.png": _png(gross),
           "me-goosta-symbol-96.png": _png(symbol_bild(96))}
    bilder = {n: symbol_bild(n) for n in ICO}
    puffer = io.BytesIO()
    bilder[256].save(puffer, "ICO", sizes=[(n, n) for n in ICO], append_images=[bilder[n] for n in ICO if n != 256])
    aus["me-goosta-symbol.ico"] = puffer.getvalue()
    puffer = io.BytesIO()
    symbol_bild(1024).save(puffer, "ICNS", append_images=[bilder[n] for n in (16, 32, 64, 128, 256)] + [gross])
    aus["me-goosta-symbol.icns"] = puffer.getvalue()
    return aus


def main(argv):
    pruefen = "--pruefen" in argv
    rest = [a for a in argv if not a.startswith("--")]
    ziel = Path(rest[0]) if rest else PROGRAMM / "assets"
    if pruefen:
        gleich = (ziel / "me-goosta-symbol.svg").read_text(encoding="utf-8") == symbol_svg()
        print("Symbol-SVG = Ausgabe von zeichne_symbol.py" if gleich else "Symbol-SVG weicht ab – zeichne_symbol.py ausführen")
        return 0 if gleich else 1
    ziel.mkdir(parents=True, exist_ok=True)
    for name, daten in dateien().items():
        (ziel / name).write_bytes(daten)
        print(f"{name}: {len(daten):,} Bytes".replace(",", "."))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
