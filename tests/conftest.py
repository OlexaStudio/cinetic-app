import shutil
import subprocess
import sys
from pathlib import Path

import pytest

RES = Path(__file__).resolve().parents[1] / "app" / "Cinetic.app" / "Contents" / "Resources"
sys.path.insert(0, str(RES))

import cinetic_app  # noqa: E402

HAS_FFMPEG = shutil.which("ffmpeg", path=cinetic_app.run_env()["PATH"]) is not None
needs_ffmpeg = pytest.mark.skipif(not HAS_FFMPEG, reason="ffmpeg not installed")
needs_macos = pytest.mark.skipif(sys.platform != "darwin", reason="macOS only (sips)")


@pytest.fixture
def app(tmp_path, monkeypatch):
    """The backend module pointed at a throw-away films folder."""
    films = tmp_path / "Cinetic"
    films.mkdir()
    monkeypatch.setattr(cinetic_app, "FILMS_ROOT", films)
    monkeypatch.setattr(cinetic_app, "SETTINGS_FILE", films / ".settings.json")
    monkeypatch.setattr(cinetic_app, "write_theme_js", lambda theme: None)
    return cinetic_app


@pytest.fixture
def no_open(monkeypatch):
    """Swallow `open` / `open -R` calls so tests never pop Finder or QuickTime."""
    real = subprocess.run

    def fake(cmd, *args, **kwargs):
        if cmd and cmd[0] == "open":
            return subprocess.CompletedProcess(cmd, 0)
        return real(cmd, *args, **kwargs)
    monkeypatch.setattr(subprocess, "run", fake)


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, args)], env=cinetic_app.run_env(), check=True)


def make_video(path, seconds=3, audio=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    inputs = ["-f", "lavfi", "-i", f"testsrc=size=640x360:rate=30:duration={seconds}"]
    if audio:
        inputs += ["-f", "lavfi", "-i", f"sine=f=440:duration={seconds}"]
    ffmpeg(*inputs, "-pix_fmt", "yuv420p", "-shortest", path)
    return path


def make_audio(path, seconds):
    ffmpeg("-f", "lavfi", "-i", f"sine=f=330:duration={seconds}", "-c:a", "libmp3lame", path)
    return path
