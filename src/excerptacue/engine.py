"""Export subtitle tracks from a video to files."""

import re
import tempfile
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

from . import ffmpeg
from .cues import parse_srt, strip_drawings, strip_fonts
from .errors import ExcerptaCueError
from .formats import FORMATS, Format
from .probe import Track, probe

VIDEO_SUFFIXES = frozenset(
    {".mkv", ".mp4", ".m4v", ".mov", ".webm", ".avi", ".ts", ".m2ts", ".mts", ".mpg", ".ogm"}
)


@dataclass
class ExportResult:
    video: Path
    files: list[Path] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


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
) -> ExportResult:
    """Export text subtitle tracks; all of them unless numbers or languages are given.

    Existing files are kept and the new file is numbered, unless `overwrite` is set.
    Pass one `reserved` set to every call in a batch, so that videos sharing a name
    (movie.mkv and movie.mp4) never replace each other's output.
    """
    video = Path(video).resolve()
    chosen_formats = _pick_formats(formats)
    all_tracks = probe(video)
    result = ExportResult(video)
    tracks = _pick_tracks(video, all_tracks, set(track_numbers), languages, result)
    out_dir = Path(out_dir).resolve() if out_dir else video.parent
    reserved = set() if reserved is None else reserved

    with tempfile.TemporaryDirectory(prefix="excerptacue-") as temp:
        extracted = _extract(video, tracks, chosen_formats, Path(temp), result)
        try:
            out_dir.mkdir(parents=True, exist_ok=True)
            for track in tracks:
                cues = parse_srt(extracted[track.index, "srt"].read_text("utf-8", "replace"))
                if not cues:
                    result.warnings.append(f"Track {track.number} is empty, so it was skipped.")
                    continue
                stem = _output_stem(video, track, all_tracks)
                for fmt in chosen_formats:
                    if fmt.render:
                        data = fmt.render(video.name, track, cues).encode(fmt.encoding)
                    else:
                        data = extracted[track.index, fmt.key].read_bytes()
                    target = _free_path(out_dir, stem, fmt.suffix, overwrite, reserved)
                    target.write_bytes(data)
                    reserved.add(target)
                    result.files.append(target)
        except OSError as error:
            raise ExcerptaCueError(f"Could not save to {out_dir}: {error}") from error
    return result


def _pick_formats(keys: Iterable[str]) -> list[Format]:
    keys = list(dict.fromkeys(keys))
    unknown = [key for key in keys if key not in FORMATS]
    if unknown or not keys:
        problem = f"Unknown format: {', '.join(unknown)}." if unknown else "Choose a format."
        raise ExcerptaCueError(f"{problem} Available: {', '.join(FORMATS)}")
    return [FORMATS[key] for key in keys]


def _pick_tracks(
    video: Path,
    tracks: list[Track],
    numbers: set[int],
    languages: Iterable[str],
    result: ExportResult,
) -> list[Track]:
    if not tracks:
        raise ExcerptaCueError(f"No subtitle tracks in {video.name}.")
    missing = numbers - {track.number for track in tracks}
    if missing:
        listed = ", ".join(map(str, sorted(missing)))
        raise ExcerptaCueError(f"{video.name} has no subtitle track {listed}.")

    wanted = {language.lower() for language in languages}
    picked = [
        track
        for track in tracks
        if (not numbers or track.number in numbers)
        and (not wanted or track.language.lower() in wanted)
    ]
    if not picked:
        raise ExcerptaCueError(f"No matching subtitle tracks in {video.name}.")

    for track in picked:
        if track.kind == "image":
            result.warnings.append(
                f"Track {track.number} is made of images, not text, so it was skipped."
            )
        elif track.kind == "other":
            result.warnings.append(
                f"Track {track.number} uses an unsupported type ({track.codec}), "
                "so it was skipped."
            )
    text_tracks = [track for track in picked if track.kind == "text"]
    if not text_tracks:
        raise ExcerptaCueError(
            f"No text subtitles to export in {video.name}. {' '.join(result.warnings)}"
        )
    return text_tracks


def _extract(
    video: Path, tracks: list[Track], formats: list[Format], temp: Path, result: ExportResult
) -> dict[tuple[int, str], Path]:
    """Pull everything needed in one read of the video, which matters for large files."""
    # SRT is always extracted: the text formats and the empty-track check rely on it.
    subtitle_formats = {fmt.key: fmt for fmt in (FORMATS["srt"], *formats) if fmt.codec}
    outputs: dict[tuple[int, str], Path] = {}
    args = ["-nostdin", "-y", "-v", "error", "-protocol_whitelist", "file", "-i", str(video)]
    for track in tracks:
        for fmt in subtitle_formats.values():
            path = temp / f"{track.index}{fmt.suffix}"
            # Copying ASS to ASS keeps the original styling untouched.
            codec = "copy" if fmt.key == "ass" and track.codec == "ass" else fmt.codec
            args += ["-map", f"0:{track.index}", "-c:s", codec, str(path)]
            outputs[track.index, fmt.key] = path

    run = ffmpeg.run("ffmpeg", args)
    problems = list(dict.fromkeys(run.stderr.strip().splitlines()))
    if run.returncode != 0 or not all(path.is_file() for path in outputs.values()):
        reason = f" ({problems[-1]})" if problems else ""
        raise ExcerptaCueError(f"Could not extract subtitles from {video.name}{reason}")
    if problems:
        result.warnings.append(
            f"The video has errors, so subtitles may be incomplete: {problems[0]}"
        )
    # Undo FFmpeg's conversion clutter. Tracks that are already SRT are left as they are.
    codecs = {track.index: track.codec for track in tracks}
    for (index, key), path in outputs.items():
        if key == "ass" or codecs[index] in ("subrip", "srt"):
            continue
        text = path.read_text("utf-8", "replace")
        if codecs[index] in ("ass", "ssa"):
            text = strip_drawings(text)
        if key == "srt":
            text = strip_fonts(text)
        path.write_text(text, "utf-8", newline="\n")
    return outputs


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
