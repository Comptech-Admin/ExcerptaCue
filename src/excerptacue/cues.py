"""Subtitle cues: parsing FFmpeg's SRT output and cleaning the text."""

import re
from dataclasses import dataclass, replace

_HEADER = re.compile(
    r"^\d+[ \t]*\n"
    r"(\d+):(\d\d):(\d\d)[,.](\d{3}) --> (\d+):(\d\d):(\d\d)[,.](\d{3})[^\n]*(?:\n|\Z)",
    re.MULTILINE,
)
# Only known tags, so that text such as "x < y" or "<sigh>" survives.
_TAG = re.compile(r"</?(?:b|i|u|s|font)(?:\s[^>]*)?>", re.IGNORECASE)
_FONT = re.compile(r"</?font(?:\s[^>]*)?>", re.IGNORECASE)
_ASS_OVERRIDE =re.compile(r"\{\\[^}]*\}")
# A whole SRT or WebVTT cue holding only an ASS vector shape: "m 0 0 l 100 0 ...".
_NUMBERS = r"(?: +-?\d+(?:\.\d+)?)"
_DRAWING_CUE = re.compile(
    r"^(?:\d+\n)?[\d:.,]+ --> [^\n]*\n"
    r"(?:<[^>\n]*>|\{[^}\n]*\})*"
    rf"[mn]{_NUMBERS}{{2}}(?: +[mnlbspc]{_NUMBERS}*)+ *"
    r"(?:<[^>\n]*>)*\n(?:\n|\Z)",
    re.MULTILINE,
)


@dataclass(frozen=True)
class Cue:
    start_ms: int
    end_ms: int
    text: str  # no styling tags; may contain line breaks

    @property
    def one_line(self) -> str:
        return " ".join(self.text.split())


def clean_text(text: str) -> str:
    text = _ASS_OVERRIDE.sub("", _TAG.sub("", text)).replace("\u00a0", " ")
    lines = (line.strip() for line in text.splitlines())
    return "\n".join(line for line in lines if line)


def strip_drawings(subtitles: str) -> str:
    """Drop vector shapes, which FFmpeg writes as text when converting from ASS."""
    return _DRAWING_CUE.sub("", subtitles)


def strip_fonts(srt: str) -> str:
    """Drop font tags, which many players show as text; keeps bold and italics."""
    return _FONT.sub("", srt)


def _to_ms(hours: str, minutes: str, seconds: str, millis: str) -> int:
    return ((int(hours) * 60 + int(minutes)) * 60 + int(seconds)) * 1000 + int(millis)


def parse_srt(srt: str) -> list[Cue]:
    """Parse SRT into cues in time order, dropping cues with no visible text."""
    srt = srt.lstrip("\ufeff").replace("\r\n", "\n")
    headers = list(_HEADER.finditer(srt))
    cues = []
    for position, header in enumerate(headers):
        # Reading up to the next header keeps cues that contain blank lines whole.
        is_last = position + 1 == len(headers)
        body_end = len(srt) if is_last else headers[position + 1].start()
        text = clean_text(srt[header.end() : body_end])
        if text:
            time = header.groups()
            cues.append(Cue(_to_ms(*time[:4]), _to_ms(*time[4:]), text))
    return sorted(cues, key=lambda cue: cue.start_ms)


def merge_repeats(cues: list[Cue]) -> list[Cue]:
    """Join back-to-back cues with the same text (common in styled subtitles).

    A line genuinely spoken twice has a gap between its cues, so it is kept.
    """
    merged: list[Cue] = []
    for cue in cues:
        last = merged[-1] if merged else None
        if last and last.text == cue.text and cue.start_ms <= last.end_ms + 50:
            merged[-1] = replace(last, end_ms=max(last.end_ms, cue.end_ms))
        else:
            merged.append(cue)
    return merged
