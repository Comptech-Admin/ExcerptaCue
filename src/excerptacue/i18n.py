"""The app's wording. Each language is one file in locales/, shared with the window."""

import ctypes
import json
import locale
from functools import lru_cache
from pathlib import Path

_FOLDER = Path(__file__).parent / "locales"
LANGUAGES = tuple(sorted(file.stem for file in _FOLDER.glob("*.json")))


@lru_cache
def _texts(language: str) -> dict:
    return json.loads((_FOLDER / f"{language}.json").read_text("utf-8"))


def text(key: str, language: str = "en") -> str:
    """The wording for a key, in English when it is not translated."""
    return _texts(language).get(key) or _texts("en")[key]


def system_language() -> str:
    """The Windows display language when the app has it, otherwise English."""
    try:
        code = locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage(), "")
    except AttributeError:  # not Windows
        code = locale.getlocale()[0] or ""
    language = code.split("_")[0]
    return language if language in LANGUAGES else "en"


class Message(str):
    """An engine message: reads as English, and carries what is needed to translate it."""

    key: str
    params: dict

    def __new__(cls, key: str, **params: "str | int | list[Message]") -> "Message":
        shown = {k: " ".join(v) if isinstance(v, list) else v for k, v in params.items()}
        message = super().__new__(cls, text(f"engine.{key}").format(**shown))
        message.key, message.params = key, params
        return message

    def to_dict(self) -> dict:
        params = {
            name: [item.to_dict() for item in value] if isinstance(value, list) else value
            for name, value in self.params.items()
        }
        return {"key": self.key, "params": params}
