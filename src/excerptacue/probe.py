"""List the subtitle tracks inside a video."""

import json
from dataclasses import dataclass
from pathlib import Path

from . import ffmpeg
from .errors import ExcerptaCueError

TEXT_CODECS = frozenset(
    {
        "ass", "ssa", "subrip", "srt", "mov_text", "webvtt", "text", "eia_608",
        "jacosub", "microdvd", "mpl2", "pjs", "realtext", "sami", "stl",
        "subviewer", "subviewer1", "vplayer",
    }
)  # fmt: skip
IMAGE_CODECS = frozenset({"hdmv_pgs_subtitle", "dvd_subtitle", "dvb_subtitle", "xsub"})


@dataclass(frozen=True)
class Track:
    number: int  # 1-based position among the subtitle tracks, as shown to users
    index: int  # FFmpeg's stream index within the file
    codec: str
    language: str  # as tagged in the file; "und" when missing
    title: str
    default: bool
    forced: bool

    @property
    def kind(self) -> str:
        """"text" can be exported, "image" needs OCR, "other" is unsupported."""
        if self.codec in TEXT_CODECS:
            return "text"
        if self.codec in IMAGE_CODECS:
            return "image"
        return "other"


@dataclass(frozen=True)
class VideoInfo:
    path: Path
    size: int  # bytes
    duration: float  # seconds; 0 when the file does not say
    tracks: list[Track]


def probe(video: Path) -> list[Track]:
    return inspect(video).tracks


def inspect(video: Path) -> VideoInfo:
    video = Path(video).resolve()
    if not video.is_file():
        raise ExcerptaCueError(f"File not found: {video}")

    result = ffmpeg.run(
        "ffprobe",
        [
            "-v", "error",
            "-protocol_whitelist", "file",
            "-select_streams", "s",
            "-show_entries",
            "format=duration:stream=index,codec_name:stream_tags=language,title"
            ":stream_disposition=default,forced",
            "-of", "json",
            str(video),
        ],
    )  # fmt: skip
    if result.returncode != 0:
        detail = ffmpeg.problems(result.stderr, video)
        reason = f" ({detail[-1]})" if detail else ""
        raise ExcerptaCueError(f"Could not read this file as a video: {video.name}{reason}")

    data = json.loads(result.stdout)
    tracks = []
    for number, stream in enumerate(data.get("streams", []), start=1):
        tags = {key.lower(): value for key, value in stream.get("tags", {}).items()}
        disposition = stream.get("disposition", {})
        tracks.append(
            Track(
                number=number,
                index=stream["index"],
                codec=stream.get("codec_name", "unknown"),
                language=tags.get("language") or "und",
                title=tags.get("title", ""),
                default=bool(disposition.get("default")),
                forced=bool(disposition.get("forced")),
            )
        )
    try:
        duration = float(data.get("format", {}).get("duration", 0))
    except ValueError:  # "N/A"
        duration = 0.0
    return VideoInfo(video, video.stat().st_size, duration, tracks)
