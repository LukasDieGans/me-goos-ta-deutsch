#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ME GOOS-TA DEUTSCH – Gänse-Figur                                    Version 3.1 (02.12.2026)
=============================================================================================
Die Cartoon-Gans des Programms als Vektor-Figur: eine Quelle für Programmsymbol (werkstatt/zeichne_symbol.py),
Rückseite (gans_lernkarten.zeichne_gans), Beispielbilder und Grammatikkarten. Gezeichnet wird nur mit
ReportLab-Zeichenbefehlen (saveState/restoreState, translate/scale/rotate, Farben, Linien, Pfade, clipPath) – damit
gilt dieselbe Zeichnung für ReportLab (PDF), leinwand.Leinwand (Pillow) und den SVG-Schreiber `SVG` hier.
Nur Standardbibliothek.

Gestaltung (SPEC §2): Tropfenkörper, S-Hals, großer runder Kopf, kurzer kräftiger Schnabel (oben #F6A94B, unten
#E0862E), Füße mit Schwimmhäuten; Kontur Nachtblau #1B2D4F (≈ 2,2 % der Figurhöhe, runde Enden und Ecken); Flächen
deckend ohne Verlauf (Körper weiß, eine Schattenfläche #DCE7F2, Wange #F9CDBE); große Augen mit Glanzpunkt, die
Augenbrauen tragen den Ausdruck. Lustig über Proportionen, Mimik und Posen – nie über Verzerrung.

Figur-Einheiten: Höhe 1000 (stehende Gans vom Boden bis zum Scheitel ≈ 920), Ursprung = Bodenmitte, y nach oben,
die Gans schaut nach rechts (gespiegelt = nach links). Bei „schwimmen“ ist y = 0 die Wasserlinie.

    zeichne(c, x, y, hoehe, pose="stehen", ausdruck="froh", extras=(), blick=(0, 0), gespiegelt=False, wasser=True)
    zeichne_kopf(c, x, y, hoehe, ausdruck="froh", extras=("sombrero",), kontur=1.0)   # Kopfmotiv für kleine Symbole
    figur_svg(...)  → SVG-Text (viewBox passend zur Figur) · SVG(w, h) → Zeichenfläche, .text() · KATALOG (Namen de/en/es)
"""

from __future__ import annotations

import math
import re

# ---------- Farben (alle deckend) ----------
FARBE = dict(
    kontur="#1B2D4F", koerper="#FFFFFF", schatten="#DCE7F2", wange="#F9CDBE", wange_stark="#F6A7A2",
    schnabel="#F6A94B", schnabel_unten="#E0862E", fuss="#F6A94B", fuss_hinten="#E0862E", zunge="#E5737A",
    rot="#D7263D", gelb="#F7D046", gruen="#1E9E5A", pink="#E4007C", tuerkis="#1FA2B8", orange="#F6A94B",
    gold="#F2C462", gold_dunkel="#D9A23A", stroh="#F2C462", stroh_dunkel="#E0A93C", herz="#E5484D",
    wasser="#A6CCE8", welle="#D6EBF9", traene="#8CC4EE", braun="#9A5B32", braun_hell="#C98A55", blau="#2F6FDE",
    papier="#FFFDF6", grau="#7C8CA8",
)
KONTUR = 22                     # Strichstärke der Kontur in Figur-Einheiten (2,2 % von 1000)

POSEN = ("stehen", "schwimmen", "sitzen", "laufen", "zeigen", "denken", "winken", "schlafen")
EXTRAS = ("sombrero", "sarape", "brille", "fliege", "krone", "schal", "buch", "tasse", "regenschirm", "doktorhut",
          "kopfhoerer", "koffer", "schild")
GEHALTEN = ("buch", "tasse", "regenschirm", "schild")      # hält die Gans mit dem Flügel

KATALOG = {
    "posen": {
        "stehen": ("steht", "standing", "de pie"), "schwimmen": ("schwimmt", "swimming", "nadando"),
        "sitzen": ("sitzt", "sitting", "sentada"), "laufen": ("läuft", "walking", "caminando"),
        "zeigen": ("zeigt", "pointing", "señalando"), "denken": ("denkt nach", "thinking", "pensando"),
        "winken": ("winkt", "waving", "saludando"), "schlafen": ("schläft", "sleeping", "durmiendo"),
    },
    "ausdruecke": {
        "froh": ("fröhlich", "happy", "contenta"), "neutral": ("ruhig", "calm", "tranquila"),
        "staunend": ("staunend", "amazed", "asombrada"), "nachdenklich": ("nachdenklich", "pensive", "pensativa"),
        "frech": ("frech", "cheeky", "pícara"), "muede": ("müde", "sleepy", "cansada"),
        "wuetend": ("grimmig", "grumpy", "enojada"), "traurig": ("traurig", "sad", "triste"),
        "verliebt": ("verliebt", "in love", "enamorada"),
    },
    "extras": {
        "sombrero": ("Sombrero", "sombrero", "sombrero"), "sarape": ("Sarape", "sarape", "sarape"),
        "brille": ("Brille", "glasses", "lentes"), "fliege": ("Fliege", "bow tie", "moño"),
        "krone": ("Krone", "crown", "corona"), "schal": ("Schal", "scarf", "bufanda"),
        "buch": ("Buch", "book", "libro"), "tasse": ("Tasse", "mug", "taza"),
        "regenschirm": ("Regenschirm", "umbrella", "paraguas"), "doktorhut": ("Doktorhut", "graduation cap", "birrete"),
        "kopfhoerer": ("Kopfhörer", "headphones", "audífonos"), "koffer": ("Koffer", "suitcase", "maleta"),
        "schild": ("Schild", "sign", "letrero"),
    },
}

# Ausdruck: Auge, Augenbraue (Bézier im Kopf-System), Schnabel, Wange, Blick (Standard), Zusätze
AUSDRUECKE = {
    "froh":         dict(auge="auf", braue=(12, 110, 40, 136, 76, 138, 100, 118), schnabel="laecheln", wange=1),
    "neutral":      dict(auge="auf", braue=(12, 114, 40, 120, 76, 120, 100, 114), schnabel="zu", wange=0),
    "staunend":     dict(auge="gross", braue=(8, 136, 38, 168, 80, 170, 104, 142), schnabel="offen", wange=0),
    "nachdenklich": dict(auge="auf", braue=(12, 108, 40, 116, 76, 128, 100, 138), schnabel="schief", wange=0,
                         blick=(-0.35, 0.8)),
    "frech":        dict(auge="zwinker", braue=(12, 112, 40, 144, 76, 146, 100, 126), schnabel="grinsen", wange=1),
    "muede":        dict(auge="halb", braue=(12, 102, 40, 108, 76, 106, 100, 96), schnabel="zu", wange=0,
                         blick=(0.2, -0.7)),
    "wuetend":      dict(auge="klein", braue=(6, 136, 38, 128, 70, 110, 102, 88), schnabel="grimmig", wange=0),
    "traurig":      dict(auge="auf", braue=(8, 98, 38, 108, 70, 122, 100, 138), schnabel="grimmig", wange=0,
                         blick=(0.1, -0.75), traene=True),
    "verliebt":     dict(auge="herz", braue=(12, 112, 40, 138, 76, 140, 100, 120), schnabel="laecheln", wange=2,
                         herz=True),
}

# Pose: Körper senken (dy), kippen (Grad, um die Körpermitte), Kopf (Mitte, Neigung), Beine, Flügel, Wasser
_KOPF = (185, 800)
POSE = {
    "stehen":    dict(dy=0, kipp=0, kopf=_KOPF, neig=0, beine="stehen", fluegel="angelegt"),
    "laufen":    dict(dy=0, kipp=-7, kopf=(200, 795), neig=-4, beine="laufen", fluegel="angelegt"),
    "zeigen":    dict(dy=0, kipp=0, kopf=_KOPF, neig=-3, beine="stehen", fluegel="zeigen"),
    "denken":    dict(dy=0, kipp=0, kopf=(175, 805), neig=8, beine="stehen", fluegel="kinn"),
    "winken":    dict(dy=0, kipp=0, kopf=_KOPF, neig=-5, beine="stehen", fluegel="winken"),
    "sitzen":    dict(dy=-160, kipp=0, kopf=_KOPF, neig=0, beine="sitzen", fluegel="angelegt"),
    "schwimmen": dict(dy=-230, kipp=0, kopf=_KOPF, neig=0, beine="", fluegel="angelegt"),
    "schlafen":  dict(dy=-160, kipp=0, kopf=(245, 600), neig=-14, beine="sitzen", fluegel="angelegt"),
}

KOERPER = ("M -372 584 C -350 430 -282 212 -70 200 C 90 190 260 240 275 352 C 290 446 232 514 130 532 "
           "C 20 554 -160 500 -262 520 C -312 530 -346 556 -372 584 Z")
FLUEGEL = {
    "angelegt": "M 140 452 C 130 340 -30 290 -180 320 C -260 338 -322 396 -362 462 C -250 472 -60 505 140 452 Z",
    "halten":   ("M 70 482 C 160 478 236 420 266 342 C 274 318 256 300 234 306 C 200 318 150 334 90 324 "
                 "C -40 300 -210 318 -362 462 C -250 476 -80 506 70 482 Z"),
    "zeigen":   ("M 40 484 C 140 540 300 578 446 566 C 466 562 464 540 442 536 C 456 526 450 504 424 506 "
                 "C 430 490 414 478 392 484 C 300 472 170 424 90 382 C 10 340 -10 440 40 484 Z"),
    "winken":   ("M -10 470 C -90 560 -150 700 -142 842 C -128 864 -100 856 -100 832 C -80 846 -56 830 -66 804 "
                 "C -46 806 -34 784 -52 764 C -26 650 60 560 120 470 C 80 420 20 420 -10 470 Z"),
    "kinn":     ("M -20 490 C 120 560 250 580 290 668 C 302 702 292 732 264 736 C 240 736 232 714 242 694 "
                 "C 190 620 130 510 60 380 C 10 380 -40 430 -20 490 Z"),
}
FEDERN = {          # feine Linien der Schwungfedern (im Flügel)
    "angelegt": ("M -300 432 C -250 408 -200 400 -150 404", "M -232 452 C -180 436 -120 434 -70 442"),
    "halten": ("M -300 432 C -250 408 -200 400 -150 404", "M -232 452 C -180 436 -120 434 -70 442"),
    "zeigen": ("M 300 540 C 340 548 380 550 420 548",),
    "winken": ("M -120 760 C -110 720 -90 680 -66 650",),
    "kinn": ("M 150 560 C 200 590 240 630 262 676",),
}
HAND = {"halten": (252, 318), "zeigen": (440, 552), "winken": (-110, 840), "kinn": (276, 716), "angelegt": (252, 318)}


# =============================================================================================
# Pfade aus SVG-ähnlichen Zeichenketten (nur absolute M, L, C, Z)
# =============================================================================================
_TOKEN = re.compile(r"[MLCZ]|-?\d+(?:\.\d+)?")
_CACHE: dict = {}


def _befehle(d):
    if d not in _CACHE:
        aus, akt, zahlen = [], None, []
        for t in _TOKEN.findall(d) + ["M"]:
            if t in "MLCZ":
                if akt:
                    n = {"M": 2, "L": 2, "C": 6, "Z": 0}[akt]
                    if n == 0:
                        aus.append(("Z",))
                    for i in range(0, len(zahlen), n or 1):
                        if n:
                            aus.append((akt if i == 0 or akt != "M" else "L", *zahlen[i:i + n]))
                akt, zahlen = t, []
            else:
                zahlen.append(float(t))
        _CACHE[d] = aus
    return _CACHE[d]


def _pfad(c, d):
    p = c.beginPath()
    for b in _befehle(d):
        if b[0] == "M":
            p.moveTo(*b[1:])
        elif b[0] == "L":
            p.lineTo(*b[1:])
        elif b[0] == "C":
            p.curveTo(*b[1:])
        else:
            p.close()
    return p


def _ellipse_pfad(c, cx, cy, rx, ry):
    p = c.beginPath()
    p.ellipse(cx - rx, cy - ry, 2 * rx, 2 * ry)
    return p


def _zeichne(c, p, fuell=None, linie=None, breite=0.0):
    if fuell:
        c.setFillColor(fuell)
    if linie:
        c.setStrokeColor(linie)
        c.setLineWidth(breite)
    c.drawPath(p, stroke=1 if linie else 0, fill=1 if fuell else 0)


def form(c, d, fuell=None, linie=None, breite=0.0):
    _zeichne(c, _pfad(c, d), fuell, linie, breite)


def oval(c, cx, cy, rx, ry, fuell=None, linie=None, breite=0.0):
    _zeichne(c, _ellipse_pfad(c, cx, cy, rx, ry), fuell, linie, breite)


def strich(c, d, farbe=FARBE["kontur"], breite=KONTUR * 0.6):
    c.setStrokeColor(farbe)
    c.setLineWidth(breite)
    c.drawPath(_pfad(c, d), stroke=1, fill=0)


def _herz_d(cx, cy, s):
    """Herz der Größe s (Breite ≈ 2 s), Spitze unten."""
    def p(x, y):
        return f"{cx + x * s:.2f} {cy + y * s:.2f}"
    return (f"M {p(0, -0.9)} C {p(-0.35, -0.55)} {p(-1, -0.2)} {p(-1, 0.3)} C {p(-1, 0.75)} {p(-0.45, 0.95)} {p(0, 0.55)} "
            f"C {p(0.45, 0.95)} {p(1, 0.75)} {p(1, 0.3)} C {p(1, -0.2)} {p(0.35, -0.55)} {p(0, -0.9)} Z")


class _Stift:
    """Zwei Durchgänge für eine geschlossene Silhouette ohne Nähte: erst alle Teile in Konturfarbe mit doppelter
    Strichstärke (außen bleibt genau eine Kontur sichtbar), dann alle Flächen ohne Strich darüber."""

    def __init__(self, c, modus, k=1.0):
        self.c, self.modus, self.k = c, modus, k

    def teil(self, d, farbe):
        if self.modus == "kontur":
            form(self.c, d, FARBE["kontur"], FARBE["kontur"], 2 * KONTUR * self.k)
        else:
            form(self.c, d, farbe)

    def oval(self, cx, cy, rx, ry, farbe):
        if self.modus == "kontur":
            oval(self.c, cx, cy, rx, ry, FARBE["kontur"], FARBE["kontur"], 2 * KONTUR * self.k)
        else:
            oval(self.c, cx, cy, rx, ry, farbe)


# =============================================================================================
# Kopf (im Kopf-System: Mitte 0/0, Schnabel nach rechts)
# =============================================================================================
_SCHNABEL_OBEN = "M 104 26 C 170 42 240 16 270 -22 C 240 -36 170 -42 108 -28 Z"
_SCHNABEL_UNTEN = "M 112 -26 C 166 -46 226 -48 256 -36 C 230 -70 168 -84 118 -64 Z"
_SCHOPF = "M -52 126 C -82 180 -40 214 -4 196 C -30 186 -36 162 -12 134 Z"


HUETE = ("sombrero", "krone", "doktorhut")


def _kopf_silhouette(st, a, schopf=True):
    """Kopf, Schopf und Schnabel – in beiden Durchgängen gleich (Schnabel offen: Unterschnabel gedreht)."""
    c = st.c
    if schopf:
        st.teil(_SCHOPF, FARBE["koerper"])
    st.oval(0, 0, 150, 140, FARBE["koerper"])
    c.saveState()
    offen = {"offen": -20, "grinsen": -7}.get(a["schnabel"], 0)
    if offen:
        c.translate(112, -32)
        c.rotate(offen)
        c.translate(-112, 32)
    st.teil(_SCHNABEL_UNTEN, FARBE["schnabel_unten"])
    c.restoreState()
    st.teil(_SCHNABEL_OBEN, FARBE["schnabel"])


def _kopf_innen(c, a, blick, k=1.0, schopf=True):
    """Gesicht: Mund, Wange, Auge, Braue, Nasenloch und Zusätze des Ausdrucks."""
    n = FARBE["kontur"]
    if a["schnabel"] in ("offen", "grinsen"):                  # Mundinneres zwischen den Schnabelhälften
        w = math.radians({"offen": -20, "grinsen": -7}[a["schnabel"]])
        sx, sy = 256 - 112, -36 + 32
        tx, ty = 112 + sx * math.cos(w) - sy * math.sin(w), -32 + sx * math.sin(w) + sy * math.cos(w)
        form(c, f"M 110 -28 C 170 -40 230 -36 262 -26 L {tx:.2f} {ty:.2f} C 200 -60 150 -50 112 -34 Z", n)
        if a["schnabel"] == "offen":
            oval(c, 176, -52, 34, 12, FARBE["zunge"])
        _kopf_silhouette(_Stift(c, "fuell", k), a, schopf)      # Schnabel über dem Mund neu decken
    strich(c, "M 112 -28 C 170 -40 232 -34 266 -23", n, KONTUR * 0.55 * k)   # Schnabelspalt
    strich(c, "M 176 6 C 182 9 188 9 194 6", n, KONTUR * 0.5 * k)            # Nasenloch
    winkel = {"laecheln": "M 114 -30 C 98 -28 86 -18 80 -4", "grinsen": "M 114 -32 C 94 -30 78 -14 74 4",
              "schief": "M 114 -30 C 102 -34 92 -38 82 -36", "grimmig": "M 114 -30 C 102 -36 92 -46 88 -60"}
    if a["schnabel"] in winkel:
        strich(c, winkel[a["schnabel"]], n, KONTUR * 0.55 * k)
    if a.get("wange"):
        oval(c, 62, -48, 30, 18, FARBE["wange_stark" if a["wange"] == 2 else "wange"])
    ex, ey = 50, 34
    bx, by = blick
    auge = a["auge"]
    if auge in ("auf", "gross", "klein", "herz", "halb"):
        rx, ry, rp = {"gross": (56, 68, 21), "klein": (46, 52, 23)}.get(auge, (50, 60, 29))
        oval(c, ex, ey, rx, ry, FARBE["koerper"], n, KONTUR * 0.6 * k)
        px, py = ex + 6 + bx * (rx - rp - 8), ey + by * (ry - rp - 8)
        if auge == "herz":
            form(c, _herz_d(px, py + 4, 26), FARBE["herz"])
            oval(c, px - 9, py + 14, 6, 6, FARBE["koerper"])
        else:
            oval(c, px, py, rp, rp, n)
            oval(c, px - rp * 0.32, py + rp * 0.38, rp * 0.36, rp * 0.36, FARBE["koerper"])
            oval(c, px + rp * 0.38, py - rp * 0.36, rp * 0.15, rp * 0.15, FARBE["koerper"])
        if auge == "halb":                                     # Lid halb zu
            form(c, f"M {ex - rx - 2} {ey + 4} C {ex - rx} {ey + ry * 1.3} {ex + rx} {ey + ry * 1.3} {ex + rx + 2} {ey + 4} "
                    f"C {ex + rx * 0.5} {ey - 2} {ex - rx * 0.5} {ey - 2} {ex - rx - 2} {ey + 4} Z", FARBE["koerper"])
            strich(c, f"M {ex - rx} {ey + 2} C {ex - rx * 0.5} {ey - 4} {ex + rx * 0.5} {ey - 4} {ex + rx} {ey + 2}", n,
                   KONTUR * 0.65 * k)
    elif auge == "zwinker":                                    # fröhlich zugekniffen ∩
        strich(c, f"M {ex - 38} {ey - 6} C {ex - 22} {ey + 34} {ex + 22} {ey + 34} {ex + 38} {ey - 6}", n, KONTUR * 0.75 * k)
    else:                                                      # schläft ∪
        strich(c, f"M {ex - 38} {ey + 10} C {ex - 22} {ey - 18} {ex + 22} {ey - 18} {ex + 38} {ey + 10}", n, KONTUR * 0.75 * k)
    b = a["braue"]
    c.setLineCap(1)
    strich(c, "M {} {} C {} {} {} {} {} {}".format(*b), n, KONTUR * 0.85 * k)
    if a.get("traene"):
        form(c, f"M {ex + 4} {ey - 60} C {ex - 12} {ey - 82} {ex - 16} {ey - 100} {ex + 4} {ey - 104} "
                f"C {ex + 24} {ey - 100} {ex + 20} {ey - 82} {ex + 4} {ey - 60} Z", FARBE["traene"], n, KONTUR * 0.4 * k)


def _kopf_extras(c, extras, k=1.0):
    """Was auf bzw. am Kopf sitzt (Kopf-System). Reihenfolge: Kopfhörer, Brille, Hüte."""
    n, kb = FARBE["kontur"], KONTUR * 0.6 * k
    if "kopfhoerer" in extras:
        c.setLineCap(1)
        strich(c, "M -40 70 C -70 210 80 236 118 112", n, 46 * k)
        strich(c, "M -40 70 C -70 210 80 236 118 112", FARBE["grau"], 26 * k)
        oval(c, -36, 22, 46, 62, FARBE["herz"], n, kb)
        oval(c, -36, 22, 24, 40, FARBE["kontur"])
    if "brille" in extras:
        c.setLineCap(1)
        strich(c, "M -16 52 L -120 64", n, KONTUR * 0.55 * k)
        oval(c, 50, 34, 70, 70, None, n, KONTUR * 0.55 * k)
        strich(c, "M 118 50 L 140 44", n, KONTUR * 0.55 * k)
    if "doktorhut" in extras:
        c.saveState()
        c.translate(0, 120)
        c.rotate(-6)
        form(c, "M -88 0 C -88 40 -60 56 0 56 C 60 56 88 40 88 0 C 60 -14 -60 -14 -88 0 Z", n, n, kb)
        form(c, "M -170 62 L 0 18 L 170 62 L 0 106 Z", "#2B4170", n, kb)
        oval(c, 0, 62, 12, 8, FARBE["gelb"], n, KONTUR * 0.4 * k)
        strich(c, "M 0 62 C 60 72 120 70 150 52 L 152 -10", FARBE["gelb"], 10 * k)
        form(c, "M 140 -10 L 164 -10 L 168 -46 L 136 -46 Z", FARBE["gelb"], n, KONTUR * 0.35 * k)
        c.restoreState()
    if "krone" in extras:
        c.saveState()
        c.translate(-10, 128)
        c.rotate(8)
        form(c, "M -84 0 L -96 104 L -50 56 L 0 120 L 50 56 L 96 104 L 84 0 C 40 -10 -40 -10 -84 0 Z",
             FARBE["gold"], n, kb)
        for x, y in ((-96, 104), (0, 120), (96, 104)):
            oval(c, x, y, 12, 12, FARBE["gold_dunkel"], n, KONTUR * 0.35 * k)
        oval(c, 0, 32, 16, 16, FARBE["herz"], n, KONTUR * 0.35 * k)
        oval(c, -52, 26, 11, 11, FARBE["tuerkis"], n, KONTUR * 0.35 * k)
        oval(c, 52, 26, 11, 11, FARBE["tuerkis"], n, KONTUR * 0.35 * k)
        c.restoreState()
    if "sombrero" in extras:
        sombrero(c, k)


def sombrero(c, k=1.0):
    """Sombrero auf dem Kopf (Kopf-System), leicht schräg."""
    n, kb = FARBE["kontur"], KONTUR * 0.6 * k
    c.saveState()
    c.translate(-6, 124)
    c.rotate(-8)
    oval(c, 0, 8, 242, 54, FARBE["stroh_dunkel"], n, kb)                 # Krempe
    oval(c, 0, 16, 226, 42, FARBE["stroh"])
    oval(c, 0, 16, 196, 32, None, FARBE["gruen"], 7 * k)
    oval(c, 0, 16, 172, 26, None, FARBE["rot"], 6 * k)
    krone = "M -84 18 C -86 110 -48 170 0 170 C 48 170 86 110 84 18 C 40 6 -40 6 -84 18 Z"
    form(c, krone, FARBE["stroh"], n, kb)
    c.saveState()
    c.clipPath(_pfad(c, krone), stroke=0, fill=0)
    c.setFillColor(FARBE["rot"])
    c.rect(-100, 34, 200, 34, stroke=0, fill=1)
    strich(c, "M -100 51 L -84 39 L -68 51 L -52 39 L -36 51 L -20 39 L -4 51 L 12 39 L 28 51 L 44 39 L 60 51 "
              "L 76 39 L 92 51", FARBE["gelb"], 6 * k)
    c.restoreState()
    form(c, krone, None, n, kb)
    for x, f in ((-200, "rot"), (-160, "gruen"), (160, "gruen"), (200, "rot")):          # Bommel an der Krempe
        oval(c, x, -18, 13, 13, FARBE[f], n, KONTUR * 0.35 * k)
    c.restoreState()


# =============================================================================================
# Beine, Füße, Körper-Zubehör
# =============================================================================================
def _fuss_d(fx, fy=0.0):
    return (f"M {fx - 26} {fy + 18} C {fx - 26} {fy + 46} {fx + 4} {fy + 58} {fx + 26} {fy + 52} L {fx + 106} {fy + 24} "
            f"C {fx + 120} {fy + 18} {fx + 118} {fy} {fx + 100} {fy} L {fx - 12} {fy} C {fx - 22} {fy} {fx - 26} {fy + 8} "
            f"{fx - 26} {fy + 18} Z")


def _fuss(c, fx, fy, farbe, winkel=0.0):
    c.saveState()
    c.translate(fx, fy)
    c.rotate(winkel)
    for modus in ("kontur", "fuell"):
        _Stift(c, modus).teil(_fuss_d(0), farbe)
    c.setLineCap(1)
    strich(c, "M 26 42 L 58 6", FARBE["schnabel_unten"] if farbe != FARBE["fuss_hinten"] else "#C46F1E", 7)
    strich(c, "M 26 42 L 92 8", FARBE["schnabel_unten"] if farbe != FARBE["fuss_hinten"] else "#C46F1E", 7)
    c.restoreState()


def _bein(c, x1, y1, x2, y2, farbe):
    c.setLineCap(1)
    c.setStrokeColor(FARBE["kontur"])
    c.setLineWidth(34 + 2 * KONTUR)
    c.line(x1, y1, x2, y2)
    c.setStrokeColor(farbe)
    c.setLineWidth(34)
    c.line(x1, y1, x2, y2)


def _beine(c, art):
    if art == "stehen":
        _bein(c, -50, 240, -46, 40, FARBE["fuss_hinten"])
        _fuss(c, -40, 0, FARBE["fuss_hinten"])
        _bein(c, 80, 240, 88, 40, FARBE["fuss"])
        _fuss(c, 94, 0, FARBE["fuss"])
    elif art == "laufen":
        _bein(c, -30, 240, -130, 74, FARBE["fuss_hinten"])
        _fuss(c, -140, 44, FARBE["fuss_hinten"], -24)
        _bein(c, 70, 240, 150, 40, FARBE["fuss"])
        _fuss(c, 156, 0, FARBE["fuss"])
    elif art == "sitzen":
        _fuss(c, 70, 0, FARBE["fuss_hinten"])
        _fuss(c, 150, 0, FARBE["fuss"])


def _hals_d(kx, ky):
    a, b = ky - 30 - 490, ky - 85 - 430
    return (f"M 40 490 C 40 {490 + 0.42 * a:.1f} {kx - 50} {ky - 30 - 0.4 * a:.1f} {kx - 70} {ky - 30} "
            f"L {kx + 45} {ky - 85} C {kx + 10} {ky - 85 - 0.4 * b:.1f} 250 {430 + 0.45 * b:.1f} 262 430 Z")


def _sarape(c):
    n = FARBE["kontur"]
    decke = "M -350 470 C -210 566 20 566 120 500 C 136 440 150 380 154 330 C 30 300 -200 300 -314 336 C -330 380 -340 430 -350 470 Z"
    c.saveState()
    c.clipPath(_pfad(c, decke), stroke=0, fill=0)
    streifen = (("rot", 34), ("gelb", 16), ("gruen", 40), ("koerper", 12), ("pink", 40), ("orange", 16), ("tuerkis", 44),
                ("kontur", 12), ("gelb", 40), ("rot", 16), ("gruen", 40), ("koerper", 12), ("pink", 40), ("orange", 16),
                ("rot", 90))
    x = -370
    for f, b in streifen:
        c.setFillColor(FARBE[f])
        c.rect(x, 260, b + 0.5, 340, stroke=0, fill=1)
        x += b
    c.restoreState()
    form(c, decke, None, n, KONTUR * 0.7)
    c.setLineCap(1)
    for i in range(10):                                         # Fransen
        t = (i + 0.5) / 10
        xs = -314 + t * (154 + 314)
        ys = 336 - math.sin(t * math.pi) * 34 + (8 if i in (0, 9) else 0)
        strich(c, f"M {xs:.1f} {ys - 4:.1f} L {xs - 6 + t * 12:.1f} {ys - 34:.1f}", FARBE["rot"], 9)


def _schal(c, kx, ky):
    n = FARBE["kontur"]
    y = 520 + (ky - 520) * 0.34
    form(c, f"M 70 {y - 20:.0f} C 40 {y - 120:.0f} 10 {y - 200:.0f} -20 {y - 250:.0f} L 50 {y - 266:.0f} "
            f"C 80 {y - 210:.0f} 110 {y - 120:.0f} 130 {y - 30:.0f} Z", FARBE["rot"], n, KONTUR * 0.6)
    for d in (100, 170):
        strich(c, f"M {48 - d * 0.28:.0f} {y - d:.0f} L {108 - d * 0.18:.0f} {y - d - 12:.0f}", FARBE["koerper"], 14)
    form(c, f"M 18 {y + 34:.0f} C 90 {y + 64:.0f} 210 {y + 54:.0f} 282 {y + 10:.0f} L 274 {y - 48:.0f} "
            f"C 200 {y - 6:.0f} 90 {y + 4:.0f} 10 {y - 26:.0f} Z", FARBE["rot"], n, KONTUR * 0.6)
    for x in (80, 150, 220):
        strich(c, f"M {x} {y + 40:.0f} L {x + 4} {y - 14:.0f}", FARBE["koerper"], 14)


def _fliege(c, kx, ky):
    n = FARBE["kontur"]
    cx, cy = 248, 486
    form(c, f"M {cx} {cy} L {cx - 74} {cy + 44} C {cx - 86} {cy + 10} {cx - 86} {cy - 10} {cx - 74} {cy - 44} Z "
            f"M {cx} {cy} L {cx + 74} {cy + 44} C {cx + 86} {cy + 10} {cx + 86} {cy - 10} {cx + 74} {cy - 44} Z",
         FARBE["rot"], n, KONTUR * 0.6)
    for dx, dy in ((-46, 14), (-52, -18), (46, 16), (54, -16)):
        oval(c, cx + dx, cy + dy, 8, 8, FARBE["koerper"])
    oval(c, cx, cy, 22, 26, FARBE["rot"], n, KONTUR * 0.6)


def _gehalten(c, extra, hx, hy, hinten=False):
    """Gegenstand in der Flügelspitze (hx, hy); Regenschirm und Schild stehen hinter der Gans (hinten=True), vorn nur
    der Griff."""
    n, kb = FARBE["kontur"], KONTUR * 0.6
    c.setLineCap(1)
    c.setLineJoin(1)
    if extra == "buch" and not hinten:
        c.saveState()
        c.translate(hx + 6, hy + 8)
        c.rotate(-10)
        form(c, "M -78 -100 L 78 -100 L 78 100 L -78 100 Z", FARBE["papier"], n, kb)
        form(c, "M -92 -112 L 66 -112 L 66 92 L -92 92 Z", FARBE["blau"], n, kb)
        strich(c, "M -70 -112 L -70 92", n, KONTUR * 0.45)
        form(c, "M -40 30 L 40 30 L 40 62 L -40 62 Z", FARBE["papier"])
        c.restoreState()
    elif extra == "tasse" and not hinten:
        c.saveState()
        c.translate(hx + 20, hy + 10)
        strich(c, "M 66 40 C 120 40 120 -40 66 -40", n, 30 + 2 * KONTUR * 0.6)
        strich(c, "M 66 40 C 120 40 120 -40 66 -40", FARBE["rot"], 30)
        form(c, "M -66 80 L 70 80 L 62 -64 C 60 -84 -58 -84 -60 -64 Z", FARBE["rot"], n, kb)
        strich(c, "M -40 30 L 40 30", FARBE["koerper"], 14)
        for x in (-30, 20):
            strich(c, f"M {x} 110 C {x - 20} 140 {x + 20} 160 {x} 196", FARBE["grau"], 12)
        c.restoreState()
    elif extra == "schild" and hinten:
        strich(c, f"M {hx + 8} {hy - 40} L {hx + 70} {hy + 700}", n, 26 + 2 * KONTUR * 0.6)
        strich(c, f"M {hx + 8} {hy - 40} L {hx + 70} {hy + 700}", FARBE["braun"], 26)
        c.saveState()
        c.translate(hx + 70, hy + 720)
        c.rotate(4)
        c.setFillColor(FARBE["papier"])
        c.setStrokeColor(n)
        c.setLineWidth(KONTUR * 0.7)
        c.roundRect(-150, -96, 300, 192, 26, stroke=1, fill=1)
        c.restoreState()
    elif extra == "regenschirm" and not hinten:
        strich(c, f"M {hx} {hy + 40} L {hx} {hy} C {hx} {hy - 50} {hx + 50} {hy - 50} {hx + 50} {hy}", n,
               22 + 2 * KONTUR * 0.6)
        strich(c, f"M {hx} {hy + 40} L {hx} {hy} C {hx} {hy - 50} {hx + 50} {hy - 50} {hx + 50} {hy}", FARBE["braun"], 22)
    elif extra == "regenschirm":
        strich(c, f"M {hx} {hy} L {hx - 90} {hy + 720}", n, 18 + 2 * KONTUR * 0.6)
        strich(c, f"M {hx} {hy} L {hx - 90} {hy + 720}", FARBE["grau"], 18)
        c.saveState()
        c.translate(hx - 96, hy + 760)
        c.rotate(-7)
        dach = ("M -320 0 C -300 200 -160 300 0 300 C 160 300 300 200 320 0 C 290 30 240 30 213 0 C 180 30 140 30 107 0 "
                "C 76 30 32 30 0 0 C -32 30 -76 30 -107 0 C -140 30 -180 30 -213 0 C -240 30 -290 30 -320 0 Z")
        form(c, dach, FARBE["rot"], n, kb)
        c.saveState()
        c.clipPath(_pfad(c, dach), stroke=0, fill=0)
        form(c, "M -107 0 C -100 200 -50 290 0 300 C 50 290 100 200 107 0 Z", FARBE["gelb"])
        c.restoreState()
        form(c, dach, None, n, kb)
        oval(c, 0, 306, 14, 14, FARBE["kontur"])
        c.restoreState()


def _koffer(c):
    n, kb = FARBE["kontur"], KONTUR * 0.6
    c.setLineCap(1)
    strich(c, "M 296 176 L 296 214 L 376 214 L 376 176", n, 16 + 2 * kb)
    strich(c, "M 296 176 L 296 214 L 376 214 L 376 176", FARBE["braun"], 16)
    c.setFillColor(FARBE["braun_hell"])
    c.setStrokeColor(n)
    c.setLineWidth(kb)
    c.roundRect(226, 0, 220, 176, 24, stroke=1, fill=1)
    for x in (270, 402):
        c.setFillColor(FARBE["braun"])
        c.rect(x - 9, 0, 18, 176, stroke=0, fill=1)
    oval(c, 336, 116, 26, 18, FARBE["gelb"], n, KONTUR * 0.35)


# =============================================================================================
# Ganze Figur
# =============================================================================================
def _ausdruck(ausdruck, blick, pose):
    a = dict(AUSDRUECKE.get(ausdruck) or AUSDRUECKE["froh"])
    if pose == "schlafen":
        a.update(auge="zu", schnabel="zu", wange=1, braue=(14, 96, 40, 104, 76, 104, 100, 96))
    b = tuple(blick or (0, 0))
    if b == (0, 0):
        b = a.get("blick", (0.6, 0.55) if pose == "denken" else (0.15, 0))
    return a, (max(-1.0, min(1.0, float(b[0]))), max(-1.0, min(1.0, float(b[1]))))


def _wasser(c, vorn):
    """Wasser um die schwimmende Gans: hinten eine Fläche, vorn die Wellenkante (über dem Körper)."""
    if not vorn:
        form(c, "M -520 -120 L -520 10 C -380 40 -200 26 0 30 C 200 34 380 40 520 10 L 520 -120 Z", FARBE["wasser"])
        return
    form(c, "M -520 -120 L -520 4 C -440 26 -360 26 -280 6 C -200 26 -120 26 -40 6 C 40 26 120 26 200 6 "
            "C 280 26 360 26 440 6 C 470 14 500 14 520 6 L 520 -120 Z", FARBE["wasser"])
    c.setLineCap(1)
    for x, y in ((-400, -40), (-60, -60), (260, -34)):
        strich(c, f"M {x} {y} C {x + 30} {y + 18} {x + 60} {y + 18} {x + 90} {y}", FARBE["welle"], 12)


def zeichne(c, x, y, hoehe, pose="stehen", ausdruck="froh", extras=(), blick=(0, 0), gespiegelt=False, wasser=True):
    """Gans mit Bodenmitte (x, y) und Höhe hoehe (in den Einheiten von c). Unbekannte Pose → stehen, unbekannte Extras
    werden übergangen."""
    g = POSE.get(pose) or POSE["stehen"]
    pose = pose if pose in POSE else "stehen"
    extras = tuple(e for e in (extras or ()) if e in EXTRAS)
    a, b = _ausdruck(ausdruck, blick, pose)
    halten = [e for e in GEHALTEN if e in extras]
    fluegel = g["fluegel"]
    if halten and fluegel == "angelegt" and pose != "schlafen":
        fluegel = "halten"
    hand = HAND[fluegel]
    kx, ky = g["kopf"]

    c.saveState()
    c.translate(x, y)
    s = hoehe / 1000
    c.scale(-s if gespiegelt else s, s)
    c.setLineCap(1)
    c.setLineJoin(1)
    if pose == "schwimmen" and wasser:
        _wasser(c, vorn=False)
    _beine(c, g["beine"])
    if "koffer" in extras:
        _koffer(c)

    c.saveState()                                               # Körpergruppe: gesenkt und gekippt
    c.translate(0, g["dy"])
    if g["kipp"]:
        c.translate(0, 360)
        c.rotate(g["kipp"])
        c.translate(0, -360)
    for e in halten:
        _gehalten(c, e, *hand, hinten=True)
    schopf = not any(h in extras for h in HUETE)
    for modus in ("kontur", "fuell"):
        st = _Stift(c, modus)
        st.teil(KOERPER, FARBE["koerper"])
        st.teil(_hals_d(kx, ky), FARBE["koerper"])
        c.saveState()
        c.translate(kx, ky)
        c.rotate(g["neig"])
        _kopf_silhouette(st, a, schopf)
        c.restoreState()
    c.saveState()                                               # Schatten am Bauch (im Körper ausgeschnitten)
    c.clipPath(_pfad(c, KOERPER), stroke=0, fill=0)
    oval(c, -30, 150, 400, 150, FARBE["schatten"])
    c.restoreState()
    if "schal" in extras:
        _schal(c, kx, ky)
    if "fliege" in extras:
        _fliege(c, kx, ky)
    c.saveState()                                               # Kopf: Gesicht und Kopf-Extras
    c.translate(kx, ky)
    c.rotate(g["neig"])
    _kopf_innen(c, a, b, schopf=schopf)
    _kopf_extras(c, extras)
    c.restoreState()
    if "sarape" in extras:
        _sarape(c)
    for e in halten:
        _gehalten(c, e, *hand)
    if not ("sarape" in extras and fluegel == "angelegt"):
        form(c, FLUEGEL[fluegel], FARBE["koerper"], FARBE["kontur"], KONTUR * 0.85)
        c.setLineCap(1)
        for d in FEDERN[fluegel]:
            strich(c, d, FARBE["kontur"], KONTUR * 0.4)
    if fluegel == "winken":                                     # Schwung-Striche
        for d in ("M -214 800 C -230 840 -228 880 -206 912", "M -250 770 C -272 830 -268 890 -236 936"):
            strich(c, d, FARBE["kontur"], KONTUR * 0.5)
    if a.get("herz"):
        form(c, _herz_d(kx + 120, ky + 210, 34), FARBE["herz"], FARBE["kontur"], KONTUR * 0.45)
    if pose == "denken":
        for i, (dx, dy, r) in enumerate(((-150, 150, 14), (-190, 210, 20), (-240, 290, 28))):
            oval(c, kx + dx, ky + dy, r, r, FARBE["koerper"], FARBE["kontur"], KONTUR * 0.45)
    if pose == "schlafen":
        for zx, zy, zs in ((kx + 150, ky + 150, 46), (kx + 220, ky + 240, 64)):
            strich(c, f"M {zx} {zy + zs} L {zx + zs} {zy + zs} L {zx} {zy} L {zx + zs} {zy}", FARBE["kontur"], KONTUR * 0.6)
    c.restoreState()

    if pose == "schwimmen" and wasser:
        _wasser(c, vorn=True)
    c.restoreState()


def zeichne_kopf(c, x, y, hoehe, ausdruck="froh", extras=("sombrero",), kontur=1.0):
    """Kopfmotiv (Kopf mit Schnabel, ohne Körper) für kleine Symbole: (x, y) = Kopfmitte, hoehe = Kopfhöhe ohne Hut;
    kontur > 1 macht die Linien kräftiger (16–32 px)."""
    a, b = _ausdruck(ausdruck, (0, 0), "stehen")
    c.saveState()
    c.translate(x, y)
    s = hoehe / 280
    c.scale(s, s)
    c.setLineCap(1)
    c.setLineJoin(1)
    schopf = not any(h in extras for h in HUETE)
    for modus in ("kontur", "fuell"):
        _kopf_silhouette(_Stift(c, modus, kontur), a, schopf)
    _kopf_innen(c, a, b, kontur, schopf)
    _kopf_extras(c, tuple(e for e in extras if e in EXTRAS), kontur)
    c.restoreState()


# =============================================================================================
# SVG-Schreiber: dieselben Zeichenbefehle → <path>
# =============================================================================================
def _hex(farbe):
    if farbe is None:
        return "none"
    if hasattr(farbe, "red"):
        return "#%02X%02X%02X" % tuple(max(0, min(255, round(v * 255))) for v in (farbe.red, farbe.green, farbe.blue))
    if isinstance(farbe, str):
        return farbe.upper() if farbe.startswith("#") else farbe
    return "#%02X%02X%02X" % tuple(int(v) for v in farbe[:3])


def _z(v):
    t = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if t in ("-0", "") else t


class _SvgPfad:
    def __init__(self):
        self.teile = []                       # (befehl, punkte)

    def moveTo(self, x, y):
        self.teile.append(("M", [(x, y)]))

    def lineTo(self, x, y):
        self.teile.append(("L", [(x, y)]))

    def curveTo(self, x1, y1, x2, y2, x3, y3):
        self.teile.append(("C", [(x1, y1), (x2, y2), (x3, y3)]))

    def close(self):
        self.teile.append(("Z", []))

    def rect(self, x, y, w, h):
        self.moveTo(x, y)
        self.lineTo(x + w, y)
        self.lineTo(x + w, y + h)
        self.lineTo(x, y + h)
        self.close()

    def roundRect(self, x, y, w, h, r):
        r = max(0.0, min(r, abs(w) / 2, abs(h) / 2))
        k = 0.5523 * r
        self.moveTo(x + r, y)
        self.lineTo(x + w - r, y)
        self.curveTo(x + w - r + k, y, x + w, y + r - k, x + w, y + r)
        self.lineTo(x + w, y + h - r)
        self.curveTo(x + w, y + h - r + k, x + w - r + k, y + h, x + w - r, y + h)
        self.lineTo(x + r, y + h)
        self.curveTo(x + r - k, y + h, x, y + h - r + k, x, y + h - r)
        self.lineTo(x, y + r)
        self.curveTo(x, y + r - k, x + r - k, y, x + r, y)
        self.close()

    def ellipse(self, x, y, w, h):
        cx, cy, rx, ry = x + w / 2, y + h / 2, w / 2, h / 2
        kx, ky = 0.5523 * rx, 0.5523 * ry
        self.moveTo(cx + rx, cy)
        self.curveTo(cx + rx, cy + ky, cx + kx, cy + ry, cx, cy + ry)
        self.curveTo(cx - kx, cy + ry, cx - rx, cy + ky, cx - rx, cy)
        self.curveTo(cx - rx, cy - ky, cx - kx, cy - ry, cx, cy - ry)
        self.curveTo(cx + kx, cy - ry, cx + rx, cy - ky, cx + rx, cy)
        self.close()

    def circle(self, x, y, r):
        self.ellipse(x - r, y - r, 2 * r, 2 * r)


class SVG:
    """Zeichenfläche w × h (Punkte, Ursprung links unten wie ReportLab) → SVG-Text mit text(). Kann alles, was
    gans_figur zeichnet; misst nebenbei die Ausdehnung (grenzen, ohne Strichbreite)."""

    def __init__(self, w=0.0, h=0.0, praefix="mgd"):
        self.w, self.h, self.praefix = w, h, praefix
        self.z = dict(ctm=(1.0, 0.0, 0.0, -1.0, 0.0, float(h)), fuell="#000000", linie="#000000", breite=1.0, kappe=0,
                      gelenk=0, strich=None, gruppen=0)
        self.stapel, self.teile, self.n = [], [], 0
        self.grenzen = [math.inf, math.inf, -math.inf, -math.inf]

    def saveState(self):
        self.stapel.append(self.z)
        self.z = dict(self.z, gruppen=0)

    def restoreState(self):
        self.teile.extend(["</g>"] * self.z["gruppen"])
        self.z = self.stapel.pop()

    def translate(self, dx, dy):
        a, b, c, d, e, f = self.z["ctm"]
        self.z["ctm"] = (a, b, c, d, a * dx + c * dy + e, b * dx + d * dy + f)

    def scale(self, sx, sy):
        a, b, c, d, e, f = self.z["ctm"]
        self.z["ctm"] = (a * sx, b * sx, c * sy, d * sy, e, f)

    def rotate(self, grad):
        a, b, c, d, e, f = self.z["ctm"]
        co, si = math.cos(math.radians(grad)), math.sin(math.radians(grad))
        self.z["ctm"] = (a * co + c * si, b * co + d * si, c * co - a * si, d * co - b * si, e, f)

    def setFillColor(self, farbe, alpha=None):
        self.z["fuell"] = _hex(farbe)

    def setStrokeColor(self, farbe, alpha=None):
        self.z["linie"] = _hex(farbe)

    def setLineWidth(self, breite):
        self.z["breite"] = float(breite)

    def setLineCap(self, kappe):
        self.z["kappe"] = int(kappe)

    def setLineJoin(self, gelenk):
        self.z["gelenk"] = int(gelenk)

    def setDash(self, an=None, aus=None, *rest):
        if an is None or an == []:
            self.z["strich"] = None
        else:
            werte = list(an) if isinstance(an, (list, tuple)) else [an, an if aus is None else aus]
            self.z["strich"] = werte

    def beginPath(self):
        return _SvgPfad()

    def _p(self, x, y):
        a, b, c, d, e, f = self.z["ctm"]
        px, py = a * x + c * y + e, b * x + d * y + f
        g = self.grenzen
        g[0], g[1], g[2], g[3] = min(g[0], px), min(g[1], py), max(g[2], px), max(g[3], py)
        return f"{_z(px)} {_z(py)}"

    def _d(self, pfad):
        aus = []
        for befehl, punkte in pfad.teile:
            aus.append(befehl + (" " + " ".join(self._p(x, y) for x, y in punkte) if punkte else ""))
        return " ".join(aus)

    def _mass(self):
        a, b, c, d, _, _ = self.z["ctm"]
        return math.sqrt(abs(a * d - b * c))

    def drawPath(self, pfad, stroke=1, fill=0, fillMode=None):
        if not pfad.teile or not (stroke or fill):
            return
        attr = [f'd="{self._d(pfad)}"', f'fill="{self.z["fuell"] if fill else "none"}"']
        if stroke:
            attr.append(f'stroke="{self.z["linie"]}" stroke-width="{_z(self.z["breite"] * self._mass())}"')
            if self.z["kappe"]:
                attr.append(f'stroke-linecap="{("butt", "round", "square")[self.z["kappe"]]}"')
            if self.z["gelenk"]:
                attr.append(f'stroke-linejoin="{("miter", "round", "bevel")[self.z["gelenk"]]}"')
            if self.z["strich"]:
                attr.append('stroke-dasharray="' + " ".join(_z(v * self._mass()) for v in self.z["strich"]) + '"')
        self.teile.append("<path " + " ".join(attr) + "/>")

    def clipPath(self, pfad, stroke=0, fill=0, fillMode=None):
        self.n += 1
        kid = f"{self.praefix}-k{self.n}"
        self.teile.append(f'<clipPath id="{kid}"><path d="{self._d(pfad)}"/></clipPath><g clip-path="url(#{kid})">')
        self.z["gruppen"] += 1
        if stroke or fill:
            self.drawPath(pfad, stroke, fill)

    def _form(self, fn, stroke, fill):
        p = _SvgPfad()
        fn(p)
        self.drawPath(p, stroke, fill)

    def rect(self, x, y, w, h, stroke=1, fill=0):
        self._form(lambda p: p.rect(x, y, w, h), stroke, fill)

    def roundRect(self, x, y, w, h, r, stroke=1, fill=0):
        self._form(lambda p: p.roundRect(x, y, w, h, r), stroke, fill)

    def ellipse(self, x1, y1, x2, y2, stroke=1, fill=0):
        self._form(lambda p: p.ellipse(min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1)), stroke, fill)

    def circle(self, x, y, r, stroke=1, fill=0):
        self.ellipse(x - r, y - r, x + r, y + r, stroke, fill)

    def line(self, x1, y1, x2, y2):
        p = _SvgPfad()
        p.moveTo(x1, y1)
        p.lineTo(x2, y2)
        self.drawPath(p, 1, 0)

    def inhalt(self):
        while self.stapel:
            self.restoreState()
        return "\n".join(self.teile)

    def text(self, titel=None, attribute=""):
        kopf = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_z(self.w)} {_z(self.h)}"{attribute}>'
        mitte = f"\n<title>{titel}</title>" if titel else ""
        return f"{kopf}{mitte}\n{self.inhalt()}\n</svg>\n"


def figur_svg(pose="stehen", ausdruck="froh", extras=(), blick=(0, 0), gespiegelt=False, hoehe=300, rand=12,
              praefix="mgd", titel=None):
    """Die Figur als eigenständiges SVG (viewBox eng um die Figur plus rand, ganze Zahlen)."""
    probe = SVG(0, 0, praefix)
    zeichne(probe, 0, 0, hoehe, pose, ausdruck, extras, blick, gespiegelt)
    x0, y0, x1, y1 = probe.grenzen
    luft = rand + KONTUR * hoehe / 1000
    x0, y0 = math.floor(x0 - luft), math.floor(y0 - luft)
    w, h = math.ceil(x1 + luft) - x0, math.ceil(y1 + luft) - y0
    svg = SVG(w, h, praefix)
    zeichne(svg, -x0, y0 + h, hoehe, pose, ausdruck, extras, blick, gespiegelt)
    attr = ' role="img" aria-label="' + titel + '"' if titel else ' aria-hidden="true"'
    return svg.text(titel, attr)
