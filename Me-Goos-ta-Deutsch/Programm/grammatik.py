#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ME GOOS-TA DEUTSCH – Grammatikkarten: Format, Prüfung, Speicher                     Version 2.6 (18.11.2026)
=============================================================================================
Grammatikkarten sind eine eigene Kartenart (Tool „grammatik“, SPEC „Grammatikkarten“) mit eigenem Speicher – nie in
karten.csv. Nur Standardbibliothek; läuft auch in der Web-App (ohne Nebenläufigkeit, ohne Unterprozesse).

    pruefe_karte(k) / pruefe_thema(t) / pruefe_paket(d)   strenge Prüfung → bereinigte Kopie oder GrammatikFehler
    sammlung(projekt)          Beispiele + installierte Pakete + eigene Karten → {themen, karten, pakete, eigene}
    liste(projekt, ziel, hilfe) Karten einer Richtung (Lernsprache ziel, Hilfssprache hilfe)
    speichere_eigene / loesche_eigene   eigene Karten in <projekt>/grammatik/eigene.json (atomar)
    installiere_paket / entferne_paket  geprüfte Pakete in <projekt>/grammatik/pakete/<id>.json
    lernkarten(projekt)        Karten für lernen.py (art "g", eine je Hilfssprache)
    pruefwert(karte, hilfe)    ändert sich, sobald Satz, Lösung oder Übersetzung sich ändern

Karte  {"id", "ziel", "niveau", "thema", "satz" (genau ein "[…]" = Lösung), "hinweis", "glosse" {hilfe},
        "uebersetzung" {hilfe}, "notiz" {hilfe}, "umschrift", "auch" [...], "motiv" {"pose", "ausdruck", "extras"}}
Thema  {"id", "niveau", "etikett", "symbol", "regel" {hilfe}}
Paket  {"art": "me-goosta-grammatik", "format": 1, "id": "<ziel>-<niveau>", "ziel", "niveau", "version", "hilfen",
        "pruefung" {code: "maschinell"|"muttersprachlich"}, "themen", "karten"}
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import secrets
from pathlib import Path

HIER = Path(__file__).resolve().parent
ART = "me-goosta-grammatik"
ART_EIGENE = "me-goosta-grammatik-eigene"
FORMAT = 1
ORDNER_NAME = "grammatik"
EIGENE = "eigene.json"
NIVEAUS = ("a1", "a2", "b1", "b2", "c1")
SYMBOLE = ("zeit", "ort", "fall", "stellung", "verbindung", "form", "wunsch", "passiv", "frage", "vergleich",
           "hoeflichkeit", "zahl")
PRUEFSTAND = ("maschinell", "muttersprachlich")
MAX = dict(satz=200, hinweis=60, glosse=80, uebersetzung=240, notiz=160, umschrift=240, auch=60, etikett=40, regel=140)
MAX_AUCH, MAX_EXTRAS = 5, 4
MAX_KARTEN, MAX_THEMEN, MAX_EIGENE = 1000, 200, 5000
MAX_PAKET_BYTES = 2 * 1024 * 1024
KARTE_FELDER = {"id", "ziel", "niveau", "thema", "satz", "hinweis", "glosse", "uebersetzung", "notiz", "umschrift", "auch",
                "motiv"}
THEMA_FELDER = {"id", "niveau", "etikett", "symbol", "regel"}
PAKET_FELDER = {"art", "format", "id", "ziel", "niveau", "version", "hilfen", "pruefung", "themen", "karten"}
RE_THEMA = re.compile(r"[a-z0-9][a-z0-9-]{2,59}")
RE_EIGENE_ID = re.compile(r"g-eigen-[0-9a-f]{12}")
RE_EIGENES_THEMA = re.compile(r"t-eigen-[0-9a-f]{8}")
RE_STEUER = re.compile(r"[\x00-\x1f\x7f-\x9f  ]")
RE_SATZ = re.compile(r"[^\[\]]*\[([^\[\]]+)\][^\[\]]*")
FORMEL = ("=", "+", "-", "@")                    # Tabellenformeln (CSV-Export) – nie am Anfang eines Textes …
RE_ENDUNG = re.compile(r"-\w", re.UNICODE)       # … außer Endungen wie „-ría“, „-t“ (Bindestrich vor einem Buchstaben)

try:
    import sprachen
    KARTENSPRACHEN = tuple(sprachen.SPRACHEN)
except ImportError:                              # Testkopie ohne sprachen.py
    KARTENSPRACHEN = ("es", "en")
LERNSPRACHEN = ("de",) + tuple(c for c in KARTENSPRACHEN if c != "de")

try:
    import gans_figur
    POSEN, AUSDRUECKE, EXTRAS = gans_figur.POSEN, tuple(gans_figur.AUSDRUECKE), gans_figur.EXTRAS
except ImportError:
    POSEN, AUSDRUECKE, EXTRAS = ("zeigen",), ("froh",), ()


class GrammatikFehler(Exception):
    """Fehler mit Code für die Oberfläche (gans_ui übersetzt ihn über TEXTE „gr_<code>“); feld = betroffenes Feld."""
    def __init__(self, code, status=400, **werte):
        super().__init__(f"{code} {werte}")
        self.code, self.status, self.werte = code, status, werte


# =============================================================================================
# Prüfung
# =============================================================================================
def _text(wert, feld, pflicht=False):
    if wert is None or wert == "":
        if pflicht:
            raise GrammatikFehler("fehlt", feld=feld)
        return ""
    if not isinstance(wert, str):
        raise GrammatikFehler("ungueltig", feld=feld)
    t = wert.strip()
    if not t:
        if pflicht:
            raise GrammatikFehler("fehlt", feld=feld)
        return ""
    if RE_STEUER.search(t):
        raise GrammatikFehler("zeichen", feld=feld)
    if t.startswith(FORMEL) and not (RE_ENDUNG.match(t) and not t[1].isdigit()):
        raise GrammatikFehler("formel", feld=feld)
    grenze = MAX[feld.split(".")[0]]
    if len(t) > grenze:
        raise GrammatikFehler("zu_lang", feld=feld, max=grenze)
    return t


def _code(c, feld):
    if c not in LERNSPRACHEN:
        raise GrammatikFehler("sprache", feld=feld)
    return c


def _je_sprache(wert, feld, ziel, pflicht=False):
    """{hilfe: Text} – Hilfssprachen gültig und nie die Lernsprache; leere Texte fallen weg."""
    if wert is None:
        wert = {}
    if not isinstance(wert, dict) or len(wert) > len(LERNSPRACHEN):
        raise GrammatikFehler("ungueltig", feld=feld)
    aus = {}
    for c, t in wert.items():
        if not isinstance(c, str) or c == ziel or c not in LERNSPRACHEN:
            raise GrammatikFehler("sprache", feld=f"{feld}.{c}" if isinstance(c, str) and len(c) <= 3 else feld)
        t = _text(t, f"{feld}.{c}")
        if t:
            aus[c] = t
    if pflicht and not aus:
        raise GrammatikFehler("fehlt", feld=feld)
    return aus


def _niveau(n, feld="niveau"):
    n = str(n or "").lower()
    if n not in NIVEAUS:
        raise GrammatikFehler("niveau", feld=feld)
    return n


def loesung(satz):
    """Text in der Lücke ("" wenn der Satz nicht genau eine Lücke hat)."""
    m = RE_SATZ.fullmatch(str(satz or ""))
    return m.group(1).strip() if m else ""


def satz_teile(satz):
    """"Die Gans [wohnt] hier." → ("Die Gans ", "wohnt", " hier.") oder None."""
    m = RE_SATZ.fullmatch(str(satz or ""))
    if not m or not m.group(1).strip():
        return None
    return satz[:m.start(1) - 1], m.group(1).strip(), satz[m.end(1) + 1:]


def _motiv(m):
    if m is None:
        return {}
    if not isinstance(m, dict) or set(m) - {"pose", "ausdruck", "extras"}:
        raise GrammatikFehler("motiv", feld="motiv")
    aus = {}
    if m.get("pose") is not None:
        if m["pose"] not in POSEN:
            raise GrammatikFehler("motiv", feld="motiv.pose")
        aus["pose"] = m["pose"]
    if m.get("ausdruck") is not None:
        if m["ausdruck"] not in AUSDRUECKE:
            raise GrammatikFehler("motiv", feld="motiv.ausdruck")
        aus["ausdruck"] = m["ausdruck"]
    ex = m.get("extras") or []
    if not isinstance(ex, list) or len(ex) > MAX_EXTRAS or any(e not in EXTRAS for e in ex) or len(set(ex)) != len(ex):
        raise GrammatikFehler("motiv", feld="motiv.extras")
    if ex:
        aus["extras"] = list(ex)
    return aus


def pruefe_karte(k, ziel=None, niveau=None, eigen=False):
    """Eine Karte streng prüfen → bereinigte Kopie. eigen: ID g-eigen-<12 hex> (fehlt sie, wird sie vergeben);
    sonst g-<ziel>-<niveau>-<nnn>. ziel/niveau: müssen zum Paket passen."""
    if not isinstance(k, dict):
        raise GrammatikFehler("ungueltig", feld="karte")
    fremd = set(k) - KARTE_FELDER
    if fremd:
        raise GrammatikFehler("unbekannt", feld=sorted(fremd)[0])
    z = _code(str(k.get("ziel") or ""), "ziel")
    if ziel and z != ziel:
        raise GrammatikFehler("sprache", feld="ziel")
    n = _niveau(k.get("niveau"))
    if niveau in NIVEAUS and n != niveau:
        raise GrammatikFehler("niveau", feld="niveau")
    kid = k.get("id")
    if eigen:
        if kid in (None, ""):
            kid = "g-eigen-" + secrets.token_hex(6)
        if not isinstance(kid, str) or not RE_EIGENE_ID.fullmatch(kid):
            raise GrammatikFehler("id", feld="id")
    elif not isinstance(kid, str) or not re.fullmatch(rf"g-{z}-{n}-\d{{3}}", kid):
        raise GrammatikFehler("id", feld="id")
    thema = k.get("thema")
    if not isinstance(thema, str) or not RE_THEMA.fullmatch(thema):
        raise GrammatikFehler("thema", feld="thema")
    satz = _text(k.get("satz"), "satz", pflicht=True)
    if not satz_teile(satz):
        raise GrammatikFehler("luecke", feld="satz")
    aus = dict(id=kid, ziel=z, niveau=n, thema=thema, satz=satz)
    hinweis = _text(k.get("hinweis"), "hinweis")
    if hinweis:
        aus["hinweis"] = hinweis
    for feld, pflicht in (("glosse", False), ("uebersetzung", True), ("notiz", False)):
        werte = _je_sprache(k.get(feld), feld, z, pflicht)
        if werte:
            aus[feld] = werte
    um = _text(k.get("umschrift"), "umschrift")
    if um:
        aus["umschrift"] = um
    auch = k.get("auch") or []
    if not isinstance(auch, list) or len(auch) > MAX_AUCH:
        raise GrammatikFehler("ungueltig", feld="auch")
    auch = [_text(a, "auch", pflicht=True) for a in auch]
    if auch:
        aus["auch"] = auch
    motiv = _motiv(k.get("motiv"))
    if motiv:
        aus["motiv"] = motiv
    return aus


def pruefe_thema(t, ziel=None, eigen=False):
    if not isinstance(t, dict):
        raise GrammatikFehler("ungueltig", feld="thema")
    fremd = set(t) - THEMA_FELDER
    if fremd:
        raise GrammatikFehler("unbekannt", feld="thema." + sorted(fremd)[0])
    tid = t.get("id")
    if eigen and tid in (None, ""):
        tid = "t-eigen-" + secrets.token_hex(4)
    if not isinstance(tid, str) or not (RE_EIGENES_THEMA if eigen else RE_THEMA).fullmatch(tid):
        raise GrammatikFehler("thema", feld="thema.id")
    sym = t.get("symbol") or "form"
    if sym not in SYMBOLE:
        raise GrammatikFehler("ungueltig", feld="thema.symbol")
    aus = dict(id=tid, niveau=_niveau(t.get("niveau"), "thema.niveau"), etikett=_text(t.get("etikett"), "etikett",
                                                                                      pflicht=True), symbol=sym)
    regel = _je_sprache(t.get("regel"), "regel", ziel)
    if regel:
        aus["regel"] = regel
    return aus


def pruefe_paket(d, beispiel=False):
    """Ein ganzes Paket streng prüfen → bereinigte Kopie (Karten verweisen nur auf eigene Themen, IDs eindeutig)."""
    if not isinstance(d, dict) or d.get("art") != ART or d.get("format") != FORMAT:
        raise GrammatikFehler("paket_fremd")
    fremd = set(d) - PAKET_FELDER
    if fremd:
        raise GrammatikFehler("unbekannt", feld=sorted(fremd)[0])
    ziel = _code(str(d.get("ziel") or ""), "ziel")
    niveau = str(d.get("niveau") or "")
    if not (beispiel and niveau == "beispiel"):
        niveau = _niveau(niveau)
    if d.get("id") != f"{ziel}-{niveau}":
        raise GrammatikFehler("id", feld="id")
    v = d.get("version")
    if not isinstance(v, int) or isinstance(v, bool) or not 1 <= v <= 1_000_000:
        raise GrammatikFehler("ungueltig", feld="version")
    hilfen = d.get("hilfen")
    if not isinstance(hilfen, list) or not hilfen or len(set(hilfen)) != len(hilfen) or ziel in hilfen:
        raise GrammatikFehler("sprache", feld="hilfen")
    for h in hilfen:
        _code(h, "hilfen")
    pruefung = d.get("pruefung") or {}
    if not isinstance(pruefung, dict) or set(pruefung) - set(hilfen) or any(x not in PRUEFSTAND for x in pruefung.values()):
        raise GrammatikFehler("ungueltig", feld="pruefung")
    themen, karten = d.get("themen"), d.get("karten")
    if not isinstance(themen, list) or not isinstance(karten, list) or not karten:
        raise GrammatikFehler("ungueltig", feld="karten")
    if len(themen) > MAX_THEMEN or len(karten) > MAX_KARTEN:
        raise GrammatikFehler("zu_viele", feld="karten", max=MAX_KARTEN)
    th = [pruefe_thema(t, ziel) for t in themen]
    tids = {t["id"] for t in th}
    if len(tids) != len(th):
        raise GrammatikFehler("doppelt", feld="themen")
    ka = [pruefe_karte(k, ziel, None if beispiel else niveau) for k in karten]
    if len({k["id"] for k in ka}) != len(ka):
        raise GrammatikFehler("doppelt", feld="karten")
    if any(k["thema"] not in tids for k in ka):
        raise GrammatikFehler("thema", feld="thema")
    return dict(art=ART, format=FORMAT, id=d["id"], ziel=ziel, niveau=niveau, version=v, hilfen=list(hilfen),
                pruefung={h: pruefung.get(h, "maschinell") for h in hilfen}, themen=th, karten=ka)


def paket_aus_bytes(roh, beispiel=False):
    """JSON-Bytes eines Pakets → geprüftes Paket (Größe, UTF-8, JSON, Format)."""
    if len(roh) > MAX_PAKET_BYTES:
        raise GrammatikFehler("paket_gross", status=413, mb=MAX_PAKET_BYTES // (1024 * 1024))
    try:
        d = json.loads(roh.decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError):
        raise GrammatikFehler("paket_kaputt") from None
    return pruefe_paket(d, beispiel)


def pruefwert(karte, hilfe):
    """Kurzer Prüfwert der Lernkarte <id>|<hilfe>|g: Satz (mit Lösung), weitere Lösungen und Übersetzung."""
    def norm(t):
        return " ".join(str(t or "").split())
    roh = "\x1f".join((norm(karte.get("satz")), "|".join(norm(a) for a in karte.get("auch") or []),
                       norm((karte.get("uebersetzung") or {}).get(hilfe))))
    return hashlib.sha1(roh.encode("utf-8")).hexdigest()[:16]


# =============================================================================================
# Speicher: <projekt>/grammatik/eigene.json und grammatik/pakete/<id>.json (Nutzerdaten)
# =============================================================================================
def ordner(projekt):
    return Path(projekt) / ORDNER_NAME


def eigene_pfad(projekt):
    return ordner(projekt) / EIGENE


def pakete_ordner(projekt):
    return ordner(projekt) / "pakete"


def paket_dateien(projekt):
    """Installierte Paketdateien (für das Deinstallieren des Tools – eigene Karten bleiben)."""
    o = pakete_ordner(projekt)
    return sorted(p for p in o.glob("*.json") if p.is_file() and not p.is_symlink()) if o.is_dir() else []


def _atomar(pfad, daten, sichere=None):
    pfad.parent.mkdir(parents=True, exist_ok=True)
    if sichere and pfad.is_file():
        sichere(pfad)
    tmp = pfad.with_name(pfad.name + ".tmp")
    tmp.write_bytes(daten)
    os.replace(tmp, pfad)


_cache: dict = {}


def _stempel(p):
    try:
        st = p.stat()
        return st.st_size, st.st_mtime_ns
    except OSError:
        return None


def _gelesen(p, fn):
    """JSON-Datei lesen und prüfen (zwischengespeichert je Größe + Änderungszeit); kaputt → None."""
    st = _stempel(p)
    if st is None:
        return None
    c = _cache.get(str(p))
    if c and c[0] == st:
        return c[1]
    try:
        wert = fn(p.read_bytes())
    except (OSError, GrammatikFehler):
        wert = None
    if len(_cache) > 200:
        _cache.clear()
    _cache[str(p)] = (st, wert)
    return wert


def beispiele():
    """Eingebaute Beispielkarten (beispiel-grammatik.json, Paketformat mit niveau „beispiel“)."""
    return _gelesen(HIER / "beispiel-grammatik.json", lambda b: paket_aus_bytes(b, beispiel=True))


def _eigene_aus(roh):
    d = json.loads(roh.decode("utf-8"))
    if not isinstance(d, dict) or d.get("art") != ART_EIGENE:
        raise GrammatikFehler("ungueltig", feld="eigene")
    themen, karten = [], []
    for t in (d.get("themen") or [])[:MAX_THEMEN * 5]:
        try:
            themen.append(pruefe_thema(t, eigen=True))
        except GrammatikFehler:
            pass
    for k in (d.get("karten") or [])[:MAX_EIGENE]:
        try:
            karten.append(pruefe_karte(k, eigen=True))
        except GrammatikFehler:
            pass
    return dict(art=ART_EIGENE, format=FORMAT, themen=themen, karten=karten)


def eigene(projekt):
    """Eigene Karten und Themen (ungültige Einträge fallen beim Lesen weg)."""
    d = None
    try:
        d = _gelesen(eigene_pfad(projekt), _eigene_aus)
    except ValueError:
        d = None
    return copy.deepcopy(d) if d else dict(art=ART_EIGENE, format=FORMAT, themen=[], karten=[])


def pakete(projekt):
    """Installierte Pakete (gültige Dateien), sortiert nach Lernsprache und Stufe."""
    aus = []
    for p in paket_dateien(projekt):
        d = _gelesen(p, paket_aus_bytes)
        if d and p.stem == d["id"]:
            aus.append(d)
    return sorted(aus, key=lambda d: (d["ziel"], NIVEAUS.index(d["niveau"])))


def paket_meta(d):
    return dict(id=d["id"], ziel=d["ziel"], niveau=d["niveau"], version=d["version"], hilfen=d["hilfen"],
                pruefung=d["pruefung"], karten=len(d["karten"]), themen=len(d["themen"]))


def sammlung(projekt):
    """Alles, was es gibt: {themen: {id: Thema}, karten: [Karte + quelle], pakete: [Meta], eigene: Anzahl}. quelle =
    "beispiel", "eigen" oder die Paket-ID. Beispiele zählen nur, solange kein Paket ihrer Lernsprache installiert ist."""
    themen, karten = {}, []
    pk = pakete(projekt)
    mit_paket = {d["ziel"] for d in pk}
    bsp = beispiele()
    for d, quelle in ([(bsp, "beispiel")] if bsp else []) + [(d, d["id"]) for d in pk]:
        for t in d["themen"]:
            themen[t["id"]] = t
        for k in d["karten"]:
            karten.append(dict(k, quelle=quelle, versteckt=quelle == "beispiel" and k["ziel"] in mit_paket))
    e = eigene(projekt)
    for t in e["themen"]:
        themen.setdefault(t["id"], t)
    for k in e["karten"]:
        karten.append(dict(k, quelle="eigen", versteckt=False))
    return dict(themen=themen, karten=karten, pakete=[paket_meta(d) for d in pk], eigene=len(e["karten"]))


def thema_fuer(karte, themen):
    """Thema einer Karte; fehlt es, ein schlichtes Ersatz-Thema (Etikett leer, Symbol „form“)."""
    return themen.get(karte.get("thema")) or dict(id=karte.get("thema") or "", niveau=karte.get("niveau") or "a1",
                                                  etikett="", symbol="form")


def liste(projekt, ziel, hilfe, s=None):
    """Karten einer Richtung: Lernsprache ziel; vollstaendig = Übersetzung in der Hilfssprache vorhanden."""
    s = s or sammlung(projekt)
    return [dict(k, vollstaendig=hilfe in (k.get("uebersetzung") or {})) for k in s["karten"] if k["ziel"] == ziel]


def finde(projekt, kid, s=None):
    s = s or sammlung(projekt)
    k = next((k for k in s["karten"] if k["id"] == kid), None)
    if k is None:
        raise GrammatikFehler("karte_fehlt", status=404)
    return k, thema_fuer(k, s["themen"])


def _schreibe_eigene(projekt, d, sichere=None):
    roh = json.dumps(dict(art=ART_EIGENE, format=FORMAT, themen=d["themen"], karten=d["karten"]), ensure_ascii=False,
                     indent=1).encode("utf-8")
    _atomar(eigene_pfad(projekt), roh, sichere)


def speichere_eigene(projekt, karte, thema=None, sichere=None):
    """Eigene Karte anlegen oder ersetzen (gleiche ID). thema (optional): eigenes Thema anlegen/ändern – die Karte
    verweist dann darauf. → (Karte, Thema)."""
    d = eigene(projekt)
    if isinstance(karte, dict) and karte.get("id") and not RE_EIGENE_ID.fullmatch(str(karte["id"])):
        raise GrammatikFehler("id", feld="id")
    if thema is not None:
        th = pruefe_thema(thema, ziel=(karte or {}).get("ziel") if isinstance(karte, dict) else None, eigen=True)
        karte = dict(karte, thema=th["id"]) if isinstance(karte, dict) else karte
    k = pruefe_karte(karte, eigen=True)
    alt = next((i for i, x in enumerate(d["karten"]) if x["id"] == k["id"]), None)
    if alt is None and len(d["karten"]) >= MAX_EIGENE:
        raise GrammatikFehler("zu_viele", feld="karten", max=MAX_EIGENE)
    if thema is not None:
        d["themen"] = [t for t in d["themen"] if t["id"] != th["id"]] + [th]
    s = sammlung(projekt)
    if k["thema"] not in s["themen"] and not any(t["id"] == k["thema"] for t in d["themen"]):
        raise GrammatikFehler("thema", feld="thema")
    if alt is None:
        d["karten"].append(k)
    else:
        d["karten"][alt] = k
    _schreibe_eigene(projekt, d, sichere)
    return k, next((t for t in d["themen"] if t["id"] == k["thema"]), None) or s["themen"].get(k["thema"])


def loesche_eigene(projekt, kid, sichere=None):
    """Eigene Karte löschen; nicht mehr benutzte eigene Themen fallen mit weg."""
    d = eigene(projekt)
    rest = [k for k in d["karten"] if k["id"] != kid]
    if len(rest) == len(d["karten"]):
        raise GrammatikFehler("karte_fehlt", status=404)
    benutzt = {k["thema"] for k in rest}
    d["karten"], d["themen"] = rest, [t for t in d["themen"] if t["id"] in benutzt]
    _schreibe_eigene(projekt, d, sichere)
    return kid


def installiere_paket(projekt, paket):
    """Geprüftes Paket (dict oder JSON-Bytes) speichern; ersetzt dieselbe ID. → Meta mit alt (vorige Version)."""
    d = paket_aus_bytes(paket) if isinstance(paket, (bytes, bytearray)) else pruefe_paket(paket)
    ziel = pakete_ordner(projekt) / f"{d['id']}.json"
    alt = _gelesen(ziel, paket_aus_bytes) if ziel.is_file() else None
    _atomar(ziel, json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    return dict(paket_meta(d), alt=alt["version"] if alt else None)


def entferne_paket(projekt, pid):
    if not isinstance(pid, str) or not re.fullmatch(r"[a-z]{2,3}-(a1|a2|b1|b2|c1)", pid):
        raise GrammatikFehler("paket_fehlt", status=404)
    p = pakete_ordner(projekt) / f"{pid}.json"
    if not p.is_file() or p.is_symlink():
        raise GrammatikFehler("paket_fehlt", status=404)
    p.unlink()
    return pid


def entferne_alle_pakete(projekt):
    """Deinstallieren des Tools: nur die installierten Pakete (eigene Karten bleiben). → gelöschte Pfade"""
    weg = []
    for p in paket_dateien(projekt):
        p.unlink()
        weg.append(p)
    try:
        pakete_ordner(projekt).rmdir()                  # nur, wenn jetzt leer (nie rekursiv)
    except OSError:
        pass
    return weg


def sicherung(projekt):
    """[(Name in der ZIP, Bytes)] für die Komplettsicherung: grammatik/eigene.json und grammatik/pakete/<id>.json."""
    aus = []
    p = eigene_pfad(projekt)
    if p.is_file() and not p.is_symlink():
        aus.append((f"{ORDNER_NAME}/{EIGENE}", p.read_bytes()))
    for p in paket_dateien(projekt):
        aus.append((f"{ORDNER_NAME}/pakete/{p.name}", p.read_bytes()))
    return aus


def uebernehmen(projekt, eigene_roh=None, pakete_roh=(), sichere=None):
    """Import einer Komplettsicherung: eigene Karten dazu (gleiche ID wird ersetzt, ungültige fallen weg), Pakete
    installieren, wenn sie fehlen oder neuer sind. → {karten, pakete}"""
    n_k = n_p = 0
    if eigene_roh:
        try:
            neu = _eigene_aus(eigene_roh)
        except (ValueError, UnicodeDecodeError, GrammatikFehler):
            neu = None
        if neu and neu["karten"]:
            d = eigene(projekt)
            ids = {t["id"] for t in d["themen"]}
            d["themen"] += [t for t in neu["themen"] if t["id"] not in ids]
            nach_id = {k["id"]: i for i, k in enumerate(d["karten"])}
            for k in neu["karten"]:
                if k["id"] in nach_id:
                    d["karten"][nach_id[k["id"]]] = k
                elif len(d["karten"]) < MAX_EIGENE:
                    d["karten"].append(k)
                else:
                    continue
                n_k += 1
            _schreibe_eigene(projekt, d, sichere)
    da = {d["id"]: d["version"] for d in pakete(projekt)}
    for roh in pakete_roh:
        try:
            d = paket_aus_bytes(roh)
        except GrammatikFehler:
            continue
        if d["version"] > da.get(d["id"], 0):
            installiere_paket(projekt, d)
            da[d["id"]] = d["version"]
            n_p += 1
    return dict(karten=n_k, pakete=n_p)


# =============================================================================================
# Lernen: Karten für lernen.py (Lernkarte <id>|<hilfe>|g)
# =============================================================================================
def titel(karte):
    """Satz mit „…“ statt der Lücke (Meldungen, Listen)."""
    t = satz_teile(karte.get("satz"))
    return f"{t[0]}…{t[2]}" if t else str(karte.get("satz") or "")


def lernkarten(projekt, s=None):
    """[{art "g", bild (= Karten-ID), hilfe, ziel, niveau, quelle, versteckt, pruef, de (Titel), aktiv, nr}] – eine je
    Hilfssprache mit Übersetzung."""
    s = s or sammlung(projekt)
    aus = []
    for nr, k in enumerate(s["karten"]):
        for h in (k.get("uebersetzung") or {}):
            aus.append(dict(art="g", bild=k["id"], hilfe=h, ziel=k["ziel"], niveau=k["niveau"], quelle=k["quelle"],
                            versteckt=k.get("versteckt", False), pruef=pruefwert(k, h), de=titel(k), aktiv=True, nr=nr))
    return aus


def lern_daten(karte, thema, hilfe):
    """Alles, was die Oberfläche für eine g-Lernkarte braucht (HTML-Karte vorn, Lösung hinten, 🔊)."""
    vor, loe, nach = satz_teile(karte["satz"]) or ("", "", "")
    return dict(id=karte["id"], ziel=karte["ziel"], hilfe=hilfe, niveau=karte["niveau"], quelle=karte.get("quelle"),
                thema=dict(id=thema.get("id"), etikett=thema.get("etikett", ""), symbol=thema.get("symbol", "form")),
                vorn=dict(vor=vor, nach=nach, hinweis=karte.get("hinweis", ""),
                          glosse=(karte.get("glosse") or {}).get(hilfe, ""), motiv=karte.get("motiv") or {}),
                loesung=loe, auch=karte.get("auch") or [], loesungssatz=f"{vor}{loe}{nach}",
                uebersetzung=(karte.get("uebersetzung") or {}).get(hilfe, ""),
                regel=(thema.get("regel") or {}).get(hilfe, ""), notiz=(karte.get("notiz") or {}).get(hilfe, ""),
                umschrift=karte.get("umschrift", ""))
