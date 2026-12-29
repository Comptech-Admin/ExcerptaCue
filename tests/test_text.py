"""Cue parsing and text formats; no FFmpeg needed."""

import csv
import io
import json

import pytest

from excerptacue.cues import Cue, clean_text, merge_repeats, parse_srt, strip_drawings
from excerptacue.formats import FORMATS
from excerptacue.probe import Track

TRACK = Track(1, 2, "subrip", "eng", "Full", default=True, forced=False)


def render(key: str, *cues: Cue) -> str:
    return FORMATS[key].render("talk.mkv", TRACK, list(cues))


def test_clean_text_removes_styling_but_keeps_real_angle_brackets():
    text = '{\\an8}<font color="red">Hi</font> <i>you</i>, x < y <sigh> {note}'
    assert clean_text(text) == "Hi you, x < y <sigh> {note}"


def test_parse_keeps_blank_lines_and_numbers_inside_a_cue():
    srt = "1\n00:00:01,000 --> 00:00:02,000\nfirst\n\n42\n\n2\n01:00:00,005 --> 01:00:01,000\nlast"
    assert parse_srt(srt) == [
        Cue(1000, 2000, "first\n42"),
        Cue(3_600_005, 3_601_000, "last"),
    ]


def test_parse_handles_windows_line_endings_bom_and_out_of_order_cues():
    srt = (
        "\ufeff1\r\n00:00:05,000 --> 00:00:06,000\r\nB\r\n\r\n"
        "2\r\n00:00:01,000 --> 00:00:02,000\r\nA\r\n\r\n"
    )
    assert [cue.text for cue in parse_srt(srt)] == ["A", "B"]


def test_parse_drops_cues_without_visible_text():
    empty = "1\n00:00:01,000 --> 00:00:02,000\n\n2\n00:00:03,000 --> 00:00:04,000\n<i> </i>\n"
    assert parse_srt(empty) == []
    assert parse_srt("") == []


def test_strip_drawings_leaves_ordinary_text_alone():
    speech = "1\n00:00:01,000 --> 00:00:02,000\nm 5 10 is a size\n\n"
    shape = "2\n00:00:02,000 --> 00:00:03,000\n<b>m 0 0 l 1.5 -2 b 1 2 3 4 5 6</b>\n\n"
    assert strip_drawings(speech + shape + speech) == speech + speech


def test_merge_joins_touching_repeats_but_keeps_spoken_repeats():
    touching = [Cue(0, 1000, "No."), Cue(1000, 2000, "No.")]
    assert merge_repeats(touching) == [Cue(0, 2000, "No.")]
    spoken = [Cue(0, 1000, "No."), Cue(1500, 2000, "No.")]
    assert merge_repeats(spoken) == spoken


def test_plain_text_joins_wrapped_lines_but_separates_speakers():
    text = render("txt", Cue(0, 1, "one long\nsentence"), Cue(2, 3, "- Hi.\n- Hello."))
    assert text == "one long sentence\n- Hi.\n- Hello.\n"


def test_timed_text():
    assert render("timed", Cue(3_661_900, 3_662_000, "a\nb")) == "[01:01:01] a b\n"


def test_markdown_escapes_symbols():
    text = render("md", Cue(1000, 2000, "*music* [laughs] _wow_ my_file_1.mp4"))
    assert text.startswith("# talk.mkv\n")
    assert "- **Language:** eng\n- **Track:** Full\n" in text
    assert "**00:00:01** \\*music\\* \\[laughs] \\_wow\\_ my_file_1.mp4\n" in text


def test_csv_survives_commas_quotes_and_line_breaks():
    rows = list(csv.reader(io.StringIO(render("csv", Cue(1500, 2000, 'a, "b"\nc')))))
    assert rows == [
        ["number", "start", "end", "text"],
        ["1", "00:00:01.500", "00:00:02.000", 'a, "b"\nc'],
    ]


def test_json():
    data = json.loads(render("json", Cue(1500, 2000, "日本")))
    assert data["track"] == {"number": 1, "language": "eng", "title": "Full", "codec": "subrip"}
    assert data["cues"] == [{"start": 1.5, "end": 2.0, "text": "日本"}]


@pytest.mark.parametrize("text", ["=1+1", "+1", "-1", "@SUM(1)", " =1+1", "- Hi.\n- Hello."])
def test_csv_never_starts_a_spreadsheet_formula(text):
    rows = list(csv.reader(io.StringIO(render("csv", Cue(0, 1, text)))))
    assert rows[1][3] == f"'{text}"
