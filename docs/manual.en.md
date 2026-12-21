# Cinetic — user manual

**Languages:** [Українська](manual.uk.md) · [English](manual.en.md) · [Deutsch](manual.de.md) · [Français](manual.fr.md) · [Italiano](manual.it.md) · [Español](manual.es.md)

Cinetic is a macOS app that makes short promo films from code. You fill in a form and press "Create film". Claude Code with the [cinetic](https://github.com/Leonxlnx/cinetic) skill then works in the background: it comes up with the idea, animates it, adds sound and renders the finished video. No terminal needed.

---

## 1. Requirements

| What | Why |
|---|---|
| macOS 13 Ventura or later (Apple Silicon or Intel) | required by Claude Code |
| A paid Claude plan: Pro, Max, Ultra, Team, Enterprise, or a Console account with an API key | the free plan does not include Claude Code; usage is billed to your account |
| [Claude Code](https://code.claude.com/docs) | it makes the film |
| Node.js 22+ | the cinetic skill and [Remotion](https://www.remotion.dev) |
| Python 3.11+ | the app window and the skill's audio scripts |
| ffmpeg 6+ | rendering, thumbnails, export |
| ~3 GB for the install + ~1–1.5 GB per film | each film gets its own Remotion project with packages (`node_modules`) |
| Internet | Claude, packages, music and logos |

One film takes about **1–2 hours** and uses a lot of your Claude limits. In the skill author's measurements a run averaged ~95 minutes and ~626k tokens.

## 2. Installation — step by step

### Ready-made app (recommended, no Terminal)

1. Download `Cinetic-<version>.dmg` from the [Releases](https://github.com/OlexaStudio/cinetic-app/releases/latest) page, open it and drag **Cinetic** onto the **Applications** folder in the same window.
2. Open Cinetic from Applications. macOS says it **"could not verify"** the app: it is free and not signed with a paid Apple Developer ID. That's expected; you allow it **once**:
   - **macOS 15 Sequoia and later:** "Done" → **System Settings → Privacy & Security** → scroll to "Security" → **"Open Anyway"** → password or Touch ID → **"Open Anyway"** again;
   - **macOS 13–14:** in Applications, Control-click (or right-click) Cinetic → **Open** → **Open**.

   If macOS says the app "is damaged", or there is no button, run `/usr/bin/xattr -dr com.apple.quarantine /Applications/Cinetic.app` once in Terminal.
3. **First start.** Cinetic checks what is missing and offers to install it: Python and packages, Node.js 22, ffmpeg, Claude Code and the cinetic skill. Everything goes into your home folder (`~/.local`, `~/.venvs/cinetic`, `~/.claude/skills`), with no administrator password and no Terminal: about 1.5 GB and 10–20 minutes. Each step sends a notification; the log is `~/Movies/Cinetic/.setup.log`. Whatever is already there (your Claude Code, say) is not reinstalled.
4. Then your browser opens: sign in to a Claude account with a **paid plan** (Pro, Max or higher), or choose Console if you have an API key. Cinetic does not work on the free plan.

**Updating:** download the new DMG and drag Cinetic into Applications, replacing the old one. **Uninstalling:** drag Cinetic to the Trash; the components are in `~/.venvs/cinetic`, `~/.local/share/cinetic`, `~/.local/bin` and `~/.claude/skills/cinetic*`.

### Through Terminal (for developers)

Everything together takes 20–40 minutes; Intel Macs may take longer because of ffmpeg (see step 4). You only need the Terminal to install; after that Cinetic is an ordinary app.

### Step 0. Know your Mac

Apple menu  → **About This Mac**.
- **macOS** must be 13 or later.
- **Chip:** "Apple M1/M2/M3/M4…" means Apple Silicon, "Intel" means Intel. A few steps below depend on it.

### Step 1. Open Terminal

Press ⌘ Space, type **Terminal**, press Enter.

How to run the commands in this manual: copy a line, paste it into Terminal (⌘ V) and press Enter. If Terminal asks for a password, it is your Mac's password; nothing shows while you type, which is normal.

### Step 2. Apple developer tools (git and compilers)

```bash
xcode-select --install
```
A window appears: click **Install** and wait 5–15 minutes. If Terminal says `already installed`, this step is done.

Check: `git --version` prints a version such as `git version 2.50.1`.

### Step 3. Homebrew (package manager)

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```
It asks for your password and to press Enter. At the end it prints a **Next steps** block.

**Apple Silicon only:** run the two commands from that block so Terminal finds `brew`:
```bash
echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
eval "$(/opt/homebrew/bin/brew shellenv)"
```

Check: `brew --version`.

### Step 4. Node.js, Python and ffmpeg

```bash
brew install node python@3.12 ffmpeg
```

Check:
```bash
node -v                 # v22 or later
python3.12 --version    # Python 3.12.x
ffmpeg -version | head -1
```

**Intel Mac and ffmpeg.** On Intel, Homebrew often builds ffmpeg's dependencies from source, which can take hours. If `brew install` sits on `Building…` for a long time, press Ctrl+C and either:
- install without ffmpeg: `brew install node python@3.12`;
- if the Mac already has ffmpeg 6+ (for example inside Jellyfin), link it:
  ```bash
  ln -s /Applications/Jellyfin.app/Contents/MacOS/ffmpeg /usr/local/bin/ffmpeg
  ln -s /Applications/Jellyfin.app/Contents/MacOS/ffprobe /usr/local/bin/ffprobe
  ```
- or leave `brew install ffmpeg` running overnight.

### Step 5. Claude Code

The official installer (updates itself):
```bash
curl -fsSL https://claude.ai/install.sh | bash
```
It shows no progress while downloading; that is normal. When it finishes, **open a new Terminal window** (⌘ N) and check:
```bash
claude --version
```

If you see `command not found: claude`, add the install folder to your PATH and check again:
```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc
```

**Sign in:** run `claude`; a sign-in page opens in the browser. Sign in with your paid Claude account, go back to Terminal and type `/exit`.

Detailed check: `claude doctor`.

### Step 6. Download Cinetic

**Option A — with git (recommended, easiest to update):**
```bash
git clone https://github.com/OlexaStudio/cinetic-app.git ~/cinetic-app
```

**Option B — as a ZIP:** on the repository page click **Code → Download ZIP**, unzip it, rename the folder to `cinetic-app` and move it to your home folder. Then clear the "downloaded from the internet" flag:
```bash
xattr -dr com.apple.quarantine ~/cinetic-app
```

### Step 7. Run the installer

```bash
cd ~/cinetic-app
./scripts/install.sh
```

The lines marked ▸ show what is happening:
1. checks for macOS 13+, Claude Code, Node 22+ and Python 3.11+;
2. ffmpeg (installed with Homebrew if missing);
3. installs the cinetic skill: `npx skills add Leonxlnx/cinetic -g -a claude-code -y`. The skills installer may show a security summary marked **MEDIUM**. That is about the sound library the skill downloads; Snyk rates the actual risk as low (0.10);
4. the Python environment `~/.venvs/cinetic` and its packages (a few hundred MB, 5–15 minutes);
5. copies `Cinetic.app` to `~/Applications`.

If you see `permission denied`, run `chmod +x scripts/*.sh` and start again.

### Step 8. Check that everything is in place

```bash
./scripts/check.sh
```
Every line should have a green ✓ and the last line should say **All set**. Each red ✖ comes with the command that fixes it.

### Step 9. First launch

1. ⌘ Space → **Cinetic** → Enter. To keep it handy, drag its icon to the permanent part of the Dock.
2. If macOS blocks it: **System Settings → Privacy & Security → "Open Anyway"**, or run:
   `xattr -dr com.apple.quarantine ~/Applications/Cinetic.app`
3. **First test film:** 10 s, fast mode, one line of description. In 30–60 minutes you will know the whole chain works.

### Updating

```bash
cd ~/cinetic-app && git pull && ./scripts/install.sh
```
Your films and settings in `~/Movies/Cinetic` are not touched. The cinetic skill updates with the same `npx skills add …` command (run by `install.sh`). Claude Code from the official installer updates itself.

### Uninstalling

```bash
rm -rf ~/Applications/Cinetic.app ~/.venvs/cinetic ~/cinetic-app
rm -rf ~/.claude/skills/cinetic ~/.claude/skills/cinetic-studio
```
Delete the films folder `~/Movies/Cinetic` only if you no longer need the videos. Homebrew packages (`node`, `python@3.12`, `ffmpeg`) can stay or be removed with `brew uninstall`.

### Manual install (without the script)

If you prefer to see every step, this is exactly what `install.sh` does:
```bash
npx -y skills add Leonxlnx/cinetic -g -a claude-code -y
python3.12 -m venv ~/.venvs/cinetic
~/.venvs/cinetic/bin/pip install --upgrade pip
~/.venvs/cinetic/bin/pip install -r ~/cinetic-app/requirements.txt
mkdir -p ~/Applications ~/Movies/Cinetic
cp -R ~/cinetic-app/app/Cinetic.app ~/Applications/
```

### If something goes wrong

| What you see | What to do |
|---|---|
| `zsh: command not found: brew` | on Apple Silicon run the two `shellenv` commands from step 3 |
| `Node 18 found; the cinetic skill needs Node 22+` | `brew upgrade node` |
| `claude: command not found` | the PATH command from step 5, then a new Terminal window |
| the installer says "Claude Code not found" although it is installed | open a new Terminal window, or set the path: `export CINETIC_CLAUDE=/path/to/claude` |
| `Could not build wheels for llvmlite` (Intel) | packages were not installed from the repository's `requirements.txt`, which pins Intel-compatible versions; run `install.sh` again |
| `brew install ffmpeg` builds for hours (Intel) | Ctrl+C and link a ready ffmpeg (step 4) |
| the app does not open or closes at once | read `~/Movies/Cinetic/.app.log`; check `~/.venvs/cinetic/bin/python -c "import webview"` |
| a "Missing components" banner in the window | `./scripts/check.sh` shows what is missing |
| "the app is damaged" / "unidentified developer" | the `xattr` command from step 9 |

## 3. The window

- **Left panel:** "New film", the "My films" gallery with thumbnails and status (green dot: done, pulsing orange: in progress, red: failed), "Open folder".
- **Top right:** theme switch (☀️ light, 🌙 dark, 🖥 system) and the interface language (UA, EN, DE, FR, IT, ES). Both choices are remembered, and the theme also switches the macOS window frame.

## 4. Making a film

### What we promote and description
The product, website or brand name (required) and a short description: what it is, who it is for, the key message, 2–3 benefits. **The description can be in any language.** The language of the text inside the film is set separately (see below).

### Photos & logo (optional)
- **Logo:** one PNG, SVG or JPG. Claude uses it as the brand mark and never redraws it.
- **Photos:** up to 30 files (JPG, PNG, WebP, iPhone HEIC). Thumbnails show on the form; remove one with its ×.
- HEIC is converted to JPG automatically at start.
- A yellow "!" means the photo is under 1280 px and may look soft in the film.
- Claude builds the film around your photos and never swaps them for stock. All photos are graded into one look and acted on: slow push-ins, masks, a "developing" effect, before/after comparisons. A photo is dropped only if it is blurry at the size it would be shown, and Claude names any dropped photo.
- **Tip:** bright, sharp photos from 1920 px with one clear subject work best. 5–10 good photos beat 30 mixed ones.

### Film type
| Type | Use |
|---|---|
| Launch teaser | intrigue and the core idea |
| Feature loop | shows one capability |
| Logo sting | short logo animation (length set to 6 s) |
| Social vertical | vertical film (format switches to 9:16) |

### Format and length
- **Formats:** 16:9 (YouTube, website, 1920×1080), 9:16 (Reels, TikTok, Shorts, 1080×1920), 1:1 (feed, 1080×1080).
- **Length:** 6, 10, 15, 20, 25 or 30 s. Longer films take proportionally longer to render.

### On-screen text languages
- Pick one or several: English, Українська, Deutsch, Français, Italiano, Español, עברית. A number next to each selected language shows the order; **the first one is the main language**.
- The film is built once in the main language. Each extra language is rendered as its own file with the same animation and translated text. Brand names stay untranslated; Hebrew reads right to left.
- Each extra language is one more render, roughly +10–20 minutes.
- Files are named `name-uk.mp4`, `name-en.mp4` and so on. With one language the file is simply `name.mp4`.

### Brand, colours, website
- **Brand:** free text about style, font and mood. It overrides the default style.
- **Brand colours:** accent and background, picked with a colour picker.
- **Website:** a link Claude studies for the brand's style.

### Sound and music
- **Sound:** effects synced to the motion. Off means a silent film.
- **Music → Auto:** Claude picks from the skill's built-in library: 39 tracks with measured tempo and beats (31 from Mixkit, 8 under CC BY) plus Mixkit sound effects. Tracks that need no credit are preferred; any required credit line goes into `film/CREDITS.md`.
- **Music → Own:** choose your own track (MP3, WAV, M4A, AAC, AIFF, FLAC). Its length is shown next to it.
  - **How the fragment is chosen:** the skill's script measures the tempo (BPM) and beats, then looks for a start point where the film's main moment lands on a lift in the music. Cuts and moves sit on the beat. The ending is music only: it fades or stops, and the last 0.5–1 s is silent.
  - **"Start at" field:** empty means Claude picks the start. `1:05` or `65` starts the track exactly there.
  - **Length:** the track must be longer than the film, at least 10–15 s longer. No need to trim it to the film's length; the rest is cut off. If there is not enough music from the chosen point, the app will not start and shows a hint.

**Music licences.** The Mixkit free licence allows commercial use on the web, social media and online ads with no credit. It does not cover TV, radio or games. Read the [Mixkit licence](https://mixkit.co/license/) once yourself before delivering work to a client. For TV or broadcast, use licensed music in "Own" mode.

### Fast mode
Renders without motion blur, several times faster. Motion blur multiplies render time by 3–8×. Keep fast mode on for drafts and turn it off for the final version.

### Create film
On press, the form remembers your settings (except the name, description, website, photos and logo), a film folder is created and Claude Code starts in the background. The Mac stays awake while the film is being made.

## 5. While the film is being made

- A large timer and ticked stages: Idea → Project → Animation → Sound → Render → Review → Done. Stages can repeat, for example a review followed by a fix and another render.
- **Log** (expandable): what Claude is doing right now.
- **Stop** ends Claude and the render. Progress is lost.
- Closing the window during a run asks whether to stop the film.
- A macOS notification with a sound tells you when the film is ready.

## 6. A finished film

- The video plays in the window. With several languages, tabs above the player switch between them.
- **Open in QuickTime** and **Show in Finder**.
- **Export** (the file lands next to the video and Finder shows it):

| Option | What it is |
|---|---|
| Audio MP3 | 320 kbps, for phones and messengers |
| Audio WAV | lossless, for editing |
| MP4 for messengers | smaller file, up to 1280 px (Telegram, WhatsApp) |
| WebM for websites | VP9 + Opus, lightweight format for web pages |

**The main format** is MP4: H.264 video + AAC 48 kHz stereo audio. It plays on phones, in messengers, on social media, YouTube and websites. Loudness is around −16 LUFS, a normal level for the web.

## 7. Where the files are

Each film has its own folder `~/Movies/Cinetic/<date>-<name>/`:

| File | What it is |
|---|---|
| `<name>.mp4` / `<name>-<lang>.mp4` | the finished films |
| `brief.txt` | the exact brief Claude received |
| `meta.json` | the form settings and status |
| `run.log` | the full Claude Code session log |
| `thumb.jpg` | the gallery thumbnail |
| `assets/` | copies of your photos and logo |
| `music-own.*` | a copy of your track |
| `film/` | the Remotion project: the film's code, `BEATS.md` (script), `CREDITS.md` (music and image credits), `out/` (renders) |

`film/node_modules` takes ~1 GB. Once you are happy with a film you can delete that folder. To re-render later, run `npm install` in the `film` folder.

The app's settings are in `~/Movies/Cinetic/.settings.json`; the app's own error log is `~/Movies/Cinetic/.app.log`.

## 8. Safety and your account

- The app runs Claude Code in headless mode (`claude -p`) with file editing allowed and this tool list: Bash, Read, Write, Edit, Glob, Grep, Skill, Task, WebFetch, TodoWrite. Nobody is there to approve steps, so **commands run without confirmation**, as if you pressed "Allow" every time. Claude works in the film folder and the skill, but technically it can run any command.
- The app and this repository contain no credentials. Every user signs in to **their own** Claude Code, and usage is billed to their account.
- The skill's scripts only go online for openly licensed logos (Simple Icons, svgl, Wikimedia Commons) and for Mixkit sounds and music. The [Snyk report](https://skills.sh/Leonxlnx/cinetic) rates the sound library as low risk.

## 9. Common questions

- **No sound.** Watching through TeamViewer or other remote access usually does not carry the Mac's audio. Export MP3 or MP4, send it to yourself and listen on the phone.
- **"Missing components" banner:** Claude Code, the cinetic skill, `~/.venvs/cinetic` or ffmpeg is missing. `./scripts/check.sh` shows which; then run `./scripts/install.sh` again.
- **A film failed:** open its folder and read `run.log`; it shows where Claude stopped.
- **Very slow:** normal on Intel Macs. Use fast mode and short films for drafts. Apple Silicon Macs render many times faster.
- **Running out of space:** delete `film/node_modules` in old films.

## 10. Licences and credits

The app's code is MIT-licensed. Every third-party component (the cinetic skill, Remotion, Claude Code, ffmpeg, pywebview, Mixkit, the Python libraries) has its own licence; they are listed with links in [CREDITS.md](../CREDITS.md).
