# Me Goos-ta Deutsch 🪿

**Learn German with goose puns – printable and digital flashcards.**
*Deutsch lernen mit Gänse-Wortwitzen · Aprende alemán con juegos de palabras de gansos*

**⬇️ Download:** https://lukasdiegans.github.io/me-goos-ta-deutsch/download/ – one package for Windows, macOS and Linux (free, MIT).

Me Goos-ta Deutsch turns pictures with a “Gans …” pun into flashcards: the picture on the front, the word in
Spanish on the back with a cheeky goose in the corner. (“Gans” – goose – sounds just like “ganz”, “quite”.)
Spanish always means Spanish as spoken in Mexico.
Print them at home, order them from a print shop, or study digitally with Anki, a study page or a screen PDF.

## Get started

1. **Extract the ZIP** (Windows 11: first right-click → Properties → tick “Unblock”).
2. **Double-click the start file** for your system:
   - Windows: `Me Goos-ta Deutsch - Windows`
   - Mac: `Me Goos-ta Deutsch - Mac`
   - Linux: `sh "Me Goos-ta Deutsch - Linux.sh"`
3. The first start sets everything up by itself (3–10 minutes, about 90 MB, **no administrator rights**, no Python
   needed beforehand). Then the interface opens in your browser and a welcome assistant greets you.

**“LIES MICH ZUERST.html” (Read me first)** explains every step with pictures – in English, with German and Spanish
one click away. Everything before and during the setup starts in English; afterwards the language you pick in the
program counts.

**Already have it?** From version 2.4 on, **Tools → “Keep the program up to date”** finds a new version and installs it
in the same folder – no second folder, your cards stay.

## New in 3.1

**Grammar packs grow up** – every level now covers the whole grammar of its level: a topic plan per language decides how
many cards each topic gets (5 for a single rule, 8–12 where there are many forms), so a pack has about 85–140 cards
instead of 60. German A1–C1 (help in Spanish and English) now has 558 cards, Spanish A1–C1 549 and English A1–C1 548 –
755 new cards. Already have a pack? “Update” brings version 2; your learning progress stays, because the existing cards
keep their IDs. Each tile shows the number of cards in its pack.

Earlier versions: see `CHANGELOG.md`.

## What it can do

- Prepare many images at once – format, size and sharpness are checked automatically
- Label cards in Spanish, with optional translation suggestions (only after your consent)
- **Back side in 15 languages** – Spanish plus English, Low German, French, Italian, Russian, Japanese, Chinese,
  Korean, Hindi, Arabic, Turkish, Swedish, Norwegian and Polish (each one a small optional download)
- **Learn your cards** right in the program with spaced repetition (FSRS-6, like Anki) – your progress is kept
- **Grammar cards** (tool “🧩 Learn grammar”, since 3.0): gap sentences with the goose, A1–C1 in two directions, signed
  ready-made packs with one click or your own cards – learn, print and export them like your vocabulary cards
- Collect half-finished ideas, check for words you already have, import and export cards and ideas
- AI image enhancement (Real-ESRGAN, pure NumPy – no GPU needed) and realistic AI goose images, offline
- **Optional tools**: image enhancement, translation, AI images, languages and learning are only downloaded or
  switched on when you want them – and removed again just as easily
- A **queue** runs background jobs one after the other; **colours & display** with themes or your own colours
- Print files for home (A4 or Letter), for print shops (with bleed) and a proof sheet
- Digital flashcards: Anki package, offline study page, screen PDF, CSV for other apps
- Optional phone access in your own Wi-Fi (PIN-protected, off by default)
- **Phone app** for Android, iPhone/iPad and Google Pixel (web app, works offline, data stays on the phone):
  https://lukasdiegans.github.io/me-goos-ta-deutsch/
- Interface in English, German and Spanish; runs on Windows, macOS and Linux

## Documentation

| File | Content |
| --- | --- |
| `LIES MICH ZUERST.html` | Read me first: installation with pictures (EN · DE · ES) |
| `Me Goos-ta Deutsch - Android.html` · `… - iPhone.html` · `… - Google Pixel.html` | phone app: link, QR code, steps with sketches (EN · DE · ES) |
| `Programm/LEITFADEN_en.md` · `LEITFADEN.md` · `LEITFADEN_es.md` | user guide (EN · DE · ES), also under “Help” in the interface |
| `Programm/SPEC.md` | technical specification (German) |
| `Programm/DRITTLIZENZEN.md` | third-party licenses |

## Privacy and security

Everything stays on your computer. Internet is only used for the one-time setup (python.org, pypi.org, github.com –
every download is checked by checksum; from version 2.5 on the Python packages come in exactly pinned versions whose
checksums ship with the program, `Programm/pakete.lock`), for tools you install yourself (models and fonts from github.com or
huggingface.co, checked by checksum) and, only if you switch it on, for translation suggestions (only the single word
is sent). Checking for a new version happens only when you click “Check for a new version” (Tools, Help → About this
program, or below the version number in the menu): one request to api.github.com, with no data about you or your cards –
the program never checks on its own. “Update now” downloads only the release of this project from github.com, checked
against its published checksum – and from version 2.5 on only if `SHA256SUMS.txt` carries a valid signature of the
project’s key (minisign/Ed25519, key ID `6885AC6ACBF317E0`; how to check it yourself: `.github/SECURITY.md` or the
download page → “Check it’s genuine”).
Grammar packs (tool “Learn grammar”) are downloaded only when you click, only from the project’s website on GitHub Pages, checked by signature and checksum – with no data about you or your cards.
Read aloud (🔊) only uses offline voices of your system. The interface is reachable only from your own computer unless
you deliberately enable phone access.

## For developers

Source code, build and test tools, automatic checks and how to contribute: https://github.com/lukasdiegans/me-goos-ta-deutsch (see `CONTRIBUTING.md` there). Self-tests: `python Programm/test_gans_lernkarten.py` and `python Programm/test_erweiterungen.py`.

## License

MIT – see `LICENSE.txt` (© Eine Gans namens Lukas). Third-party components (Poppins font, FSRCNN and Real-ESRGAN weights, Python packages) keep
their own licenses – see `Programm/DRITTLIZENZEN.md`.

Have fun learning – you’re doing great! 🪿
