#!/usr/bin/env python3
"""Cinetic: a premium macOS window (WebKit via pywebview) over the cinetic Claude Code skill."""
import json
import os
import re
import shutil
import signal
import subprocess
import threading
import time
from datetime import datetime
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote

import webview

HOME = Path.home()
FILMS_ROOT = HOME / "Movies" / "Cinetic"
SKILL_DIR = HOME / ".claude" / "skills" / "cinetic"
VENV_PY = HOME / ".venvs" / "cinetic" / "bin" / "python"
SETTINGS_FILE = FILMS_ROOT / ".settings.json"
HERE = Path(__file__).resolve().parent

# Tools the headless session may use without asking (nobody is there to approve).
ALLOWED_TOOLS = "Bash,Read,Write,Edit,Glob,Grep,Skill,Task,WebFetch,TodoWrite"

KINDS = {
    "teaser": "a launch teaser",
    "feature": "a feature loop that shows one feature",
    "logo": "a short logo sting",
    "vertical": "a vertical social video",
}
FORMATS = {"16x9": "16:9, 1920x1080", "9x16": "9:16, 1080x1920", "1x1": "1:1, 1080x1080"}
DURATIONS = ["6", "10", "15", "20", "25", "30"]
TEXT_LANGS = {"en": "English", "uk": "Ukrainian", "de": "German", "fr": "French",
              "it": "Italian", "es": "Spanish", "he": "Hebrew"}
UI_LANGS = ["uk", "en", "de", "fr", "it", "es"]
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif", ".svg"}
MAX_PHOTOS = 30
AUDIO_EXT = {".mp3", ".wav", ".m4a", ".aac", ".aif", ".aiff", ".flac"}
THEMES = ["light", "dark", "system"]
STAGES = ["plan", "project", "animation", "sound", "render", "qa", "done"]

# Substrings of Bash commands mapped to a stage (first match wins).
PHASES = [
    ("new-film", "project"), ("npm install", "project"), ("npm i ", "project"),
    ("pick.py", "plan"), ("sfx.mjs", "sound"), ("earshot", "sound"),
    ("logos.mjs", "animation"), ("assets.mjs", "animation"),
    ("frames.mjs render", "render"), ("frames.mjs strip", "qa"), ("frames.mjs motion", "qa"),
    ("frames.mjs check", "qa"), ("remotion render", "render"), ("render", "render"),
    ("audit", "qa"), ("ffmpeg", "render"),
]

# Export presets: output suffix and ffmpeg arguments (between input and output).
EXPORTS = {
    "mp3": (".mp3", ["-vn", "-c:a", "libmp3lame", "-b:a", "320k"]),
    "wav": (".wav", ["-vn", "-c:a", "pcm_s16le"]),
    "small": ("-small.mp4", ["-vf", "scale='if(gt(iw,ih),min(1280,iw),-2)':'if(gt(iw,ih),-2,min(1280,ih))'",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-pix_fmt", "yuv420p",
                             "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart"]),
    "webm": (".webm", ["-c:v", "libvpx-vp9", "-crf", "34", "-b:v", "0", "-row-mt", "1", "-deadline", "good",
                       "-cpu-used", "4", "-c:a", "libopus", "-b:a", "128k"]),
}

NOTIFY = {
    "uk": ("Ролик готовий", "Ролик не вдалося зробити"),
    "en": ("Your film is ready", "The film could not be made"),
    "de": ("Dein Film ist fertig", "Film konnte nicht erstellt werden"),
    "fr": ("Votre film est prêt", "Le film n'a pas pu être créé"),
    "it": ("Il video è pronto", "Impossibile creare il video"),
    "es": ("Tu vídeo está listo", "No se pudo crear el vídeo"),
}

DEFAULT_FORM = {"kind": "teaser", "format": "16x9", "duration": "30", "text_langs": ["en"], "sound": True,
                "fast": True, "use_colors": False, "c1": "#ff6a2b", "c2": "#0b0b10", "brand": "",
                "music": "auto", "music_file": "", "music_name": "", "music_start": "", "music_len": None}


# ---------------------------------------------------------------- helpers
def slugify(text):
    slug = re.sub(r"[^\w]+", "-", text.strip().lower(), flags=re.UNICODE).strip("-_")
    return slug[:40] or "film"


def short(text, n=160):
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[: n - 1] + "…"


EXTRA_PATH = [str(HOME / ".local" / "bin"), str(HOME / ".claude" / "local"), "/opt/homebrew/bin", "/usr/local/bin",
              "/usr/bin", "/bin", "/usr/sbin", "/sbin"]


def run_env():
    env = os.environ.copy()
    env["PATH"] = ":".join(EXTRA_PATH + [env.get("PATH", "")])
    env["PYTHON"] = str(VENV_PY)
    return env


def find_claude():
    """Claude Code binary: $CINETIC_CLAUDE, then the usual install locations."""
    custom = os.environ.get("CINETIC_CLAUDE")
    if custom and Path(custom).exists():
        return custom
    return shutil.which("claude", path=run_env()["PATH"]) or "/usr/local/bin/claude"


CLAUDE_BIN = find_claude()


def load_settings():
    try:
        s = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        s = {}
    s.setdefault("ui_lang", "uk")
    if s.get("theme") not in THEMES:
        s["theme"] = "system"
    s["last"] = {**DEFAULT_FORM, **(s.get("last") or {})}
    return s


def save_settings(patch):
    s = load_settings()
    s.update(patch)
    try:
        FILMS_ROOT.mkdir(parents=True, exist_ok=True)
        SETTINGS_FILE.write_text(json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass
    return s


def env_problems():
    problems = []
    if not Path(CLAUDE_BIN).exists():
        problems.append("Claude Code")
    if not SKILL_DIR.exists():
        problems.append("cinetic skill")
    if not VENV_PY.exists():
        problems.append("~/.venvs/cinetic")
    if not shutil.which("ffmpeg", path=run_env()["PATH"]):
        problems.append("ffmpeg")
    return problems


def clean_form(form):
    """Validate the form coming from the page; unknown values fall back to defaults."""
    f = form or {}
    color = re.compile(r"^#[0-9a-fA-F]{6}$")
    d = {
        "product": short(f.get("product", ""), 120),
        "about": str(f.get("about", ""))[:2000].strip(),
        "brand": short(f.get("brand", ""), 300),
        "url": short(f.get("url", ""), 300),
        "kind": f.get("kind") if f.get("kind") in KINDS else "teaser",
        "format": f.get("format") if f.get("format") in FORMATS else "16x9",
        "duration": str(f.get("duration")) if str(f.get("duration")) in DURATIONS else "30",
        "text_langs": [c for c in dict.fromkeys(f.get("text_langs") if isinstance(f.get("text_langs"), list)
                                                else [f.get("text_lang")]) if c in TEXT_LANGS] or ["en"],
        "sound": bool(f.get("sound", True)),
        "fast": bool(f.get("fast", True)),
        "use_colors": bool(f.get("use_colors", False)),
        "c1": f.get("c1") if color.match(str(f.get("c1", ""))) else DEFAULT_FORM["c1"],
        "c2": f.get("c2") if color.match(str(f.get("c2", ""))) else DEFAULT_FORM["c2"],
        "music": "own" if f.get("music") == "own" else "auto",
        "music_file": str(f.get("music_file") or "")[:1000],
        "music_name": short(f.get("music_name") or "", 120),
        "music_start": short(f.get("music_start") or "", 12),
        "music_len": f.get("music_len") if isinstance(f.get("music_len"), (int, float)) else None,
        "photos": [str(x)[:1000] for x in (f.get("photos") or []) if isinstance(x, str)][:MAX_PHOTOS],
        "logo": str(f.get("logo") or "")[:1000],
    }
    return d


def parse_time(text):
    """'1:05', '65' or '65.5' -> seconds; '' -> None; anything else -> ValueError."""
    text = str(text or "").strip()
    if not text:
        return None
    m = re.fullmatch(r"(\d{1,2}):([0-5]?\d(?:\.\d+)?)", text)
    if m:
        return int(m.group(1)) * 60 + float(m.group(2))
    if re.fullmatch(r"\d+(?:\.\d+)?", text):
        return float(text)
    raise ValueError(text)


def audio_len(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       env=run_env(), capture_output=True, text=True, check=False)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


def image_info(path):
    """Width, height and a small JPEG data URL for the page; SVG gets no thumbnail."""
    import base64, tempfile
    info = {"path": str(path), "name": path.name, "w": None, "h": None, "thumb": None}
    if path.suffix.lower() == ".svg":
        return info
    r = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(path)], capture_output=True, text=True, check=False)
    for key, val in re.findall(r"pixel(Width|Height):\s*(\d+)", r.stdout):
        info["w" if key == "Width" else "h"] = int(val)
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "t.jpg"
        subprocess.run(["sips", "-Z", "240", "-s", "format", "jpeg", str(path), "--out", str(out)],
                       capture_output=True, check=False)
        if out.exists():
            info["thumb"] = "data:image/jpeg;base64," + base64.b64encode(out.read_bytes()).decode()
    return info


def copy_image(src, dest_stem):
    """Copy a picture into the job; HEIC/HEIF become JPEG because the renderer cannot read them."""
    ext = src.suffix.lower()
    if ext in (".heic", ".heif"):
        dest = dest_stem.with_suffix(".jpg")
        subprocess.run(["sips", "-s", "format", "jpeg", str(src), "--out", str(dest)], capture_output=True, check=False)
    else:
        dest = dest_stem.with_suffix(ext)
        shutil.copy2(src, dest)
    return dest if dest.exists() else None


def build_prompt(d, film_dir, finals):
    langs = d["text_langs"]
    names = [TEXT_LANGS[c] for c in langs]
    lines = [
        "Use the cinetic skill to direct and render one short film, start to finish.",
        "Nobody is watching this session: never ask questions or wait for approval. Make every creative "
        "decision yourself, pick the strongest concept and carry on until every final render exists.",
        f'Create the film project in "{film_dir}" (it does not exist yet; use it as the <folder> for new-film.mjs).',
        "",
        "BRIEF (it may be written in Ukrainian or another language; that is not the film's language)",
        f"- Product / brand: {d['product']}",
        f"- What it is and what the film must say: {d['about'] or '(nothing more; infer it from the name)'}",
        f"- Film type: {KINDS[d['kind']]}",
        f"- Format: {FORMATS[d['format']]}",
        f"- Length: about {d['duration']} seconds",
    ]
    if len(langs) == 1:
        lines.append(f"- Language of all on-screen text: {names[0]}")
    else:
        lines.append(
            f"- On-screen text languages: {', '.join(names)}. Build and finish the film once in {names[0]}. "
            "Then, without changing the concept, motion or timing, render one more master per other language "
            "with every on-screen word translated naturally by you. Adapt line breaks and type size so each "
            "line fits; keep brand and product names as they are; Hebrew reads right to left. Keep the text "
            "in one place (props or a strings table) so each language is a re-render, not a rebuild.")
    if d.get("logo_path"):
        lines.append(f'- Brand logo, the user\'s own file: "{d["logo_path"]}". Use it as the mark; do not redraw or recolour it.')
    if d.get("photo_paths"):
        lines.append(f"- The user's own photos ({len(d['photo_paths'])}), cleared for use:")
        lines += [f'  - "{x}"' for x in d["photo_paths"]]
        lines.append("  Copy them into the film's public/img/ and make them the film's imagery: they show the real "
                     "product, people or place, so never replace them with stock or code-drawn stand-ins. Grade them "
                     "as one image world, act on them (push, mask, develop, compare) and put the strongest ones on "
                     "the key beats. Drop a photo only if it is blurry at the size it would be shown, and name every "
                     "dropped photo in your final summary.")
    if d["brand"]:
        lines.append(f"- Brand notes (override your defaults): {d['brand']}")
    if d["use_colors"]:
        lines.append(f"- Brand colours (override your palette): accent {d['c1']}, background {d['c2']}")
    if d["url"]:
        lines.append(f"- Website to study for the brand: {d['url']}")
    if not d["sound"]:
        lines.append("- No sound: render a silent film and skip the sound steps.")
    elif d.get("music_path"):
        lines.append(f'- Music: use the user\'s own track "{d["music_path"]}" as the music bed (the user has cleared '
                     "its licence). Copy it into the film's public/music/, register it in music.json with licence "
                     "'user-supplied', measure its tempo with the kit and cut to its beat. Do not fetch other music.")
        if d.get("music_start_s") is not None:
            lines.append(f"- Start the track at exactly {d['music_start_s']:.2f} s (startFrom={d['music_start_s']:.2f}): the user "
                         "chose this fragment. Build the beat grid from there and do not pick another start.")
        else:
            lines.append("- Pick the start point in the track yourself so the film's main hit lands on a lift.")
    else:
        lines.append("- Music: choose from the kit's licensed shortlist and prefer tracks that need no credit "
                     "(mixkit-music-free). Any credit line goes into the film's CREDITS.md, as the kit does.")
    if d["fast"]:
        lines.append("- Speed matters more than polish: skip motion blur on the masters and keep QA passes short.")
    else:
        lines.append("- Render full motion-blurred masters.")
    lines.append("")
    if len(langs) == 1:
        path = finals[langs[0]]
        lines.append(f'When the master is rendered, copy it to "{path}" and end with one line: DONE {path}')
    else:
        lines.append("When all masters are rendered, copy each one to its path:")
        lines += [f'- {TEXT_LANGS[c]}: "{finals[c]}"' for c in langs]
        lines.append("End with one line per file: DONE <path>")
    return "\n".join(lines)


def collect_videos(job, meta, extra=()):
    """Finished masters as [{"lang", "path"}], one per on-screen language when possible."""
    langs = meta.get("text_langs") or [meta.get("text_lang") or "en"]
    finals = meta.get("finals") or {}
    found = []
    for code in langs:
        cands = [finals.get(code)] + sorted(str(x) for x in job.glob(f"*-{code}.mp4"))
        path = next((c for c in cands if c and Path(c).exists()), None)
        if path:
            found.append({"lang": code, "path": str(path)})
    if not found:
        v = find_video(job, [x for x in list(extra) + [meta.get("video")] if x])
        if v:
            found.append({"lang": langs[0], "path": str(v)})
    return found


def tool_event(name, inp):
    """Return (event or None, stage or None) for one tool call."""
    if name == "Bash":
        cmd = inp.get("command", "")
        stage = next((s for key, s in PHASES if key in cmd), None)
        return {"t": "tool", "k": "bash", "a": short(inp.get("description") or cmd)}, stage
    if name in ("Write", "Edit"):
        path = inp.get("file_path", "")
        stage = "animation" if path.endswith((".tsx", ".ts")) else None
        return {"t": "tool", "k": name.lower(), "a": Path(path).name}, stage
    if name == "Skill":
        return {"t": "tool", "k": "skill", "a": inp.get("skill", "")}, "plan"
    if name == "Task":
        return {"t": "tool", "k": "task", "a": short(inp.get("description", ""), 90)}, None
    if name == "WebFetch":
        return {"t": "tool", "k": "web", "a": inp.get("url", "")}, "plan"
    return None, None


def find_video(job, hints=()):
    for p in hints:
        if p and Path(p).exists():
            return Path(p)
    # Only look where renders land; never walk node_modules.
    vids = [p for p in list(job.glob("*.mp4")) + list((job / "film" / "out").glob("*.mp4")) if "preview" not in p.name]
    return max(vids, key=lambda p: p.stat().st_mtime) if vids else None


def make_thumb(video, job):
    thumb = job / "thumb.jpg"
    if not thumb.exists() and video:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1", "-i", str(video), "-frames:v", "1",
                        "-vf", "scale=640:-2", str(thumb)], env=run_env(), check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return thumb if thumb.exists() else None


def notify(title):
    safe = title.replace('"', "'")
    subprocess.run(["osascript", "-e", f'display notification "{safe}" with title "Cinetic" sound name "Glass"'],
                   check=False)


# ---------------------------------------------------------------- media server (byte ranges for <video>)
class RangeHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def end_headers(self):
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_head(self):
        self._remaining = None
        rng = self.headers.get("Range")
        path = self.translate_path(self.path)
        if not rng or not os.path.isfile(path):
            return super().send_head()
        size = os.path.getsize(path)
        m = re.match(r"bytes=(\d*)-(\d*)", rng)
        if not m:
            return super().send_head()
        if m.group(1):
            start = int(m.group(1))
            end = int(m.group(2)) if m.group(2) else size - 1
        else:
            start, end = max(size - int(m.group(2) or 0), 0), size - 1
        end = min(end, size - 1)
        if start > end:
            self.send_error(416)
            return None
        f = open(path, "rb")
        f.seek(start)
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        self._remaining = end - start + 1
        return f

    def copyfile(self, source, outputfile):
        remaining = getattr(self, "_remaining", None)
        try:
            if remaining is None:
                return super().copyfile(source, outputfile)
            while remaining > 0:
                chunk = source.read(min(65536, remaining))
                if not chunk:
                    break
                outputfile.write(chunk)
                remaining -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass


def start_media_server():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(RangeHandler, directory=str(FILMS_ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{srv.server_address[1]}/"


# ---------------------------------------------------------------- API exposed to the page
class Api:
    def __init__(self, base_url):
        self._base = base_url
        self._lock = threading.Lock()
        self._proc = None
        self._events = []
        self._state = {"status": "idle"}
        self._window = None
        self._final = None
        self._done_paths = []
        self._stopped = False

    def _url(self, path):
        rel = Path(path).relative_to(FILMS_ROOT).as_posix()
        return self._base + quote(rel)

    def _running(self):
        return self._proc is not None and self._proc.poll() is None

    # ---- page calls
    def init(self):
        return {"settings": load_settings(), "problems": env_problems(), "films": self.films(),
                "running": self._running()}

    def save_settings(self, patch):
        allowed = {k: v for k, v in (patch or {}).items() if k in ("ui_lang", "last")}
        if allowed.get("ui_lang") not in UI_LANGS:
            allowed.pop("ui_lang", None)
        save_settings(allowed)
        return True

    def set_theme(self, theme):
        if theme not in THEMES:
            return False
        save_settings({"theme": theme})
        write_theme_js(theme)
        try:
            from PyObjCTools import AppHelper
            AppHelper.callAfter(apply_appearance, theme)
        except Exception:
            pass
        return True

    def pick_images(self, kind):
        dialog = webview.FileDialog.OPEN if hasattr(webview, "FileDialog") else webview.OPEN_DIALOG
        res = self._window.create_file_dialog(
            dialog, allow_multiple=(kind == "photos"),
            file_types=("Images (*.jpg;*.jpeg;*.png;*.webp;*.heic;*.heif;*.svg)",))
        if not res:
            return []
        files = [Path(x) for x in (res if isinstance(res, (list, tuple)) else [res])]
        return [image_info(x) for x in files if x.suffix.lower() in IMAGE_EXT][:MAX_PHOTOS]

    def pick_music(self):
        kind = webview.FileDialog.OPEN if hasattr(webview, "FileDialog") else webview.OPEN_DIALOG
        res = self._window.create_file_dialog(
            kind, allow_multiple=False, file_types=("Audio (*.mp3;*.wav;*.m4a;*.aac;*.aif;*.aiff;*.flac)",))
        if not res:
            return None
        chosen = Path(res[0] if isinstance(res, (list, tuple)) else res)
        return {"path": str(chosen), "name": chosen.name, "length": audio_len(chosen)}

    def films(self):
        out = []
        if not FILMS_ROOT.exists():
            return out
        for job in sorted((x for x in FILMS_ROOT.iterdir() if x.is_dir() and not x.name.startswith(".")),
                          key=lambda x: x.name, reverse=True):
            try:
                meta = json.loads((job / "meta.json").read_text(encoding="utf-8"))
            except (OSError, ValueError):
                meta = {}
            status = meta.get("status", "unknown")
            if status == "running" and not (self._running() and self._state.get("film_id") == job.name):
                status = "failed"
            videos = collect_videos(job, meta) if status != "running" else []
            thumb = make_thumb(Path(videos[0]["path"]), job) if videos else None
            out.append({
                "id": job.name, "product": meta.get("product") or job.name, "created": meta.get("created"),
                "kind": meta.get("kind"), "format": meta.get("format"), "duration": meta.get("duration"),
                "langs": meta.get("text_langs") or ([meta["text_lang"]] if meta.get("text_lang") else []),
                "status": "done" if videos else status,
                "videos": [{"lang": v["lang"], "video": v["path"], "video_url": self._url(v["path"])} for v in videos],
                "video": videos[0]["path"] if videos else None,
                "thumb_url": self._url(thumb) if thumb else None, "path": str(job),
            })
        return out

    def start(self, form):
        with self._lock:
            if self._running():
                return {"ok": False, "error": "busy"}
        d = clean_form(form)
        if not d["product"]:
            return {"ok": False, "error": "empty_product"}
        own = Path(d["music_file"]) if d["sound"] and d["music"] == "own" else None
        if own and not (own.is_file() and own.suffix.lower() in AUDIO_EXT):
            return {"ok": False, "error": "music_missing"}
        photos = [Path(x) for x in d["photos"]]
        logo = Path(d["logo"]) if d["logo"] else None
        for img in photos + ([logo] if logo else []):
            if not (img.is_file() and img.suffix.lower() in IMAGE_EXT):
                return {"ok": False, "error": "media_missing"}
        if own:
            try:
                d["music_start_s"] = parse_time(d["music_start"])
            except ValueError:
                return {"ok": False, "error": "bad_start"}
            length = audio_len(own)
            if length and length - (d["music_start_s"] or 0) < int(d["duration"]) + 1:
                return {"ok": False, "error": "music_short"}
        save_settings({"last": {k: d[k] for k in DEFAULT_FORM}})
        slug = slugify(d["product"])
        job = FILMS_ROOT / f"{datetime.now():%Y-%m-%d_%H%M%S}-{slug}"
        job.mkdir(parents=True, exist_ok=False)
        langs = d["text_langs"]
        finals = {c: job / (f"{slug}.mp4" if len(langs) == 1 else f"{slug}-{c}.mp4") for c in langs}
        self._final = finals[langs[0]]
        if photos or logo:
            assets = job / "assets"
            assets.mkdir()
            d["photo_paths"] = [str(x) for i, img in enumerate(photos, 1)
                                if (x := copy_image(img, assets / f"photo-{i:02d}"))]
            if logo:
                got = copy_image(logo, assets / "logo")
                d["logo_path"] = str(got) if got else ""
        if own:
            d["music_path"] = str(job / f"music-own{own.suffix.lower()}")
            shutil.copy2(own, d["music_path"])
        prompt = build_prompt(d, job / "film", finals)
        (job / "brief.txt").write_text(prompt, encoding="utf-8")
        meta = {**d, "finals": {c: str(x) for c, x in finals.items()}, "created": datetime.now().isoformat(timespec="seconds"), "status": "running"}
        (job / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

        cmd = [CLAUDE_BIN, "-p", "--output-format", "stream-json", "--verbose",
               "--permission-mode", "acceptEdits", "--allowedTools", ALLOWED_TOOLS, "--add-dir", str(SKILL_DIR)]
        try:
            proc = subprocess.Popen(cmd, cwd=job, env=run_env(), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, text=True, bufsize=1, start_new_session=True)
        except OSError as e:
            self._set_meta(job, status="failed")
            return {"ok": False, "error": str(e)}
        proc.stdin.write(prompt)
        proc.stdin.close()
        # Keep the Mac awake while the session runs.
        subprocess.Popen(["caffeinate", "-im", "-w", str(proc.pid)])
        with self._lock:
            self._proc = proc
            self._events = []
            self._done_paths = []
            self._stopped = False
            self._state = {"status": "running", "film_id": job.name, "product": d["product"], "stage": None,
                           "max_stage": -1, "started": time.time()}
        threading.Thread(target=self._reader, args=(proc, job), daemon=True).start()
        return {"ok": True, "film_id": job.name}

    def poll(self, cursor):
        with self._lock:
            cursor = max(0, int(cursor or 0))
            events = self._events[cursor:]
            return {"events": events, "cursor": cursor + len(events), "state": dict(self._state)}

    def stop(self):
        proc = self._proc
        if not proc or proc.poll() is not None:
            return False
        self._stopped = True
        self._push({"t": "warn", "a": "■"})
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        except (ProcessLookupError, PermissionError):
            return False

        def hard_kill():
            time.sleep(5)
            if proc.poll() is None:
                try:
                    os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
                except (ProcessLookupError, PermissionError):
                    pass
        threading.Thread(target=hard_kill, daemon=True).start()
        return True

    def open_path(self, path):
        p = Path(path or "")
        if p.exists() and FILMS_ROOT in p.resolve().parents:
            subprocess.run(["open", str(p)], check=False)

    def reveal(self, path):
        p = Path(path or "")
        if p.exists() and (p.resolve() == FILMS_ROOT or FILMS_ROOT in p.resolve().parents):
            subprocess.run(["open", "-R", str(p)] if p.is_file() else ["open", str(p)], check=False)

    def export(self, path, preset):
        """Convert a finished video with ffmpeg; the result lands next to it and is shown in Finder."""
        src = Path(path or "")
        if preset not in EXPORTS or not src.is_file() or FILMS_ROOT not in src.resolve().parents:
            return {"ok": False, "error": "bad request"}
        suffix, args = EXPORTS[preset]
        out = src.with_name(src.stem + suffix)
        r = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(src), *args, str(out)],
                           env=run_env(), capture_output=True, text=True, check=False)
        if r.returncode != 0 or not out.exists():
            return {"ok": False, "error": short(r.stderr or "ffmpeg failed", 200)}
        subprocess.run(["open", "-R", str(out)], check=False)
        size_mb = out.stat().st_size / 1_048_576
        return {"ok": True, "path": str(out), "name": out.name, "size": f"{size_mb:.1f} MB"}

    def open_folder(self):
        subprocess.run(["open", str(FILMS_ROOT)], check=False)

    # ---- internals
    def _push(self, ev):
        with self._lock:
            self._events.append(ev)

    def _set_meta(self, job, **patch):
        try:
            meta = json.loads((job / "meta.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            meta = {}
        meta.update(patch)
        (job / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    def _set_stage(self, stage):
        with self._lock:
            self._state["stage"] = stage
            self._state["max_stage"] = max(self._state.get("max_stage", -1), STAGES.index(stage))

    def _reader(self, proc, job):
        with open(job / "run.log", "a", encoding="utf-8") as log:
            for line in proc.stdout:
                log.write(line)
                log.flush()
                line = line.strip()
                if not line:
                    continue
                try:
                    ev = json.loads(line)
                except ValueError:
                    if not line.startswith("Warning: no stdin"):
                        self._push({"t": "warn", "a": short(line, 300)})
                    continue
                self._handle(ev)
        proc.wait()
        self._finish(proc.returncode, job)

    def _handle(self, ev):
        t = ev.get("type")
        if t == "system" and ev.get("subtype") == "init":
            self._push({"t": "info", "k": "session", "a": ev.get("model", "?")})
        elif t == "assistant":
            for b in ev.get("message", {}).get("content", []) or []:
                if b.get("type") == "text" and b.get("text", "").strip():
                    self._push({"t": "text", "a": b["text"].strip()[:4000]})
                elif b.get("type") == "tool_use":
                    item, stage = tool_event(b.get("name", ""), b.get("input") or {})
                    if item:
                        self._push(item)
                    if stage:
                        self._set_stage(stage)
        elif t == "user":
            content = ev.get("message", {}).get("content", [])
            for b in content if isinstance(content, list) else []:
                if isinstance(b, dict) and b.get("type") == "tool_result" and b.get("is_error"):
                    c = b.get("content")
                    text = c if isinstance(c, str) else " ".join(
                        x.get("text", "") for x in (c or []) if isinstance(x, dict))
                    first = text.strip().splitlines()[0] if text.strip() else "error"
                    self._push({"t": "warn", "a": short(first, 220)})
        elif t == "result":
            self._done_paths = [x.strip().strip('"') for x in
                                re.findall(r"DONE\s+(\S[^\n]*?\.mp4)", ev.get("result") or "")]
            self._push({"t": "info", "k": "summary", "error": bool(ev.get("is_error")), "a": {
                "minutes": round((ev.get("duration_ms") or 0) / 60000), "turns": ev.get("num_turns")}})

    def _finish(self, code, job):
        try:
            meta = json.loads((job / "meta.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            meta = {}
        videos = collect_videos(job, meta, self._done_paths + [self._final])
        if videos:
            make_thumb(Path(videos[0]["path"]), job)
            status = "done"
        else:
            status = "stopped" if self._stopped else "failed"
        self._set_meta(job, status=status, video=videos[0]["path"] if videos else None,
                       videos=videos, exit_code=code)
        with self._lock:
            self._state["status"] = status
            if status == "done":
                self._state["stage"] = "done"
                self._state["max_stage"] = len(STAGES) - 1
        if status != "stopped":
            lang = load_settings().get("ui_lang", "uk")
            ok_msg, fail_msg = NOTIFY.get(lang, NOTIFY["en"])
            notify(ok_msg if status == "done" else fail_msg)

    def _on_closing(self):
        if self._running():
            lang = load_settings().get("ui_lang", "uk")
            msg = {"uk": "Ролик ще робиться. Зупинити і вийти?", "en": "A film is still being made. Stop and quit?",
                   "de": "Ein Film wird noch erstellt. Stoppen und beenden?",
                   "fr": "Un film est en cours. Arrêter et quitter ?",
                   "it": "Un video è in corso. Interrompere e uscire?",
                   "es": "Se está creando un vídeo. ¿Detener y salir?"}.get(lang)
            if not self._window.create_confirmation_dialog("Cinetic", msg):
                return False
            self.stop()
        return True


def write_theme_js(theme):
    """Tiny script the page loads in <head>, so the first paint already has the right theme."""
    try:
        (HERE / "ui" / "theme.js").write_text(f'document.documentElement.dataset.theme="{theme}";\n', encoding="utf-8")
    except OSError:
        pass


def system_is_dark():
    r = subprocess.run(["defaults", "read", "-g", "AppleInterfaceStyle"], capture_output=True, text=True, check=False)
    return r.stdout.strip().lower() == "dark"


def apply_appearance(theme):
    """Match the native window frame to the theme (must run on the main thread)."""
    try:
        from AppKit import NSAppearance, NSApplication
        names = {"light": "NSAppearanceNameAqua", "dark": "NSAppearanceNameDarkAqua"}
        app = NSApplication.sharedApplication()
        app.setAppearance_(NSAppearance.appearanceNamed_(names[theme]) if theme in names else None)
    except Exception:
        pass


def brand_process():
    """Show "Cinetic" and its icon in the menu bar and Dock instead of "Python"."""
    try:
        from AppKit import NSApplication, NSImage
        from Foundation import NSBundle
        info = NSBundle.mainBundle().infoDictionary()
        info["CFBundleName"] = "Cinetic"
        info["CFBundleDisplayName"] = "Cinetic"
        icon = NSImage.alloc().initWithContentsOfFile_(str(HERE / "AppIcon.icns"))
        if icon:
            NSApplication.sharedApplication().setApplicationIconImage_(icon)
    except Exception:
        pass


def main():
    FILMS_ROOT.mkdir(parents=True, exist_ok=True)
    brand_process()
    theme = load_settings()["theme"]
    write_theme_js(theme)
    apply_appearance(theme)
    dark = theme == "dark" or (theme == "system" and system_is_dark())
    api = Api(start_media_server())
    win = webview.create_window("Cinetic", str(HERE / "ui" / "index.html"), js_api=api, width=1260, height=880,
                                min_size=(1040, 720), background_color="#09090D" if dark else "#F5F4F8", text_select=False)
    api._window = win
    win.events.closing += api._on_closing
    webview.start(http_server=True)
    api.stop()


if __name__ == "__main__":
    main()
