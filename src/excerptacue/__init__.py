"""ExcerptaCue engine: find and export embedded text subtitles."""

from .engine import ExportResult, export, find_videos, read_track
from .errors import Cancelled, ExcerptaCueError
from .formats import FORMATS
from .probe import Track, VideoInfo, inspect, probe
from .resources import app_version

__version__ = app_version()

__all__ = [
    "FORMATS",
    "Cancelled",
    "ExcerptaCueError",
    "ExportResult",
    "Track",
    "VideoInfo",
    "export",
    "find_videos",
    "inspect",
    "probe",
    "read_track",
]
