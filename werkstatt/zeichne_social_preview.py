#!/usr/bin/env python3
"""Zeichnet docs/social-preview.png (1280 × 640, Vorschaubild des Repos auf GitHub) aus Symbol, Beispielbild und
Gänse-Figur – ohne Zufall, gleiche Eingaben = gleiche Bytes.
Aufruf: python werkstatt/zeichne_social_preview.py [Zieldatei]   (Standard: docs/social-preview.png)"""
import io
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HIER = Path(__file__).resolve().parent
ARBEIT = HIER.parent
PROGRAMM = ARBEIT / "Me-Goos-ta-Deutsch" / "Programm"
sys.path.insert(0, str(PROGRAMM))

import gans_figur as gf  # noqa: E402
import leinwand  # noqa: E402

W, H = 1280, 640
NAVY = (27, 45, 79)
GRUND = (232, 241, 250)


def font(art, g):
    return ImageFont.truetype(str(PROGRAMM / "schrift" / f"Poppins-{art}.ttf"), g)


def karte(w, h, innen, rand=14, radius=26):
    """Weiße Karte mit abgerundeten Ecken, innen = Bild oder Farbe."""
    k = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius, fill=255)
    k.paste((255, 255, 255, 255), (0, 0), m)
    iw, ih = w - 2 * rand, h - 2 * rand
    mi = Image.new("L", (iw, ih), 0)
    ImageDraw.Draw(mi).rounded_rectangle([0, 0, iw - 1, ih - 1], radius - 8, fill=255)
    if isinstance(innen, Image.Image):
        k.paste(innen.convert("RGB").resize((iw, ih), Image.LANCZOS), (rand, rand), mi)
    else:
        k.paste(innen, (rand, rand), mi)
    return k


def setze(bild, k, x, y, winkel):
    k = k.rotate(winkel, resample=Image.BICUBIC, expand=True)
    schatten = Image.new("RGBA", k.size, (0, 0, 0, 0))
    schatten.putalpha(k.getchannel("A").point(lambda a: a * 50 // 255))
    schatten = schatten.filter(ImageFilter.GaussianBlur(10))
    bild.paste(schatten, (x + 4, y + 10), schatten)
    bild.paste(k, (x, y), k)


def figur(w, h, pose, ausdruck, extras=(), hoehe=None, x=None, y=0.0, wasser=True, grund=(191, 221, 242)):
    lw = leinwand.Leinwand(w, h, dpi=72, ueber=4)
    lw._setze_bild(Image.new("RGB", lw.groesse_px, grund))
    gf.zeichne(lw, w / 2 if x is None else x, y, hoehe or h * 0.9, pose, ausdruck, extras, wasser=wasser)
    return lw.bild_fertig()


def main(argv):
    ziel = Path(argv[1]) if len(argv) > 1 else ARBEIT / "docs" / "social-preview.png"
    bild = Image.new("RGBA", (W, H), GRUND + (255,))
    d = ImageDraw.Draw(bild)
    symbol = Image.open(PROGRAMM / "assets" / "me-goosta-symbol.png").convert("RGBA").resize((150, 150), Image.LANCZOS)
    bild.paste(symbol, (70, 70), symbol)
    d.text((70, 262), "Me Goos-ta Deutsch", font=font("Bold", 64), fill=NAVY)
    d.text((70, 344), "Learn German with goose puns", font=font("Medium", 32), fill=NAVY)
    for i, z in enumerate(("Flashcards to print and to study", "Free · offline · MIT")):
        d.text((70, 402 + i * 40), z, font=font("Regular", 26), fill=(70, 88, 120))
    # Rückseite: Wort + schwimmende Gans
    hinten = Image.new("RGB", (360, 236), (191, 221, 242))
    dh = ImageDraw.Draw(hinten)
    dh.text((180, 78), "vespertino", font=font("Bold", 50), fill=NAVY, anchor="mm")
    dh.text((180, 128), "del atardecer", font=font("Medium", 26), fill=(70, 88, 120), anchor="mm")
    teich = figur(96, 88, "schwimmen", "froh", hoehe=70, x=46, y=24)
    hinten.paste(teich, (254, 146))
    setze(bild, karte(390, 264, hinten), 852, 306, -4)
    vorne = Image.open(PROGRAMM / "beispiel-bilder" / "gans-abendlich.jpg")
    setze(bild, karte(390, 286, vorne), 808, 58, 6)
    d = ImageDraw.Draw(bild)
    d.rectangle([0, 560, W, H], fill=NAVY)
    d.text((70, 600), "Windows · macOS · Linux · phone app", font=font("Regular", 28), fill="white", anchor="lm")
    d.text((1210, 600), "DE · EN · ES", font=font("Regular", 28), fill=(246, 169, 75), anchor="rm")
    aus = io.BytesIO()
    bild.convert("RGB").save(aus, "PNG", optimize=True)
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_bytes(aus.getvalue())
    print("✓", ziel, f"{len(aus.getvalue()) // 1024} KB")


if __name__ == "__main__":
    main(sys.argv)
