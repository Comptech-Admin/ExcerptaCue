"""Output formats.

Subtitle formats are written by FFmpeg, which preserves styling.
Text formats are rendered here from cleaned cues.
"""

import csv
import io
import json
import re
from collections.abc import Callable
from dataclasses import dataclass

from .cues import Cue, merge_repeats
from .probe import Track


@dataclass(frozen=True)
class Format:
    key: str
    suffix: str
    group: str  # how the window groups it: text, subtitles, or data
    codec: str = ""  # FFmpeg subtitle encoder, for subtitle formats
    render: Callable[[str, Track, list[Cue]], str] | None = None  # for text formats
    encoding: str = "utf-8"


def _clock(ms: int, *, millis: bool = False) -> str:
    seconds, rest = divmod(ms, 1000)
    clock = f"{seconds // 3600:02}:{seconds // 60 % 60:02}:{seconds % 60:02}"
    return f"{clock}.{rest:03}" if millis else clock


def _plain(source: str, track: Track, cues: list[Cue]) -> str:
    blocks = []
    for cue in merge_repeats(cues):
        # Lines starting with a dash are different speakers, so keep them apart.
        speakers = any(line.startswith(("-", "–", "—")) for line in cue.text.split("\n")[1:])
        blocks.append(cue.text if speakers else cue.one_line)
    return "\n".join(blocks) + "\n"


def _timed(source: str, track: Track, cues: list[Cue]) -> str:
    return "".join(f"[{_clock(cue.start_ms)}] {cue.one_line}\n" for cue in merge_repeats(cues))


def _markdown(source: str, track: Track, cues: list[Cue]) -> str:
    def escape(text: str) -> str:
        # An underscore inside a word, as in a file name, is never formatting.
        return re.sub(r"([\\`*<\[]|(?<!\w)_|_(?!\w))", r"\\\1", text)

    lines = [f"# {escape(source)}", "", f"- **Language:** {escape(track.language)}"]
    if track.title:
        lines.append(f"- **Track:** {escape(track.title)}")
    lines += ["", "## Transcript", ""]
    for cue in merge_repeats(cues):
        lines += [f"**{_clock(cue.start_ms)}** {escape(cue.one_line)}", ""]
    return "\n".join(lines)


def _cell(text: str) -> str:
    # Spreadsheets run text that starts like a formula. The apostrophe makes them show it instead.
    return f"'{text}" if text.lstrip().startswith(("=", "+", "-", "@")) else text


def _csv(source: str, track: Track, cues: list[Cue]) -> str:
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["number", "start", "end", "text"])
    for number, cue in enumerate(cues, start=1):
        start, end = _clock(cue.start_ms, millis=True), _clock(cue.end_ms, millis=True)
        writer.writerow([number, start, end, _cell(cue.text)])
    return out.getvalue()


def _json(source: str, track: Track, cues: list[Cue]) -> str:
    data = {
        "source": source,
        "track": {
            "number": track.number,
            "language": track.language,
            "title": track.title,
            "codec": track.codec,
        },
        "cues": [
            {"start": cue.start_ms / 1000, "end": cue.end_ms / 1000, "text": cue.text}
            for cue in cues
        ],
    }
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


FORMATS: dict[str, Format] = {
    fmt.key: fmt
    for fmt in (
        Format("srt", ".srt", "subtitles", codec="srt"),
        Format("vtt", ".vtt", "subtitles", codec="webvtt"),
        Format("ass", ".ass", "subtitles", codec="ass"),
        Format("txt", ".txt", "text", render=_plain),
        Format("timed", ".timed.txt", "text", render=_timed),
        Format("md", ".md", "text", render=_markdown),
        # The byte order mark is what makes Excel read accents correctly.
        Format("csv", ".csv", "data", render=_csv, encoding="utf-8-sig"),
        Format("json", ".json", "data", render=_json),
    )
}
