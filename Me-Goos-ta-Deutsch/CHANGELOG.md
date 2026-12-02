# Changelog

All notable changes to Me Goos-ta Deutsch are listed here – the newest first. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions are numbered *major.minor* (a fix becomes a patch
version such as 2.5.1). Updating always keeps your cards, images, ideas, settings and learning progress.

## [Unreleased]

## [3.1] – 2026-12-02

### Changed
- Grammar packs grow with the real grammar of each level: a topic plan per language now sets how many cards each topic
  gets (5 for a single rule, 8–12 where there are many forms) and adds the topics that were missing – about 85–140 cards
  per level instead of 60. Existing cards keep their IDs, so your learning progress stays. The program no longer says
  “60 cards”: each tile shows the number of cards in the pack.
- All 15 grammar packs are now complete (version 2): German A1–C1 with Spanish and English help (558 cards), Spanish A1–C1
  (549 cards) and English A1–C1 (548 cards) for German speakers – 755 new cards, from plurals and possessives to
  Konjunktiv II, the subjunctive and mixed conditionals, with the goose cheering you on in about every third German card.

## [3.0] – 2026-12-01

### Changed
- A new, friendlier goose: the program icon and the goose on the card back are redrawn as one clean cartoon figure
  (round head, big eyes with expressive eyebrows, S-shaped neck, webbed feet, crisp navy outline). The icon still wears
  her sombrero and sarape; at 16–32 px it shows a simplified head so she stays recognizable.
- The 10 example pictures are redrawn with the new goose (same names and sizes, calmer backgrounds): she swims into the
  sunset, wears a crown, a bow tie or glasses, holds a sign “Alle zusammen ♥” and more. Existing cards and images stay as
  they are – only fresh installations get the new examples. The download page and the social preview show her too.

### Added
- Groundwork for grammar cards: a new card standard drawn by the program – a sentence with one gap on the front (level
  badge A1–C1 in its own color, a topic pictogram, the goose pointing at a speech bubble with a hint), the full sentence
  with the highlighted answer, a translation and a short rule on the back. Right-to-left scripts, Japanese/Chinese line
  breaks and Hindi are supported. 12 example cards (German A1–B1, help in Spanish and English) are included.
- New tool “🧩 Learn grammar” (off by default, Tools section): grammar cards get their own storage next to your card list
  (`grammatik/` – never mixed into `karten.csv`), your own grammar cards and installed packs, two directions (“Learn
  German” with your card language as help, or “Learn {card language}” with German as help) and a level A1–C1. Learning
  works with the same FSRS planner in its own decks (“Grammar”, “My grammar cards”, one per pack) with a separate daily
  limit “New grammar cards per day” (10). “All active cards” stays vocabulary only. Grammar cards travel with the full
  backup and the app backup; uninstalling the tool removes only downloaded packs – your own grammar cards stay.
- Grammar packs: ready-made grammar cards per language and level as signed packs (`mgd-grammatik-<language>-<level>.zip`)
  on the website. In the program they arrive with one click (“Download B2 cards”, “Look for new grammar cards”, “Update”) –
  only when you click, only from the project’s own website (GitHub Pages), checked by signature and checksum; packs are data,
  never program code. The same ZIP can be added by hand (“Add pack …”); files without a valid signature can be taken over
  as your own cards after a preview. Your own grammar cards can be exported as a ZIP to share. The download page gets a
  “Grammar cards” section with a tile per level and three steps to add them.
- The “🧩 Grammar” view: pick “Learn German” or “Learn {card language}” and your level, download packs A1–C1 (the next level
  is highlighted), build your own gap-sentence cards in a friendly editor (answer in [square brackets], special characters,
  translation suggestion for the whole sentence, goose picture, live preview of front and back, checklist) and learn them:
  “What goes in the gap?” – the learning overview now shows Vocabulary and Grammar side by side, with its own setting
  “New grammar cards per day”. User guides (DE/EN/ES) have a new section “Learning grammar (tool)”.
- Print and take along your grammar cards: in “Create” choose “Which cards?” → “🧩 Grammar cards”, then the direction, a level
  (or all, only your own, the examples) and the helper language – everything for print (print-shop PDF, home print A4/Letter,
  proof sheet, single images) and the digital formats work just like for vocabulary cards: an Anki package with its own note
  type “Me Goos-ta Deutsch – Grammatik” (one sub-deck per pack), a study page that runs offline, a screen PDF and tables for other
  apps. File names start with `…_Grammatik_…`, so your vocabulary files stay untouched. Command line: `--grammatik de-b1`
  (`--hilfe en`). In the phone app, grammar works too – packs come from the same website as the app itself.
- Ready-made German grammar cards A1–C1: 300 cards (60 topics, 12 per level, 5 cards each from easy to hard) with help in
  Spanish and English – from present tense, articles and the accusative up to the Konjunktiv I in news reports, modal
  particles and extended participle phrases. Every card was written for this project, about every third one is a little
  goose scene. Translations are machine-checked for now (“checked by native speakers” follows).
- Ready-made grammar cards for German speakers learning Spanish (as spoken in Mexico) and English (US), A1–C1: 300 cards
  each with help in German – from ser/estar, gustar and por/para up to the pluperfect subjunctive and discourse markers,
  and from to be and there is/are up to inversion, cleft sentences and hedging. Mexican usage (ustedes, carro, celular,
  camión) and US spelling throughout; a goose scene on about every fourth card.

## [2.6] – 2026-11-18

### Added
- Learning: new switch “🔊 Pronunciation in both languages” in the learning settings (off by default). When it is on, the
  word in the card language gets its own 🔊 too, so you can also learn Spanish or another card language with German as
  your starting point. Next to the switch you see which offline voices your system has, with a link to the new guide
  section “Installing voices” (Windows, macOS, Linux, Android, iPhone).
- The study page (`.html`) has the same switch (“🔊 Both languages”, off by default, remembered by the page).
- New tool “🎙 Your own voice” (nothing to download, off until you activate it): choose voice, speed and pitch per
  language for your system’s voice, and import your own recordings – get the word list (CSV), name one audio file per
  word (WAV, MP3, OGG, Opus, M4A or WebM, at most 2 MB), then drop the folder, files or a ZIP into the tool. Every 🔊
  plays your recording first and falls back to the system voice. Recordings live in the `stimmen` folder next to
  `karten.csv`, travel in the project ZIP, can be undone with ↶, and are checked on import (file signature, size, WAV
  rewritten). New guide section “Your own voice”.
- Your own voice: record words right in the program – 🎙 next to each word in the card editor and in the tool, or the
  recording round that goes through all words without a recording (picture and big word, space bar = start/stop,
  Enter = keep). Silence is trimmed and the volume evened out; the microphone only runs while recording and is only
  allowed with the tool active (on the computer and in the phone app).
- Your recordings travel along in the study page and the Anki package (switch “Leave out your own recordings”;
  without recordings both stay exactly as before).
- New guide “Voice with other programs” (Help tab, German/English/Spanish): record with Audacity or a phone, ready-made
  voices with Piper, cloning with Chatterbox Multilingual or Pocket TTS, your own Piper model, voice conversion – free
  programs only, with licence and size.

### Changed
- With the switch off (the default), learning only offers the German 🔊; until 2.5.1 the 🔊 for the card language was
  always shown. Switch it on to get it back.
- Spanish voices: a voice from Mexico (es-MX) is preferred, then Latin America, the USA and Spain.

### Fixed
- Phone access: a button that only works on the computer (quit, uninstall, phone switch) now always shows its friendly
  “only on the computer” answer on the phone; on Windows the connection was occasionally reset instead.

## [2.5.1] – 2026-11-10

### Security
- Pillow 13 everywhere: the standard package set and both fallback sets for Smart App Control now install Pillow 13.0.0,
  which closes the vulnerabilities in the image library published in October 2026 (every older version is affected).
  An existing installation fetches the new packages on its first start of this version (needs the internet once).
- New installations get Python 3.13.17 (Windows) and 3.13.18 (macOS, Linux) with their security fixes.
- pypdfium2 5.15.2 in the standard package set.
- The automatic checks on GitHub install every helper with checksums, run on fixed system versions, use the newest
  GitHub Actions and now include fuzzing: five entry points that read outside data (help pages, word lists, release
  signatures, update ZIPs, the card list) get fed huge numbers of scrambled inputs every week.

### Fixed
- A request without a valid session always gets its clear “403” answer now; on Windows the connection was occasionally
  reset instead.
- A damaged update ZIP (wrong checksum inside, unknown ZIP version) now ends with the friendly “The ZIP is damaged.”
  instead of an internal error (found by fuzzing).
- A card list that is neither UTF-8 nor Windows-1252, that uses old Mac line endings (CR only) or that names a picture
  with an extremely long name is read instead of stopping with an error (found by fuzzing).

## [2.5] – 2026-10-23

### Security
- Releases are signed: `SHA256SUMS.txt` carries a minisign/Ed25519 signature, and “Update now” installs a new version
  only if that signature is valid (key ID `6885AC6ACBF317E0`).
- The setup installs the Python packages in exactly pinned versions with a SHA-256 checksum for every file
  (`Programm/pakete.lock`, `pip --require-hashes`).
- Every release comes from a signed tag of the source code and is immutable once published – a fix gets a new version
  number instead of replacing files.

### Added
- The repository now holds the complete source code, the build and test tools and the automatic checks; every change
  and every pull request is built and tested on Windows, macOS and Linux (x64 and ARM) and in WebKit, Firefox and Chromium.
- Screenshots, this changelog and a privacy section on the download page.

### Changed
- Phone access in your Wi-Fi: the guide says more clearly that it is meant for your own home network only.
- `LICENSE.txt` is the plain MIT text (third-party licenses: `Programm/DRITTLIZENZEN.md`).

## [2.4] – 2026-10-22

### Added
- Update right inside the program: Tools → “Keep the program up to date” (and below the version number in the menu)
  finds a new version, “⬆️ Update now” downloads and checks it, “🔄 Restart now” installs it in the same folder.
- Undo and redo everywhere: ↶ ↷ in the header or Ctrl+Z / Ctrl+Y, up to 30 steps.
- Every card needs its goose: if “Gans” is missing from the German text, saving puts it at the start with a short note;
  “Add the goose” fixes older cards in one go.

### Fixed
- Clicking with a tiny drag in the before/after comparison no longer creates a new image in “Prepare images”.

## [2.3] – 2026-10-22

### Added
- “🪄 Create with AI …” right on an idea (with the optional “AI images” tool).
- New “Image idea” field: a note on what a fitting image could look like, also used as the AI description.

### Changed
- Ideas get their image through one “🖼️ Choose image …” button (or a click on the empty image area, or dragging).

## [2.2] – 2026-10-21

### Added
- 🔊 reads the German text aloud after you reveal the answer (offline voices of your system).
- Word lists in Ideas: up to 500 ideas at once with a preview and one-click undo; “🌐 Translate all”.
- “🔎 Check for a new version” in Help → About this program – only when you click.
- Automatic tests of every version on Windows, macOS and Linux and in three browser engines.

### Fixed
- The download page no longer shows only the start screen on phones with an app from before 2.1.

## [2.1] – 2026-10-20

### Added
- One ZIP for Windows, macOS and Linux as a GitHub release, with a friendly download page (EN · DE · ES).

### Changed
- Everything before the setup starts in English; afterwards the language you pick in the program counts.
- A new goose on the back side: the word stays on a calm background while the goose paddles in a little pond.
- The “Faster ×2” button in Tools is neatly laid out.

## [2.0] – 2026-10-16

### Added
- Optional tools on demand (image enhancement, translation, AI images, languages, learning) – removable again.
- A queue for background jobs, colours & display, 15 back-side languages.
- Learn your cards with FSRS spaced repetition, like Anki.
- Phone app for Android, iPhone and Google Pixel (web app, works offline).
- Change a card’s picture in the editor; realistic AI geese offline.

### Changed
- “Spanish” everywhere (as spoken in Mexico).

### Fixed
- The specification in Help no longer loads endlessly; friendlier error messages and phone polish.

## [1.6] – 2026-10-12

### Added
- Import and export of cards, an “Ideas” tab, “GANS image designer”, a compact table view and the swimming loading duck.
- Choose how the program opens (default browser, a specific browser or its own window); uninstall with double confirmation.
- Load your own goose image for the back side; an “Image enhancement” tab with a before/after comparison; a “Table” tab
  to check translations; translation suggestions after your consent; several images at once.

### Changed
- Updating keeps your own cards: the example cards ship as `beispiel-karten.csv` and `beispiel-bilder/`.

[Unreleased]: https://github.com/lukasdiegans/me-goos-ta-deutsch/compare/v3.1...HEAD
[3.1]: https://github.com/lukasdiegans/me-goos-ta-deutsch/compare/v3.0...v3.1
[3.0]: https://github.com/lukasdiegans/me-goos-ta-deutsch/compare/v2.6...v3.0
[2.6]: https://github.com/lukasdiegans/me-goos-ta-deutsch/compare/v2.5.1...v2.6
[2.5.1]: https://github.com/lukasdiegans/me-goos-ta-deutsch/compare/v2.5...v2.5.1
[2.5]: https://github.com/lukasdiegans/me-goos-ta-deutsch/releases/tag/v2.5
[2.4]: https://github.com/lukasdiegans/me-goos-ta-deutsch/releases/tag/v2.4
[2.3]: https://github.com/lukasdiegans/me-goos-ta-deutsch/releases/tag/v2.3
[2.2]: https://github.com/lukasdiegans/me-goos-ta-deutsch/releases/tag/v2.2
[2.1]: https://github.com/lukasdiegans/me-goos-ta-deutsch/releases/tag/v2.1
