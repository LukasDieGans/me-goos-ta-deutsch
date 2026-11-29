#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Galerie der Grammatikkarten (Auftrag 29.11.2026, G03): je 3 Karten vorn/hinten für de→es, es→de, de→ja, de→ar, de→hi
(alle Stufenfarben) als ein PNG – zum Ansehen des Kartenstandards (grammatik_bild) vor den Inhalten.

    & $py werkstatt\\zeichne_grammatik_galerie.py [Ausgabe.png] [Datenordner mit Sprachpaketen ja/ar/hi]

Ohne Datenordner: %TEMP%\\mgd-e27-sprachen (der Zwischenspeicher des Erweiterungstests E27). Fehlen die Pakete, zeichnet
Poppins (ja/ar/hi dann unvollständig). Standardausgabe: probe\\grammatik_galerie.png.
"""
import copy
import os
import sys
import tempfile
from pathlib import Path

ARBEIT = Path(__file__).resolve().parent.parent
PROGRAMM = ARBEIT / "Me-Goos-ta-Deutsch" / "Programm"
AUS = Path(sys.argv[1]) if len(sys.argv) > 1 else ARBEIT / "probe" / "grammatik_galerie.png"
os.environ["MGD_DATEN"] = sys.argv[2] if len(sys.argv) > 2 else str(Path(tempfile.gettempdir()) / "mgd-e27-sprachen")
sys.path.insert(0, str(PROGRAMM))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import grammatik_bild as gb  # noqa: E402

PAKET, THEMEN = gb.lies_beispiele()
KARTEN = {k["id"]: k for k in PAKET["karten"]}
DE = ["g-de-a1-901", "g-de-a2-903", "g-de-b1-903"]
HILFE = {   # glosse, uebersetzung, regel je Karte (maschinell, nur für die Galerie)
    "ja": [("住む", "ガチョウはベルリンに住んでいます。", "現在形：語幹＋語尾。er/sie/es では -t がつく：wohnen → sie wohnt。"),
           ("食べる", "ガチョウはピザを食べました。", "現在完了：haben/sein＋過去分詞を文末に。AからBへの移動 → sein。"),
           ("〜だろう（仮定）", "お金があれば、ガチョウは旅行するだろう。", "接続法II：願望や非現実。würde＋不定詞；haben → hätte、sein → wäre。")],
    "ar": [("يسكن", "تسكن الإوزة في برلين.", "المضارع: الجذر + النهاية. مع er/sie/es تضاف ‎-t: wohnen → sie wohnt."),
           ("يأكل", "أكلت الإوزة البيتزا.", "Perfekt: haben/sein + اسم المفعول في آخر الجملة. الحركة من مكان إلى آخر → sein."),
           ("لَـ… (الشرط)", "لو كان لدى الإوزة مال، لسافرت.", "Konjunktiv II للأمنيات وغير الواقع: würde + المصدر؛ haben → hätte، sein → wäre.")],
    "hi": [("रहना", "हंस बर्लिन में रहता है।", "वर्तमान काल: धातु + अंत। er/sie/es के साथ -t: wohnen → sie wohnt।"),
           ("खाना", "हंस ने पिज़्ज़ा खाया।", "Perfekt: haben/sein + Partizip II वाक्य के अंत में। A से B जाना → sein।"),
           ("-ता (शर्त)", "अगर हंस के पास पैसे होते, तो वह यात्रा करता।", "Konjunktiv II इच्छा और कल्पना के लिए: würde + Infinitiv; haben → hätte, sein → wäre।")],
}
ES_THEMEN = {
    "es-a1-ser-estar": dict(id="es-a1-ser-estar", niveau="a1", etikett="ser y estar", symbol="form",
                            regel=dict(de="ser: Wesen, Herkunft, Beruf · estar: Ort, Zustand, Gefühl.")),
    "es-b2-preterito": dict(id="es-b2-preterito", niveau="b2", etikett="Pretérito", symbol="zeit",
                            regel=dict(de="Abgeschlossene Handlung mit Zeitangabe (ayer, el lunes …) → Pretérito: comí, fue.")),
    "es-c1-subjuntivo": dict(id="es-c1-subjuntivo", niveau="c1", etikett="Subjuntivo", symbol="wunsch",
                             regel=dict(de="Nach Wunsch oder Gefühl + que folgt der Subjuntivo: quiero que vengas.")),
}
ES_KARTEN = [
    dict(id="g-es-a1-901", ziel="es", niveau="a1", thema="es-a1-ser-estar", satz="La gansa [está] cansada.", hinweis="estar",
         glosse=dict(de="sein (Zustand)"), uebersetzung=dict(de="Die Gans ist müde."), motiv=dict(ausdruck="muede")),
    dict(id="g-es-b2-901", ziel="es", niveau="b2", thema="es-b2-preterito", satz="Ayer la gansa [comió] tacos.", hinweis="comer",
         glosse=dict(de="essen"), uebersetzung=dict(de="Gestern hat die Gans Tacos gegessen."), motiv=dict(ausdruck="verliebt")),
    dict(id="g-es-c1-901", ziel="es", niveau="c1", thema="es-c1-subjuntivo", satz="La gansa quiere que su amiga [venga].",
         hinweis="venir", glosse=dict(de="kommen"), uebersetzung=dict(de="Die Gans möchte, dass ihre Freundin kommt."),
         motiv=dict(pose="winken", ausdruck="froh")),
]


def reihe(hilfe):
    if hilfe == "es→de":
        return [(k, ES_THEMEN[k["thema"]], "de") for k in ES_KARTEN]
    aus = []
    for i, kid in enumerate(DE):
        k, t = copy.deepcopy(KARTEN[kid]), copy.deepcopy(THEMEN[KARTEN[kid]["thema"]])
        if hilfe in HILFE:
            g, u, r = HILFE[hilfe][i]
            k["glosse"][hilfe], k["uebersetzung"][hilfe], t["regel"][hilfe] = g, u, r
        aus.append((k, t, hilfe))
    return aus


def main():
    reihen = [("de › es", reihe("es")), ("es › de", reihe("es→de")), ("de › ja", reihe("ja")), ("de › ar", reihe("ar")),
              ("de › hi", reihe("hi"))]
    breite, rand, kopf = 420, 16, 34
    hoehe = round(breite * 63 / 88)
    blatt = Image.new("RGB", (6 * (breite + rand) + rand + 90, len(reihen) * (hoehe + rand) + rand + kopf), "#5B6B85")
    zug = ImageDraw.Draw(blatt)
    schrift = ImageFont.truetype(str(PROGRAMM / "schrift" / "Poppins-Bold.ttf"), 20)
    for i, t in enumerate(("vorn", "hinten") * 3):
        zug.text((90 + rand + i * (breite + rand) + breite // 2, rand + 4), t, fill="#FFFFFF", font=schrift, anchor="mt")
    for r, (name, karten) in enumerate(reihen):
        y = kopf + rand + r * (hoehe + rand)
        zug.text((rand, y + hoehe // 2), name, fill="#FFFFFF", font=schrift, anchor="lm")
        for k, (karte, thema, hilfe) in enumerate(karten):
            for s, seite in enumerate(("vorn", "hinten")):
                bild = gb.bild(karte, thema, hilfe, seite, breite)
                blatt.paste(bild, (90 + rand + (2 * k + s) * (breite + rand), y))
                for m in gb.passt(karte, thema, hilfe):
                    print(f"{name} {karte['id']}: {m['text']}")
    AUS.parent.mkdir(parents=True, exist_ok=True)
    blatt.save(AUS, optimize=True)
    print(AUS)


if __name__ == "__main__":
    main()
