#!/usr/bin/env python3
"""Zeichnet die 10 Beispielbilder von Me Goos-ta Deutsch selbst (lizenzfrei, MIT wie das Programm).
Die Gans kommt aus Programm/gans_figur.py (dieselbe Figur wie Symbol, Rückseite und Grammatikkarten), gezeichnet auf der
Pillow-Leinwand (Programm/leinwand.py); Hintergründe aus klaren Flächen, ohne Zufall – zweimal erzeugen = gleiche Bytes.
Aufruf: python zeichne_beispielbilder.py <Programm-Ordner> [Zielordner]   (Standard: <Programm>/beispiel-bilder)"""
import contextlib
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PROGRAMM = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "Me-Goos-ta-Deutsch" / "Programm"
ZIEL = Path(sys.argv[2]) if len(sys.argv) > 2 else PROGRAMM / "beispiel-bilder"
SCHRIFT = PROGRAMM / "schrift" / "Poppins-Bold.ttf"
sys.path.insert(0, str(PROGRAMM))

import gans_figur as gf  # noqa: E402
import leinwand  # noqa: E402

B, H = 1200, 840                                              # quer, etwa wie die Karte (957 × 661)
NAVY = gf.FARBE["kontur"]
BODEN = 196                                                   # Fußlinie der Gans (über dem Schriftzug „GANS …“)
LW = 7                                                        # Konturstärke der Requisiten (≈ Gans bei Höhe 540)


# ---------- Zeichenhilfen (Koordinaten wie ReportLab: Punkte, y nach oben) ----------
def rechteck(c, x, y, w, h, farbe, r=0, linie=None, b=LW):
    c.setFillColor(farbe)
    if linie:
        c.setStrokeColor(linie)
        c.setLineWidth(b)
    if r:
        c.roundRect(x, y, w, h, r, stroke=1 if linie else 0, fill=1)
    else:
        c.rect(x, y, w, h, stroke=1 if linie else 0, fill=1)


def ellipse(c, cx, cy, rx, ry, farbe, linie=None, b=LW):
    gf.oval(c, cx, cy, rx, ry, farbe, linie, b if linie else 0)


def pfad(c, d, farbe=None, linie=None, b=LW):
    gf.form(c, d, farbe, linie, b if linie else 0)


def polygon(c, punkte, farbe, linie=None, b=LW):
    pfad(c, "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in punkte) + " Z", farbe, linie, b)


def strich(c, d, farbe=NAVY, b=LW):
    c.setLineCap(1)
    c.setLineJoin(1)
    gf.strich(c, d, farbe, b)


def stab(c, d, farbe, b):
    """Linie mit Kontur (wie die Beine der Gans): erst dick in Nachtblau, dann die Farbe."""
    strich(c, d, NAVY, b + 2 * LW)
    strich(c, d, farbe, b)


def wolke(c, x, y, s=1.0, farbe="#FFFFFF"):
    for dx, dy, r in ((-60, 0, 38), (-15, 18, 52), (40, 6, 44), (80, -4, 30)):
        ellipse(c, x + dx * s, y + dy * s, r * s, r * s, farbe)
    rechteck(c, x - 90 * s, y - 34 * s, 200 * s, 34 * s, farbe, r=17 * s)


def tropfen(c, x, y, s=1.0, farbe=gf.FARBE["traene"]):
    pfad(c, f"M {x} {y + 34 * s} C {x - 6 * s} {y + 16 * s} {x - 20 * s} {y + 6 * s} {x - 20 * s} {y - 8 * s} "
            f"C {x - 20 * s} {y - 22 * s} {x - 10 * s} {y - 30 * s} {x} {y - 30 * s} C {x + 10 * s} {y - 30 * s} "
            f"{x + 20 * s} {y - 22 * s} {x + 20 * s} {y - 8 * s} C {x + 20 * s} {y + 6 * s} {x + 6 * s} {y + 16 * s} {x} {y + 34 * s} Z",
         farbe, NAVY, LW * 0.8)


def stern(c, x, y, r, farbe):
    punkte = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        punkte.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    polygon(c, punkte, farbe)


def boden(c, w, farbe, y=BODEN + 40, wellig=60):
    """Sanfter Hügel/Boden bis zur Höhe y."""
    pfad(c, f"M -10 -10 L -10 {y} C {w * 0.3} {y + wellig} {w * 0.7} {y - wellig * 0.5} {w + 10} {y + wellig * 0.4} "
            f"L {w + 10} -10 Z", farbe)


def schatten(c, x, breite, farbe, y=BODEN + 2):
    ellipse(c, x, y, breite, breite * 0.13, farbe)


def gans(c, x, y=BODEN, hoehe=540, pose="stehen", ausdruck="froh", extras=(), blick=(0, 0), gespiegelt=False, wasser=True):
    gf.zeichne(c, x, y, hoehe, pose, ausdruck, extras, blick, gespiegelt, wasser)


@contextlib.contextmanager
def gefieder(koerper, schattenfarbe=None):
    """Gans in anderer Gefiederfarbe (nur für diese Zeichnung)."""
    alt = dict(gf.FARBE)
    gf.FARBE["koerper"] = koerper
    if schattenfarbe:
        gf.FARBE["schatten"] = schattenfarbe
    try:
        yield
    finally:
        gf.FARBE.clear()
        gf.FARBE.update(alt)


@contextlib.contextmanager
def gehalten(name, zeichnen):
    """Eigener Gegenstand in der Flügelspitze (z. B. Spazierstock): Flügel in Haltung „halten“; zeichnen(c, hx, hy)
    malt ihn hinter die Gans, die Flügelspitze liegt darüber."""
    extras, halten, vorher = gf.EXTRAS, gf.GEHALTEN, gf._gehalten

    def neu(c, extra, hx, hy, hinten=False):
        if extra == name:
            if hinten:
                zeichnen(c, hx, hy)
        else:
            vorher(c, extra, hx, hy, hinten)
    gf.EXTRAS, gf.GEHALTEN, gf._gehalten = extras + (name,), halten + (name,), neu
    try:
        yield
    finally:
        gf.EXTRAS, gf.GEHALTEN, gf._gehalten = extras, halten, vorher


def verlauf(lw, oben, unten):
    """Senkrechter Farbverlauf als Grund der Leinwand."""
    w, h = lw.groesse_px
    im = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        im.putpixel((0, y), tuple(round(oben[i] + (unten[i] - oben[i]) * t) for i in range(3)))
    lw._setze_bild(im.resize((w, h)))


def schrift(g):
    return ImageFont.truetype(str(SCHRIFT), g)


def text(im, wort):
    d = ImageDraw.Draw(im)
    zeile = f"GANS {wort.upper()}"
    g = 120
    font = schrift(g)
    while d.textlength(zeile, font=font) > im.width * 0.9 and g > 40:
        g -= 4
        font = schrift(g)
    w = d.textlength(zeile, font=font)
    d.text(((im.width - w) / 2, im.height - g * 1.45), zeile, font=font, fill="white", stroke_width=max(4, g // 14),
           stroke_fill=NAVY)


def schild_text(im, mitte, zeilen, g, winkel=0.0, farbe=NAVY):
    """Mehrzeiliger Text (mitte in Bildpunkten, y nach unten), um winkel gedreht (gegen den Uhrzeigersinn)."""
    font = schrift(g)
    tw = max(ImageDraw.Draw(im).textlength(z, font=font) for z in zeilen)
    lage = Image.new("RGBA", (int(tw + g), int(len(zeilen) * g * 1.15 + g)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lage)
    for i, z in enumerate(zeilen):
        d.text((lage.width / 2, g * 0.5 + i * g * 1.15), z, font=font, fill=farbe, anchor="mt")
    lage = lage.rotate(winkel, resample=Image.BICUBIC, expand=True)
    im.paste(lage, (round(mitte[0] - lage.width / 2), round(mitte[1] - lage.height / 2)), lage)


def bild(name, wort, oben, unten, szene, hochkant=False):
    w, h = (H, B) if hochkant else (B, H)
    lw = leinwand.Leinwand(w, h, dpi=72, ueber=3)
    verlauf(lw, oben, unten)
    nach = szene(lw, w, h)
    im = lw.bild_fertig().convert("RGB")
    if nach:
        nach(im)
    text(im, wort)
    ZIEL.mkdir(parents=True, exist_ok=True)
    im.save(ZIEL / name, "JPEG", quality=90, optimize=True)
    print("✓", name, im.size)


# ---------- Szenen ----------
def s_abendlich(c, w, h):
    """Schwimmt im Abendrot: Sonne am Horizont, Spiegelung, erste Sterne."""
    see = 300
    for x, y, r in ((120, 760, 5), (300, 700, 4), (520, 780, 6), (690, 730, 4), (980, 790, 5), (1110, 700, 4)):
        stern(c, x, y, r * 2.2, "#FFF6D8")
    ellipse(c, 860, see + 20, 150, 150, "#FFD27A")
    ellipse(c, 860, see + 20, 118, 118, "#FFC25C")
    pfad(c, f"M -10 {see} C 120 {see + 70} 260 {see + 80} 380 {see} Z", "#6A3F7A")
    pfad(c, f"M 1000 {see} C 1080 {see + 50} 1160 {see + 60} 1210 {see + 30} L 1210 {see} Z", "#6A3F7A")
    rechteck(c, -10, -10, w + 20, see + 10, "#5B3C86")
    for i, (bw, y) in enumerate(((260, see - 22), (200, see - 52), (150, see - 86), (100, see - 124), (60, see - 166))):
        rechteck(c, 860 - bw / 2, y, bw, 12, "#F7A86A" if i % 2 else "#FFC25C", r=6)
    gans(c, 440, see, 500, "schwimmen", "verliebt", blick=(0.9, 0.1), wasser=False)
    pfad(c, f"M -10 -10 L -10 {see - 6} C 80 {see + 10} 160 {see + 10} 240 {see - 6} C 320 {see + 10} 400 {see + 10} "
            f"480 {see - 6} C 560 {see + 10} 640 {see + 10} 720 {see - 6} L 720 -10 Z", "#5B3C86")
    for x, y in ((150, see - 40), (520, see - 70), (300, see - 110)):
        strich(c, f"M {x} {y} C {x + 20} {y + 12} {x + 40} {y + 12} {x + 60} {y}", "#8E6DB5", 8)


def s_adelig(c, w, h):
    """Hochkant: Krone, Vorhang, Podest mit rotem Teppich."""
    for x in range(0, w, 84):
        rechteck(c, x + 30, 300, 24, h, "#C29BD0")
    rechteck(c, -10, -10, w + 20, 330, "#7A2E5C")
    pfad(c, f"M {w / 2 - 150} -10 L {w / 2 - 90} 300 L {w / 2 + 90} 300 L {w / 2 + 150} -10 Z", "#C8243F")
    for seite in (1, -1):
        x0 = 0 if seite == 1 else w
        pfad(c, f"M {x0} {h} L {x0 + seite * 230} {h} C {x0 + seite * 170} {h - 260} {x0 + seite * 200} {h - 520} "
                f"{x0 + seite * 120} {h - 760} C {x0 + seite * 80} {h - 840} {x0 + seite * 40} {h - 900} {x0} {h - 920} Z",
             "#B21E3A", NAVY)
        for k in (60, 120):
            strich(c, f"M {x0 + seite * k} {h} C {x0 + seite * (k - 10)} {h - 300} {x0 + seite * (k - 30)} {h - 600} "
                      f"{x0 + seite * (k - 50)} {h - 820}", "#8E1530", 6)
        ellipse(c, x0 + seite * 118, h - 760, 22, 22, gf.FARBE["gold"], NAVY)
    rechteck(c, -10, h - 70, w + 20, 80, "#B21E3A", linie=NAVY)
    for i in range(9):
        pfad(c, f"M {i * 100 - 10} {h - 70} C {i * 100 + 20} {h - 120} {i * 100 + 70} {h - 120} {i * 100 + 100} {h - 70} Z",
             "#B21E3A", NAVY)
    rechteck(c, 150, 330, w - 300, 90, gf.FARBE["gold"], r=18, linie=NAVY)
    rechteck(c, 180, 404, w - 360, 34, "#C8243F", r=12, linie=NAVY)
    gans(c, w / 2 - 20, 438, 600, "stehen", "neutral", ("krone",), blick=(0.6, 0.3))


def s_aggressiv(c, w, h):
    """Grimmig im Sturmschritt vor Strahlen, mit Dampf über dem Kopf."""
    cx, cy = 600, 470
    for i in range(18):
        if i % 2:
            continue
        a1, a2 = i * math.pi / 9, (i + 1) * math.pi / 9
        polygon(c, [(cx, cy), (cx + math.cos(a1) * 1600, cy + math.sin(a1) * 1600),
                    (cx + math.cos(a2) * 1600, cy + math.sin(a2) * 1600)], "#E8705A")
    boden(c, w, "#9E3A3A")
    schatten(c, 500, 230, "#7E2B2E")
    gans(c, 480, hoehe=560, pose="laufen", ausdruck="wuetend", blick=(0.9, 0))
    dampf = ((520, 770, 30), (556, 792, 36), (596, 776, 28), (430, 730, 22), (456, 748, 26))
    for x, y, r in dampf:
        ellipse(c, x, y, r, r, "#F4F1F4", NAVY, 5)
    for x, y, r in dampf:
        ellipse(c, x, y, r - 5, r - 5, "#F4F1F4")
    for x, y in ((880, 640), (960, 600)):
        rechteck(c, x, y, 34, 130, "#FFE680", r=17, linie=NAVY, b=6)
        ellipse(c, x + 17, y - 40, 20, 20, "#FFE680", NAVY, 6)


def _stock(c, hx, hy):
    stab(c, f"M {hx + 40} 0 L {hx + 6} {hy + 40} C {hx} {hy + 120} {hx + 110} {hy + 130} {hx + 110} {hy + 60}",
         gf.FARBE["braun"], 30)


def s_alt(c, w, h):
    """Stube mit Pendeluhr: Brille, graues Gefieder, Spazierstock."""
    for x in range(40, w, 120):
        rechteck(c, x, 240, 8, h, "#E3D5B8")
    rechteck(c, -10, -10, w + 20, 250, "#A9825A")
    rechteck(c, -10, 236, w + 20, 18, "#8A6644")
    ellipse(c, 420, 150, 360, 70, "#B4574A")
    ellipse(c, 420, 150, 300, 52, "#C7695A")
    rechteck(c, 880, 230, 180, 470, "#9A6A42", r=24, linie=NAVY)
    ellipse(c, 970, 600, 70, 70, "#FFFDF6", NAVY)
    strich(c, "M 970 600 L 970 645", NAVY, 8)
    strich(c, "M 970 600 L 1000 585", NAVY, 8)
    rechteck(c, 920, 290, 100, 200, "#7A5232", r=14, linie=NAVY)
    strich(c, "M 970 490 L 940 350", gf.FARBE["gold_dunkel"], 8)
    ellipse(c, 940, 340, 22, 22, gf.FARBE["gold"], NAVY, 5)
    schatten(c, 400, 210, "#99493E", y=BODEN)
    with gefieder("#ECEBEA", "#D2D3D8"), gehalten("stock", _stock):
        gans(c, 380, hoehe=540, ausdruck="froh", extras=("brille", "stock"), blick=(0.6, 0.1))


def _tupfen(c, x, hoehe):
    """Bunte Tupfen auf dem Körper (im Körper ausgeschnitten), danach der Flügel neu darüber."""
    s = hoehe / 1000
    c.saveState()
    c.translate(x, BODEN)
    c.scale(s, s)
    c.saveState()
    c.clipPath(gf._pfad(c, gf.KOERPER), stroke=0, fill=0)
    farben = ("pink", "gelb", "tuerkis", "gruen", "orange", "rot")
    for i, (tx, ty) in enumerate(((-250, 470), (-120, 520), (40, 480), (180, 430), (-300, 400), (230, 300), (110, 260),
                                  (-30, 250), (-180, 270), (60, 360), (-90, 380), (170, 500))):
        gf.oval(c, tx, ty, 38, 38, gf.FARBE[farben[i % len(farben)]])
    c.restoreState()
    gf.form(c, gf.FLUEGEL["angelegt"], gf.FARBE["koerper"], NAVY, gf.KONTUR * 0.85)
    for d in gf.FEDERN["angelegt"]:
        gf.strich(c, d, NAVY, gf.KONTUR * 0.4)
    for i, (tx, ty) in enumerate(((-230, 400), (-80, 420), (60, 440))):
        gf.oval(c, tx, ty, 30, 30, gf.FARBE[farben[(i + 2) % len(farben)]])
    c.restoreState()


def s_anders(c, w, h):
    """Bunt getupft zwischen zwei staunenden weißen Gänsen."""
    for x, y, s in ((220, 700, 1.0), (930, 740, 0.8), (620, 780, 0.6)):
        wolke(c, x, y, s)
    boden(c, w, "#7DBF7A", y=BODEN + 90, wellig=40)
    for x in (140, 250, 960, 1080):
        strich(c, f"M {x} {BODEN + 60} C {x - 6} {BODEN + 80} {x - 8} {BODEN + 92} {x - 14} {BODEN + 104}", "#5A9E5A", 6)
    for x, gesp in ((190, False), (1010, True)):
        schatten(c, x, 110, "#68A866", y=BODEN + 110)
        gans(c, x, BODEN + 110, 300, "stehen", "staunend", blick=(-0.9 if gesp else 0.9, 0), gespiegelt=gesp)
    schatten(c, 600, 220, "#68A866")
    gans(c, 590, hoehe=540, ausdruck="frech", blick=(0.4, 0.2))
    _tupfen(c, 590, 540)


def s_anstaendig(c, w, h):
    """Mit Fliege, höflich winkend, im aufgeräumten Zimmer."""
    rechteck(c, -10, -10, w + 20, 250, "#C9D9E6")
    rechteck(c, -10, 236, w + 20, 16, "#A9BCCB")
    rechteck(c, 70, 420, 230, 280, "#FFFDF6", r=10, linie=NAVY)
    rechteck(c, 92, 442, 186, 236, "#EAF2F8", r=6)
    for i in range(4):
        rechteck(c, 120, 600 - i * 42, 130 - (i % 2) * 40, 12, "#9FB4C8", r=6)
    ellipse(c, 185, 470, 26, 26, gf.FARBE["rot"], NAVY, 5)
    rechteck(c, 960, 236, 110, 130, "#C98A55", r=14, linie=NAVY)
    for dx, dy, r in ((-36, 440, 46), (36, 450, 50), (0, 500, 52)):
        ellipse(c, 1015 + dx, dy, r, r, "#4FA36A", NAVY, 6)
    schatten(c, 600, 210, "#AFC3D2")
    gans(c, 600, hoehe=540, pose="winken", ausdruck="froh", extras=("fliege",), blick=(0.4, 0.3))


def _banner(c, hx, hy):
    stab(c, f"M {hx - 10} {hy - 40} L {hx + 200} {hy + 700}", gf.FARBE["braun"], 30)
    c.saveState()
    c.translate(hx + 230, hy + 820)
    c.rotate(3)
    rechteck(c, -270, -170, 540, 340, gf.FARBE["papier"], r=36, linie=NAVY, b=gf.KONTUR * 0.8)
    c.restoreState()


def s_antifaschistisch(c, w, h):
    """Mit Schild „Alle zusammen ♥“ und Freundinnen in vielen Farben."""
    for i, x in enumerate(range(-20, w + 60, 90)):
        y = 790 - 26 * math.sin((x + 20) / w * math.pi)
        polygon(c, [(x, y), (x + 70, y - 6), (x + 32, y - 70)],
                gf.FARBE[("rot", "gelb", "tuerkis", "pink", "gruen", "orange")[i % 6]], NAVY, 4)
    strich(c, f"M -20 790 C {w * 0.3} 760 {w * 0.7} 760 {w + 20} 790", NAVY, 5)
    boden(c, w, "#A9D4B0", y=BODEN + 60, wellig=30)
    for x, farbe, schatten_f in ((150, "#F7D7E4", "#E9BACB"), (310, "#D8ECF8", "#B9D6EA")):
        schatten(c, x, 90, "#8FC09A", y=BODEN + 70)
        with gefieder(farbe, schatten_f):
            gans(c, x, BODEN + 70, 270, "winken", "froh", blick=(0.6, 0.2))
    hoehe, gx = 470, 680
    s = hoehe / 1000
    schatten(c, gx + 30, 190, "#8FC09A")
    with gehalten("banner", _banner):
        gans(c, gx, hoehe=hoehe, ausdruck="froh", extras=("banner",), blick=(0.3, 0.6))
    mx, my = gx + (252 + 230) * s, BODEN + (318 + 820) * s
    c.saveState()
    c.translate(mx, my - 50)
    gf.form(c, gf._herz_d(0, 0, 22), gf.FARBE["herz"], NAVY, 4)
    c.restoreState()

    def nach(im):
        schild_text(im, (mx, h - my - 22), ["Alle", "zusammen"], 38, winkel=3)
    return nach


def s_arg_hunger(c, w, h):
    """Arg Hunger: zeigt auf den leeren Teller, Schnabel offen."""
    rechteck(c, -10, -10, w + 20, 250, "#E2B871")
    rechteck(c, 760, 236, 380, 40, "#B9784A", r=12, linie=NAVY)
    for x in (800, 1090):
        rechteck(c, x, 0, 30, 240, "#9A5B32", linie=NAVY)
    ellipse(c, 950, 290, 140, 30, "#FFFFFF", NAVY)
    ellipse(c, 950, 294, 98, 18, "#E6EEF5")
    stab(c, "M 790 300 L 790 360", "#C9D3DE", 10)
    stab(c, "M 1110 300 L 1110 360", "#C9D3DE", 10)
    schatten(c, 400, 200, "#C99D58", y=BODEN)
    gans(c, 380, hoehe=540, pose="zeigen", ausdruck="staunend", blick=(0.9, -0.4))
    bx, by = 860, 640
    rechteck(c, bx - 170, by - 70, 340, 140, "#FFFFFF", r=60, linie=NAVY)
    polygon(c, [(bx - 70, by - 64), (bx - 120, by - 140), (bx - 10, by - 64)], "#FFFFFF")
    strich(c, f"M {bx - 70} {by - 70} L {bx - 120} {by - 140} L {bx - 10} {by - 70}", NAVY, LW)

    def nach(im):
        schild_text(im, (bx, h - by), ["Mampf?"], 64)
    return nach


def s_aufgeregt(c, w, h):
    """Aufgeregt: Ringe wie ein Sonnenausbruch, Schweißtropfen, Ausrufezeichen."""
    for i, r in enumerate(range(1000, 0, -110)):
        ellipse(c, w / 2, 470, r, r, "#FFD166" if i % 2 else "#FFE29A")
    boden(c, w, "#F2A65A", wellig=30)
    schatten(c, 590, 210, "#D98C46")
    gans(c, 560, hoehe=540, pose="winken", ausdruck="staunend", blick=(-0.2, 0.5))
    for x, y, s in ((420, 720, 1.0), (380, 640, 0.75), (820, 700, 0.85)):
        tropfen(c, x, y, s)
    for x, y in ((110, 600), (1030, 640), (1090, 420)):
        rechteck(c, x, y, 34, 130, gf.FARBE["rot"], r=17, linie=NAVY, b=6)
        ellipse(c, x + 17, y - 40, 20, 20, gf.FARBE["rot"], NAVY, 6)


def s_aufmuepfig(c, w, h):
    """Aufmüpfig: frech durch das offene Gartentor."""
    for x, y, s in ((250, 720, 0.9), (1000, 760, 0.7)):
        wolke(c, x, y, s)
    boden(c, w, "#86C487", y=BODEN + 70, wellig=30)
    for x in range(780, 1220, 70):
        rechteck(c, x, BODEN + 40, 40, 300, "#E9D7B8", linie=NAVY, b=6)
        polygon(c, [(x, BODEN + 340), (x + 20, BODEN + 372), (x + 40, BODEN + 340)], "#E9D7B8", NAVY, 6)
    for y in (BODEN + 120, BODEN + 260):
        rechteck(c, 770, y, 460, 26, "#D6BE96", linie=NAVY, b=6)
    rechteck(c, 720, BODEN + 40, 40, 340, "#D6BE96", linie=NAVY, b=6)
    schatten(c, 420, 200, "#6DAA6E")
    gans(c, 400, hoehe=540, pose="laufen", ausdruck="frech", blick=(0.7, 0.3))


BILDER = [
    ("gans-abendlich.jpg", "abendlich", (44, 36, 92), (246, 140, 96), s_abendlich, False),
    ("gans-adelig.jpg", "adelig", (150, 96, 172), (232, 208, 238), s_adelig, True),
    ("gans-aggressive.jpg", "aggressiv", (222, 86, 70), (232, 98, 78), s_aggressiv, False),
    ("gans-alt.jpg", "alt", (240, 230, 206), (222, 204, 170), s_alt, False),
    ("gans-anders.jpg", "anders", (150, 206, 246), (222, 240, 252), s_anders, False),
    ("gans-anstaendig.jpg", "anständig", (196, 218, 236), (236, 244, 250), s_anstaendig, False),
    ("gans-antifaschistisch.jpg", "antifaschistisch", (206, 232, 214), (246, 250, 244), s_antifaschistisch, False),
    ("gans-arg-hunger.jpg", "arg Hunger", (255, 226, 160), (252, 244, 222), s_arg_hunger, False),
    ("gans-aufgeregt.jpg", "aufgeregt", (255, 236, 170), (255, 214, 120), s_aufgeregt, False),
    ("gans-aufmuepfig.jpg", "aufmüpfig", (146, 202, 248), (222, 240, 255), s_aufmuepfig, False),
]

if __name__ == "__main__":
    for name, wort, oben, unten, szene, hoch in BILDER:
        bild(name, wort, oben, unten, szene, hoch)
