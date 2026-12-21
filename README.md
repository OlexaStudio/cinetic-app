# Cinetic

A native macOS window for making short promo films with **Claude Code** and the open-source **[cinetic](https://github.com/Leonxlnx/cinetic)** skill. Fill in a form, press *Create film*, and Claude comes up with the idea, animates it with [Remotion](https://www.remotion.dev), adds licensed music and sound, and renders the video. No terminal needed after installation.

**Manual:** [Українська](docs/manual.uk.md) · [English](docs/manual.en.md) · [Deutsch](docs/manual.de.md) · [Français](docs/manual.fr.md) · [Italiano](docs/manual.it.md) · [Español](docs/manual.es.md)

![Cinetic: fill in the form, watch the progress, get the film in several languages](docs/demo.gif)

> Cinetic is an independent project. It is not affiliated with or endorsed by Anthropic, Remotion or the author of the cinetic skill. It runs Claude Code; every user signs in with their own Claude account.

## Features

- **Form instead of prompts:** product, description (any language), film type, format (16:9 / 9:16 / 1:1), length (6–30 s), brand notes, brand colours, website.
- **Several on-screen languages in one run:** English, Ukrainian, German, French, Italian, Spanish, Hebrew. The film is built once and re-rendered per language.
- **Your own photos and logo** (up to 30 photos, iPhone HEIC converted automatically): the film is built around them.
- **Music:** automatic pick from the skill's licensed library, or your own track with an optional exact start point; the app checks the track is long enough.
- **Live progress:** stages, timer, log, stop button, macOS notification when done.
- **Gallery** of finished films with an in-window player and per-language tabs.
- **Export:** MP3, WAV, a small MP4 for messengers, WebM for websites.
- **Interface** in 6 languages, light / dark / system theme.

## Screenshots

<p>
  <img src="docs/screenshots/form-dark.png" width="49%" alt="The form: product, photos and logo, film type, format">
  <img src="docs/screenshots/progress.png" width="49%" alt="Progress: stages, timer and live log">
</p>
<p>
  <img src="docs/screenshots/done.png" width="49%" alt="A finished film with tabs for each language and export">
  <img src="docs/screenshots/form-light.png" width="49%" alt="Light theme">
</p>
<p>
  <img src="docs/screenshots/form-uk.png" width="49%" alt="Interface in Ukrainian">
</p>

The screenshots and the GIF use made-up films and are generated from the real interface by `scripts/demo/shoot.py`.

## Install

1. Download **`Cinetic-<version>.dmg`** from [Releases](https://github.com/OlexaStudio/cinetic-app/releases/latest), open it and drag Cinetic onto **Applications**.
2. **First launch:** the app is free and not signed with a paid Apple Developer ID, so macOS says it "could not verify" it. Allow it once:
   - macOS 15 Sequoia and later: click **Done** → **System Settings → Privacy & Security** → scroll to "Security" → **Open Anyway** → confirm with your password or Touch ID → **Open Anyway**;
   - macOS 13–14: Control-click Cinetic in Applications → **Open** → **Open**.

   If macOS says the app "is damaged", run `/usr/bin/xattr -dr com.apple.quarantine /Applications/Cinetic.app` once in Terminal.
3. On the first start Cinetic offers to install what it needs (Python and packages, Node.js 22, ffmpeg, Claude Code, the cinetic skill) into your home folder, with no administrator password and no Terminal: about 1.5 GB, 10–20 minutes. Then your browser opens to sign in to Claude.

**A paid Claude plan (Pro, Max or higher) or a Console API key is required:** Claude Code, which makes the films, is not part of the free plan.

## Install from source (Terminal)

```bash
git clone https://github.com/OlexaStudio/cinetic-app.git ~/cinetic-app
cd ~/cinetic-app
./scripts/install.sh     # skill, Python packages, the app → ~/Applications
./scripts/check.sh       # every line should be ✓
```

You need macOS 13+, [Claude Code](https://code.claude.com/docs) with a paid Claude plan (or a Console API key), Node.js 22+, Python 3.11+ and ffmpeg 6+. The manual walks through installing each of them step by step, from a clean Mac.

A film takes about 1–2 hours and a large share of your Claude limits; each film folder needs ~1–1.5 GB of disk space while its Remotion packages are kept.

## How it works

```
Cinetic.app (pywebview / WebKit window, ui/index.html)
   │  form → JSON
   ▼
cinetic_app.py (Python backend)
   ├─ validates the form, copies photos / logo / music into ~/Movies/Cinetic/<date>-<name>/
   ├─ writes brief.txt and starts:  claude -p --output-format stream-json --permission-mode acceptEdits
   │                                 --allowedTools Bash,Read,Write,Edit,Glob,Grep,Skill,Task,WebFetch,TodoWrite
   ├─ parses the stream into stages, log lines and the final "DONE <path>" lines
   ├─ serves finished videos to the page over a local byte-range HTTP server (127.0.0.1 only)
   └─ exports with ffmpeg (MP3 / WAV / small MP4 / WebM)
   ▼
Claude Code + cinetic skill → Remotion project in film/ → film.mp4 (H.264 + AAC 48 kHz)
```

Because nobody can approve steps in headless mode, Claude Code runs the allowed tools without asking. Read the safety section of the manual before use.

## Repository layout

```
app/Cinetic.app/            the macOS app bundle
  Contents/MacOS/Cinetic    launcher (runs the backend with ~/.venvs/cinetic)
  Contents/Resources/
    cinetic_app.py          backend
    ui/index.html           the whole interface (HTML/CSS/JS, 6 languages)
    AppIcon.icns, icon.png  icon (scripts/make_icon.py)
scripts/install.sh          installer
scripts/check.sh            read-only installation check
scripts/make_icon.py        draws the icon
scripts/demo/               screenshots and demo GIF from the real interface with made-up data
tests/                      pytest suite
docs/manual.*.md            user manual in 6 languages
CREDITS.md                  everything this project uses, with licences and links
```

## Tests

```bash
~/.venvs/cinetic/bin/pip install -r requirements-dev.txt
~/.venvs/cinetic/bin/python -m pytest
```

The tests never start a Claude Code session. They cover the form validation, the brief sent to Claude (languages, music, photos, brand options), stream parsing, finished-film discovery, the byte-range media server, every export preset, image handling (including HEIC), settings, and the page itself (script syntax and that all six languages have every string the page uses).

## Credits

Built on the work of others: the [cinetic](https://github.com/Leonxlnx/cinetic) skill by Leonxlnx (MIT), [Remotion](https://www.remotion.dev), [Claude Code](https://code.claude.com/docs) by Anthropic, [pywebview](https://pywebview.flowrl.com/), [FFmpeg](https://ffmpeg.org), [Mixkit](https://mixkit.co) audio and a set of open-source Python libraries. The full list with licences and links is in **[CREDITS.md](CREDITS.md)**.

This app was written with the help of Claude (Anthropic).

## License

The code in this repository is released under the [MIT License](LICENSE). Third-party components keep their own licences and terms (see [CREDITS.md](CREDITS.md)).
