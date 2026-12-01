#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ME GOOS-TA DEUTSCH – Grammatikkarten zeichnen                       Version 3.0 (01.12.2026)
=============================================================================================
Der Kartenstandard der Grammatikkarte (SPEC „Grammatikkarten“) als Zeichenmodul: eine Quelle für Druck, Exporte,
Webseiten-Vorschau (PNG) und die HTML-Karte der Oberfläche (`masse()`). Gezeichnet wird nur mit ReportLab-Befehlen –
dieselbe Routine läuft auf ReportLab (PDF) und auf leinwand.Leinwand (Pillow, ohne pypdfium2).

    zeichne_vorderseite(c, x, y, w, h, karte, thema, hilfe, cfg=None)   # x, y, w, h = Endformat in pt (wie Vokabelkarte)
    zeichne_rueckseite(c, x, y, w, h, karte, thema, hilfe, cfg=None)
    passt(karte, thema, hilfe, cfg=None)  → Liste von Meldungen ({stufe, code, werte, text}); leer = alles passt
    png(karte, thema, hilfe, seite="vorn", breite=600, cache_dir=None, cfg=None) → PNG-Bytes (Zwischenspeicher
        <cache_dir>/grammatik-<schlüssel>.png, Schlüssel = Inhalt + STANDARD)
    masse() → alle Maße als Anteile der Innenfläche (y von oben), Farben, Mindestgrößen

Karte  {"id", "ziel", "niveau", "thema", "satz" (genau ein "[…]" = Lösung), "hinweis", "glosse" {hilfe},
        "uebersetzung" {hilfe}, "notiz" {hilfe}, "umschrift", "auch", "motiv" {"pose", "ausdruck", "extras"}}
Thema  {"id", "niveau", "etikett" (Lernsprache), "symbol", "regel" {hilfe}}
"""

from __future__ import annotations

import hashlib
import io
import itertools
import json
import math
import re
from pathlib import Path

import gans_lernkarten as gl
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas as rl_canvas

L = gl.L
HIER = Path(__file__).resolve().parent
STANDARD = "2"                       # Version des Kartenstandards (Zwischenspeicher-Schlüssel; erhöhen bei neuer Zeichnung)
NIVEAUS = ("a1", "a2", "b1", "b2", "c1")
# Stufenfarben: farbe = Abzeichen/Band (weiße Schrift, Kontrast ≥ 4,5), hell = Fläche vorn, boden = Boden vorn
STUFEN = {
    "a1": dict(farbe="#2E7D50", hell="#E4F3EA", boden="#BCDFC8"),
    "a2": dict(farbe="#215EA0", hell="#E3EDF9", boden="#BBD3EF"),
    "b1": dict(farbe="#B05A14", hell="#FBEEE2", boden="#F1D0B0"),
    "b2": dict(farbe="#6A4FA3", hell="#EEEAF7", boden="#D4CAEC"),
    "c1": dict(farbe="#A3304E", hell="#F8E6EB", boden="#EDC3CF"),
}
SYMBOLE = ("zeit", "ort", "fall", "stellung", "verbindung", "form", "wunsch", "passiv", "frage", "vergleich",
           "hoeflichkeit", "zahl")
POSEN_VORN = "zeigen"                # Standard-Pose der Gans vorn (motiv.pose ersetzt sie)
LUECKE = dict(breite=3.1, hoehe=1.08, unten=0.27, radius=0.24, strich=0.07, fuell="#FFE8C8", rand=gl.PAL["orange"])
ZEILEN_FAKTOR = 0.8                  # eine Zeile mehr nur, wenn die Schrift dadurch um mehr als 25 % größer wird
MIN_PT = dict(satz=11.0, hinweis=8.0, glosse=7.5, regel=6.5, etikett=6.5, uebersetzung=8.0, umschrift=6.5)
KONTUR = "#1B2D4F"
WEISS = "#FFFFFF"

# Maße als Anteile der Innenfläche (x von links, y von oben; Schriftgrößen als Anteil der Innenhöhe). Gespiegelt bei
# rechts-nach-links: vorn nach der Lernsprache, hinten nach der Hilfssprache.
VORN = dict(
    abzeichen=dict(x=0.04, y=0.05, h=0.125, schrift=0.066, max_w=0.80),
    kuerzel=dict(schrift=0.05),
    satz=dict(x=0.04, y=0.205, w=0.92, h=0.345, rand=0.05, gross=0.115, zeilen=3, abstand=1.3, radius=0.05),
    boden=dict(y=0.885),
    gans=dict(x=0.03, unten=0.955, h=0.375),
    blase=dict(x=0.335, y=0.605, w=0.625, h=0.245, rand=0.045, hinweis=0.07, glosse=0.06, radius=0.06),
)
HINTEN = dict(
    band=dict(h=0.085, schrift=0.05),
    oben=0.13,                                      # Satzbereich beginnt hier …
    satz=dict(x=0.05, w=0.90, gross=0.105, zeilen=3, abstand=1.3),
    umschrift=dict(schrift=0.05),
    uebersetzung=dict(schrift=0.066, zeilen=2, abstand=1.25),
    regel=dict(x=0.05, w=0.64, unten=0.955, schrift=0.054, zeilen=4, abstand=1.22, luft=0.04),
)

# kein Artikel / keine Präposition am Zeilenende (je Lernsprache; sonst nur Ausgleich)
NICHT_AM_ENDE = {
    "de": "der die das den dem des ein eine einen einem einer eines kein keine keinen keinem keiner in im an am auf zu "
          "zum zur mit von vom bei beim nach aus für um über unter vor hinter neben zwischen durch ohne gegen seit "
          "bis und oder dass weil wenn als ob mein meine dein deine sein seine ihr ihre",
    "nds": "de dat en een in an op to mit vun bi na ut för un",
    "es": "el la los las lo un una unos unas de del a al en con por para sin y o que se me te le les su sus mi mis",
    "en": "the a an of to in on at for with by from and or my your his her its our their",
    "fr": "le la les l' un une des de du d' à au aux en dans sur pour par avec et ou que ne se mon ma mes",
    "it": "il lo la i gli le un uno una di del della a al alla in nel con per da su e o che non mi ti si",
    "sv": "en ett den det de på i till av för med och att om",
    "no": "en ei et den det de på i til av for med og å om",
    "pl": "w we z ze na do o u i a od po za przez dla bez nie",
    "tr": "",
    "ru": "в во на с со к ко о об у и а но не от до по за из для без",
}

MELDUNGEN = {
    "g_luecke": L("Der Satz braucht genau eine Lücke in eckigen Klammern, z. B. „Die Gans [trinkt] Wasser.“",
                  "The sentence needs exactly one gap in square brackets, e.g. “The goose [drinks] water.”",
                  "La oración necesita exactamente un hueco entre corchetes, p. ej. «La gansa [toma] agua.»"),
    "g_satz_zu_lang": L("Der Satz ist etwas lang für die Vorderseite – ein wenig kürzer, und er passt gans "
                        "(bis 3 Zeilen ab {pt} pt)",
                        "The sentence is a bit long for the front – a little shorter and it fits just fine "
                        "(up to 3 lines from {pt} pt)",
                        "La oración es algo larga para el frente: un poco más corta y cabe completita "
                        "(hasta 3 líneas desde {pt} pt)"),
    "g_rueckseite_zu_lang": L("Satz und Übersetzung brauchen auf der Rückseite etwas viel Platz – ein wenig kürzer, "
                              "und alles passt",
                              "Sentence and translation need a bit much room on the back – a little shorter and "
                              "everything fits",
                              "La oración y la traducción ocupan algo de más en el reverso: un poco más cortas y "
                              "todo cabe"),
    "g_hinweis_zu_lang": L("Der Hinweis in der Sprechblase ist etwas lang – kürzer, dann passt er ab {pt} pt",
                           "The hint in the speech bubble is a bit long – shorter and it fits from {pt} pt",
                           "La pista del globo es algo larga: más corta y cabe desde {pt} pt"),
    "g_glosse_zu_lang": L("Die Bedeutung in der Sprechblase ist etwas lang – kürzer, dann passt sie ab {pt} pt",
                          "The meaning in the speech bubble is a bit long – shorter and it fits from {pt} pt",
                          "El significado del globo es algo largo: más corto y cabe desde {pt} pt"),
    "g_regel_zu_lang": L("Regel und Notiz sind etwas lang (Regel höchstens 140 Zeichen) – kürzer, dann passen sie ab "
                         "{pt} pt",
                         "Rule and note are a bit long (rule at most 140 characters) – shorter and they fit from {pt} pt",
                         "La regla y la nota son algo largas (regla de 140 caracteres como máximo): más cortas y "
                         "caben desde {pt} pt"),
    "g_etikett_zu_lang": L("Das Thema im Abzeichen ist etwas lang – ein kürzeres Etikett passt besser",
                           "The topic in the badge is a bit long – a shorter label fits better",
                           "El tema de la insignia es algo largo: una etiqueta más corta queda mejor"),
    "g_hilfe_fehlt": L("Für {hilfe} fehlt noch {feld} – die Karte zeigt solange eine andere Sprache",
                       "{feld} is still missing for {hilfe} – until then the card shows another language",
                       "Aún falta {feld} para {hilfe}: mientras tanto la carta muestra otro idioma"),
    "g_zeichen": L("Diese Zeichen kennt die Schrift nicht: {zeichen}",
                   "The font doesn't know these characters: {zeichen}",
                   "La fuente no conoce estos caracteres: {zeichen}"),
}
FELD = {"glosse": L("die Bedeutung", "the meaning", "el significado"),
        "uebersetzung": L("die Übersetzung", "the translation", "la traducción"),
        "regel": L("die Regel", "the rule", "la regla")}
_LUECKE_RE = re.compile(r"\[([^\[\]]*)\]")


def meldung(code, stufe="fehler", **werte):
    text = gl.text_in(MELDUNGEN[code]).format(**{k: gl.text_in(v) for k, v in werte.items()})
    return dict(stufe=stufe, code=code, werte={k: gl.text_in(v) for k, v in werte.items()},
                text=f"{gl.text_in(gl.STUFE_WORT[stufe])}: {text}")


# =============================================================================================
# Hilfen
# =============================================================================================
def _schriften():
    if gl.F_BOLD.startswith("Helvetica"):
        gl.registriere_schriften()


def _satz(code):
    return gl.satz("es" if code in (None, "", "de") else code)


def stufe(niveau):
    return STUFEN.get(str(niveau or "").lower(), STUFEN["a1"])


def teile(text):
    """(vor, Lösung, nach) – None, wenn der Satz nicht genau eine nicht-leere Lücke „[…]“ hat."""
    m = list(_LUECKE_RE.finditer(text or ""))
    if len(m) != 1 or not m[0].group(1).strip() or "[" in _LUECKE_RE.sub("", text) or "]" in _LUECKE_RE.sub("", text):
        return None
    return text[:m[0].start()], m[0].group(1).strip(), text[m[0].end():]


def _hilfstext(feld, hilfe):
    """(Text, vorhanden?) – fehlt die Hilfssprache, en/es/de bzw. die erste vorhandene (für die Anzeige)."""
    if isinstance(feld, str):
        return feld, True
    feld = feld or {}
    if feld.get(hilfe):
        return feld[hilfe], True
    for k in ("en", "es", "de", *feld):
        if feld.get(k):
            return feld[k], False
    return "", False


def _y(iy, ih, anteil):                    # Anteil von oben → pt von unten
    return iy + ih * (1 - anteil)


def _ist_pdf(c):
    return isinstance(c, rl_canvas.Canvas)


PFEIL = "→"                         # kennt Poppins nicht: als Strich-Pfeil gezeichnet (Breite wie „–“)


def _b(s_, text, font, groesse):
    """Breite in pt (geformt); „→“ zählt wie „–“."""
    return s_.breite(text.replace(PFEIL, ">" if s_.rtl else "–"), font, groesse)


def _schreibe(c, x, y, text, font, groesse, s_, pdf):
    """Text links an der Grundlinie; im PDF geformt (hi, ar), auf der Leinwand formt Pillow selbst; „→“ als Vektor."""
    if PFEIL in text and s_.rtl:                               # rechts-nach-links: schlicht „>“ (Lauf bleibt ganz)
        text = text.replace(PFEIL, ">")
    if PFEIL in text:
        teile_ = text.split(PFEIL)
        for i, t in enumerate(teile_):
            if t:
                _schreibe(c, x, y, t, font, groesse, s_, pdf)
                x += _b(s_, t, font, groesse)
            if i < len(teile_) - 1:
                pw = _b(s_, "–", font, groesse)
                ym = y + groesse * 0.3
                c.saveState()
                c.setStrokeColor(c._fillColorObj) if pdf else c.setStrokeColor(c.z["fuell"])
                c.setLineWidth(groesse * 0.075)
                c.setLineCap(1)
                c.setLineJoin(1)
                c.line(x + pw * 0.08, ym, x + pw * 0.9, ym)
                p = c.beginPath()
                p.moveTo(x + pw * 0.62, ym + groesse * 0.17)
                p.lineTo(x + pw * 0.92, ym)
                p.lineTo(x + pw * 0.62, ym - groesse * 0.17)
                c.drawPath(p, stroke=1, fill=0)
                c.restoreState()
                x += pw
        return
    c.setFont(font, groesse)
    t = s_.geformt(text, font, groesse)[0] if pdf else text
    if hasattr(t, "__shapeData__"):
        to = c.beginText(x, y)
        to.setFont(font, groesse)
        to.textOut(t)
        c.drawText(to)
    else:
        c.drawString(x, y, str(t))


def _schrift_fuer(text, s_h, s_):
    """Schriftsatz für Text in der Hilfssprache: enthält er Zeichen der Lernsprache (z. B. „を“ in einer deutschen Regel), die
    nur deren Schrift kennt, gilt die Schrift der Lernsprache (nicht bei rechts-nach-links – die Wortfolge bliebe falsch)."""
    if not text or s_ is s_h or s_.rtl or s_h.rtl or not s_h.voll or not s_h.fehlende_zeichen(text):
        return s_h
    return s_ if s_.voll and len(s_.fehlende_zeichen(text)) < len(s_h.fehlende_zeichen(text)) else s_h


def _rtl(code):
    return code not in (None, "", "de") and _satz(code).rtl


# =============================================================================================
# Zeilen: Wörter (bzw. Zeichen bei ja/zh) als Bausteine, Lücke fest 3,1 em, Umbruch ausgeglichen
# =============================================================================================
def _stuecke(wort, zeichenweise):
    if not zeichenweise:
        return [wort]
    aus = []
    for z in wort:
        if aus and (z in gl._KEIN_ZEILENANFANG or aus[-1][-1] in gl._KEIN_ZEILENENDE
                    or (z.isascii() and z.isalnum() and aus[-1][-1].isascii() and aus[-1][-1].isalnum())):
            aus[-1] += z
        else:
            aus.append(z)
    return aus


def bausteine(abschnitte, code, s_):
    """abschnitte = [(text, art, font)] mit art "w" (Wörter), "l" (Lösung, ein Baustein) oder "luecke".
    Baustein {t, art, font, w (Breite bei 1 pt), vor (Leerzeichen davor), kann_vor (Umbruch davor erlaubt), bindet}."""
    zeichenweise = s_.zeichenweise
    liste = set((NICHT_AM_ENDE.get(code) or "").split())
    aus, leer = [], False
    for text, art, font in abschnitte:
        if art == "luecke":
            aus.append(dict(t="", art=art, font=font, w=LUECKE["breite"], vor=leer, kann_vor=leer or zeichenweise,
                            bindet=False))
            leer = False
            continue
        if art == "l":
            if text.strip():
                aus.append(dict(t=text.strip(), art=art, font=font, w=_b(s_, text.strip(), font, 10) / 10,
                                vor=leer, kann_vor=leer or zeichenweise, bindet=False))
            leer = text[-1:].isspace() if text else leer
            continue
        for teil in re.findall(r"\s+|\S+", text):
            if teil.isspace():
                leer = True
                continue
            for i, st in enumerate(_stuecke(teil, zeichenweise)):
                vor = leer and i == 0
                kann = vor or (zeichenweise and st[0] not in gl._KEIN_ZEILENANFANG
                               and not (aus and aus[-1]["t"][-1:] in gl._KEIN_ZEILENENDE))
                sauber = st.strip(".,;:!?¿¡«»\"'„“”()").lower()
                aus.append(dict(t=st, art="w", font=font, w=_b(s_, st, font, 10) / 10, vor=vor, kann_vor=kann,
                                bindet=sauber in liste))
                leer = False
    if aus:
        aus[0]["kann_vor"] = False
    return aus


def _breite(zeile, raum):
    return sum(b["w"] for b in zeile) + sum(raum for i, b in enumerate(zeile) if i and b["vor"])


def _aufteilungen(bs, n, raum):
    """Alle Aufteilungen in n Zeilen, sortiert nach (Artikel am Zeilenende, längste Zeile)."""
    stellen = [i for i in range(1, len(bs)) if bs[i]["kann_vor"]]
    if n - 1 > len(stellen):
        return []
    aus = []
    for kombi in itertools.combinations(stellen, n - 1):
        g = (0, *kombi, len(bs))
        zeilen = [bs[a:b] for a, b in zip(g, g[1:])]
        aus.append((sum(1 for k in kombi if bs[k - 1]["bindet"]), max(_breite(z, raum) for z in zeilen), zeilen))
    aus.sort(key=lambda a: (a[0], a[1]))
    return aus


def umbrechen(bs, raum, max_w, max_h, gross, klein, zeilen=3, abstand=1.3, notfalls=5.0):
    """Größte Schrift (Schritte 0,25 pt) und Aufteilung in ≤ zeilen ausgeglichene Zeilen, die in max_w × max_h passen.
    → (Größe, Zeilen, passt). Passt nichts ab klein, wird weiter verkleinert (bis notfalls) – nie Überlauf."""
    if not bs:
        return gross, [], True
    kandidaten = {n: _aufteilungen(bs, n, raum) for n in range(1, zeilen + 1)}
    je_n = {}                                                  # je Zeilenzahl: größte passende Schrift
    for n in range(1, zeilen + 1):
        for straf, w, z in kandidaten[n]:
            s = min(gross, math.floor(min(max_w / max(w, 1e-6), max_h / (n * abstand)) * 4) / 4)
            if s >= notfalls - 1e-9 and (n not in je_n or (straf, -s) < (je_n[n][0], -je_n[n][1])):
                je_n[n] = (straf, s, z)
    if je_n:                                                   # weniger Zeilen, solange die Schrift kaum kleiner wird
        groesste = max(v[1] for v in je_n.values())
        n = min(n for n, v in je_n.items() if v[1] >= groesste * ZEILEN_FAKTOR - 1e-9)
        _, s, z = je_n[n]
        return s, z, s >= klein - 1e-9
    beste = min((a for v in kandidaten.values() for a in v[:1]), key=lambda a: a[1], default=(0, 0, [bs]))
    s = max(1.0, min(max_w / max(beste[1], 1e-6), max_h / (len(beste[2]) * abstand)))
    return s, beste[2], False


def _zeichne_zeilen(c, zeilen, s, cx, mitte_y, abstand, raum, s_, rtl, farbe_text, pdf, seite):
    """Zeilen mittig um (cx, mitte_y); Lücke als Kästchen, Lösung fett + orange unterstrichen. → Kästen [(x, y, w, h)]."""
    lh = s * abstand
    kaesten = []
    for k, zeile in enumerate(zeilen):
        mitte = mitte_y + (len(zeilen) - 1) / 2 * lh - k * lh
        b = mitte - 0.34 * s                                      # Grundlinie
        w = _breite(zeile, raum) * s
        x = cx + w / 2 if rtl else cx - w / 2
        kaesten.append((cx - w / 2, b - 0.3 * s, w, 1.15 * s))
        for i, bs in enumerate(zeile):
            if i and bs["vor"]:
                x += -raum * s if rtl else raum * s
            bw = bs["w"] * s
            x0 = x - bw if rtl else x
            if bs["art"] == "luecke":
                gl.farbe(c, LUECKE["fuell"])
                gl.farbe(c, LUECKE["rand"], stroke=True)
                c.setLineWidth(LUECKE["strich"] * s)
                c.roundRect(x0, b - LUECKE["unten"] * s, bw, LUECKE["hoehe"] * s, LUECKE["radius"] * s, stroke=1, fill=1)
            else:
                gl.farbe(c, farbe_text)
                _schreibe(c, x0, b, bs["t"], bs["font"], s, s_, pdf)
                if bs["art"] == "l" and seite == "hinten":
                    gl.farbe(c, gl.PAL["orange"], stroke=True)
                    c.setLineWidth(0.085 * s)
                    c.setLineCap(1)
                    c.line(x0, b - 0.17 * s, x0 + bw, b - 0.17 * s)
            x = x0 if rtl else x0 + bw
    return kaesten


def _eine_zeile(text, font, s_, max_w, gross, klein, notfalls=4.0):
    """Größe für eine Zeile (Schritte 0,25 pt) → (Größe, passt)."""
    w = _b(s_, text, font, 10) / 10 if text else 0
    if not w:
        return gross, True
    s = min(gross, math.floor(max_w / w * 4) / 4)
    if s >= klein:
        return s, True
    return max(1.0, s if s >= notfalls else max_w / w), False


def _absatz(text, font, s_, max_w, max_h, gross, klein, zeilen, abstand, code):
    """Fließtext (Regel) links ausgerichtet: Wörter gierig auf Zeilen verteilt. → (Größe, [Zeilen-Text], passt)."""
    bs = bausteine([(text, "w", font)], code, s_)
    raum = _b(s_, " ", font, 10) / 10
    s = gross
    while True:
        z, akt = [], []
        for b in bs:
            if akt and b["kann_vor"] and _breite(akt + [b], raum) * s > max_w:
                z.append(akt)
                akt = []
            akt.append(b)
        if akt:
            z.append(akt)
        passt_jetzt = len(z) <= zeilen and len(z) * s * abstand <= max_h + 1e-6 \
            and all(_breite(zz, raum) * s <= max_w + 1e-6 for zz in z)
        if passt_jetzt or s <= 4.0:
            texte = ["".join((" " if i and b["vor"] else "") + b["t"] for i, b in enumerate(zz)) for zz in z]
            return s, texte, passt_jetzt and s >= klein - 1e-9
        s = round(s - 0.25, 2)


# =============================================================================================
# Piktogramme der Themen (weiß auf Stufenfarbe), Mitte (cx, cy), Radius r
# =============================================================================================
def _pfad(c, punkte, zu=True, stroke=0, fill=1):
    p = c.beginPath()
    p.moveTo(*punkte[0])
    for q in punkte[1:]:
        (p.curveTo if len(q) == 6 else p.lineTo)(*q)
    if zu:
        p.close()
    c.drawPath(p, stroke=stroke, fill=fill)


def zeichne_symbol(c, art, cx, cy, r, vorn="#FFFFFF", hinten="#2E7D50"):
    c.saveState()
    gl.farbe(c, vorn)
    gl.farbe(c, vorn, stroke=True)
    c.setLineWidth(r * 0.2)
    c.setLineCap(1)
    c.setLineJoin(1)
    if art == "zeit":
        c.circle(cx, cy, r * 0.78, stroke=1, fill=0)
        c.line(cx, cy, cx, cy + r * 0.48)
        c.line(cx, cy, cx + r * 0.36, cy - r * 0.12)
    elif art == "ort":
        _pfad(c, [(cx, cy - r * 0.9), (cx - r * 0.2, cy - r * 0.45, cx - r * 0.66, cy - r * 0.1, cx - r * 0.66, cy + r * 0.25),
                  (cx - r * 0.66, cy + r * 0.98, cx + r * 0.66, cy + r * 0.98, cx + r * 0.66, cy + r * 0.25),
                  (cx + r * 0.66, cy - r * 0.1, cx + r * 0.2, cy - r * 0.45, cx, cy - r * 0.9)])
        gl.farbe(c, hinten)
        c.circle(cx, cy + r * 0.27, r * 0.24, stroke=0, fill=1)
    elif art == "fall":
        _pfad(c, [(cx - r * 0.8, cy + r * 0.52), (cx + r * 0.3, cy + r * 0.52), (cx + r * 0.85, cy), (cx + r * 0.3, cy - r * 0.52),
                  (cx - r * 0.8, cy - r * 0.52)])
        gl.farbe(c, hinten)
        c.circle(cx + r * 0.28, cy, r * 0.15, stroke=0, fill=1)
    elif art == "stellung":
        for dx, dy in ((-0.82, -0.3), (-0.21, 0.12), (0.4, -0.3)):
            c.roundRect(cx + dx * r, cy + dy * r, r * 0.44, r * 0.44, r * 0.08, stroke=0, fill=1)
        _pfad(c, [(cx - r * 0.6, cy - r * 0.62), (cx - r * 0.6, cy - r * 0.85), (cx + r * 0.62, cy - r * 0.85),
                  (cx + r * 0.62, cy - r * 0.62)], zu=False, stroke=1, fill=0)
    elif art == "verbindung":
        c.setLineWidth(r * 0.22)
        c.circle(cx - r * 0.3, cy, r * 0.42, stroke=1, fill=0)
        c.circle(cx + r * 0.3, cy, r * 0.42, stroke=1, fill=0)
    elif art == "form":
        c.circle(cx - r * 0.38, cy - r * 0.32, r * 0.32, stroke=0, fill=1)
        _pfad(c, [(cx + r * 0.05, cy - r * 0.64), (cx + r * 0.85, cy - r * 0.64), (cx + r * 0.45, cy + r * 0.04)])
        c.roundRect(cx - r * 0.42, cy + r * 0.12, r * 0.62, r * 0.62, r * 0.08, stroke=0, fill=1)
    elif art == "wunsch":
        pk = []
        for i in range(10):
            w = math.pi / 2 + i * math.pi / 5
            rr = r * (0.9 if i % 2 == 0 else 0.38)
            pk.append((cx + rr * math.cos(w), cy - r * 0.05 + rr * math.sin(w)))
        _pfad(c, pk)
    elif art == "passiv":
        pk = [(cx + r * 0.58 * math.cos(math.radians(a)), cy + r * 0.58 * math.sin(math.radians(a))) for a in range(60, 331, 15)]
        _pfad(c, pk, zu=False, stroke=1, fill=0)
        ex, ey = pk[-1]
        _pfad(c, [(ex + r * 0.3, ey + r * 0.12), (ex - r * 0.22, ey + r * 0.2), (ex + r * 0.02, ey - r * 0.32)])
    elif art == "frage":
        c.setFont(gl.F_BOLD, r * 1.55)
        c.drawCentredString(cx, cy - r * 0.55, "?")
    elif art == "vergleich":
        c.roundRect(cx - r * 0.66, cy - r * 0.62, r * 0.46, r * 0.7, r * 0.06, stroke=0, fill=1)
        c.roundRect(cx + r * 0.14, cy - r * 0.62, r * 0.46, r * 1.3, r * 0.06, stroke=0, fill=1)
    elif art == "hoeflichkeit":
        _pfad(c, [(cx, cy - r * 0.72), (cx - r * 0.95, cy + r * 0.05, cx - r * 0.55, cy + r * 0.95, cx, cy + r * 0.42),
                  (cx + r * 0.55, cy + r * 0.95, cx + r * 0.95, cy + r * 0.05, cx, cy - r * 0.72)])
    else:                                                      # zahl (und Unbekanntes): „#“
        for d in (-0.26, 0.26):
            c.line(cx + d * r - r * 0.12, cy - r * 0.7, cx + d * r + r * 0.12, cy + r * 0.7)
            c.line(cx - r * 0.7, cy + d * r, cx + r * 0.7, cy + d * r)
    c.restoreState()


# =============================================================================================
# Bausteine der Karte
# =============================================================================================
def _innen(x, y, w, h, cfg):
    return gl._innen(x, y, w, h, cfg)


def _abzeichen(niveau, thema, ziel):
    return str(niveau or "").upper(), (thema or {}).get("etikett") or ""


def _abzeichen_mass(ix, iy, iw, ih, niveau, thema, ziel, hoehe, schrift, max_w):
    """Breite und Schriftgröße des Abzeichens „B1 · Perfekt“ (mit Piktogramm) → (w, g, passt)."""
    s_ = _satz(ziel)
    stufe_t, etikett = _abzeichen(niveau, thema, ziel)
    g = schrift
    while True:
        w = hoehe * 1.12 + gl._breite(stufe_t + "  ·  ", gl.F_BOLD, g) + _b(s_, etikett, s_.fett, g) + hoehe * 0.42
        if w <= max_w or g <= 4.0:
            return w, g, w <= max_w and g >= MIN_PT["etikett"] - 1e-9
        g = round(g - 0.25, 2)


def _zeichne_abzeichen(c, x, y, h, w, g, niveau, thema, ziel, farbe, rtl, pdf):
    """Kapsel in Stufenfarbe (x, y = links unten): Piktogramm im Kreis, „B1 · Etikett“ weiß."""
    s_ = _satz(ziel)
    stufe_t, etikett = _abzeichen(niveau, thema, ziel)
    gl.farbe(c, farbe)
    c.roundRect(x, y, w, h, h / 2, stroke=0, fill=1)
    r = h * 0.36
    kx = x + w - h * 0.5 if rtl else x + h * 0.5
    gl.farbe(c, WEISS)
    c.circle(kx, y + h / 2, r * 1.12, stroke=0, fill=1)
    zeichne_symbol(c, (thema or {}).get("symbol") or "zahl", kx, y + h / 2, r * 0.8, vorn=farbe, hinten=WEISS)
    b = y + h / 2 - g * 0.36
    gl.farbe(c, WEISS)
    teil1 = stufe_t + "  ·  "
    w1, w2 = gl._breite(teil1, gl.F_BOLD, g), _b(s_, etikett, s_.fett, g)
    if rtl:                                                    # rechts: Kreis, „B1 ·“, dann das Etikett nach links
        x1 = x + w - h * 1.12 - w1
        c.setFont(gl.F_BOLD, g)
        c.drawString(x1, b, teil1)
        _schreibe(c, x1 - w2, b, etikett, s_.fett, g, s_, pdf)
    else:
        x1 = x + h * 1.12
        c.setFont(gl.F_BOLD, g)
        c.drawString(x1, b, teil1)
        _schreibe(c, x1 + w1, b, etikett, s_.fett, g, s_, pdf)


def _boden(c, ix, iy, iw, ih, farbe):
    y0 = _y(iy, ih, VORN["boden"]["y"])
    a = ih * 0.02
    gl.farbe(c, farbe)
    _pfad(c, [(ix - 2, iy - 2), (ix - 2, y0), (ix + iw * 0.25, y0 + a * 1.4, ix + iw * 0.45, y0 - a, ix + iw * 0.7, y0 + a * 0.4),
              (ix + iw * 0.85, y0 + a, ix + iw * 0.95, y0 + a * 0.6, ix + iw + 2, y0), (ix + iw + 2, iy - 2)])


def _motiv(karte):
    m = karte.get("motiv") or {}
    return m.get("pose") or POSEN_VORN, m.get("ausdruck") or "froh", tuple(m.get("extras") or ())


# =============================================================================================
# Layout (eine Rechnung für Zeichnen und passt())
# =============================================================================================
def _layout_vorn(ix, iy, iw, ih, karte, thema, hilfe):
    _schriften()
    ziel = karte.get("ziel") or "de"
    s_, s_h = _satz(ziel), _satz(hilfe)
    rtl = _rtl(ziel)
    v = VORN
    t = teile(karte.get("satz")) or (karte.get("satz") or "", "?", "")
    bs = bausteine([(t[0], "w", s_.fett), ("", "luecke", s_.fett), (t[2], "w", s_.fett)], ziel, s_)
    raum = _b(s_, " ", s_.fett, 10) / 10
    sv = v["satz"]
    max_w = iw * (sv["w"] - 2 * sv["rand"])
    max_h = ih * (sv["h"] - 0.06)
    s, zeilen, satz_ok = umbrechen(bs, raum, max_w, max_h, ih * sv["gross"], MIN_PT["satz"], sv["zeilen"], sv["abstand"])
    va = v["abzeichen"]
    ah = ih * va["h"]
    aw, ag, ab_ok = _abzeichen_mass(ix, iy, iw, ih, karte.get("niveau"), thema, ziel, ah, ih * va["schrift"], iw * va["max_w"])
    vb = v["blase"]
    bw = iw * vb["w"] - 2 * iw * vb["rand"]
    hinweis = karte.get("hinweis") or ""
    glosse, glosse_da = _hilfstext(karte.get("glosse"), hilfe)
    gh, h_ok = _eine_zeile(hinweis, s_.fett, s_, bw, ih * vb["hinweis"], MIN_PT["hinweis"]) if hinweis else (0, True)
    s_g = _schrift_fuer(glosse, s_h, s_)
    gg, g_ok = _eine_zeile(glosse, s_g.normal, s_g, bw, ih * vb["glosse"], MIN_PT["glosse"]) if glosse else (0, True)
    return dict(ziel=ziel, s_=s_, s_h=s_h, s_g=s_g, rtl=rtl, bs=bs, raum=raum, s=s, zeilen=zeilen, satz_ok=satz_ok, ah=ah, aw=aw, ag=ag,
                ab_ok=ab_ok, hinweis=hinweis, glosse=glosse, glosse_da=glosse_da, gh=gh, h_ok=h_ok, gg=gg, g_ok=g_ok)


def _layout_hinten(ix, iy, iw, ih, karte, thema, hilfe):
    _schriften()
    ziel = karte.get("ziel") or "de"
    s_, s_h = _satz(ziel), _satz(hilfe)
    rtl = _rtl(hilfe)
    hn = HINTEN
    t = teile(karte.get("satz")) or (karte.get("satz") or "", "", "")
    bs = bausteine([(t[0], "w", s_.normal), (t[1], "l", s_.fett), (t[2], "w", s_.normal)], ziel, s_)
    raum = _b(s_, " ", s_.normal, 10) / 10
    # Regel + Notiz unten (Hilfssprache)
    regel, regel_da = _hilfstext((thema or {}).get("regel"), hilfe)
    notiz, _ = _hilfstext(karte.get("notiz"), hilfe) if karte.get("notiz") else ("", True)
    text_regel = (regel + ("  ·  " + notiz if notiz else "")).strip()
    hr = hn["regel"]
    r_max_h = ih * 0.30
    s_r = _schrift_fuer(text_regel, s_h, s_)
    rs, r_zeilen, r_ok = _absatz(text_regel, s_r.normal, s_r, iw * hr["w"], r_max_h, ih * hr["schrift"], MIN_PT["regel"],
                                 hr["zeilen"], hr["abstand"], hilfe) if text_regel else (0, [], True)
    r_h = len(r_zeilen) * rs * hr["abstand"]
    r_oben = ih * (1 - hr["unten"]) + r_h                       # pt über iy
    # Satz, Umschrift, Übersetzung im Bereich zwischen Band und Regel
    oben = ih * (1 - hn["oben"])
    unten = r_oben + ih * hr["luft"]
    platz = oben - unten
    hs, hu = hn["satz"], hn["uebersetzung"]
    umschrift = karte.get("umschrift") or ""
    s_lat = _satz("es")                                         # Umschrift immer lateinisch (Poppins)
    ueb, ueb_da = _hilfstext(karte.get("uebersetzung"), hilfe)
    s_u = _schrift_fuer(ueb, s_h, s_)
    ub = bausteine([(ueb, "w", s_u.normal)], hilfe, s_u) if ueb else []
    u_raum = _b(s_u, " ", s_u.normal, 10) / 10
    gross_s, gross_u = ih * hs["gross"], ih * hu["schrift"]
    for _ in range(80):
        s, zeilen, s_ok = umbrechen(bs, raum, iw * hs["w"], platz, gross_s, MIN_PT["satz"], hs["zeilen"], hs["abstand"])
        us, u_ok = _eine_zeile(umschrift, s_lat.normal, s_lat, iw * hs["w"], ih * hn["umschrift"]["schrift"], MIN_PT["umschrift"]) \
            if umschrift else (0, True)
        ts, t_zeilen, t_ok = umbrechen(ub, u_raum, iw * hs["w"], platz, gross_u, MIN_PT["uebersetzung"], hu["zeilen"],
                                       hu["abstand"]) if ub else (0, [], True)
        hoehe = len(zeilen) * s * hs["abstand"] + (us * 1.5 if umschrift else 0) \
            + (len(t_zeilen) * ts * hu["abstand"] + s * 0.35 if t_zeilen else 0)
        if hoehe <= platz + 1e-6 or (gross_s <= 4 and gross_u <= 4):
            break
        if gross_s > MIN_PT["satz"] + 1e-9:                   # erst den Satz, dann die Übersetzung, dann beide verkleinern
            gross_s = max(MIN_PT["satz"], gross_s - 0.5)
        elif gross_u > MIN_PT["uebersetzung"] + 1e-9:
            gross_u = max(MIN_PT["uebersetzung"], gross_u - 0.5)
        else:
            gross_s, gross_u = max(4.0, gross_s - 0.5), max(4.0, gross_u - 0.5)
    ok = s_ok and t_ok and u_ok and hoehe <= platz + 1e-6
    return dict(ziel=ziel, s_=s_, s_h=s_h, s_r=s_r, s_u=s_u, rtl=rtl, ziel_rtl=_rtl(ziel), bs=bs, raum=raum, s=s, zeilen=zeilen, umschrift=umschrift,
                us=us, ub=ub, u_raum=u_raum, ts=ts, t_zeilen=t_zeilen, oben=oben, unten=unten, hoehe=hoehe, ok=ok,
                ueb_da=ueb_da, regel_da=regel_da, rs=rs, r_zeilen=r_zeilen, r_ok=r_ok, r_oben=r_oben, text_regel=text_regel)


# =============================================================================================
# Zeichnen
# =============================================================================================
def zeichne_vorderseite(c, x, y, w, h, karte, thema, hilfe, cfg=None):
    """Vorderseite: Fläche in Stufenfarbe (hell) mit Boden, Abzeichen „B1 · Thema“ mit Piktogramm, weiße Satzfläche
    mit fester Lücke, Gans (motiv) mit Sprechblase: Hinweis (Lernsprache, fett) + Bedeutung (Hilfssprache)."""
    import gans_figur as gf
    cfg = cfg or gl.Konfig()
    ix, iy, iw, ih = _innen(x, y, w, h, cfg)
    lay = _layout_vorn(ix, iy, iw, ih, karte, thema, hilfe)
    st = stufe(karte.get("niveau"))
    rtl, pdf = lay["rtl"], _ist_pdf(c)
    v = VORN
    c.saveState()
    gl._clip_rund(c, ix, iy, iw, ih, cfg)
    gl.farbe(c, st["hell"])
    c.rect(ix, iy, iw, ih, stroke=0, fill=1)
    _boden(c, ix, iy, iw, ih, st["boden"])
    # Abzeichen (RTL rechts) und Sprachkürzel gegenüber
    va = v["abzeichen"]
    ax = ix + iw - iw * va["x"] - lay["aw"] if rtl else ix + iw * va["x"]
    ay = _y(iy, ih, va["y"]) - lay["ah"]
    _zeichne_abzeichen(c, ax, ay, lay["ah"], lay["aw"], lay["ag"], karte.get("niveau"), thema, lay["ziel"], st["farbe"], rtl, pdf)
    kz = (lay["ziel"] or "de").upper() + " › " + (hilfe or "").upper()
    kg = ih * v["kuerzel"]["schrift"]
    gl.farbe(c, st["farbe"])
    c.setFont(gl.F_BOLD, kg)
    ky = ay + lay["ah"] / 2 - kg * 0.36
    (c.drawString if rtl else c.drawRightString)(ix + iw * va["x"] if rtl else ix + iw - iw * va["x"], ky, kz)
    # Satzfläche (mit Schatten) und Satz
    sv = v["satz"]
    sx, sw = ix + iw * sv["x"], iw * sv["w"]
    sy_oben = _y(iy, ih, sv["y"])
    sh = ih * sv["h"]
    gl.farbe(c, st["boden"])
    c.roundRect(sx, sy_oben - sh - ih * 0.018, sw, sh, ih * sv["radius"], stroke=0, fill=1)
    gl.farbe(c, WEISS)
    c.roundRect(sx, sy_oben - sh, sw, sh, ih * sv["radius"], stroke=0, fill=1)
    _zeichne_zeilen(c, lay["zeilen"], lay["s"], sx + sw / 2, sy_oben - sh / 2, sv["abstand"], lay["raum"], lay["s_"], rtl,
                    gl.PAL["text"], pdf, "vorn")
    # Gans und Sprechblase
    vg = v["gans"]
    gh = ih * vg["h"]
    gx = ix + iw - iw * vg["x"] - 0.44 * gh if rtl else ix + iw * vg["x"] + 0.44 * gh
    gy = _y(iy, ih, vg["unten"])
    pose, ausdruck, extras = _motiv(karte)
    extras = tuple(e for e in extras if e != "schild")  # hochgehaltenes Schild ragte in die Satzfläche (G10)
    gf.zeichne(c, gx, gy, gh, pose, ausdruck, extras, gespiegelt=rtl, wasser=True)
    if lay["hinweis"] or lay["glosse"]:
        vb = v["blase"]
        bw, bh = iw * vb["w"], ih * vb["h"]
        bx = ix + iw - iw * vb["x"] - bw if rtl else ix + iw * vb["x"]
        by = _y(iy, ih, vb["y"]) - bh
        spitze = (gx + (-1 if rtl else 1) * 0.5 * gh, gy + 0.8 * gh)
        fuss_x = bx + bw if rtl else bx
        dreieck = [spitze, (fuss_x, by + bh * 0.80), (fuss_x, by + bh * 0.48)]
        r = ih * vb["radius"]
        lw = ih * 0.011
        for modus in ("kontur", "fuell"):
            if modus == "kontur":
                gl.farbe(c, KONTUR)
                gl.farbe(c, KONTUR, stroke=True)
                c.setLineWidth(lw * 2)
                c.setLineJoin(1)
                _pfad(c, dreieck, stroke=1, fill=1)
                c.roundRect(bx, by, bw, bh, r, stroke=1, fill=1)
            else:
                gl.farbe(c, WEISS)
                _pfad(c, dreieck)
                c.roundRect(bx, by, bw, bh, r, stroke=0, fill=1)
        zeilen = [(t, f, g, s, farbe) for t, f, g, s, farbe in
                  ((lay["hinweis"], lay["s_"].fett, lay["gh"], lay["s_"], gl.PAL["text"]),
                   (lay["glosse"], lay["s_g"].normal, lay["gg"], lay["s_g"], gl.PAL["text2"])) if t]
        gesamt = sum(g * 1.25 for _, _, g, _, _ in zeilen)
        oben = by + bh / 2 + gesamt / 2
        for t, f, g, s_, farbe in zeilen:
            oben -= g * 1.25
            gl.farbe(c, farbe)
            tw = _b(s_, t, f, g)
            _schreibe(c, bx + bw / 2 - tw / 2, oben + g * 0.28, t, f, g, s_, pdf)
    c.restoreState()


def _gans_box_seite(ix, iy, iw, ih, boxen, links):
    if not links:
        return gl.gans_box(ix, iy, iw, ih, boxen)
    gespiegelt = [(2 * ix + iw - bx - bw, by, bw, bh) for bx, by, bw, bh in boxen]
    box = gl.gans_box(ix, iy, iw, ih, gespiegelt)
    if not box:
        return None
    x, y, w, h = box
    return 2 * ix + iw - x - w, y, w, h


def zeichne_rueckseite(c, x, y, w, h, karte, thema, hilfe, cfg=None):
    """Rückseite: Fläche wie die Vokabel-Rückseite, oben schmales Stufenband, groß der ganze Satz (Lösung fett + orange
    unterstrichen), Umschrift, Übersetzung (Hilfssprache), unten klein Regel + Notiz, Gans im Teich (weicht dem Text aus)."""
    cfg = cfg or gl.Konfig()
    ix, iy, iw, ih = _innen(x, y, w, h, cfg)
    lay = _layout_hinten(ix, iy, iw, ih, karte, thema, hilfe)
    st = stufe(karte.get("niveau"))
    pdf, rtl = _ist_pdf(c), lay["rtl"]
    hn = HINTEN
    c.saveState()
    gl._clip_rund(c, ix, iy, iw, ih, cfg)
    gl.farbe(c, gl.PAL["bg"])
    c.rect(ix, iy, iw, ih, stroke=0, fill=1)
    bh = ih * hn["band"]["h"]
    gl.farbe(c, st["farbe"])
    c.rect(ix, iy + ih - bh, iw, bh, stroke=0, fill=1)
    g = ih * hn["band"]["schrift"]
    s_z = lay["s_"]
    stufe_t, etikett = _abzeichen(karte.get("niveau"), thema, lay["ziel"])
    r = bh * 0.32
    zr = lay["ziel_rtl"]
    kx = ix + iw - iw * 0.04 - r if zr else ix + iw * 0.04 + r
    zeichne_symbol(c, (thema or {}).get("symbol") or "zahl", kx, iy + ih - bh / 2, r, vorn=WEISS, hinten=st["farbe"])
    gl.farbe(c, WEISS)
    b = iy + ih - bh / 2 - g * 0.36
    t1 = stufe_t + "  ·  "
    w1, w2 = gl._breite(t1, gl.F_BOLD, g), _b(s_z, etikett, s_z.fett, g)
    c.setFont(gl.F_BOLD, g)
    if zr:
        x1 = kx - r * 1.6 - w1
        c.drawString(x1, b, t1)
        _schreibe(c, x1 - w2, b, etikett, s_z.fett, g, s_z, pdf)
    else:
        x1 = kx + r * 1.6
        c.drawString(x1, b, t1)
        _schreibe(c, x1 + w1, b, etikett, s_z.fett, g, s_z, pdf)
    # Satz + Umschrift + Übersetzung: Block mittig im freien Bereich
    cx = ix + iw / 2
    mitte = iy + (lay["oben"] + lay["unten"]) / 2
    oben = mitte + lay["hoehe"] / 2
    hs, hu = hn["satz"], hn["uebersetzung"]
    s = lay["s"]
    boxen = []
    sh = len(lay["zeilen"]) * s * hs["abstand"]
    boxen += _zeichne_zeilen(c, lay["zeilen"], s, cx, oben - sh / 2, hs["abstand"], lay["raum"], s_z, lay["ziel_rtl"],
                             gl.PAL["text"], pdf, "hinten")
    oben -= sh
    if lay["umschrift"]:
        us = lay["us"]
        gl.farbe(c, gl.PAL["text2"])
        s_lat = _satz("es")
        uw = _b(s_lat, lay["umschrift"], s_lat.normal, us)
        _schreibe(c, cx - uw / 2, oben - us * 1.05, lay["umschrift"], s_lat.normal, us, s_lat, pdf)
        boxen.append((cx - uw / 2, oben - us * 1.4, uw, us * 1.4))
        oben -= us * 1.5
    if lay["t_zeilen"]:
        oben -= s * 0.35
        th = len(lay["t_zeilen"]) * lay["ts"] * hu["abstand"]
        boxen += _zeichne_zeilen(c, lay["t_zeilen"], lay["ts"], cx, oben - th / 2, hu["abstand"], lay["u_raum"], lay["s_u"], rtl,
                                 gl.PAL["text2"], pdf, "hinten")
    # Regel + Notiz unten (Akzentstrich in Stufenfarbe)
    if lay["r_zeilen"]:
        hr = hn["regel"]
        rs = lay["rs"]
        rx = ix + iw * hr["x"]
        rw = iw * hr["w"]
        b = iy + lay["r_oben"] - rs * 0.95
        breite = max(_b(lay["s_r"], z, lay["s_r"].normal, rs) for z in lay["r_zeilen"])
        strich_x = ix + iw - iw * hr["x"] + rs * 0.2 if rtl else rx - rs * 0.55
        gl.farbe(c, st["farbe"], stroke=True)
        c.setLineWidth(max(1.0, rs * 0.22))
        c.setLineCap(1)
        c.line(strich_x, iy + lay["r_oben"] - rs * 0.1, strich_x, iy + lay["r_oben"] - len(lay["r_zeilen"]) * rs * hr["abstand"] + rs * 0.15)
        gl.farbe(c, gl.PAL["text"])
        for z in lay["r_zeilen"]:
            zw = _b(lay["s_r"], z, lay["s_r"].normal, rs)
            _schreibe(c, ix + iw - iw * hr["x"] - zw if rtl else rx, b, z, lay["s_r"].normal, rs, lay["s_r"], pdf)
            b -= rs * hr["abstand"]
        bx = ix + iw - iw * hr["x"] - breite if rtl else rx
        boxen.append((bx - rs, iy + lay["r_oben"] - len(lay["r_zeilen"]) * rs * hr["abstand"] - rs * 0.3, min(breite, rw) + rs * 1.2,
                      len(lay["r_zeilen"]) * rs * hr["abstand"] + rs * 0.4))
    box = _gans_box_seite(ix, iy, iw, ih, boxen, links=rtl)
    if box:
        if rtl:
            c.saveState()
            c.translate(2 * box[0] + box[2], 0)
            c.scale(-1, 1)
            gl.zeichne_gans(c, *box)
            c.restoreState()
        else:
            gl.zeichne_gans(c, *box)
    c.restoreState()


# =============================================================================================
# Prüfung, Vorschau, Maße
# =============================================================================================
def passt(karte, thema, hilfe, cfg=None):
    """Meldungen für Inhalte und Editor (leer = alles passt): Lücke, Platz vorn/hinten, Sprechblase, Regel, Abzeichen,
    fehlende Hilfssprache, Zeichen außerhalb der Schrift."""
    cfg = cfg or gl.Konfig()
    w, h = cfg.b * mm, cfg.h * mm
    ix, iy, iw, ih = _innen(0, 0, w, h, cfg)
    aus = []
    if not teile(karte.get("satz")):
        aus.append(meldung("g_luecke"))
    v = _layout_vorn(ix, iy, iw, ih, karte, thema, hilfe)
    hi = _layout_hinten(ix, iy, iw, ih, karte, thema, hilfe)
    if not v["satz_ok"]:
        aus.append(meldung("g_satz_zu_lang", pt=f"{MIN_PT['satz']:g}"))
    if not hi["ok"]:
        aus.append(meldung("g_rueckseite_zu_lang"))
    if not v["h_ok"]:
        aus.append(meldung("g_hinweis_zu_lang", pt=f"{MIN_PT['hinweis']:g}"))
    if not v["g_ok"]:
        aus.append(meldung("g_glosse_zu_lang", pt=f"{MIN_PT['glosse']:g}"))
    regel, _ = _hilfstext((thema or {}).get("regel"), hilfe)
    if not hi["r_ok"] or len(regel) > 140:
        aus.append(meldung("g_regel_zu_lang", pt=f"{MIN_PT['regel']:g}"))
    if not v["ab_ok"]:
        aus.append(meldung("g_etikett_zu_lang"))
    hilfe_name = hilfe.upper() if hilfe else "?"
    try:
        import sprachen
        hilfe_name = sprachen.name(hilfe, gl.sprache()) if hilfe in sprachen.SPRACHEN else \
            gl.text_in(L("Deutsch", "German", "alemán")) if hilfe == "de" else hilfe_name
    except Exception:  # noqa: BLE001
        pass
    for feld, da in (("glosse", v["glosse_da"] or not karte.get("glosse")), ("uebersetzung", hi["ueb_da"]),
                     ("regel", hi["regel_da"])):
        if not da:
            aus.append(meldung("g_hilfe_fehlt", stufe="hinweis", hilfe=hilfe_name, feld=FELD[feld]))
    fehlend = set()
    for s_, texte in ((v["s_"], [karte.get("satz") or "", karte.get("hinweis") or "", (thema or {}).get("etikett") or ""]),
                      (_satz("es"), [karte.get("umschrift") or ""]),
                      (v["s_g"], [v["glosse"]]), (hi["s_r"], [hi["text_regel"]]),
                      (hi["s_u"], [_hilfstext(karte.get("uebersetzung"), hilfe)[0]])):
        if s_.voll:
            for t in texte:
                fehlend.update(z for z in s_.fehlende_zeichen(t) if z not in "[]" + PFEIL)
    if fehlend:
        aus.append(meldung("g_zeichen", zeichen=" ".join(sorted(fehlend))))
    return aus


def cache_schluessel(karte, thema, hilfe, seite, breite, cfg=None):
    cfg = cfg or gl.Konfig()
    roh = json.dumps(dict(k=karte, t=thema, h=hilfe, s=seite, b=breite, std=STANDARD, gl=gl.VERSION,
                          f=(cfg.b, cfg.h, cfg.rand, cfg.radius)), sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(roh.encode("utf-8")).hexdigest()[:24]


def bild(karte, thema, hilfe, seite="vorn", breite=600, cfg=None):
    """Kartenseite (Endformat, ohne Beschnitt) als Pillow-Bild: pypdfium2, sonst die Leinwand."""
    cfg = cfg or gl.Konfig()
    w, h = cfg.b * mm, cfg.h * mm
    dpi = breite * 72 / w
    zeichne = zeichne_vorderseite if seite == "vorn" else zeichne_rueckseite
    try:
        import pypdfium2 as pdfium
    except Exception:  # noqa: BLE001 – Web-App oder gesperrte DLL
        import leinwand
        lw = leinwand.Leinwand(w, h, dpi)
        gl.farbe(lw, WEISS)
        lw.rect(0, 0, w, h, stroke=0, fill=1)
        zeichne(lw, 0, 0, w, h, karte, thema, hilfe, cfg)
        return lw.bild_fertig()
    puffer = io.BytesIO()
    c = rl_canvas.Canvas(puffer, pagesize=(w, h))
    gl.farbe(c, WEISS)
    c.rect(0, 0, w, h, stroke=0, fill=1)
    zeichne(c, 0, 0, w, h, karte, thema, hilfe, cfg)
    c.showPage()
    c.save()
    pdf = pdfium.PdfDocument(puffer.getvalue())
    try:
        return pdf[0].render(scale=dpi / 72).to_pil().convert("RGB")
    finally:
        pdf.close()


def png(karte, thema, hilfe, seite="vorn", breite=600, cache_dir=None, cfg=None):
    """PNG-Bytes einer Kartenseite; Zwischenspeicher <cache_dir>/grammatik-<schlüssel>.png (Standard ausgabe/.cache)."""
    ordner = Path(cache_dir) if cache_dir else HIER / "ausgabe" / ".cache"
    pfad = ordner / f"grammatik-{cache_schluessel(karte, thema, hilfe, seite, breite, cfg)}.png"
    if pfad.is_file():
        return pfad.read_bytes()
    aus = io.BytesIO()
    bild(karte, thema, hilfe, seite, breite, cfg).save(aus, "PNG", compress_level=6)
    daten = aus.getvalue()
    try:
        ordner.mkdir(parents=True, exist_ok=True)
        tmp = pfad.with_suffix(".tmp")
        tmp.write_bytes(daten)
        tmp.replace(pfad)
    except OSError:
        pass
    return daten


def masse():
    """Alle Maße als Anteile der Innenfläche (y von oben), Farben, Lücke (em), Mindestgrößen (pt) – für die HTML-Karte."""
    cfg = gl.Konfig()
    return json.loads(json.dumps(dict(standard=STANDARD, format_mm=[cfg.b, cfg.h], rand_mm=cfg.rand, radius_mm=cfg.radius,
                                      vorn=VORN, hinten=HINTEN, luecke=LUECKE, stufen=STUFEN, min_pt=MIN_PT,
                                      symbole=list(SYMBOLE), farben=dict(text=gl.PAL["text"], text2=gl.PAL["text2"],
                                                                         rueckseite=gl.PAL["bg"], kontur=KONTUR))))


def lies_beispiele(pfad=None):
    """Eingebaute Beispielkarten (beispiel-grammatik.json) → (Paket, {thema_id: Thema})."""
    daten = json.loads(Path(pfad or HIER / "beispiel-grammatik.json").read_text(encoding="utf-8"))
    return daten, {t["id"]: t for t in daten.get("themen", [])}
