#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Me Goos-ta Deutsch – Grammatik-Pakete prüfen und bauen (seit G05, Auftrag 29.11.2026)
=====================================================================================
Quellen (Quellbaum, MIT): werkstatt/grammatik/themen/<ziel>.json  {"ziel", "themen": [Thema mit niveau, karten (Soll)]}
                          werkstatt/grammatik/<ziel>/<niveau>.json {"ziel", "niveau", "version", "pruefung" {hilfe: stand},
                                                                    "karten": [Karte]}
Hilfssprachen eines Pakets = Schlüssel von „pruefung“ (Reihenfolge wie dort). Format der Karten/Themen: grammatik.py.
Themenplan (seit G13, Umfang nach Inventar): je Stufe 10–22 Themen, je Thema Soll `karten` (Standard 5; Richtwerte 5/8/10/12),
Summe je Stufe ≤ 200. `karten` bleibt in der Quelle – ins Paket kommt es nicht (3.0 nimmt die Pakete so weiter an).

    python werkstatt/bau_grammatik.py --pruefen [--quelle <ordner>] [--teil]
        alle Quellen: Format, genau eine Lücke, IDs, Doppelte (Sätze), Themenplan (10–22 Themen, Summe ≤ 200), vollständig =
        jedes Thema der Stufe hat genau sein Soll an Karten (--teil: fehlende Karten nur Hinweis, zu viele bleiben Fehler),
        Übersetzung + Regel je Hilfssprache vollständig, grammatik_bild.passt je Hilfssprache (Platz, Zeichen der Schriften)
    python werkstatt/bau_grammatik.py --bauen [<Ziel>] [--quelle <ordner>]
        nur fehlerfreie, vollständige Stufen → <Ziel>/grammatik/ (Standard: grammatik-bau/ im Arbeitsordner, git-ignoriert):
        pakete/mgd-grammatik-<id>.zip (paket.json + .minisig + LIESMICH.txt), vorschau/<id>.png, index.json + .minisig.
        Signiert mit dem Haupt-Schlüssel aus %USERPROFILE%\\MGD-Signatur (wie signiere_release.py).
bau_webapp.py übernimmt einen vorhandenen Bau (grammatik-bau/grammatik → web-app/grammatik, Abschnitt der Download-Seite).
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
ARBEIT = HIER.parent
PROGRAMM = ARBEIT / "Me-Goos-ta-Deutsch" / "Programm"
QUELLE = HIER / "grammatik"
ZIEL = ARBEIT / "grammatik-bau"
THEMEN_MIN, THEMEN_MAX, KARTEN_STANDARD, KARTEN_MAX_THEMA, KARTEN_MAX_STUFE = 10, 22, 5, 30, 200
if str(PROGRAMM) not in sys.path:
    sys.path.insert(0, str(PROGRAMM))

import grammatik as g  # noqa: E402


def _json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def quellen(quelle=QUELLE):
    """→ [(ziel, niveau, Pfad)] aller Stufen-Dateien."""
    quelle = Path(quelle)
    aus = []
    for o in sorted(p for p in quelle.iterdir() if p.is_dir() and p.name != "themen") if quelle.is_dir() else []:
        for n in g.NIVEAUS:
            if (o / f"{n}.json").is_file():
                aus.append((o.name, n, o / f"{n}.json"))
    return aus


def paket_aus_quelle(quelle, ziel, niveau):
    """Quelle einer Stufe + Themen der Lernsprache → Paket (ungeprüft)."""
    quelle = Path(quelle)
    st = _json(quelle / ziel / f"{niveau}.json")
    th = _json(quelle / "themen" / f"{ziel}.json") if (quelle / "themen" / f"{ziel}.json").is_file() else {"themen": []}
    if st.get("ziel") != ziel or st.get("niveau") != niveau or th.get("ziel", ziel) != ziel:
        raise g.GrammatikFehler("sprache", feld="ziel")
    pruefung = st.get("pruefung") or {}
    benutzt = {k.get("thema") for k in st.get("karten") or [] if isinstance(k, dict)}
    themen = [{f: v for f, v in t.items() if f != "karten"} for t in th.get("themen") or []   # Soll bleibt in der Quelle
              if isinstance(t, dict) and t.get("niveau") == niveau and t.get("id") in benutzt]
    return dict(art=g.ART, format=g.FORMAT, id=f"{ziel}-{niveau}", ziel=ziel, niveau=niveau, version=st.get("version"),
                hilfen=list(pruefung), pruefung=pruefung, themen=themen, karten=st.get("karten") or [])


def soll(t, roh=False):
    """Soll-Kartenzahl eines Themas im Themenplan (fehlt → 5; ungültig → 0, roh=True: Wert wie in der Quelle)."""
    s = t.get("karten", KARTEN_STANDARD) if isinstance(t, dict) else KARTEN_STANDARD
    if roh:
        return s
    return s if isinstance(s, int) and not isinstance(s, bool) and 1 <= s <= KARTEN_MAX_THEMA else 0


def themenplan(quelle, ziel, niveau):
    """→ (Themen der Stufe aus themen/<ziel>.json in Reihenfolge, [Fehler des Plans])."""
    p = Path(quelle) / "themen" / f"{ziel}.json"
    th = _json(p) if p.is_file() else {"themen": []}
    plan = [t for t in th.get("themen") or [] if isinstance(t, dict) and t.get("niveau") == niveau]
    fehler = []
    for t in plan:
        s = soll(t, roh=True)
        if not soll(t):
            fehler.append(f"{ziel}/{niveau} Thema {t.get('id')}: Soll „karten“ ungültig ({s!r}, erlaubt 1–{KARTEN_MAX_THEMA})")
    if not THEMEN_MIN <= len(plan) <= THEMEN_MAX:
        fehler.append(f"{ziel}/{niveau}: Themenplan hat {len(plan)} Themen – erlaubt {THEMEN_MIN}–{THEMEN_MAX}")
    summe = sum(soll(t) for t in plan)
    if summe > KARTEN_MAX_STUFE:
        fehler.append(f"{ziel}/{niveau}: Themenplan verlangt {summe} Karten – höchstens {KARTEN_MAX_STUFE} je Paket")
    return plan, fehler


def pruefe_stufe(quelle, ziel, niveau, teil=False):
    """→ (Paket oder None, [Fehler], [Hinweise])."""
    fehler, hinweise = [], []
    try:
        roh = paket_aus_quelle(quelle, ziel, niveau)
        d = g.pruefe_paket(roh)
    except (OSError, ValueError) as e:
        return None, [f"{ziel}/{niveau}: {e}"], []
    except g.GrammatikFehler as e:
        return None, [f"{ziel}/{niveau}: {e.code} {e.werte}"], []
    if len(d["themen"]) != len(roh["themen"]):
        fehler.append(f"{ziel}/{niveau}: Themen doppelt oder ungültig")
    themen = {t["id"]: t for t in d["themen"]}
    plan, planfehler = themenplan(quelle, ziel, niveau)
    fehler += planfehler
    je = {}
    for k in d["karten"]:
        je.setdefault(k["thema"], []).append(k)
    zu_viele = [f"{t['id']} ({len(je.get(t['id'], []))}/{soll(t)})" for t in plan if len(je.get(t["id"], [])) > soll(t)]
    fehlen = [f"{t['id']} ({len(je.get(t['id'], []))}/{soll(t)})" for t in plan if len(je.get(t["id"], [])) < soll(t)]
    if zu_viele:
        fehler.append(f"{ziel}/{niveau}: Soll ≠ Ist – mehr Karten als im Themenplan: {', '.join(zu_viele[:4])}")
    if fehlen:
        (hinweise if teil else fehler).append(
            f"{ziel}/{niveau}: Soll ≠ Ist – {len(d['karten'])} von {sum(soll(t) for t in plan)} Karten; es fehlen Karten bei "
            f"{len(fehlen)} Themen, z. B. {', '.join(fehlen[:4])}")
    saetze = {}
    for k in d["karten"]:
        s = " ".join(k["satz"].lower().split())
        if s in saetze:
            fehler.append(f"{k['id']}: gleicher Satz wie {saetze[s]}")
        saetze.setdefault(s, k["id"])
    for t in d["themen"]:
        for h in d["hilfen"]:
            if h not in (t.get("regel") or {}):
                fehler.append(f"{ziel}/{niveau} Thema {t['id']}: Regel ({h}) fehlt")
    try:
        import grammatik_bild as gb
        import gans_lernkarten as gl
    except ImportError:
        gb = None
    for k in d["karten"]:
        for h in d["hilfen"]:
            if h not in (k.get("uebersetzung") or {}):
                fehler.append(f"{k['id']}: Übersetzung ({h}) fehlt")
                continue
            if gb:
                # Ohne Schriftpaket der Lern- oder Hilfssprache (z. B. CI) lässt sich die Zeichenprüfung nicht machen: Texte der
                # Hilfssprache mit Zeichen der Lernsprache (deutsche Regel mit „чита́ю“) setzt das Programm dann in deren Schrift.
                ohne_schrift = any(c != "de" and not gl.satz(c).voll for c in (ziel, h))
                for m in gb.passt(k, themen[k["thema"]], h):
                    if not (ohne_schrift and m.get("code") == "g_zeichen"):
                        fehler.append(f"{k['id']} ({h}): {m['text']}")
    return d, fehler, hinweise


def pruefen(quelle=QUELLE, teil=False, melde=print):
    """Alle Quellen prüfen → (Zahl der Fehler, {(ziel, niveau): Paket ohne Fehler})."""
    n, gut = 0, {}
    quelle = Path(quelle)
    for ziel, niveau, _ in quellen(quelle):
        d, fehler, hinweise = pruefe_stufe(quelle, ziel, niveau, teil)
        for f in fehler:
            melde("✕ " + f)
        for h in hinweise:
            melde("• " + h)
        n += len(fehler)
        if d and not fehler and not hinweise:
            gut[(ziel, niveau)] = d
        melde(f"{'✓' if d and not fehler else '✕'} {ziel}/{niveau}: {len(d['karten']) if d else 0} Karten, Hilfen "
              f"{', '.join(d['hilfen']) if d else '–'}")
    return n, gut


def _paket_bytes(d):
    return json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def bauen(quelle, ziel, signierer, melde=print, heute=None):
    """Baut alle fehlerfreien, vollständigen Stufen. signierer(daten, kommentar) → .minisig-Bytes. → Index (dict)."""
    import grammatik_bild as gb
    n, gut = pruefen(quelle, melde=melde)
    if n:
        melde(f"Achtung: {n} Fehler – diese Stufen bleiben draußen.")
    out = Path(ziel) / "grammatik"
    (out / "pakete").mkdir(parents=True, exist_ok=True)
    (out / "vorschau").mkdir(parents=True, exist_ok=True)
    eintraege = []
    for (z, niv), d in sorted(gut.items(), key=lambda x: (g.LERNSPRACHEN.index(x[0][0]), g.NIVEAUS.index(x[0][1]))):
        roh = _paket_bytes(d)
        if len(roh) > g.MAX_PAKET_BYTES:
            melde(f"✕ {d['id']}: zu groß ({len(roh)} Bytes)")
            continue
        zip_daten = g.paket_zip_bauen(roh, signierer(roh, g.KOMMENTAR_PAKET.format(id=d["id"], version=d["version"])))
        datei = g.ZIP_NAME.format(id=d["id"])
        (out / "pakete" / datei).write_bytes(zip_daten)
        k = d["karten"][0]
        thema = next(t for t in d["themen"] if t["id"] == k["thema"])
        (out / "vorschau" / f"{d['id']}.png").write_bytes(gb.png(k, thema, d["hilfen"][0], "vorn", 480,
                                                                   cache_dir=Path(ziel) / ".cache"))
        eintraege.append(dict(id=d["id"], ziel=z, niveau=niv, version=d["version"], hilfen=d["hilfen"], pruefung=d["pruefung"],
                              karten=len(d["karten"]), themen=len(d["themen"]), groesse=len(zip_daten),
                              sha256=hashlib.sha256(zip_daten).hexdigest(), datei=datei, vorschau=f"vorschau/{d['id']}.png"))
        melde(f"✓ {datei} ({len(zip_daten) // 1024} KB, Version {d['version']})")
    idx = dict(art=g.INDEX_ART, format=g.FORMAT, erstellt=heute or datetime.date.today().isoformat(), pakete=eintraege)
    roh = json.dumps(idx, ensure_ascii=False, indent=1).encode("utf-8")
    g.pruefe_index(idx)
    (out / "index.json").write_bytes(roh)
    (out / "index.json.minisig").write_bytes(signierer(roh, g.KOMMENTAR_INDEX))
    weg = {e["datei"] for e in eintraege} | {f"{e['id']}.png" for e in eintraege}
    for p in list((out / "pakete").iterdir()) + list((out / "vorschau").iterdir()):   # alte Bauten derselben Stelle
        if p.name not in weg:
            p.unlink()
    melde(f"✓ Index: {len(eintraege)} Pakete → {out}")
    return idx


def lade_bau(ziel=ZIEL):
    """Vorhandenen Bau lesen (für bau_webapp.py): → (Ordner grammatik/, geprüfter Index) oder (None, None)."""
    out = Path(ziel) / "grammatik"
    try:
        idx = g.index_aus((out / "index.json").read_bytes(), (out / "index.json.minisig").read_bytes())
    except (OSError, g.GrammatikFehler):
        return None, None
    for e in idx["pakete"]:
        p = out / "pakete" / e["datei"]
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != e["sha256"]:
            sys.exit(f"Grammatik-Bau unvollständig: {p} fehlt oder passt nicht zum Index – bau_grammatik.py --bauen neu.")
    return out, idx


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--pruefen", action="store_true")
    ap.add_argument("--bauen", nargs="?", const=str(ZIEL), metavar="ZIEL")
    ap.add_argument("--quelle", default=str(QUELLE))
    ap.add_argument("--teil", action="store_true", help="unvollständige Stufen nur als Hinweis")
    a = ap.parse_args(argv)
    if a.bauen:
        if str(HIER) not in sys.path:                          # eingebettetes Python (._pth): eigener Ordner fehlt
            sys.path.insert(0, str(HIER))
        import signiere_release as sr

        def signierer(daten, kommentar):
            sid, seed = sr.privat(sr.ordner_pruefen(sr.STANDARD_ORDNER), "haupt")
            ms = g._signatur().signiere(seed, sid, daten, kommentar, "signature from Me Goos-ta Deutsch grammar key")
            g.pruefe_signatur(daten, ms, kommentar)            # gegen die Schlüssel im Programm
            return ms
        bauen(a.quelle, a.bauen, signierer)
        return 0
    n, gut = pruefen(a.quelle, a.teil)
    print(f"{'✓' if not n else '✕'} {n} Fehler · {len(gut)} Stufen fertig")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
