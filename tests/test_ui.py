"""Checks on the page: script syntax and that every language has every string the page asks for."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

HTML = (Path(__file__).resolve().parents[1] / "app" / "Cinetic.app" / "Contents" / "Resources" / "ui" / "index.html")
LANGS = ["uk", "en", "de", "fr", "it", "es"]
needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")


def page():
    return HTML.read_text(encoding="utf-8")


def script():
    return re.findall(r"<script>(.*?)</script>", page(), re.S)[-1]


@pytest.fixture(scope="module")
def i18n(tmp_path_factory):
    if shutil.which("node") is None:
        pytest.skip("node not installed")
    body = re.search(r"const I18N = (\{.*?\n\});", script(), re.S).group(1)
    js = tmp_path_factory.mktemp("js") / "i18n.js"
    js.write_text(f"process.stdout.write(JSON.stringify({body}));", encoding="utf-8")
    return json.loads(subprocess.run(["node", str(js)], capture_output=True, text=True, check=True).stdout)


@needs_node
def test_script_syntax(tmp_path):
    js = tmp_path / "page.js"
    js.write_text(script(), encoding="utf-8")
    subprocess.run(["node", "--check", str(js)], check=True)


def test_all_languages_present(i18n):
    assert sorted(i18n) == sorted(LANGS)


def test_languages_have_identical_keys(i18n):
    base = set(i18n["en"])
    for lang in LANGS:
        assert set(i18n[lang]) == base, f"{lang}: missing {base - set(i18n[lang])}, extra {set(i18n[lang]) - base}"


def test_no_empty_strings(i18n):
    for lang, strings in i18n.items():
        assert all(str(v).strip() for v in strings.values()), lang


def test_every_key_the_page_uses_exists(i18n):
    html, js = page(), script()
    used = set(re.findall(r'data-(?:i|ph)="([a-z_0-9]+)"', html))
    used |= set(re.findall(r'\bt\("([a-z_0-9]+)"\)', js))
    # Keys built at run time from these lists
    for k in ("teaser", "feature", "logo", "vertical"):
        used |= {f"k_{k}", f"k_{k}_d"}
    for f in ("16x9", "9x16", "1x1"):
        used |= {f"f_{f}", f"f_{f}_d"}
    used |= {f"st_{s}" for s in ("start", "plan", "project", "animation", "sound", "render", "qa", "done")}
    used |= {f"s_{s}" for s in ("running", "failed", "stopped")}
    used |= {f"tool_{k}" for k in ("write", "edit", "skill", "task", "web")}
    used |= {f"th_{k}" for k in ("light", "dark", "system")}
    used |= {f"ex_{k}" for k in ("mp3", "wav", "small", "webm")} | {f"ex_{k}_d" for k in ("mp3", "wav", "small", "webm")}
    missing = used - set(i18n["en"])
    assert not missing, missing


def test_head_loads_theme_before_first_paint():
    head = page().split("<style>")[0]
    assert '<script src="theme.js"></script>' in head
