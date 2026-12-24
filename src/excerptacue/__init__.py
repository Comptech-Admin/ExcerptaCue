"""ExcerptaCue engine: find and export embedded text subtitles."""

from importlib.metadata import PackageNotFoundError, version

from .engine import ExportResult, export, find_videos
from .errors import ExcerptaCueError
from .formats import FORMATS
from .probe import Track, probe

try:
    __version__ = version("excerptacue")
except PackageNotFoundError:  # running from source without installing
    __version__ = "0.0.0"

__all__ = [
    "FORMATS",
    "ExcerptaCueError",
    "ExportResult",
    "Track",
    "export",
    "find_videos",
    "probe",
]
