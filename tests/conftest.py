"""Builds tiny real videos with FFmpeg, so no sample media lives in the repo."""

import struct
from pathlib import Path

import pytest

from excerptacue import ffmpeg

ENGLISH = """1
00:00:00,500 --> 00:00:02,000
Hello from ExcerptaCue

2
00:00:02,500 --> 00:00:04,000
<i>Café niño 日本</i>

"""
SPANISH = ENGLISH.replace("Hello from", "Hola de")
LATE = """1
00:00:04,000 --> 00:00:05,000
Too late

"""
STYLED = """[Script Info]
ScriptType: v4.00+

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Fancy,Impact,48,&H00FF00FF,&H0,&H0,&H0,0,0,0,0,100,100,0,0,1,1,0,2,10,10,10,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:01.00,0:00:02.00,Fancy,,0,0,0,,{\\an8\\c&H0000FF&}Styled{\\b1} words{\\b0}\\Nsecond line
Dialogue: 0,0:00:02.00,0:00:03.00,Fancy,,0,0,0,,{\\p1}m 0 0 l 100 0 100 100{\\p0}
"""


def _pgs() -> bytes:
    """The smallest valid Blu-ray image subtitle: one empty screen."""
    screen = struct.pack(">HHBHBBBB", 320, 180, 0x10, 0, 0x80, 0, 0, 0)
    out = b""
    for kind, body in ((0x16, screen), (0x80, b"")):
        out += b"PG" + struct.pack(">IIBH", 90000, 0, kind, len(body)) + body
    return out


def _make(target: Path, subs: list[tuple[Path, str, str]], *extra: str) -> Path:
    args = ["-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", "color=black:s=320x180:d=5:r=5"]
    for path, _, _ in subs:
        args += ["-i", str(path)]
    args += ["-map", "0:v", "-c:v", "mpeg4"]
    for number, (_, codec, language) in enumerate(subs):
        args += ["-map", str(number + 1), f"-c:s:{number}", codec]
        if language:
            args += [f"-metadata:s:s:{number}", f"language={language}"]
    result = ffmpeg.run("ffmpeg", [*args, *extra, str(target)])
    assert result.returncode == 0, result.stderr
    return target


@pytest.fixture(scope="session")
def media(tmp_path_factory) -> dict[str, Path]:
    root = tmp_path_factory.mktemp("media")
    src = {}
    texts = {"en.srt": ENGLISH, "es.srt": SPANISH, "late.srt": LATE, "styled.ass": STYLED}
    for name, text in texts.items():
        src[name] = root / name
        src[name].write_text(text, encoding="utf-8", newline="\n")
    src["image.sup"] = root / "image.sup"
    src["image.sup"].write_bytes(_pgs())

    en, es, late = src["en.srt"], src["es.srt"], src["late.srt"]
    styled, image = src["styled.ass"], src["image.sup"]
    return {
        "mp4": _make(root / "talk.mp4", [(en, "mov_text", "eng"), (es, "mov_text", "spa")]),
        "mkv": _make(root / "talk.mkv", [(en, "srt", "eng"), (es, "srt", "spa")]),
        "webm": _make(root / "web.mkv", [(en, "webvtt", "eng")]),
        "twins": _make(root / "twins.mkv", [(en, "srt", "eng"), (es, "srt", "eng")]),
        "styled": _make(root / "styled.mkv", [(styled, "copy", "eng")]),
        "mp4_font": _make(root / "font.mp4", [(styled, "mov_text", "")]),
        "mixed": _make(root / "mixed.mkv", [(image, "copy", "eng"), (en, "srt", "eng")]),
        "image": _make(root / "image.mkv", [(image, "copy", "eng")]),
        "empty": _make(root / "empty.mkv", [(late, "srt", "eng")], "-t", "1"),
        "hostile": _make(root / "hostile.mkv", [(en, "srt", "../../evil")]),
        "none": _make(root / "none.mkv", []),
    }
