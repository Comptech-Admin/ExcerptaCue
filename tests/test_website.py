"""The website builds, and its languages match."""

import importlib.util
import re
from pathlib import Path

import pytest

from excerptacue import i18n
from excerptacue.cues import Cue
from excerptacue.formats import FORMATS
from excerptacue.probe import Track

ROOT = Path(__file__).parent.parent
spec = importlib.util.spec_from_file_location("site_build", ROOT / "site/build.py")
site = importlib.util.module_from_spec(spec)
spec.loader.exec_module(site)
LANGUAGES = site.load()
SETUP = {
    "name": "ExcerptaCue-9.8.7-Setup.exe",
    "size": 70_900_000,
    "browser_download_url": "https://example.test/ExcerptaCue-9.8.7-Setup.exe",
}
PUBLISHED = {"tag_name": "v9.8.7", "assets": [{"name": "notes.txt"}, SETUP]}


def shape(value):
    return [shape(item) for item in value] if isinstance(value, list) else type(value)


def test_website_has_the_same_languages_as_the_app():
    assert set(LANGUAGES) == set(i18n.LANGUAGES)


@pytest.mark.parametrize("code", LANGUAGES)
def test_language_has_every_text(code):
    english = LANGUAGES["en"]
    assert LANGUAGES[code].keys() == english.keys()
    assert all(shape(LANGUAGES[code][key]) == shape(english[key]) for key in english)


@pytest.mark.parametrize("code", LANGUAGES)
def test_samples_are_what_the_app_writes(code):
    srt, timed, csv = (sample for _, _, sample in LANGUAGES[code]["samples"])
    first, second = (block.split("\n", 2)[2] for block in srt.split("\n\n"))
    track = Track(1, 2, "subrip", "eng", "", default=True, forced=False)
    cues = [Cue(1000, 4000, first), Cue(4500, 8000, second)]
    assert timed + "\n" == FORMATS["timed"].render("a.mkv", track, cues)
    assert csv + "\n" == FORMATS["csv"].render("a.mkv", track, cues)


def test_built_pages_link_only_to_files_that_exist(tmp_path):
    release = site.read_release(PUBLISHED)
    site.build(tmp_path / "out", release)
    for code in LANGUAGES:
        folder = tmp_path / "out" / ("" if code == "en" else code)
        html = (folder / "index.html").read_text("utf-8")
        assert f'<html lang="{code}">' in html and "$" not in html
        assert html.count(f'href="{release.setup}"') == 2
        assert "9.8.7" in html and "71 MB" in html
        for link in re.findall(r'(?:href|src)="(?!https?:)([^"]+)"', html):
            target = folder / link
            assert target.is_file() or (target / "index.html").is_file(), link


def test_release_without_a_setup_file_stops_the_build():
    with pytest.raises(ValueError):
        site.read_release({"tag_name": "v9.8.7", "assets": []})
