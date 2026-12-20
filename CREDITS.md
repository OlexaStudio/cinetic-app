# Credits

Everything Cinetic uses, what it is used for, where it comes from and under which licence. Cinetic's own code is MIT-licensed; nothing below is relicensed by this project. Check each licence yourself before commercial use.

## Core

| Component | Used for | Licence / terms | Source |
|---|---|---|---|
| **cinetic** skill by Leonxlnx | the film-making workflow Claude follows: concepts, technique library, brand, timing, sound, rendering, QA | MIT | https://github.com/Leonxlnx/cinetic |
| **Claude Code** by Anthropic | runs the skill and makes the film (`claude -p`) | Anthropic [Consumer Terms](https://www.anthropic.com/legal/consumer-terms) (Free/Pro/Max/Ultra) or [Commercial Terms](https://www.anthropic.com/legal/commercial-terms) (Team/Enterprise/API); [Usage Policy](https://www.anthropic.com/legal/aup); [Claude Code legal & compliance](https://code.claude.com/docs/en/legal-and-compliance) | https://code.claude.com/docs |
| **Remotion** | renders the film from React code (installed by the skill inside each film project) | Remotion License: free for individuals and companies of up to 3 people; a Company License is required beyond that | https://www.remotion.dev · [licence & pricing](https://www.remotion.dev/docs/license/pricing) |
| **skills** CLI (`npx skills add`) by Vercel Labs | installs the cinetic skill for Claude Code | MIT | https://github.com/vercel-labs/skills |
| **FFmpeg** / ffprobe | rendering helpers, thumbnails, export, audio length | LGPL-2.1+ or GPL depending on the build you install | https://ffmpeg.org · [legal](https://ffmpeg.org/legal.html) |

Each user signs in to Claude Code with their own account; usage is billed to that account. Cinetic contains no credentials and does not pay for, resell or route anyone's Claude usage.

## App window

| Component | Used for | Licence | Source |
|---|---|---|---|
| **pywebview** | the native macOS window (WebKit) and the Python ↔ page bridge | BSD-3-Clause | https://pywebview.flowrl.com · https://github.com/r0x0r/pywebview |
| **PyObjC** (pulled in by pywebview) | app name and Dock icon, window appearance, file dialogs | MIT | https://github.com/ronaldoussoren/pyobjc |
| macOS `sips`, `iconutil`, `caffeinate`, `osascript` | thumbnails and HEIC → JPEG, the app icon, keeping the Mac awake, notifications | part of macOS | — |

## Python packages used by the skill's audio and image scripts

| Package | Licence | Source |
|---|---|---|
| numpy | BSD-3-Clause | https://numpy.org |
| scipy | BSD-3-Clause | https://scipy.org |
| soundfile | BSD-3-Clause | https://github.com/bastibe/python-soundfile |
| pyloudnorm | MIT | https://github.com/csteinmetz1/pyloudnorm |
| opencv-python | Apache-2.0 | https://github.com/opencv/opencv-python |
| librosa | ISC | https://librosa.org |
| numba / llvmlite (via librosa) | BSD-2-Clause | https://numba.pydata.org · https://github.com/numba/llvmlite |
| fonttools | MIT | https://github.com/fonttools/fonttools |
| brotli | MIT | https://github.com/google/brotli |
| uharfbuzz | Apache-2.0 | https://github.com/trufont/uharfbuzz |
| Pillow | MIT-CMU (HPND) | https://python-pillow.org |
| pytest (tests only) | MIT | https://docs.pytest.org |

## Media fetched by the skill at run time

These are not part of this repository. The skill downloads them into each film's `public/` folder and records every file in the film's `CREDITS.md`.

| Source | What | Licence / terms | Link |
|---|---|---|---|
| **Mixkit** | music and sound effects | Mixkit Free licences. Per the skill's notes: commercial use in web videos, social media and online ads allowed with no attribution; not for games, CD/DVD, TV or radio broadcast. Read the licence yourself before shipping. | https://mixkit.co/license/ |
| CC BY 4.0 tracks in the skill's shortlist | music | Creative Commons Attribution 4.0: credit required | https://creativecommons.org/licenses/by/4.0/ |
| **Simple Icons** | brand logos | CC0-1.0 (see their disclaimer about individual trademarks) | https://simpleicons.org |
| **svgl** | brand logos | MIT (per-logo rights belong to their owners) | https://svgl.app |
| **SVG Logos** (gilbarbara/logos) | brand logos | CC0-1.0 | https://github.com/gilbarbara/logos |
| **Wikimedia Commons** | logos and pictures | per file; the skill only uses public-domain or CC0 files | https://commons.wikimedia.org |

Brand logos are trademarks of their owners even when the image file itself is freely licensed.

## Tools used to install

| Tool | Licence | Link |
|---|---|---|
| Homebrew | BSD-2-Clause | https://brew.sh |
| Node.js / npm | MIT | https://nodejs.org |
| Python | PSF License | https://www.python.org |

## Security review

The skills installer shows a [Snyk report](https://skills.sh/Leonxlnx/cinetic) for the cinetic skill: one MEDIUM finding (W011, third-party content exposure) because the sound step reads a public sound and music catalogue; Snyk rates the exposure itself as low (0.10). A manual read of the skill's scripts for this project found no `sudo`, no destructive deletes and network calls only to the logo and Mixkit sources listed above.

## Authorship

The app (backend, interface, installer, tests and manuals) was written by Olexiy ([@StroybatPing](https://github.com/StroybatPing)) with the help of Claude (Anthropic). The icon was drawn in code (`scripts/make_icon.py`).
