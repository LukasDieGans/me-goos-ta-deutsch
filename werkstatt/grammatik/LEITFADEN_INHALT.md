# Leitfaden für Grammatik-Inhalte · Me Goos-ta Deutsch

Gilt für alle fertigen Grammatik-Pakete (`werkstatt/grammatik/`, MIT). Format und Prüfung: `werkstatt/bau_grammatik.py`,
`Programm/grammatik.py`, Zeichnung `Programm/grammatik_bild.py`. Ziel: **mit Spaß lernen** – jede Karte soll auf einen Blick
verständlich sein, ein kleines Erfolgserlebnis bringen und gern auch ein Schmunzeln.

## Aufbau

- **Themen:** `themen/<ziel>.json` – je Stufe (A1 … C1) 10–22 Themen (Themenplan, siehe „Umfang je Stufe“) mit `id`
  `<ziel>-<stufe>-<kurzname>`, `etikett` in der Lernsprache (kurz, passt ins Abzeichen), `karten` (Soll, siehe unten), `symbol` (zeit · ort · fall · stellung · verbindung · form · wunsch · passiv · frage ·
  vergleich · hoeflichkeit · zahl) und `regel` je Hilfssprache (**≤ 140 Zeichen**, ein Merksatz mit Mini-Beispiel).
- **Karten:** `<ziel>/<stufe>.json` – je Thema genau so viele Karten wie sein Soll `karten`, **von leicht nach schwer**; IDs
  fortlaufend `g-<ziel>-<stufe>-001 …` (die 60 Karten von 3.0 behalten ihre IDs, neue Karten ab 061 – auch für alte Themen,
  die mehr Karten bekommen). `version` +1 bei jeder inhaltlichen Änderung einer Stufe; ist der Ausbau einer Stufe fertig, steht
  sie auf `version` 2 (ab dann verlangt E69 Vollständigkeit).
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
- Deutsch: Anführungszeichen „…“, Gedankenstrich –, Auslassung …; Spanisch: ¿ ¡ am Satzanfang; Französisch: geschütztes Leerzeichen
  (U+00A0) vor ; : ! ?; Regeln dürfen „→“ verwenden (wird gezeichnet), aber keine Zeichen außerhalb der Schriften (`passt()` meldet sie,
  z. B. „↔“).
- Nicht-lateinische Lernsprachen: A1–A2 mit `umschrift`.

## Prüfliste für den Zweitdurchgang

- [ ] `& $py werkstatt\bau_grammatik.py --pruefen` ohne Fehler (Format, Soll = Ist je Thema, Doppelte, Übersetzung + Regel je
      Hilfssprache, Platz, Zeichen); während des Ausbaus `--teil`.
- [ ] Galerie von 20 Karten (fester Startwert) ansehen: Lücke sichtbar, Sprechblase lesbar, Rückseite nicht gedrängt.
- [ ] Jede Lücke: genau eine Lösung? Varianten in `auch`? Hinweis verrät nichts?
- [ ] Grammatik der Lernsprache und der Übersetzungen (Fall, Genus, Zeitform, Wortstellung) – bei Zweifel umformulieren.
- [ ] Regeln stimmen mit allen Karten des Themas überein.
- [ ] Varietät und Typografie je Sprache; keine Namen von Marken oder Druckdiensten.
- [ ] Etwa ein Drittel Gans-Szenen, Ton positiv, Namen vielfältig.
- [ ] Neue Inhalte → `version` +1; E69 (`test_erweiterungen.py`) grün.

## Umfang je Stufe (Themenplan seit G13)

Der GER legt keine Grammatiklisten fest; Maßstab sind die Referenzbeschreibungen je Sprache (für Deutsch *Profile deutsch*, für
Spanisch der *Plan Curricular del Instituto Cervantes*, für Englisch das *English Grammar Profile*). Sie dienen **nur als Prüfliste**,
ob ein Thema der Stufe fehlt – keine Listen, Beispielsätze oder Reihenfolgen übernehmen, Lehrwerke nie. Ein Paket deckt die
*Grammatik* einer Stufe ab, nicht die Stufe selbst (Hören, Lesen, Sprechen, Schreiben, Wortschatz) – so steht es auch im Programm.

- **Soll je Thema** (`karten`): **5** Einzelregel · **8** mittel (mehrere Formen oder Fälle) · **10** Paradigma · **12** großes
  Paradigma (jede Zelle mindestens einmal, z. B. Personen × Zeiten, Genus × Fall).
- **Richtwerte:** A1 16–18 Themen ≈ 100–115 Karten · A2 18 ≈ 110–120 · B1 18–20 ≈ 120–140 · B2 15–16 ≈ 95–110 · C1 13–14 ≈ 80–90;
  Paket ≤ 200 Karten.
- **Bestehendes bleibt:** Themen und Karten von 3.0 behalten Stufe und ID. Verschiebungen (z. B. *wegen/trotz* B2 → B1) nur über
  **neue** Themen der anderen Stufe; das alte Thema bleibt und wird dort vertieft. Neue Themen stehen hinter den alten der Stufe.
- „neu: …“ in der Tabelle = in G13 ergänzt (Grund), sonst Art des Themas.

### Deutsch (de)


**A1** – 17 Themen, 111 Karten

| Thema | Soll | Grund |
|---|---|---|
| Präsens (`praesens`) | 10 | Paradigma |
| sein und haben (`sein-haben`) | 5 | Einzelregel |
| Verbstellung (`verbstellung`) | 5 | Einzelregel |
| Fragen (`fragen`) | 8 | mittel: mehrere Formen |
| Artikel und Genus (`artikel`) | 8 | mittel: mehrere Formen |
| Akkusativ (`akkusativ`) | 8 | mittel: mehrere Formen |
| nicht und kein (`negation`) | 8 | mittel: mehrere Formen |
| Pronomen (`pronomen`) | 5 | Einzelregel |
| Modalverben (`modalverben`) | 8 | mittel: mehrere Formen |
| Trennbare Verben (`trennbare-verben`) | 5 | Einzelregel |
| Imperativ (`imperativ`) | 5 | Einzelregel |
| Zeitpräpositionen (`zeitpraep`) | 5 | Einzelregel |
| Plural (`plural`) | 8 | neu: Grundform jedes Nomens, fünf Endungsmuster |
| mein, dein, sein (`possessiv`) | 8 | neu: Possessivartikel fehlten; Personen × Genus |
| und, aber, oder, denn (`und-aber`) | 5 | neu: Hauptsatz-Konnektoren (Position 0) fehlten |
| mit, bei, zu (`mit-bei-zu`) | 5 | neu: Präpositionen mit Dativ schon auf A1 |
| Perfekt: erste Schritte (`perfekt-start`) | 5 | neu: Perfekt-Grundformen schon auf A1 (Ausbau A2) |

**A2** – 18 Themen, 118 Karten

| Thema | Soll | Grund |
|---|---|---|
| Dativ (`dativ`) | 8 | mittel: mehrere Formen |
| Wechselpräpositionen (`wechselpraep`) | 8 | mittel: mehrere Formen |
| Perfekt (`perfekt`) | 12 | großes Paradigma |
| war, hatte, konnte (`praeteritum-hilfsverben`) | 5 | Einzelregel |
| weil, dass, wenn (`nebensatz`) | 8 | mittel: mehrere Formen |
| Komparation (`komparation`) | 8 | mittel: mehrere Formen |
| Adjektive nach der/die/das (`adjektiv-artikel`) | 8 | mittel: mehrere Formen |
| Reflexive Verben (`reflexiv`) | 5 | Einzelregel |
| Verben mit Präposition (`verb-praep`) | 5 | Einzelregel |
| deshalb und trotzdem (`deshalb-trotzdem`) | 5 | Einzelregel |
| Indefinitpronomen (`indefinitpronomen`) | 5 | Einzelregel |
| Zeitangaben (`zeitangaben`) | 5 | Einzelregel |
| Verben mit Dativ (`dativ-verben`) | 8 | neu: Verben und Pronomen im Dativ (mir, dir, ihm) |
| Adjektive nach ein, mein (`adjektiv-ein`) | 8 | neu: zweite Adjektivdeklination; Genus × Fall |
| würde, könnte, hätte gern (`hoeflich`) | 5 | neu: Höflichkeitsformen vor dem Konjunktiv II (B1) |
| Indirekte Fragen (`indirekte-fragen`) | 5 | neu: Nebensatz-Grundtyp mit ob/W-Wort |
| Wohin? Woher? (`wohin-woher`) | 5 | neu: Richtung und Herkunft |
| Datum und Ordinalzahlen (`ordinalzahlen`) | 5 | neu: Datum, Ordinalzahlen |

**B1** – 19 Themen, 137 Karten

| Thema | Soll | Grund |
|---|---|---|
| Präteritum (`praeteritum`) | 12 | großes Paradigma |
| Plusquamperfekt (`plusquamperfekt`) | 8 | mittel: mehrere Formen |
| Passiv (`passiv`) | 10 | Paradigma |
| Konjunktiv II (`konjunktiv-2`) | 10 | Paradigma |
| Relativsatz (`relativsatz`) | 8 | mittel: mehrere Formen |
| Infinitiv mit zu (`infinitiv-zu`) | 8 | mittel: mehrere Formen |
| um … zu und damit (`um-zu-damit`) | 5 | Einzelregel |
| Genitiv (`genitiv`) | 5 | Einzelregel |
| n-Deklination (`n-deklination`) | 5 | Einzelregel |
| obwohl und trotzdem (`obwohl-trotzdem`) | 5 | Einzelregel |
| Adjektivendungen (`adjektivendungen`) | 12 | großes Paradigma |
| Futur I (`futur-1`) | 5 | Einzelregel |
| als, wenn, während (`als-wenn-waehrend`) | 8 | neu: Temporalsätze I |
| bevor, nachdem, seit, bis (`bevor-nachdem`) | 8 | neu: Temporalsätze II, Zeitenfolge bei nachdem |
| da- und wo-Wörter (`da-wo-woerter`) | 8 | neu: Pronominaladverbien zu Verben mit Präposition |
| lassen (`lassen`) | 5 | neu: lassen als Modal-/Vollverb |
| nicht brauchen … zu (`brauchen-zu`) | 5 | neu: Ersatz für nicht müssen |
| wegen und trotz (`wegen-trotz`) | 5 | neu: aus B2 vorgezogen (neues Thema, B2-Thema bleibt) |
| entweder … oder, sowohl … als auch (`entweder-oder`) | 5 | neu: zweiteilige Konnektoren aus B2 vorgezogen (B2 bleibt) |

**B2** – 16 Themen, 107 Karten

| Thema | Soll | Grund |
|---|---|---|
| Modal- und Zustandspassiv (`passiv-modal-zustand`) | 8 | mittel: mehrere Formen |
| Passiversatz (`passiversatz`) | 8 | mittel: mehrere Formen |
| Konjunktiv I (`konjunktiv-1`) | 8 | mittel: mehrere Formen |
| Partizipien als Adjektiv (`partizip-adjektiv`) | 8 | mittel: mehrere Formen |
| Nominalisierung (`nominalisierung`) | 8 | mittel: mehrere Formen |
| Zweiteilige Konnektoren (`zweiteilige-konnektoren`) | 5 | Einzelregel |
| Präpositionen mit Genitiv (`praep-genitiv`) | 5 | Einzelregel |
| Relativsätze mit wo, was, Präposition (`relativ-erweitert`) | 8 | mittel: mehrere Formen |
| Modalverben: Vermutung (`modal-vermutung`) | 8 | mittel: mehrere Formen |
| Futur II (`futur-2`) | 5 | Einzelregel |
| Konjunktiv II Vergangenheit (`konjunktiv-2-vergangenheit`) | 8 | mittel: mehrere Formen |
| Nomen-Verb-Verbindungen (`nomen-verb`) | 5 | Einzelregel |
| Passiv in allen Zeiten (`passiv-zeiten`) | 8 | neu: Passiv-Paradigma über alle Zeiten |
| Adjektive mit Präposition (`adjektiv-praep`) | 5 | neu: feste Rektion von Adjektiven |
| indem, sodass, sofern (`indem-sodass`) | 5 | neu: Modal-, Konsekutiv-, Konditionalsätze |
| Verbalisierung (`verbalisierung`) | 5 | neu: Gegenstück zur Nominalisierung |

**C1** – 14 Themen, 85 Karten

| Thema | Soll | Grund |
|---|---|---|
| Partizipialattribute (`partizipialattribut`) | 8 | mittel: mehrere Formen |
| Nominal- und Verbalstil (`nominalstil`) | 8 | mittel: mehrere Formen |
| Konjunktiv I im Bericht (`konjunktiv-1-bericht`) | 5 | Einzelregel |
| Modalpartikeln (`modalpartikeln`) | 8 | mittel: mehrere Formen |
| Konzessivsätze (`konzessivsaetze`) | 5 | Einzelregel |
| Konditional ohne wenn (`konditional`) | 5 | Einzelregel |
| Funktionsverbgefüge (`funktionsverbgefuege`) | 5 | Einzelregel |
| es-Konstruktionen (`es-konstruktionen`) | 5 | Einzelregel |
| je … desto, je … umso (`je-desto`) | 5 | Einzelregel |
| Wortbildung (`wortbildung`) | 8 | mittel: mehrere Formen |
| sein zu und sich lassen (`sein-zu-lassen`) | 5 | Einzelregel |
| als ob, als wenn (`als-ob`) | 5 | Einzelregel |
| zumal, wohingegen (`zumal-wohingegen`) | 5 | neu: weitere Konnektoren der Schriftsprache |
| Modalverben im Passiv und Perfekt (`modal-passiv-perfekt`) | 8 | neu: Ersatzinfinitiv, Modalverb + Passiv |

Summe Deutsch: 558 Karten (vollständig seit G14/G15, `version` 2).

### Spanisch (es)


**A1** – 16 Themen, 113 Karten

| Thema | Soll | Grund |
|---|---|---|
| ser y estar (`ser-estar`) | 10 | Paradigma |
| Presente (`presente`) | 10 | Paradigma |
| Artículos y género (`articulos`) | 8 | mittel: mehrere Formen |
| Plural y concordancia (`concordancia`) | 8 | mittel: mehrere Formen |
| gustar (`gustar`) | 8 | mittel: mehrere Formen |
| hay y está (`hay-esta`) | 5 | Einzelregel |
| Posesivos (`posesivos`) | 8 | mittel: mehrere Formen |
| Preguntas (`preguntas`) | 8 | mittel: mehrere Formen |
| Verbos reflexivos (`reflexivos`) | 8 | mittel: mehrere Formen |
| a, en, de (`preposiciones`) | 5 | Einzelregel |
| ir a + infinitivo (`ir-a`) | 5 | Einzelregel |
| La hora (`hora`) | 5 | Einzelregel |
| este, ese, aquel (`demostrativos`) | 5 | neu: Demonstrativa fehlten |
| Presente irregular (`irregulares`) | 10 | neu: Stammwechsel-Paradigma |
| tener y tener que (`tener-que`) | 5 | neu: Besitz und Pflicht |
| y, pero, porque (`y-pero-porque`) | 5 | neu: Grundkonnektoren |

**A2** – 18 Themen, 118 Karten

| Thema | Soll | Grund |
|---|---|---|
| Pretérito (`preterito`) | 10 | Paradigma |
| Imperfecto (`imperfecto`) | 8 | mittel: mehrere Formen |
| Pretérito o imperfecto (`contraste`) | 8 | mittel: mehrere Formen |
| estar + gerundio (`gerundio`) | 5 | Einzelregel |
| Pronombres de objeto (`objeto`) | 8 | mittel: mehrere Formen |
| Comparativos (`comparativos`) | 8 | mittel: mehrere Formen |
| por y para (`por-para`) | 8 | mittel: mehrere Formen |
| Imperativo (`imperativo`) | 5 | Einzelregel |
| Futuro (`futuro`) | 5 | Einzelregel |
| muy y mucho (`muy-mucho`) | 5 | Einzelregel |
| Pretérito perfecto (`perfecto`) | 8 | mittel: mehrere Formen |
| algo, nada, nunca (`indefinidos`) | 5 | Einzelregel |
| ya y todavía (`ya-todavia`) | 5 | neu: ya/todavía laut Inventar A2 |
| hace, desde hace (`hace-desde`) | 5 | neu: Zeitangaben vor/seit |
| Pretérito irregular (`preterito-irregular`) | 10 | neu: unregelmäßige Pretérito-Formen |
| Adverbios en -mente (`mente`) | 5 | neu: Adverbbildung |
| para mí, conmigo (`conmigo`) | 5 | neu: Pronomen nach Präposition |
| soler + infinitivo (`soler`) | 5 | neu: Gewohnheiten |

**B1** – 18 Themen, 131 Karten

| Thema | Soll | Grund |
|---|---|---|
| Subjuntivo presente (`subjuntivo`) | 12 | großes Paradigma |
| ojalá, para que (`ojala`) | 8 | mittel: mehrere Formen |
| Imperativo negativo (`imperativo-negativo`) | 10 | Paradigma |
| Pluscuamperfecto (`pluscuamperfecto`) | 8 | mittel: mehrere Formen |
| Condicional (`condicional`) | 8 | mittel: mehrere Formen |
| Oraciones de relativo (`relativos`) | 8 | mittel: mehrere Formen |
| se lo (`se-lo`) | 8 | mittel: mehrere Formen |
| Estilo indirecto (`estilo-indirecto`) | 8 | mittel: mehrere Formen |
| Conectores (`conectores`) | 8 | mittel: mehrere Formen |
| ponerse, volverse (`cambio`) | 5 | Einzelregel |
| acabar de, volver a (`perifrasis`) | 5 | Einzelregel |
| se impersonal (`se-impersonal`) | 5 | Einzelregel |
| Me alegra que (`emociones`) | 8 | neu: Subjuntivo nach Gefühlsausdrücken schon B1 |
| cuando + subjuntivo (`cuando-futuro`) | 5 | neu: cuando + Zukunft schon B1 |
| Subjuntivo irregular (`subjuntivo-irregular`) | 10 | neu: unregelmäßige Subjuntivo-Formen |
| lo que (`lo-que`) | 5 | neu: neutrales Relativum |
| estar + participio (`estar-participio`) | 5 | neu: Zustandspassiv |
| ¿Podría…? Me gustaría (`cortesia`) | 5 | neu: Höflichkeit mit Condicional |

**B2** – 15 Themen, 102 Karten

| Thema | Soll | Grund |
|---|---|---|
| Subjuntivo imperfecto (`subj-imperfecto`) | 12 | großes Paradigma |
| Oraciones condicionales (`condicionales`) | 10 | Paradigma |
| cuando y aunque (`cuando-aunque`) | 8 | mittel: mehrere Formen |
| Estilo indirecto (pasado) (`indirecto-pasado`) | 8 | mittel: mehrere Formen |
| Pasiva y pasiva refleja (`pasiva`) | 8 | mittel: mehrere Formen |
| Relativo con preposición (`relativo-preposicion`) | 5 | Einzelregel |
| Futuro de probabilidad (`probabilidad`) | 5 | Einzelregel |
| ser y estar: sentido (`ser-estar-sentido`) | 8 | mittel: mehrere Formen |
| Opinión y duda (`opinion-duda`) | 8 | mittel: mehrere Formen |
| Perfecto de subjuntivo (`subj-perfecto`) | 5 | Einzelregel |
| como si (`como-si`) | 5 | Einzelregel |
| se me olvidó (`se-accidental`) | 5 | Einzelregel |
| antes de que, sin que (`antes-de-que`) | 5 | neu: Konjunktionen mit festem Subjuntivo |
| pedir que, aconsejar que (`influencia`) | 5 | neu: Verben der Einflussnahme |
| así que, de modo que (`consecutivas`) | 5 | neu: Konsekutivsätze |

**C1** – 14 Themen, 85 Karten

| Thema | Soll | Grund |
|---|---|---|
| Pluscuamperfecto de subjuntivo (`plusc-subjuntivo`) | 8 | mittel: mehrere Formen |
| Condicionales mixtas (`condicional-mixto`) | 8 | mittel: mehrere Formen |
| Concordancia de tiempos (`concordancia-tiempos`) | 8 | mittel: mehrere Formen |
| Nominalización (`nominalizacion`) | 5 | Einzelregel |
| Perífrasis verbales (`perifrasis-c1`) | 8 | mittel: mehrere Formen |
| lo + adjetivo (`lo-adjetivo`) | 5 | Einzelregel |
| Marcadores del discurso (`marcadores`) | 8 | mittel: mehrere Formen |
| Registro: usted, ustedes (`registro`) | 5 | Einzelregel |
| Relativo con subjuntivo (`relativo-subjuntivo`) | 5 | Einzelregel |
| Oraciones concesivas (`concesivas`) | 5 | Einzelregel |
| Condiciones sin si (`condicion-sin-si`) | 5 | Einzelregel |
| Futuro perfecto (`futuro-perfecto`) | 5 | Einzelregel |
| el hecho de que (`el-hecho-de-que`) | 5 | neu: Subjuntivo bei Tatsachen |
| Construcciones enfáticas (`enfaticas`) | 5 | neu: Spaltsätze |

Summe Spanisch: 549 Karten (vollständig seit G16, `version` 2).

### Englisch (en)


**A1** – 16 Themen, 112 Karten

| Thema | Soll | Grund |
|---|---|---|
| to be (`to-be`) | 10 | Paradigma |
| Present simple (`present-simple`) | 12 | großes Paradigma |
| a, an, the (`articles`) | 8 | mittel: mehrere Formen |
| Plurals (`plurals`) | 8 | mittel: mehrere Formen |
| there is, there are (`there-is`) | 5 | Einzelregel |
| can (`can`) | 5 | Einzelregel |
| have, has (`have`) | 5 | Einzelregel |
| Possessives (`possessives`) | 8 | mittel: mehrere Formen |
| Questions (`questions`) | 10 | Paradigma |
| Imperatives (`imperatives`) | 5 | Einzelregel |
| in, on, at (`in-on-at`) | 8 | mittel: mehrere Formen |
| this, that, these, those (`this-that`) | 5 | Einzelregel |
| Present continuous: now (`present-continuous`) | 8 | neu: present continuous schon A1 |
| I, you, he, she, it (`subject-pronouns`) | 5 | neu: Personalpronomen schon A1 |
| and, but, because (`and-but-because`) | 5 | neu: Grundkonnektoren |
| like, love + -ing (`like-ing`) | 5 | neu: Vorlieben ausdrücken |

**A2** – 18 Themen, 118 Karten

| Thema | Soll | Grund |
|---|---|---|
| Past simple (`past-simple`) | 8 | mittel: mehrere Formen |
| Present continuous (`present-continuous`) | 8 | mittel: mehrere Formen |
| going to (`going-to`) | 8 | mittel: mehrere Formen |
| Comparatives, superlatives (`comparatives`) | 8 | mittel: mehrere Formen |
| much, many, a lot of (`much-many`) | 5 | Einzelregel |
| Present perfect (`present-perfect`) | 10 | Paradigma |
| Adverbs of frequency (`frequency`) | 5 | Einzelregel |
| will (`will`) | 5 | Einzelregel |
| must, have to (`must-have-to`) | 8 | mittel: mehrere Formen |
| Object pronouns (`object-pronouns`) | 5 | Einzelregel |
| some, any (`some-any`) | 5 | Einzelregel |
| Conditionals 0 and 1 (`conditional-0-1`) | 8 | mittel: mehrere Formen |
| Irregular past (`irregular-past`) | 10 | neu: Paradigma unregelmäßiger Verben |
| could (`could`) | 5 | neu: could laut Inventar A2 |
| mine, yours (`mine-yours`) | 5 | neu: Possessivpronomen |
| into, out of, across (`movement`) | 5 | neu: Präpositionen der Bewegung |
| too, enough (`too-enough`) | 5 | neu: Grad und Maß |
| Adverbs with -ly (`adverbs-ly`) | 5 | neu: Adverbbildung |

**B1** – 18 Themen, 129 Karten

| Thema | Soll | Grund |
|---|---|---|
| Present perfect or past simple (`perfect-or-past`) | 10 | Paradigma |
| Past continuous (`past-continuous`) | 8 | mittel: mehrere Formen |
| Passive (`passive`) | 10 | Paradigma |
| Relative clauses (`relative-clauses`) | 8 | mittel: mehrere Formen |
| Second conditional (`second-conditional`) | 8 | mittel: mehrere Formen |
| Gerund or infinitive (`gerund-infinitive`) | 10 | Paradigma |
| used to (`used-to`) | 5 | Einzelregel |
| Reported speech (`reported-speech`) | 8 | mittel: mehrere Formen |
| should, ought to (`should`) | 5 | Einzelregel |
| Question tags (`question-tags`) | 8 | mittel: mehrere Formen |
| Phrasal verbs (`phrasal-verbs`) | 8 | mittel: mehrere Formen |
| Future forms (`future-forms`) | 8 | mittel: mehrere Formen |
| might, may (`might-may`) | 5 | neu: might/may laut Inventar B1 |
| Present perfect continuous (`perfect-continuous`) | 8 | neu: Dauer bis zur Gegenwart |
| for, since (`for-since`) | 5 | neu: Zeitspanne und Zeitpunkt |
| so, such (`so-such`) | 5 | neu: Verstärkung |
| myself, yourself (`reflexive`) | 5 | neu: Reflexivpronomen |
| someone, anything (`someone-anything`) | 5 | neu: Indefinitpronomen |

**B2** – 15 Themen, 104 Karten

| Thema | Soll | Grund |
|---|---|---|
| Third conditional (`third-conditional`) | 10 | Paradigma |
| Past perfect (`past-perfect`) | 8 | mittel: mehrere Formen |
| Passive with modals (`modal-passive`) | 8 | mittel: mehrere Formen |
| wish, if only (`wish`) | 8 | mittel: mehrere Formen |
| Modals of deduction (`deduction`) | 8 | mittel: mehrere Formen |
| Causative have, get (`causative`) | 5 | Einzelregel |
| Participle clauses (`participle-clauses`) | 8 | mittel: mehrere Formen |
| Reported questions (`reported-questions`) | 5 | Einzelregel |
| Defining, non-defining (`non-defining`) | 8 | mittel: mehrere Formen |
| Linking words (`linking-words`) | 8 | mittel: mehrere Formen |
| Future perfect, continuous (`future-perfect`) | 5 | Einzelregel |
| Inversion (`inversion-basics`) | 5 | Einzelregel |
| should have, could have (`past-modals`) | 8 | neu: Modalverben der Vergangenheit |
| suggest, recommend (`suggest-recommend`) | 5 | neu: Verbmuster |
| be used to, get used to (`be-used-to`) | 5 | neu: Abgrenzung zu used to (B1) |

**C1** – 14 Themen, 85 Karten

| Thema | Soll | Grund |
|---|---|---|
| Mixed conditionals (`mixed-conditionals`) | 8 | mittel: mehrere Formen |
| Inversion (`inversion`) | 8 | mittel: mehrere Formen |
| Cleft sentences (`cleft`) | 8 | mittel: mehrere Formen |
| Advanced passive (`advanced-passive`) | 5 | Einzelregel |
| Subjunctive (`subjunctive`) | 5 | Einzelregel |
| Ellipsis, substitution (`ellipsis`) | 5 | Einzelregel |
| Emphasis (`emphasis`) | 5 | Einzelregel |
| Nominalization (`nominalisation`) | 5 | Einzelregel |
| Hedging (`hedging`) | 8 | mittel: mehrere Formen |
| would rather, had better (`would-rather`) | 5 | Einzelregel |
| Complex prepositions (`complex-prepositions`) | 5 | Einzelregel |
| Discourse markers (`discourse-markers`) | 8 | mittel: mehrere Formen |
| was going to, would (`future-in-past`) | 5 | neu: Zukunft in der Vergangenheit |
| few, little, hardly any (`quantifiers`) | 5 | neu: feine Mengenangaben |

Summe Englisch: 548 Karten (vollständig seit G17, `version` 2).

### Französisch bis Plattdeutsch (fr, it, pl, tr, ru seit G19–G28 · ar, zh, ja, ko seit G29–G36 · hi, sv, no, nds seit G37–G44)

Themenplan mit Regeln steht nur in `themen/<ziel>.json`. Alle Stufen sind vollständig (`version` 1 = erste Veröffentlichung), Hilfe de.

| Sprache | A1 | A2 | B1 | B2 | C1 | Summe |
|---|---|---|---|---|---|---|
| Französisch | 16 Th. / 102 | 18 Th. / 110 | 18 Th. / 120 | 15 Th. / 95 | 13 Th. / 80 | 507 |
| Italienisch | 16 Th. / 102 | 18 Th. / 110 | 18 Th. / 120 | 15 Th. / 95 | 13 Th. / 80 | 507 |
| Polnisch | 16 Th. / 102 | 18 Th. / 110 | 18 Th. / 120 | 15 Th. / 95 | 13 Th. / 80 | 507 |
| Türkisch | 16 Th. / 102 | 18 Th. / 110 | 18 Th. / 120 | 15 Th. / 95 | 13 Th. / 80 | 507 |
| Russisch | 16 Th. / 102 | 18 Th. / 110 | 18 Th. / 120 | 15 Th. / 95 | 13 Th. / 80 | 507 |
| Hocharabisch | 16 Th. / 102 | 18 Th. / 110 | 18 Th. / 120 | 15 Th. / 95 | 13 Th. / 80 | 507 |
| Chinesisch | 16 Th. / 102 | 18 Th. / 110 | 18 Th. / 120 | 15 Th. / 95 | 13 Th. / 80 | 507 |
| Japanisch | 16 Th. / 102 | 18 Th. / 110 | 18 Th. / 120 | 15 Th. / 95 | 13 Th. / 80 | 507 |
| Koreanisch | 16 Th. / 102 | 18 Th. / 110 | 18 Th. / 120 | 15 Th. / 95 | 13 Th. / 80 | 507 |
| Hindi | 16 Th. / 102 | 18 Th. / 110 | 18 Th. / 120 | 15 Th. / 95 | 13 Th. / 80 | 507 |
| Schwedisch | 16 Th. / 102 | 18 Th. / 110 | 18 Th. / 120 | 15 Th. / 95 | 13 Th. / 80 | 507 |
| Norwegisch (Bokmål) | 16 Th. / 102 | 18 Th. / 110 | 18 Th. / 120 | 15 Th. / 95 | 13 Th. / 80 | 507 |
| Plattdeutsch | 16 Th. / 102 | 18 Th. / 110 | 18 Th. / 120 | 15 Th. / 95 | 13 Th. / 80 | 507 |

Deutsch trägt die Hilfen es, en, fr, it, pl, tr, ru, ar, zh, ja, ko, hi, sv, no, nds (`version` 5).
Hindi: Devanagari mit der Schrift aus dem Sprachpaket hi; `umschrift` A1–A2 wird beim Bau automatisch erzeugt
(`grammatik-bau\zeilen\hi_um.py`: vereinfachtes IAST, Schwa-Tilgung, Nasal als n/m); die Gans ist हंस (männlich).
Schwedisch: Rikssvenska. Norwegisch: Bokmål, feminine Formen mit -a (gåsa, boka; -en ist ebenso erlaubt).
Plattdeutsch: Nordniedersächsisch, Schreibung nach Sass, Einheitsplural auf -t, ein Objektfall (den/de/dat). Die GER-Stufen
gelten nur sinngemäß: Es gibt keine amtlichen Niveaus, A1–C1 ordnen den Stoff nach Schwierigkeit (A1 Präsens, Artikel; A2 Perfekt,
Plural; B1 starke Vergangenheit, Passiv, Konjunktiv; B2 indirekte Rede, Irreales; C1 Redensarten, Stil, Lautverschiebung).
Regionale Formen (Mudder/Moder, kannst/kunnst) sind richtig, auch wenn die Karte nur eine zeigt. Französisch: geschütztes Leerzeichen U+00A0 vor ? ! : ; »
und nach « (das schmale U+202F fehlt in den Schriften). Russisch: Betonungszeichen nur in Hinweis und Regel, nie im Satz oder in der Lösung.

**Schriften (Grenzen der Zeichnung, `passt()` meldet Verstöße):**
- Umschriften stehen in Poppins. Pinyin: 3. Ton mit ă ĕ ĭ ŏ ŭ (ǎ ǐ ǒ ǔ ǚ fehlen). Arabisch: vereinfachte Umschrift ohne
  Punkte und ʿ ʾ; Artikel an Sonnenbuchstaben angeglichen (asch-schams).
- Deutsche Regeln mit chinesischen Zeichen: ohne ä, ö, ß (ü geht). Mit Hangul: ohne ä, ö, ü, ß, ohne Hanja und mit “ ” statt „ “.
  Mit Kana/Kanji gehen Umlaute.
- Arabisch: Tanwin als ًا (Zeichen vor dem Alif); keine mehrstelligen arabisch-indischen Ziffern (Reihenfolge), Zahlen als Wort;
  in gemischten Regeln arabische Teile kurz halten.
- Koreanisch: Endungen mit „~“ statt „-“ am Anfang (Formelschutz); Japanisch: kurze Hinweise (Mindestgröße 8 pt).
