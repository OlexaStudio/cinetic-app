"""Tests for the pure logic in cinetic_app.py (no Claude Code session is ever started)."""
import json
import urllib.request
from pathlib import Path

import pytest

import cinetic_app as a
from conftest import make_audio, make_video, needs_ffmpeg, needs_macos


# ---------------------------------------------------------------- helpers
def test_slugify():
    assert a.slugify("Мій сайт Example.com.ua") == "мій-сайт-example-com-ua"
    assert a.slugify("  !!!  ") == "film"
    assert len(a.slugify("x" * 100)) == 40


@pytest.mark.parametrize("text, expected", [("1:05", 65), ("65", 65), ("0:45.5", 45.5), ("", None), ("  ", None)])
def test_parse_time_valid(text, expected):
    assert a.parse_time(text) == expected


@pytest.mark.parametrize("text", ["abc", "1:75", "-5", "1:2:3"])
def test_parse_time_invalid(text):
    with pytest.raises(ValueError):
        a.parse_time(text)


def test_clean_form_defaults_and_validation():
    d = a.clean_form({"product": "  Netto ", "kind": "nope", "format": "4x3", "duration": "99",
                      "text_langs": ["de", "zz", "de", "uk"], "c1": "red", "c2": "#00FF00",
                      "photos": ["/a.jpg", 5, "/b.png"] + ["/x.jpg"] * 40, "music": "weird"})
    assert d["product"] == "Netto"
    assert (d["kind"], d["format"], d["duration"]) == ("teaser", "16x9", "30")
    assert d["text_langs"] == ["de", "uk"]
    assert d["c1"] == a.DEFAULT_FORM["c1"] and d["c2"] == "#00FF00"
    assert d["photos"][:2] == ["/a.jpg", "/b.png"] and len(d["photos"]) == a.MAX_PHOTOS
    assert d["music"] == "auto"


def test_clean_form_old_single_language_still_works():
    assert a.clean_form({"text_lang": "fr"})["text_langs"] == ["fr"]
    assert a.clean_form({})["text_langs"] == ["en"]


# ---------------------------------------------------------------- the brief sent to Claude
def brief(**form):
    d = a.clean_form({"product": "Netto", **form})
    for key in ("music_path", "music_start_s", "photo_paths", "logo_path"):
        if key in form:
            d[key] = form[key]
    langs = d["text_langs"]
    finals = {c: f"/j/netto{'' if len(langs) == 1 else '-' + c}.mp4" for c in langs}
    return a.build_prompt(d, Path("/j/film"), finals)


def test_prompt_single_language():
    text = brief(text_langs=["uk"], duration="20", format="9x16")
    assert "- Language of all on-screen text: Ukrainian" in text
    assert "9:16, 1080x1920" in text and "about 20 seconds" in text
    assert text.rstrip().endswith("DONE /j/netto.mp4")
    assert "not the film's language" in text


def test_prompt_several_languages():
    text = brief(text_langs=["uk", "en", "de"])
    assert "On-screen text languages: Ukrainian, English, German" in text
    assert "finish the film once in Ukrainian" in text
    for c in ("uk", "en", "de"):
        assert f'"/j/netto-{c}.mp4"' in text
    assert "End with one line per file: DONE <path>" in text


def test_prompt_options():
    text = brief(brand="dark, Inter", use_colors=True, c1="#112233", c2="#000000", url="https://x.dev",
                 sound=False, fast=False)
    assert "Brand notes (override your defaults): dark, Inter" in text
    assert "accent #112233, background #000000" in text
    assert "Website to study for the brand: https://x.dev" in text
    assert "No sound" in text and "Music:" not in text
    assert "full motion-blurred masters" in text
    assert "skip motion blur" in brief(fast=True)


def test_prompt_music_modes():
    assert "licensed shortlist" in brief() and "CREDITS.md" in brief()
    own = brief(music="own", music_path="/j/music-own.mp3")
    assert '"/j/music-own.mp3"' in own and "Pick the start point" in own
    fixed = brief(music="own", music_path="/j/music-own.mp3", music_start_s=65.0)
    assert "Start the track at exactly 65.00 s" in fixed


def test_prompt_photos_and_logo():
    text = brief(photo_paths=["/j/assets/photo-01.jpg"], logo_path="/j/assets/logo.svg")
    assert '"/j/assets/logo.svg"' in text and "do not redraw" in text
    assert "The user's own photos (1)" in text and '"/j/assets/photo-01.jpg"' in text
    assert "never replace them with stock" in text


# ---------------------------------------------------------------- stream parsing
def test_tool_event_stages():
    assert a.tool_event("Bash", {"command": "node kit/scripts/new-film.mjs film"})[1] == "project"
    assert a.tool_event("Bash", {"command": "node scripts/frames.mjs render"})[1] == "render"
    assert a.tool_event("Bash", {"command": "node scripts/sfx.mjs music 160"})[1] == "sound"
    ev, stage = a.tool_event("Write", {"file_path": "/x/src/films/main/Film.tsx"})
    assert ev == {"t": "tool", "k": "write", "a": "Film.tsx"} and stage == "animation"
    assert a.tool_event("Skill", {"skill": "cinetic"})[1] == "plan"
    assert a.tool_event("Read", {"file_path": "/x"}) == (None, None)


def test_handle_result_collects_every_done_line(app):
    api = app.Api("http://x/")
    api._handle({"type": "result", "result": "ok\nDONE /j/a-uk.mp4\nDONE /j/a-en.mp4", "num_turns": 9,
                 "duration_ms": 120000})
    assert api._done_paths == ["/j/a-uk.mp4", "/j/a-en.mp4"]
    assert api._events[-1]["a"] == {"minutes": 2, "turns": 9}


# ---------------------------------------------------------------- finished films
@needs_ffmpeg
def test_collect_videos_per_language(app, tmp_path):
    job = app.FILMS_ROOT / "2026-01-01_000000-netto"
    uk = make_video(job / "netto-uk.mp4", 1)
    make_video(job / "netto-en.mp4", 1)
    meta = {"text_langs": ["uk", "en", "de"], "finals": {"uk": str(uk)}}
    got = app.collect_videos(job, meta)
    assert [v["lang"] for v in got] == ["uk", "en"]


@needs_ffmpeg
def test_collect_videos_falls_back_to_render_folder(app):
    job = app.FILMS_ROOT / "2026-01-01_000000-x"
    make_video(job / "film" / "out" / "main-preview.mp4", 1)
    main = make_video(job / "film" / "out" / "main.mp4", 1)
    assert app.collect_videos(job, {"text_langs": ["en"]}) == [{"lang": "en", "path": str(main)}]


@needs_ffmpeg
def test_films_listing_with_thumbnail(app):
    job = app.FILMS_ROOT / "2026-01-01_000000-netto"
    make_video(job / "netto.mp4", 2)
    (job / "meta.json").write_text(json.dumps({"product": "Netto", "status": "done", "text_langs": ["uk"],
                                               "format": "9x16", "duration": "20"}))
    (app.FILMS_ROOT / ".hidden").mkdir()
    films = app.Api("http://127.0.0.1:1/").films()
    assert len(films) == 1
    f = films[0]
    assert f["status"] == "done" and f["langs"] == ["uk"] and f["videos"][0]["lang"] == "uk"
    assert (job / "thumb.jpg").exists() and f["thumb_url"].endswith("/thumb.jpg")


def test_stale_running_film_is_shown_as_failed(app):
    job = app.FILMS_ROOT / "2026-01-01_000000-x"
    job.mkdir()
    (job / "meta.json").write_text(json.dumps({"product": "X", "status": "running"}))
    assert app.Api("x").films()[0]["status"] == "failed"


@needs_ffmpeg
def test_media_server_supports_byte_ranges(app):
    make_video(app.FILMS_ROOT / "f" / "v.mp4", 1)
    base = app.start_media_server()
    req = urllib.request.Request(base + "f/v.mp4", headers={"Range": "bytes=10-19"})
    with urllib.request.urlopen(req) as resp:
        assert resp.status == 206
        assert resp.headers["Content-Range"].startswith("bytes 10-19/")
        assert len(resp.read()) == 10


# ---------------------------------------------------------------- start(): every check runs before anything starts
def start(app, **form):
    return app.Api("x").start({"product": "T", "duration": "30", **form})


def test_start_rejects_empty_product(app):
    assert app.Api("x").start({"product": "  "}) == {"ok": False, "error": "empty_product"}


def test_start_rejects_missing_music_and_media(app, tmp_path):
    assert start(app, music="own", music_file=str(tmp_path / "nope.mp3"))["error"] == "music_missing"
    assert start(app, photos=[str(tmp_path / "nope.jpg")])["error"] == "media_missing"
    assert start(app, logo=str(tmp_path / "nope.png"))["error"] == "media_missing"


@needs_ffmpeg
def test_start_checks_music_start_and_length(app, tmp_path):
    track = make_audio(tmp_path / "t.mp3", 40)
    assert start(app, music="own", music_file=str(track), music_start="abc")["error"] == "bad_start"
    assert start(app, music="own", music_file=str(track), music_start="0:20")["error"] == "music_short"
    assert start(app, music="own", music_file=str(make_audio(tmp_path / "s.mp3", 10)))["error"] == "music_short"


def test_failed_start_leaves_no_trace(app, tmp_path):
    start(app, photos=[str(tmp_path / "nope.jpg")])
    assert list(app.FILMS_ROOT.iterdir()) == []


# ---------------------------------------------------------------- export
@needs_ffmpeg
@pytest.mark.parametrize("preset, suffix", [("mp3", ".mp3"), ("wav", ".wav"), ("small", "-small.mp4"), ("webm", ".webm")])
def test_export_presets(app, no_open, preset, suffix):
    video = make_video(app.FILMS_ROOT / "f" / "film.mp4", 2)
    r = app.Api("x").export(str(video), preset)
    assert r["ok"], r
    assert Path(r["path"]).name == "film" + suffix and Path(r["path"]).stat().st_size > 0


def test_export_refuses_files_outside_the_films_folder(app, tmp_path, no_open):
    outside = tmp_path / "elsewhere.mp4"
    outside.write_bytes(b"x")
    assert app.Api("x").export(str(outside), "mp3")["ok"] is False
    assert app.Api("x").export(str(outside), "exe")["ok"] is False


# ---------------------------------------------------------------- images
@needs_macos
@needs_ffmpeg
def test_image_info_and_heic_conversion(app, tmp_path):
    import subprocess
    jpg = tmp_path / "p.jpg"
    from conftest import ffmpeg
    ffmpeg("-f", "lavfi", "-i", "testsrc=size=2000x1000", "-frames:v", "1", jpg)
    info = app.image_info(jpg)
    assert (info["w"], info["h"]) == (2000, 1000) and info["thumb"].startswith("data:image/jpeg;base64,")
    heic = tmp_path / "p.heic"
    subprocess.run(["sips", "-s", "format", "heic", str(jpg), "--out", str(heic)], capture_output=True)
    if heic.exists():
        out = app.copy_image(heic, tmp_path / "photo-01")
        assert out.suffix == ".jpg" and out.exists()
    svg = tmp_path / "logo.svg"
    svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
    assert app.image_info(svg)["thumb"] is None
    assets = tmp_path / "assets"
    assets.mkdir()
    assert app.copy_image(svg, assets / "logo").name == "logo.svg"


# ---------------------------------------------------------------- settings
def test_settings_validation(app):
    api = app.Api("x")
    api.save_settings({"ui_lang": "de", "evil": 1})
    api.save_settings({"ui_lang": "xx"})
    s = app.load_settings()
    assert s["ui_lang"] == "de" and "evil" not in s and s["theme"] == "system"
    assert api.set_theme("dark") is True and app.load_settings()["theme"] == "dark"
    assert api.set_theme("pink") is False
