#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ME GOOS-TA DEUTSCH – Grammatikkarten: Format, Prüfung, Speicher, Pakete                   Version 3.0 (01.12.2026)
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
    paket_laden(projekt, id)   Paket von der Webseite (Index signiert → SHA-256 → Paket-Signatur) installieren (seit G05)
    index_laden / angebot      Angebot der Webseite holen bzw. zuletzt geholtes lesen (grammatik/angebot.json)
    einspielen(projekt, bytes) Datei: signierte Paket-ZIP installieren, sonst als eigene Karten (Vorschau/übernehmen)
    export_eigene(projekt)     eigene Karten als ZIP zum Teilen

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
if __name__ == "__main__":                       # als Lauf gestartet: eingebettetes Python (._pth) kennt den eigenen Ordner nicht
    import sys
    if str(HIER) not in sys.path:
        sys.path.insert(0, str(HIER))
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
        if not isinstance(m["pose"], str) or m["pose"] not in POSEN:
            raise GrammatikFehler("motiv", feld="motiv.pose")
        aus["pose"] = m["pose"]
    if m.get("ausdruck") is not None:
        if not isinstance(m["ausdruck"], str) or m["ausdruck"] not in AUSDRUECKE:
            raise GrammatikFehler("motiv", feld="motiv.ausdruck")
        aus["ausdruck"] = m["ausdruck"]
    ex = m.get("extras") or []
    if not isinstance(ex, list) or len(ex) > MAX_EXTRAS or any(not isinstance(e, str) or e not in EXTRAS for e in ex) \
            or len(set(ex)) != len(ex):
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
    if not isinstance(hilfen, list) or not hilfen or not all(isinstance(h, str) for h in hilfen) \
            or len(set(hilfen)) != len(hilfen) or ziel in hilfen:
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
    for n in ("angebot.json", "angebot.json.minisig"):  # zuletzt geladenes Angebot der Webseite
        p = ordner(projekt) / n
        if p.is_file() and not p.is_symlink():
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


# =============================================================================================
# Druck und Exporte (seit G07): Auswahl für gans_lernkarten.py --grammatik <wahl> [--hilfe <code>]
# =============================================================================================
RE_DRUCK_WAHL = re.compile(r"(?:(?P<ziel>[a-z]{2,3})-)?(?P<teil>a1|a2|b1|b2|c1|eigene|beispiel|alle)")


def standard_hilfe(ziel, zs="es"):
    """Hilfssprache, wenn keine gewählt ist: „Deutsch lernen“ → Kartensprache, sonst Deutsch."""
    return (zs if zs and zs != "de" else "es") if ziel == "de" else "de"


def druck_auswahl(projekt, wahl, hilfe=None, zs="es", s=None):
    """wahl = [<ziel>-]<a1…c1|eigene|beispiel|alle> (eine Paket-ID wie „de-b1“ ist dasselbe wie Lernsprache + Stufe) →
    dict(ziel, hilfe, teil, tag, karten=[(Karte nur mit Kartenfeldern, Thema)]). Ohne Lernsprache: Deutsch (bzw. die
    Kartensprache, wenn die Hilfssprache Deutsch ist). Nur Karten mit Übersetzung in der Hilfssprache, keine versteckten
    Beispiele; tag = Teil der Dateinamen („de-b1“, mit „_<hilfe>“, wenn nicht die Standard-Hilfssprache)."""
    m = RE_DRUCK_WAHL.fullmatch(str(wahl or "").strip().lower())
    if not m:
        raise GrammatikFehler("auswahl", feld="grammatik")
    zs = zs if zs and zs != "de" else "es"
    ziel = m.group("ziel") or ("de" if hilfe != "de" else zs)
    if ziel not in LERNSPRACHEN:
        raise GrammatikFehler("auswahl", feld="grammatik")
    hilfe = hilfe or standard_hilfe(ziel, zs)
    if hilfe == ziel:
        raise GrammatikFehler("auswahl", feld="hilfe")
    teil = m.group("teil")
    s = s or sammlung(projekt)
    karten = []
    for k in s["karten"]:
        if k["ziel"] != ziel or k.get("versteckt") or hilfe not in (k.get("uebersetzung") or {}):
            continue
        if (teil in NIVEAUS and k["niveau"] != teil) or (teil == "eigene" and k["quelle"] != "eigen") \
                or (teil == "beispiel" and k["quelle"] != "beispiel"):
            continue
        karten.append(({f: v for f, v in k.items() if f in KARTE_FELDER}, thema_fuer(k, s["themen"])))
    karten.sort(key=lambda kt: NIVEAUS.index(kt[0]["niveau"]) if kt[0]["niveau"] in NIVEAUS else 0)
    tag = f"{ziel}-{teil}" + ("" if hilfe == standard_hilfe(ziel) else f"_{hilfe}")
    stand = {p["id"]: p["pruefung"] for p in s["pakete"]}
    pruefung = {k["id"]: stand.get(k["quelle"], "eigen" if k["quelle"] == "eigen" else "maschinell")
                for k in s["karten"] if k["ziel"] == ziel}
    quellen = {k["id"]: k["quelle"] for k in s["karten"] if k["ziel"] == ziel}
    return dict(ziel=ziel, hilfe=hilfe, teil=teil, tag=tag, karten=karten, pruefung=pruefung, quellen=quellen)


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


# =============================================================================================
# Pakete aus dem Netz und als Datei (seit G05): signierte ZIP mgd-grammatik-<id>.zip, Index auf GitHub Pages
# =============================================================================================
# Webseite: <web_adresse>grammatik/index.json (+ .minisig), grammatik/pakete/<datei>, grammatik/vorschau/<id>.png.
# Netz nur auf Klick (Lauf der Warteschlange: python3 grammatik.py --laden <id> | --index), nur zum Host der web_adresse.
# Prüfung: Signatur des Index (Kommentar KOMMENTAR_INDEX) → SHA-256 + Größe der ZIP aus dem Index → Signatur von paket.json
# in der ZIP (Kommentar nennt id + version, keine vertauschten Pakete) → pruefe_paket → installieren. Daten, nie Programmcode.
INDEX_ART = "me-goosta-grammatik-index"
INDEX_DATEI, ANGEBOT_DATEI = "index.json", "angebot.json"
KOMMENTAR_INDEX = "me-goos-ta-deutsch grammatik-index"
KOMMENTAR_PAKET = "me-goos-ta-deutsch grammatik {id} v{version}"
ZIP_NAME = "mgd-grammatik-{id}.zip"
ZIP_INHALT = ("paket.json", "paket.json.minisig", "LIESMICH.txt")
MAX_INDEX, MAX_SIG, MAX_ZIP = 256 * 1024, 4096, MAX_PAKET_BYTES + 256 * 1024
MAX_EINTRAEGE = 400
RE_PAKET_ID = re.compile(r"[a-z]{2,3}-(a1|a2|b1|b2|c1)")
RE_TEST_QUELLE = re.compile(r"http://127\.0\.0\.1:\d{2,5}/[A-Za-z0-9._/-]*")
ZEITLIMIT = 60
LIESMICH = """Me Goos-ta Deutsch – Grammatikkarten · Grammar cards · Cartas de gramática
=============================================================================

DE  Paket {id} (Version {version}, {karten} Karten). Einspielen: Me Goos-ta Deutsch öffnen → 🧩 Grammatik →
    „Paket einspielen …“ → diese ZIP-Datei wählen (nicht entpacken). Die Signatur (paket.json.minisig) zeigt, dass
    das Paket von Me Goos-ta Deutsch stammt. Lizenz MIT · © Eine Gans namens Lukas.

EN  Pack {id} (version {version}, {karten} cards). To add it: open Me Goos-ta Deutsch → 🧩 Grammar →
    “Add pack …” → pick this ZIP file (don’t unzip it). The signature (paket.json.minisig) shows the pack
    comes from Me Goos-ta Deutsch. MIT License · © Eine Gans namens Lukas.

ES  Paquete {id} (versión {version}, {karten} cartas). Para añadirlo: abre Me Goos-ta Deutsch → 🧩 Gramática →
    «Añadir paquete …» → elige este archivo ZIP (sin descomprimirlo). La firma (paket.json.minisig) muestra que
    el paquete viene de Me Goos-ta Deutsch. Licencia MIT · © Eine Gans namens Lukas.
"""
LIESMICH_EIGENE = """Me Goos-ta Deutsch – eigene Grammatikkarten · own grammar cards · cartas de gramática propias
=============================================================================================

DE  {karten} eigene Karten zum Teilen. Einspielen: 🧩 Grammatik → „Paket einspielen …“ → diese ZIP-Datei wählen.
EN  {karten} own cards to share. To add them: 🧩 Grammar → “Add pack …” → pick this ZIP file.
ES  {karten} cartas propias para compartir. Para añadirlas: 🧩 Gramática → «Añadir paquete …» → elige este ZIP.
"""


def _t(de, en, es):
    s = (os.environ.get("MGD_SPRACHE") or "en")[:2].lower()
    return {"en": en, "es": es}.get(s, de)


def web_adresse():
    """Adresse der Handy-App/Webseite (web_adresse.txt, https, endet auf /) oder ""."""
    try:
        z = (HIER / "web_adresse.txt").read_text(encoding="utf-8").strip().splitlines()
    except OSError:
        return ""
    a = z[0].strip() if z else ""
    return a if a.startswith("https://") and a.endswith("/") else ""


def quelle():
    """Basis der Pakete: <web_adresse>grammatik/. Nur automatische Tests dürfen MGD_GRAMMATIK_QUELLE (http://127.0.0.1)."""
    test = os.environ.get("MGD_GRAMMATIK_QUELLE", "")
    if RE_TEST_QUELLE.fullmatch(test) and test.endswith("/"):
        return test
    import sys
    if sys.platform == "emscripten":                 # Handy-App (seit G07): dieselbe Herkunft wie die App selbst
        b = _app_basis()
        if b:
            return b + "grammatik/"
    a = web_adresse()
    if not a:
        raise GrammatikFehler("netz_adresse")
    return a + "grammatik/"


def _app_basis():
    """Web-App: Ordner der App (aus der Adresse des Web-Workers, z. B. https://…/me-goos-ta-deutsch/) – nur https oder der
    lokale Test-Server http://127.0.0.1:<port>/…; sonst "" (dann gilt web_adresse.txt)."""
    try:
        import js                                    # nur in Pyodide
        href = str(js.location.href).split("?")[0].split("#")[0]
    except Exception:  # noqa: BLE001
        return ""
    basis = href.rsplit("/", 1)[0] + "/"
    return basis if basis.startswith("https://") or RE_TEST_QUELLE.fullmatch(basis) else ""


def _signatur():
    import sys
    if str(HIER) not in sys.path:                    # eingebettetes Python (._pth): eigener Ordner fehlt im Pfad
        sys.path.insert(0, str(HIER))
    import signatur
    return signatur


def schluessel(q=None):
    """Vertraute Schlüssel (signatur.SCHLUESSEL); MGD_GRAMMATIK_TESTSCHLUESSEL gilt nur zusammen mit einer Test-Quelle."""
    signatur = _signatur()
    test = os.environ.get("MGD_GRAMMATIK_TESTSCHLUESSEL", "")
    if test and not q:
        try:
            q = quelle()
        except GrammatikFehler:
            q = ""
    if test and RE_TEST_QUELLE.fullmatch(q):
        return [("test", *signatur.schluessel_lesen(test))]
    return signatur.vertraut()


def pruefe_signatur(daten, minisig, kommentar, keys=None):
    """→ Schlüssel-ID; sonst GrammatikFehler("signatur")."""
    try:
        signatur = _signatur()
        return signatur.pruefe(daten, minisig, keys if keys is not None else schluessel(), kommentar)["id"]
    except ImportError:
        raise GrammatikFehler("signatur", grund="signatur.py") from None
    except ValueError as e:                          # SignaturFehler
        raise GrammatikFehler("signatur", grund=str(e)) from None


def hole(url, max_bytes, q=None):
    """GET nur zum Host der Quelle (https; Tests: http://127.0.0.1), keine Weiterleitungen, Zertifikat geprüft → Bytes."""
    import urllib.parse
    q = q or quelle()
    a, b = urllib.parse.urlsplit(url), urllib.parse.urlsplit(q)
    test = bool(RE_TEST_QUELLE.fullmatch(q))
    if (a.scheme, a.hostname, a.port) != (b.scheme, b.hostname, b.port) or a.scheme != ("http" if test else "https") \
            or a.username or a.password or a.fragment or a.query or not a.path.startswith(b.path) or ".." in a.path:
        raise GrammatikFehler("netz_adresse")
    import sys
    if sys.platform == "emscripten":                 # Web-App: synchrones XMLHttpRequest im Web-Worker (gleiche Herkunft)
        return _hole_browser(url, max_bytes)
    import urllib.error
    import urllib.request

    class _Keine(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *_a, **_k):
            raise GrammatikFehler("netz_adresse")
    kontexte = [None]
    if not test:
        try:
            import uebersetzer
            kontexte = uebersetzer._ssl_kontexte()
        except Exception:  # noqa: BLE001
            import ssl
            kontexte = [ssl.create_default_context()]
    for i, kontext in enumerate(kontexte):
        handler = [urllib.request.HTTPSHandler(context=kontext)] if kontext else []
        oeffner = urllib.request.build_opener(*handler, _Keine())
        anfrage = urllib.request.Request(url, headers={"User-Agent": "Me-Goos-ta-Deutsch", "Accept-Encoding": "identity"})
        try:
            with oeffner.open(anfrage, timeout=ZEITLIMIT) as r:
                roh = r.read(max_bytes + 1)
        except urllib.error.HTTPError as e:
            raise GrammatikFehler("netz_fehlt" if e.code == 404 else "netz", code=e.code) from None
        except urllib.error.URLError as e:
            grund = getattr(e, "reason", None)
            if isinstance(grund, GrammatikFehler):
                raise grund from None
            if "CERTIFICATE" in str(grund).upper() and i < len(kontexte) - 1:
                continue
            raise GrammatikFehler("netz") from None
        except GrammatikFehler:
            raise
        except (OSError, ValueError):
            if i < len(kontexte) - 1:
                continue
            raise GrammatikFehler("netz") from None
        if len(roh) > max_bytes:
            raise GrammatikFehler("paket_gross", status=413, mb=max(1, max_bytes // (1024 * 1024)))
        return roh
    raise GrammatikFehler("netz")


def _hole_browser(url, max_bytes):
    import js                                        # nur in Pyodide
    x = js.XMLHttpRequest.new()
    x.open("GET", url, False)
    try:
        x.overrideMimeType("text/plain; charset=x-user-defined")   # Bytes als Zeichen 0–255 (auch synchron erlaubt)
    except Exception:  # noqa: BLE001
        pass
    try:
        x.send()
    except Exception:  # noqa: BLE001
        raise GrammatikFehler("netz") from None
    if x.status != 200:
        raise GrammatikFehler("netz_fehlt" if x.status == 404 else "netz", code=x.status)
    text = str(x.responseText)
    if len(text) > max_bytes:
        raise GrammatikFehler("paket_gross", status=413, mb=max(1, max_bytes // (1024 * 1024)))
    return bytes(ord(c) & 0xFF for c in text)


def pruefe_index(d):
    """Index der Webseite streng prüfen → bereinigte Kopie {art, format, erstellt, pakete: [Eintrag]}."""
    if not isinstance(d, dict) or d.get("art") != INDEX_ART or d.get("format") != FORMAT \
            or not isinstance(d.get("pakete"), list) or len(d["pakete"]) > MAX_EINTRAEGE:
        raise GrammatikFehler("index")
    aus = []
    for e in d["pakete"]:
        if not isinstance(e, dict) or not RE_PAKET_ID.fullmatch(str(e.get("id") or "")):
            raise GrammatikFehler("index")
        ziel, niveau = e["id"].rsplit("-", 1)
        if e.get("ziel") != ziel or e.get("niveau") != niveau or ziel not in LERNSPRACHEN:
            raise GrammatikFehler("index")
        hilfen = e.get("hilfen")
        pr = e.get("pruefung") or {}
        if not isinstance(hilfen, list) or not hilfen or any(not isinstance(h, str) or h not in LERNSPRACHEN or h == ziel
                                                             for h in hilfen) or len(set(hilfen)) != len(hilfen) \
                or not isinstance(pr, dict) or set(pr) - set(hilfen) or any(x not in PRUEFSTAND for x in pr.values()):
            raise GrammatikFehler("index")
        zahlen = [e.get(k) for k in ("version", "karten", "themen", "groesse")]
        if any(not isinstance(z, int) or isinstance(z, bool) or z < 0 for z in zahlen) or not 1 <= e["version"] <= 1_000_000 \
                or e["groesse"] > MAX_ZIP or e["karten"] > MAX_KARTEN:
            raise GrammatikFehler("index")
        if e.get("datei") != ZIP_NAME.format(id=e["id"]) or not re.fullmatch(r"[0-9a-f]{64}", str(e.get("sha256") or "")):
            raise GrammatikFehler("index")
        vs = e.get("vorschau") or ""
        if vs and vs != f"vorschau/{e['id']}.png":
            raise GrammatikFehler("index")
        aus.append(dict(id=e["id"], ziel=ziel, niveau=niveau, version=e["version"], hilfen=list(hilfen),
                        pruefung={h: pr.get(h, "maschinell") for h in hilfen}, karten=e["karten"], themen=e["themen"],
                        groesse=e["groesse"], sha256=e["sha256"], datei=e["datei"], vorschau=vs))
    if len({e["id"] for e in aus}) != len(aus):
        raise GrammatikFehler("index")
    return dict(art=INDEX_ART, format=FORMAT, erstellt=str(d.get("erstellt") or "")[:10], pakete=aus)


def index_aus(roh, minisig, keys=None):
    """Index-Bytes + Signatur → geprüfter Index (Signatur Pflicht)."""
    if len(roh) > MAX_INDEX or len(minisig) > MAX_SIG:
        raise GrammatikFehler("index")
    pruefe_signatur(roh, minisig, KOMMENTAR_INDEX, keys)
    try:
        d = json.loads(roh.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        raise GrammatikFehler("index") from None
    return pruefe_index(d)


def index_laden(projekt=None, q=None):
    """Index von der Webseite holen und prüfen; mit projekt als Angebot speichern (grammatik/angebot.json + .minisig)."""
    q = q or quelle()
    roh = hole(q + INDEX_DATEI, MAX_INDEX, q)
    sig = hole(q + INDEX_DATEI + ".minisig", MAX_SIG, q)
    idx = index_aus(roh, sig, schluessel(q))
    if projekt is not None:
        _atomar(ordner(projekt) / (ANGEBOT_DATEI + ".minisig"), sig)
        _atomar(ordner(projekt) / ANGEBOT_DATEI, roh)
    return idx


def angebot(projekt):
    """Zuletzt geladener Index (bei jedem Lesen erneut geprüft) oder None – ohne Netz."""
    p = ordner(projekt) / ANGEBOT_DATEI
    try:
        sig = (ordner(projekt) / (ANGEBOT_DATEI + ".minisig")).read_bytes()
        return copy.deepcopy(_gelesen(p, lambda b: index_aus(b, sig)))
    except (OSError, GrammatikFehler):
        return None


def _zip_lesen(roh):
    """ZIP-Bytes → {name: bytes} der erlaubten Dateien (Größen, Anzahl, keine Pfade) oder None, wenn es keine ZIP ist."""
    import io
    import zipfile
    if len(roh) > MAX_ZIP:
        raise GrammatikFehler("paket_gross", status=413, mb=MAX_ZIP // (1024 * 1024))
    if not roh.startswith(b"PK"):
        return None
    try:
        z = zipfile.ZipFile(io.BytesIO(roh))
    except zipfile.BadZipFile:
        raise GrammatikFehler("paket_kaputt") from None
    with z:
        infos = [i for i in z.infolist() if not i.is_dir() and "__MACOSX" not in i.filename]
        if len(infos) > 10 or sum(i.file_size for i in infos) > MAX_PAKET_BYTES + 64 * 1024:
            raise GrammatikFehler("paket_gross", status=413, mb=MAX_PAKET_BYTES // (1024 * 1024))
        aus = {}
        for i in infos:
            name = i.filename.rsplit("/", 1)[-1]
            if i.filename.count("/") <= 1 and name in ZIP_INHALT + (EIGENE,) and name not in aus:
                try:
                    aus[name] = z.read(i)
                except (zipfile.BadZipFile, OSError, RuntimeError, ValueError):
                    raise GrammatikFehler("paket_kaputt") from None
        return aus


def paket_aus_zip(roh, keys=None):
    """Signierte Paket-ZIP → geprüftes Paket. Signatur Pflicht (Kommentar nennt id und version)."""
    teile = _zip_lesen(roh)
    if not teile or "paket.json" not in teile:
        raise GrammatikFehler("paket_kaputt")
    if "paket.json.minisig" not in teile:
        raise GrammatikFehler("signatur", grund="fehlt")
    d = paket_aus_bytes(teile["paket.json"])
    pruefe_signatur(teile["paket.json"], teile["paket.json.minisig"], KOMMENTAR_PAKET.format(id=d["id"], version=d["version"]),
                    keys)
    return d


def paket_zip_bauen(paket_roh, minisig):
    """Paket-ZIP mit fester Zeit (gleicher Inhalt = gleiche Prüfsumme): paket.json, paket.json.minisig, LIESMICH.txt."""
    import io
    import zipfile
    d = json.loads(paket_roh.decode("utf-8"))
    puffer = io.BytesIO()
    with zipfile.ZipFile(puffer, "w", zipfile.ZIP_DEFLATED) as z:
        for name, daten in (("paket.json", paket_roh), ("paket.json.minisig", minisig),
                            ("LIESMICH.txt", LIESMICH.format(id=d["id"], version=d["version"], karten=len(d["karten"]))
                             .encode("utf-8"))):
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(info, daten)
    return puffer.getvalue()


def paket_laden(projekt, pid, melde=print, q=None):
    """Lädt ein Paket von der Webseite (Index → ZIP), prüft alles und installiert es. → Meta mit alt."""
    if not isinstance(pid, str) or not RE_PAKET_ID.fullmatch(pid):
        raise GrammatikFehler("paket_fehlt", status=404)
    q = q or quelle()
    melde(_t("Frage die Webseite nach den Grammatik-Paketen …", "Asking the website for the grammar packs …",
             "Consultando el sitio web por los paquetes de gramática …"))
    idx = index_laden(projekt, q)
    e = next((x for x in idx["pakete"] if x["id"] == pid), None)
    if e is None:
        raise GrammatikFehler("netz_fehlt", status=404)
    kb = max(1, e["groesse"] // 1024)
    melde(_t(f"Lade {e['datei']} ({kb} KB) …", f"Downloading {e['datei']} ({kb} KB) …", f"Descargando {e['datei']} ({kb} KB) …"))
    roh = hole(q + "pakete/" + e["datei"], e["groesse"], q)
    if len(roh) != e["groesse"] or hashlib.sha256(roh).hexdigest() != e["sha256"]:
        raise GrammatikFehler("pruefsumme")
    d = paket_aus_zip(roh, schluessel(q))
    if (d["id"], d["version"]) != (e["id"], e["version"]):
        raise GrammatikFehler("pruefsumme")
    meta = installiere_paket(projekt, d)
    melde(_t(f"Fertig: {len(d['karten'])} Grammatikkarten ({pid.upper()}, Version {d['version']}) sind da.",
             f"Done: {len(d['karten'])} grammar cards ({pid.upper()}, version {d['version']}) are here.",
             f"Listo: {len(d['karten'])} cartas de gramática ({pid.upper()}, versión {d['version']}) ya están aquí."))
    return meta


def _als_eigene(d):
    """Karten eines (unsignierten) Pakets → eigene Karten (IDs fest aus der Paket-ID abgeleitet: erneutes Einspielen ersetzt)."""
    def h(t, n):
        return hashlib.sha256(t.encode("utf-8")).hexdigest()[:n]
    tmap = {t["id"]: dict(t, id="t-eigen-" + h(d["id"] + "/" + t["id"], 8)) for t in d["themen"]}
    karten = [dict(k, id="g-eigen-" + h(k["id"], 12), thema=tmap[k["thema"]]["id"]) for k in d["karten"]]
    return dict(art=ART_EIGENE, format=FORMAT, themen=list(tmap.values()), karten=karten)


def einspielen(projekt, roh, speichern=False, sichere=None):
    """Datei aus „Paket einspielen …“: signierte Paket-ZIP → installieren ({art: "paket", …}). Ohne gültige Signatur (oder
    eigene Karten aus „Eigene exportieren“) → Vorschau {art: "eigene", karten, beispiele, grund}; mit speichern als eigene
    Karten übernehmen (gleiche ID wird ersetzt)."""
    teile = _zip_lesen(roh)
    grund, eig = "export", None
    if teile is None:                                # einzelne JSON-Datei
        teile = {EIGENE if b'"' + ART_EIGENE.encode() + b'"' in roh[:4096] else "paket.json": roh}
    if "paket.json" in teile:
        if "paket.json.minisig" in teile:
            try:
                d = paket_aus_bytes(teile["paket.json"])
                pruefe_signatur(teile["paket.json"], teile["paket.json.minisig"],
                                KOMMENTAR_PAKET.format(id=d["id"], version=d["version"]))
                return dict(art="paket", **installiere_paket(projekt, d))
            except GrammatikFehler as e:
                if e.code != "signatur":
                    raise
                grund = "signatur_falsch"
        else:
            grund = "ohne_signatur"
        eig = _als_eigene(paket_aus_bytes(teile["paket.json"]))
    elif EIGENE in teile:
        try:
            eig = _eigene_aus(teile[EIGENE])
        except (ValueError, UnicodeDecodeError):
            raise GrammatikFehler("paket_kaputt") from None
    if not eig or not eig["karten"]:
        raise GrammatikFehler("paket_kaputt")
    aus = dict(art="eigene", grund=grund, karten=len(eig["karten"]),
               beispiele=[titel(k) for k in eig["karten"][:5]], ziele=sorted({k["ziel"] for k in eig["karten"]}))
    if speichern:
        aus["uebernommen"] = uebernehmen(projekt, json.dumps(eig, ensure_ascii=False).encode("utf-8"), (), sichere)["karten"]
    return aus


def export_eigene(projekt):
    """Eigene Karten als ZIP zum Teilen (eigene.json + LIESMICH.txt) → (Bytes, Anzahl)."""
    import io
    import zipfile
    d = eigene(projekt)
    if not d["karten"]:
        raise GrammatikFehler("keine_eigenen", status=404)
    puffer = io.BytesIO()
    with zipfile.ZipFile(puffer, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(EIGENE, json.dumps(dict(art=ART_EIGENE, format=FORMAT, themen=d["themen"], karten=d["karten"]),
                                      ensure_ascii=False, indent=1))
        z.writestr("LIESMICH.txt", LIESMICH_EIGENE.format(karten=len(d["karten"])))
    return puffer.getvalue(), len(d["karten"])


def _fehler_text(e):
    t = {"netz": ("Die Webseite ist gerade nicht erreichbar – prüf das Internet und versuch es gleich noch einmal.",
                  "The website can’t be reached right now – check the internet and try again in a moment.",
                  "El sitio web no responde ahora; revisa el internet y vuelve a intentarlo en un momento."),
         "netz_fehlt": ("Dieses Paket liegt (noch) nicht auf der Webseite.", "This pack isn’t on the website (yet).",
                        "Este paquete (todavía) no está en el sitio web."),
         "netz_adresse": ("Unerwartete Adresse – die Gans lädt nur von der eigenen Webseite. Nichts geändert.",
                          "Unexpected address – the goose only downloads from its own website. Nothing changed.",
                          "Dirección inesperada: el ganso solo descarga de su propio sitio web. No se cambió nada."),
         "signatur": ("Achtung: Die Signatur passt nicht zum Schlüssel von Me Goos-ta Deutsch – so ein Paket übernimmt die "
                      "Gans nicht. Nichts geändert.", "Heads-up: the signature doesn’t match the Me Goos-ta Deutsch key – the "
                      "goose won’t take a pack like that. Nothing changed.", "Atención: la firma no coincide con la clave "
                      "de Me Goos-ta Deutsch; el ganso no acepta un paquete así. No se cambió nada."),
         "pruefsumme": ("Prüfsumme stimmt nicht – Datei beschädigt oder verändert. Nichts geändert.",
                        "Checksum mismatch – file damaged or altered. Nothing changed.",
                        "La suma de verificación no coincide: archivo dañado o alterado. No se cambió nada.")}
    return _t(*t.get(e.code, ("Das Paket passt so nicht – nichts geändert.", "The pack doesn’t fit like this – nothing "
                              "changed.", "El paquete no encaja así; no se cambió nada.")))


def main(argv=None):
    """python3 grammatik.py --index --projekt <ordner> | --laden <ziel>-<stufe> --projekt <ordner> (Lauf der Warteschlange)."""
    import argparse
    ap = argparse.ArgumentParser(description="Me Goos-ta Deutsch – Grammatik-Pakete laden (nur von der eigenen Webseite)")
    ap.add_argument("--index", action="store_true", help="Angebot der Webseite holen (index.json, signiert)")
    ap.add_argument("--laden", metavar="ID", help="Paket laden und installieren, z. B. de-b2")
    ap.add_argument("--projekt", required=True, help="Projektordner (dort liegt grammatik/)")
    a = ap.parse_args(argv)
    try:
        if a.laden:
            paket_laden(a.projekt, a.laden)
        else:
            print(_t("Frage die Webseite nach den Grammatik-Paketen …", "Asking the website for the grammar packs …",
                     "Consultando el sitio web por los paquetes de gramática …"))
            idx = index_laden(a.projekt)
            print(_t(f"Fertig: {len(idx['pakete'])} Pakete im Angebot.", f"Done: {len(idx['pakete'])} packs available.",
                     f"Listo: {len(idx['pakete'])} paquetes disponibles."))
    except GrammatikFehler as e:
        print("✕ " + _fehler_text(e))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
