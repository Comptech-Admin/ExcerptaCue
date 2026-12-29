"""Files that ship with the app: version, help pages, and the built window."""

import re
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from .i18n import LANGUAGES

# The project folder, or the unpacked bundle when packaged with PyInstaller.
ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2]))
UI_DIR = ROOT / "frontend" / "dist"


def app_version() -> str:
    file = ROOT / "VERSION"
    if file.is_file():
        return file.read_text("utf-8").strip()
    try:
        return version("excerptacue")
    except PackageNotFoundError:
        return "0.0.0"


def help_pages(language: str = "en") -> dict[str, str]:
    """Help pages (Markdown, keyed by file name) for the running version. Untranslated pages stay in English."""
    base = re.match(r"\d+\.\d+\.\d+", app_version())
    folder = ROOT / "docs" / "help" / (base[0] if base else "")
    pages = sorted(folder.glob("*.md"))
    if language in LANGUAGES:
        pages += sorted((folder / language).glob("*.md"))
    return {page.name: page.read_text("utf-8") for page in pages}
