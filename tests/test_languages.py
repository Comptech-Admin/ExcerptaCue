"""Every language file is complete, and messages can be shown in any language."""

import re
from pathlib import Path

import pytest

from excerptacue import ExcerptaCueError, export, i18n, resources
from excerptacue.gui.settings import Settings

ENGLISH = i18n._texts("en")
SOURCE = Path(i18n.__file__).parent


def placeholders(entry):
    texts = entry.values() if isinstance(entry, dict) else [entry]
    return [set(re.findall(r"{(\w+)}", text)) for text in texts]


@pytest.mark.parametrize("language", i18n.LANGUAGES)
def test_language_file_matches_english(language):
    texts = i18n._texts(language)
    assert texts.keys() == ENGLISH.keys()
    for key, english in ENGLISH.items():
        assert type(texts[key]) is type(english), key
        [expected] = {frozenset(names) for names in placeholders(english)}
        assert all(names == expected for names in placeholders(texts[key])), key


def test_every_engine_message_has_wording():
    code = "".join(file.read_text("utf-8") for file in SOURCE.rglob("*.py"))
    used = set(re.findall(r'(?:ExcerptaCueError|Message)\(\s*"(\w+)"', code))
    used |= set(re.findall(r'"engine\.(\w+)"', code)) | {"cancelled"}
    assert used == {key.removeprefix("engine.") for key in ENGLISH if key.startswith("engine.")}


def test_messages_inside_messages_stay_translatable(media, tmp_path):
    with pytest.raises(ExcerptaCueError) as error:
        export(media["image"], ["srt"], out_dir=tmp_path)
    message = error.value.message
    assert "made of images" in message
    assert message.to_dict()["params"]["reasons"] == [
        {"key": "track_is_images", "params": {"number": 1}}
    ]


def test_language_setting(monkeypatch):
    monkeypatch.setattr("excerptacue.gui.settings.system_language", lambda: "es")
    assert Settings().language_shown() == "es"
    assert Settings(language="en").language_shown() == "en"
    assert Settings(language="xx").language == "auto"


@pytest.mark.parametrize(("code", "expected"), [(0x080A, "es"), (0x0409, "en"), (0x0411, "en")])
def test_windows_language_falls_back_to_english(monkeypatch, code, expected):
    kernel = i18n.ctypes.windll.kernel32
    monkeypatch.setattr(kernel, "GetUserDefaultUILanguage", lambda: code)
    assert i18n.system_language() == expected


def outline(page):
    """What must match between translations: line kinds, code, and links."""
    blocks = re.findall(r"```.*?```", page, re.S)
    kinds = [re.match(r"\s*(#+|-|\||\d+\.|\*\*)?", line)[0] for line in page.splitlines()]
    return blocks, kinds, re.findall(r"\]\(([^)]+)\)", page)


@pytest.mark.parametrize("language", [code for code in i18n.LANGUAGES if code != "en"])
def test_help_is_translated_and_matches_english(language):
    english, translated = resources.help_pages(), resources.help_pages(language)
    assert translated.keys() == english.keys()
    for name, page in english.items():
        assert translated[name] != page, name
        assert outline(translated[name]) == outline(page), name


def test_help_names_buttons_as_the_window_does():
    pages, texts = resources.help_pages("es"), i18n._texts("es")
    start, formats = pages["getting-started.md"], pages["formats.md"]
    keys = "settings.language preview.copy preview.view preview.exported preview.only list.select list.main list.all track.unnamed page.settings"
    assert [key for key in keys.split() if f"**{texts[key]}" not in start] == []
    assert [key for key in texts if key.startswith("format.") and f"| {texts[key]} |" not in formats] == []


def test_help_in_an_unknown_language_is_english():
    assert resources.help_pages("../0.1.0") == resources.help_pages("xx") == resources.help_pages()
