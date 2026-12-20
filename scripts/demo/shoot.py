"""Make README screenshots and the demo GIF from the real interface with made-up data.

Renders app/.../ui/index.html in headless Google Chrome with scripts/demo/mock.js standing in for the backend,
so no Claude session, real films or personal data are involved, and it works while the Mac is locked.

Usage: python scripts/demo/shoot.py      (needs Google Chrome and ffmpeg)
Output: docs/screenshots/*.png and docs/demo.gif
"""
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UI = ROOT / "app" / "Cinetic.app" / "Contents" / "Resources" / "ui" / "index.html"
DEMO = Path(__file__).resolve().parent
OUT = ROOT / "docs"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FONT = "/System/Library/Fonts/SFNS.ttf"
W, H = 1260, 880


def ff(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, args)], check=True)


def card(path, size, colors, title, subtitle=""):
    """A gradient picture with a title, used as a made-up film frame."""
    w, h = size
    c0, c1 = colors
    vf = "null"
    if title:
        fs = int(min(w, h) * (0.13 if w >= h else 0.11))
        vf = f"drawtext=fontfile={FONT}:text='{title}':fontcolor=white:fontsize={fs}:x=(w-text_w)/2:y=(h-text_h)/2-{fs // 3}"
        if subtitle:
            vf += (f",drawtext=fontfile={FONT}:text='{subtitle}':fontcolor=white@0.8:fontsize={int(fs * 0.38)}"
                   f":x=(w-text_w)/2:y=(h/2)+{int(fs * 0.55)}")
    ff("-f", "lavfi", "-i", f"gradients=s={w}x{h}:c0={c0}:c1={c1}:x0=0:y0=0:x1={w}:y1={h}:n=2:d=1", "-frames:v", "1",
       "-vf", vf, path)


def make_assets(dest):
    dest.mkdir(parents=True, exist_ok=True)
    card(dest / "thumb-halo.jpg", (640, 360), ("0xff6a2b", "0x7a1ea0"), "Halo Notes", "Think in lists")
    card(dest / "poster-halo.jpg", (1280, 720), ("0xff6a2b", "0x7a1ea0"), "Halo Notes", "Think in lists")
    card(dest / "thumb-coffee.jpg", (360, 640), ("0x3b2416", "0xc8873a"), "Northwind", "Coffee")
    card(dest / "thumb-bakery.jpg", (480, 480), ("0xf6c1d0", "0xe0607e"), "Pixel", "Bakery")
    ff("-loop", "1", "-i", dest / "poster-halo.jpg", "-t", "2", "-pix_fmt", "yuv420p", "-c:v", "libx264", dest / "halo.mp4")
    ff("-f", "lavfi", "-i", "color=c=0x15141c:s=512x512", "-frames:v", "1", "-vf",
       f"drawtext=fontfile={FONT}:text='H':fontcolor=0xff6a2b:fontsize=330:x=(w-text_w)/2:y=(h-text_h)/2", dest / "logo.png")
    palette = [("0xfde2c4", "0xf08a5d"), ("0xcfe8ff", "0x5b8def"), ("0xd9f5e5", "0x3fae7a"), ("0xeadcff", "0x8e5bd9"),
               ("0x9a9a9a", "0x4d4d4d")]
    for i, cols in enumerate(palette, 1):
        card(dest / f"photo-{i}.jpg", (480, 320), cols, "")


def build_page(dest):
    html = UI.read_text(encoding="utf-8")
    html = html.replace('<script src="theme.js"></script>', '<script src="mock.js"></script>', 1)
    html = html.replace("</body>", '<script src="scene.js"></script>\n</body>', 1)
    # Freeze animations so every screenshot shows the settled state
    html = html.replace("</head>", "<style>*,*::before,*::after{animation:none!important;transition:none!important}</style>\n</head>", 1)
    (dest / "index.html").write_text(html, encoding="utf-8")
    for name in ("mock.js", "scene.js"):
        shutil.copy(DEMO / name, dest / name)


def shot(page, out, scale, profile, **params):
    query = "&".join(f"{k}={v}" for k, v in params.items())
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                    f"--user-data-dir={profile}", "--allow-file-access-from-files", f"--window-size={W},{H}",
                    f"--force-device-scale-factor={scale}", "--virtual-time-budget=3000",
                    f"--screenshot={out}", f"{page.as_uri()}?{query}"], check=True, capture_output=True)


def main():
    shutil.which("ffmpeg") or exit("ffmpeg not found")
    Path(CHROME).exists() or exit("Google Chrome not found")
    shots = OUT / "screenshots"
    shots.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        site, profile, frames = Path(tmp) / "site", Path(tmp) / "chrome", Path(tmp) / "frames"
        site.mkdir()
        frames.mkdir()
        make_assets(site / "assets")
        build_page(site)
        page = site / "index.html"

        # README screenshots (2x for sharp text)
        for name, params in {
            "form-dark": dict(scene="form-filled", theme="dark", lang="en"),
            "form-light": dict(scene="form-filled", theme="light", lang="en"),
            "progress": dict(scene="run", theme="dark", lang="en", stage=2, elapsed=1534),
            "done": dict(scene="done", theme="dark", lang="en", tab="en"),
            "form-uk": dict(scene="form-filled", theme="dark", lang="uk"),
        }.items():
            shot(page, shots / f"{name}.png", 2, profile, **params)
            print("screenshot", name)

        # GIF: one frame per step, each held for a set time
        steps = [
            (dict(scene="form", theme="dark", lang="en"), 1.2),
            (dict(scene="form-filled", theme="dark", lang="en"), 2.2),
            *[(dict(scene="run", theme="dark", lang="en", stage=s, elapsed=e), 0.9)
              for s, e in ((0, 14), (1, 402), (2, 1534), (3, 2611), (4, 3540), (5, 4307))],
            (dict(scene="done", theme="dark", lang="en", tab="en"), 2.0),
            (dict(scene="done", theme="dark", lang="de", tab="de"), 1.4),
            (dict(scene="done", theme="light", lang="uk", tab="uk"), 2.0),
        ]
        concat = []
        for i, (params, hold) in enumerate(steps):
            f = frames / f"{i:02d}.png"
            shot(page, f, 1, profile, **params)
            concat += [f"file '{f}'", f"duration {hold}"]
        concat.append(f"file '{frames / f'{len(steps) - 1:02d}.png'}'")
        lst = frames / "list.txt"
        lst.write_text("\n".join(concat))
        ff("-f", "concat", "-safe", "0", "-i", lst, "-vf",
           "fps=10,scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4",
           "-loop", "0", OUT / "demo.gif")
        print("gif", OUT / "demo.gif")


if __name__ == "__main__":
    main()
