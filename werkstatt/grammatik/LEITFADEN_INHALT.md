# Leitfaden für Grammatik-Inhalte · Me Goos-ta Deutsch

Gilt für alle fertigen Grammatik-Pakete (`werkstatt/grammatik/`, MIT). Format und Prüfung: `werkstatt/bau_grammatik.py`,
`Programm/grammatik.py`, Zeichnung `Programm/grammatik_bild.py`. Ziel: **mit Spaß lernen** – jede Karte soll auf einen Blick
verständlich sein, ein kleines Erfolgserlebnis bringen und gern auch ein Schmunzeln.

## Aufbau

- **Themen:** `themen/<ziel>.json` – je Stufe (A1 … C1) genau 12 Themen mit `id` `<ziel>-<stufe>-<kurzname>`, `etikett` in der
  Lernsprache (kurz, passt ins Abzeichen), `symbol` (zeit · ort · fall · stellung · verbindung · form · wunsch · passiv · frage ·
  vergleich · hoeflichkeit · zahl) und `regel` je Hilfssprache (**≤ 140 Zeichen**, ein Merksatz mit Mini-Beispiel).
- **Karten:** `<ziel>/<stufe>.json` – je Thema genau **5 Karten von leicht nach schwer** (60 je Stufe), IDs fortlaufend
  `g-<ziel>-<stufe>-001 … 060` in Themenreihenfolge. `version` +1 bei jeder inhaltlichen Änderung einer Stufe.
- **Prüfstand** (`pruefung`): `maschinell`, bis eine muttersprachliche Person die Hilfssprache durchgesehen hat → dann
  `muttersprachlich` (und `version` +1).

## Eine gute Karte

1. **Genau eine Lücke** (`[…]`) und **genau eine richtige Lösung**. Gleichwertig richtige Varianten in `auch` (z. B. `desto`/`umso`,
   `eben`/`halt`). Lässt sich die Lücke auf zwei Arten sinnvoll füllen, den Satz umbauen, bis nur eine passt.
2. **Lücke = das, worum es im Thema geht** (Endung, Artikel, Verbform, Konnektor, Präposition) – nie ein zufälliges Wort.
3. **Hinweis** (`hinweis`, Lernsprache): Grundform oder Stichwort, das zur Lösung führt, ohne sie zu verraten – z. B. `der Hund`,
   `haben`, `Wo? · der Tisch`, `Fragewort`, `je …`. Höchstens ein paar Wörter.
4. **Bedeutung** (`glosse`, Hilfssprache): kurz, was die Lösung bedeutet bzw. leistet (`al perro`, `would`, `¿dónde? → dativo`).
5. **Übersetzung** (`uebersetzung`): natürlich statt wörtlich – so, wie man es wirklich sagen würde.
6. **Wortschatz der Stufe**; A1/A2 kurze Hauptsätze, B2/C1 dürfen länger und formeller sein. Platz prüft `passt()` – ist ein
   Satz zu lang, umformulieren (nie unter die Mindestgrößen).
7. **Alles selbst verfasst:** keine Wortlisten, Sätze oder Beispiele aus Prüfungsunterlagen oder Lehrwerken übernehmen.

## Ton, Gans und Menschen

- Etwa **jede dritte Karte ist eine Gans-Szene** mit kleinem Witz (die Gans wartet auf den Bus, gibt keine Interviews, sammelt
  Gänsefedern …). Nichts Herabsetzendes, Politisches oder Anstößiges; keine Gewalt, keine Krankheit als Pointe.
- **Motiv** (`motiv`) passend zum Satz: `pose` (stehen, schwimmen, sitzen, laufen, zeigen, denken, winken, schlafen), `ausdruck`
  (froh, neutral, staunend, nachdenklich, frech, muede, wuetend, traurig, verliebt) und höchstens 4 `extras` (z. B. tasse, koffer,
  regenschirm, buch, brille, krone, schal, sombrero, kopfhoerer, schild, fliege, doktorhut).
- **Namen aus vielen Kulturen** (Amira, Kenji, Lucía, Kwame, Mei, Priya, Aylin, Mateo, Olga, Ravi …), Frauen und Männer
  gleichermaßen in allen Rollen; Berufe abwechselnd in weiblicher und männlicher Form.

## Sprachen und Typografie

- **Standardvarietät** je Sprache: Deutsch (Deutschland), Spanisch wie in **Mexiko** (carro, celular, camión, pluma, boletos,
  ustedes statt vosotros), Englisch **USA** (soccer, movies, apartment), Arabisch Hocharabisch, Chinesisch Kurzzeichen,
  Norwegisch Bokmål, Plattdeutsch Nordniedersächsisch.
- Deutsch: Anführungszeichen „…“, Gedankenstrich –, Auslassung …; Spanisch: ¿ ¡ am Satzanfang; Französisch: schmales Leerzeichen
  vor ; : ! ?; Regeln dürfen „→“ verwenden (wird gezeichnet), aber keine Zeichen außerhalb der Schriften (`passt()` meldet sie,
  z. B. „↔“).
- Nicht-lateinische Lernsprachen: A1–A2 mit `umschrift`.

## Prüfliste für den Zweitdurchgang

- [ ] `& $py werkstatt\bau_grammatik.py --pruefen` ohne Fehler (Format, 12 × 5, Doppelte, Übersetzung + Regel je Hilfssprache,
      Platz, Zeichen).
- [ ] Galerie von 20 Karten (fester Startwert) ansehen: Lücke sichtbar, Sprechblase lesbar, Rückseite nicht gedrängt.
- [ ] Jede Lücke: genau eine Lösung? Varianten in `auch`? Hinweis verrät nichts?
- [ ] Grammatik der Lernsprache und der Übersetzungen (Fall, Genus, Zeitform, Wortstellung) – bei Zweifel umformulieren.
- [ ] Regeln stimmen mit allen 5 Karten des Themas überein.
- [ ] Varietät und Typografie je Sprache; keine Namen von Marken oder Druckdiensten.
- [ ] Etwa ein Drittel Gans-Szenen, Ton positiv, Namen vielfältig.
- [ ] Neue Inhalte → `version` +1; E69 (`test_erweiterungen.py`) grün.
