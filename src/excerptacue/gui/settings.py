"""User choices, remembered between runs."""

import os
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ValidationError, field_validator

from ..formats import FORMATS
from ..i18n import LANGUAGES, system_language


class Settings(BaseModel):
    language: str = "auto"  # "auto" follows Windows
    theme: Literal["dark", "light", "auto"] = "dark"
    overwrite: bool = False
    recursive: bool = True
    formats: list[str] = ["txt", "md"]
    out_dir: str | None = None  # None saves in each video's own folder

    @field_validator("language")
    @classmethod
    def _known_language(cls, language: str) -> str:
        return language if language in LANGUAGES else "auto"

    def language_shown(self) -> str:
        return system_language() if self.language == "auto" else self.language

    @field_validator("formats")
    @classmethod
    def _known_formats(cls, keys: list[str]) -> list[str]:
        return [key for key in FORMATS if key in keys]


def default_path() -> Path:
    base = os.environ.get("APPDATA") or Path.home() / ".config"
    return Path(base) / "ExcerptaCue" / "settings.json"


def load(path: Path) -> Settings:
    try:
        return Settings.model_validate_json(path.read_text("utf-8"))
    except (OSError, ValidationError, UnicodeDecodeError):  # missing or damaged: start fresh
        return Settings()


def save(path: Path, settings: Settings) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(settings.model_dump_json(indent=2), "utf-8")
