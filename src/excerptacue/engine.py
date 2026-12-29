"""Export subtitle tracks from a video to files."""

import re
import tempfile
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from pathlib import Path
from threading import Event

from . import ffmpeg
from .cues import Cue, parse_srt, strip_drawings, strip_fonts
from .errors import ExcerptaCueError
from .formats import FORMATS, Format
from .i18n import Message
from .probe import Track, inspect

VIDEO_SUFFIXES = frozenset(
    {".mkv", ".mp4", ".m4v", ".mov", ".webm", ".avi", ".ts", ".m2ts", ".mts", ".mpg", ".ogm"}
)


@dataclass
class ExportResult:
    video: Path
    files: list[Path] = field(default_factory=list)
    warnings: list[Message] = field(default_factory=list)


def find_videos(folder: Path, *, recursive: bool = False) -> list[Path]:
    entries = Path(folder).rglob("*") if recursive else Path(folder).iterdir()
    return sorted(p for p in entries if p.suffix.lower() in VIDEO_SUFFIXES and p.is_file())


def export(
    video: Path,
    formats: Iterable[str],
    *,
    track_numbers: Iterable[int] = (),
    languages: Iterable[str] = (),
    out_dir: Path | None = None,
    overwrite: bool = False,
    reserved: set[Path] | None = None,
    on_progress: Callable[[float], None] | None = None,
    cancel: Event | None = None,
) -> ExportResult:
    """Export text subtitle tracks; all of them unless numbers or languages are given.

    Existing files are kept and the new file is numbered, unless `overwrite` is set.
    Pass one `reserved` set to every call in a batch, so that videos sharing a name
    (movie.mkv and movie.mp4) never replace each other's output.
    `on_progress` receives a fraction from 0 to 1. Setting `cancel` raises Cancelled.
    """
    video = Path(video).resolve()
    chosen_formats = _pick_formats(formats)
    info = inspect(video)
    all_tracks = info.tracks
    result = ExportResult(video)
    tracks = _pick_tracks(video, all_tracks, set(track_numbers), languages, result)
    out_dir = Path(out_dir).resolve() if out_dir else video.parent
    reserved = set() if reserved is None else reserved

    def report(seconds: float) -> None:
        if on_progress and info.duration:
            on_progress(min(seconds / info.duration, 1.0))

    texts, damage = _extract(video, tracks, chosen_formats, on_seconds=report, cancel=cancel)
    if damage:
        result.warnings.append(Message("video_damaged", detail=damage))
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        for track in tracks:
            cues = parse_srt(texts[track.index, "srt"])
            if not cues:
                result.warnings.append(Message("track_empty", number=track.number))
                continue
            stem = _output_stem(video, track, all_tracks)
            for fmt in chosen_formats:
                text = _render(video, track, fmt, texts, cues)
                target = _free_path(out_dir, stem, fmt.suffix, overwrite, reserved)
                target.write_bytes(text.encode(fmt.encoding))
                reserved.add(target)
                result.files.append(target)
    except OSError as error:
        raise ExcerptaCueError("cannot_save", folder=str(out_dir), reason=str(error)) from error
    return result


def read_track(video: Path, number: int, *, limit_seconds: float | None = None) -> dict[str, str]:
    """Return one track's text in every format, keyed by format; empty if it has no text.

    With a limit, reading stops early, which keeps previews of large videos quick.
    """
    video = Path(video).resolve()
    tracks = inspect(video).tracks
    [track] = _pick_tracks(video, tracks, {number}, (), ExportResult(video))
    texts, _ = _extract(video, [track], list(FORMATS.values()), limit_seconds=limit_seconds)
    cues = parse_srt(texts[track.index, "srt"])
    if not cues:
        return {}
    return {fmt.key: _render(video, track, fmt, texts, cues) for fmt in FORMATS.values()}


def _render(
    video: Path, track: Track, fmt: Format, texts: dict[tuple[int, str], str], cues: list[Cue]
) -> str:
    return fmt.render(video.name, track, cues) if fmt.render else texts[track.index, fmt.key]


def _pick_formats(keys: Iterable[str]) -> list[Format]:
    keys = list(dict.fromkeys(keys))
    unknown = [key for key in keys if key not in FORMATS]
    available = ", ".join(FORMATS)
    if unknown:
        raise ExcerptaCueError("unknown_format", format=", ".join(unknown), available=available)
    if not keys:
        raise ExcerptaCueError("no_format", available=available)
    return [FORMATS[key] for key in keys]


def _pick_tracks(
    video: Path,
    tracks: list[Track],
    numbers: set[int],
    languages: Iterable[str],
    result: ExportResult,
) -> list[Track]:
    if not tracks:
        raise ExcerptaCueError("no_tracks", name=video.name)
    missing = numbers - {track.number for track in tracks}
    if missing:
        listed = ", ".join(map(str, sorted(missing)))
        raise ExcerptaCueError("no_such_track", name=video.name, numbers=listed)

    wanted = {language.lower() for language in languages}
    picked = [
        track
        for track in tracks
        if (not numbers or track.number in numbers)
        and (not wanted or track.language.lower() in wanted)
    ]
    if not picked:
        raise ExcerptaCueError("no_matching_tracks", name=video.name)

    for track in picked:
        if track.kind == "image":
            result.warnings.append(Message("track_is_images", number=track.number))
        elif track.kind == "other":
            result.warnings.append(
                Message("track_unsupported", number=track.number, codec=track.codec)
            )
    text_tracks = [track for track in picked if track.kind == "text"]
    if not text_tracks:
        raise ExcerptaCueError("no_text_tracks", name=video.name, reasons=result.warnings)
    return text_tracks


def _extract(
    video: Path,
    tracks: list[Track],
    formats: list[Format],
    *,
    limit_seconds: float | None = None,
    on_seconds: Callable[[float], None] = lambda seconds: None,
    cancel: Event | None = None,
) -> tuple[dict[tuple[int, str], str], str]:
    """Pull everything needed in one read of the video, which matters for large files.

    Returns the text for each (stream index, format), and any damage FFmpeg reported.
    """
    # SRT is always extracted: the text formats and the empty-track check rely on it.
    subtitle_formats = {fmt.key: fmt for fmt in (FORMATS["srt"], *formats) if fmt.codec}
    args = ["-nostdin", "-y", "-v", "error", "-protocol_whitelist", "file", "-i", str(video)]
    limit = ["-t", str(limit_seconds)] if limit_seconds else []
    with tempfile.TemporaryDirectory(prefix="excerptacue-") as temp:
        outputs: dict[tuple[int, str], Path] = {}
        for track in tracks:
            for fmt in subtitle_formats.values():
                path = Path(temp) / f"{track.index}{fmt.suffix}"
                # Copying ASS to ASS keeps the original styling untouched.
                codec = "copy" if fmt.key == "ass" and track.codec == "ass" else fmt.codec
                args += ["-map", f"0:{track.index}", "-c:s", codec, *limit, str(path)]
                outputs[track.index, fmt.key] = path

        run = ffmpeg.run_with_progress(args, on_seconds, cancel or Event())
        problems = ffmpeg.problems(run.stderr, video)
        if run.returncode != 0 or not all(path.is_file() for path in outputs.values()):
            reason = f" ({problems[-1]})" if problems else ""
            raise ExcerptaCueError("cannot_extract", name=video.name, reason=reason)
        texts = {key: path.read_bytes().decode("utf-8", "replace") for key, path in outputs.items()}

    # Undo FFmpeg's conversion clutter. Tracks that are already SRT are left as they are.
    for track in tracks:
        if track.codec in ("subrip", "srt"):
            continue
        for key in subtitle_formats.keys() - {"ass"}:
            text = texts[track.index, key]
            if track.codec in ("ass", "ssa"):
                text = strip_drawings(text)
            texts[track.index, key] = strip_fonts(text) if key == "srt" else text
    return texts, problems[0] if problems else ""


def _output_stem(video: Path, track: Track, all_tracks: list[Track]) -> str:
    # The language tag comes from the file, so keep it safe to use in a file name.
    language = re.sub(r"[^A-Za-z0-9-]", "", track.language) or "und"
    shared = sum(other.language == track.language for other in all_tracks) > 1
    return f"{video.stem}.{language}" + (f".track{track.number}" if shared else "")


def _free_path(
    out_dir: Path, stem: str, suffix: str, overwrite: bool, reserved: set[Path]
) -> Path:
    path = out_dir / f"{stem}{suffix}"
    number = 2
    while path in reserved or (path.exists() and not overwrite):
        path = out_dir / f"{stem} ({number}){suffix}"
        number += 1
    return path
