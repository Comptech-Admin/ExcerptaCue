"""Probing, exporting, and the command line, run against real videos."""

import json
import shutil
from pathlib import Path
from threading import Event

import pytest
from conftest import ENGLISH

from excerptacue import (
    FORMATS,
    Cancelled,
    ExcerptaCueError,
    export,
    find_videos,
    inspect,
    probe,
    read_track,
)
from excerptacue import ffmpeg as ffmpeg_module
from excerptacue.cli import main


def names(result) -> list[str]:
    return [file.name for file in result.files]


@pytest.mark.parametrize(
    ("video", "codec"), [("mp4", "mov_text"), ("mkv", "subrip"), ("webm", "webvtt")]
)
def test_probe_lists_text_tracks(media, video, codec):
    first = probe(media[video])[0]
    assert (first.number, first.codec, first.language, first.kind) == (1, codec, "eng", "text")


def test_probe_image_track_and_no_tracks(media):
    assert [track.kind for track in probe(media["mixed"])] == ["image", "text"]
    assert probe(media["none"]) == []


@pytest.mark.parametrize("video", ["mp4", "mkv"])
def test_srt_matches_the_original(media, tmp_path, video):
    result = export(media[video], ["srt"], languages=["ENG"], out_dir=tmp_path)
    assert names(result) == ["talk.eng.srt"]
    assert result.files[0].read_text("utf-8") == ENGLISH
    assert result.warnings == []


def test_every_format_for_every_track(media, tmp_path):
    result = export(media["mkv"], FORMATS, out_dir=tmp_path / "new" / "folder")
    assert len(result.files) == len(FORMATS) * 2
    for file in result.files:
        assert "Café niño 日本" in file.read_text("utf-8-sig"), file.name


def test_webvtt_source(media, tmp_path):
    result = export(media["webm"], ["txt"], out_dir=tmp_path)
    assert result.files[0].read_text("utf-8") == "Hello from ExcerptaCue\nCafé niño 日本\n"


def test_default_folder_is_beside_the_video(media, tmp_path):
    video = shutil.copy(media["mkv"], tmp_path / "Été 100% [1080p] 日本.mkv")
    result = export(video, ["txt"], track_numbers=[2])
    assert result.files == [tmp_path / "Été 100% [1080p] 日本.spa.txt"]


def test_styled_source_keeps_style_in_ass_and_drops_it_in_text(media, tmp_path):
    files = export(media["styled"], ["ass", "txt", "srt", "vtt"], out_dir=tmp_path).files
    ass, txt, srt, vtt = (file.read_text("utf-8") for file in files)
    assert "Impact,48" in ass
    assert "{\\an8\\c&H0000FF&}" in ass
    assert "{\\p1}m 0 0 l 100" in ass
    assert txt == "Styled words second line\n"
    for text in (srt, vtt):
        assert "second line" in text
        assert "100 0 100" not in text
        assert text.count("-->") == 1


@pytest.mark.parametrize("video", ["styled", "mp4_font"])
def test_srt_has_no_font_clutter_but_keeps_bold(media, tmp_path, video):
    ass, srt = export(media[video], ["ass", "srt"], out_dir=tmp_path).files
    assert "Impact" in ass.read_text("utf-8")
    assert "<font" not in srt.read_text("utf-8")
    assert "<b> words</b>" in srt.read_text("utf-8")


def test_tracks_sharing_a_language_get_separate_files(media, tmp_path):
    result = export(media["twins"], ["srt"], out_dir=tmp_path)
    assert names(result) == ["twins.eng.track1.srt", "twins.eng.track2.srt"]


def test_language_tag_cannot_escape_the_output_folder(media, tmp_path):
    result = export(media["hostile"], ["srt"], out_dir=tmp_path)
    assert [file.parent for file in result.files] == [tmp_path]


def test_existing_files_are_kept_unless_overwriting(media, tmp_path):
    existing = tmp_path / "web.eng.txt"
    existing.write_text("mine")
    assert names(export(media["webm"], ["txt"], out_dir=tmp_path)) == ["web.eng (2).txt"]
    assert existing.read_text() == "mine"
    assert names(export(media["webm"], ["txt"], out_dir=tmp_path, overwrite=True)) == [existing.name]
    assert existing.read_text("utf-8").startswith("Hello")


def test_image_tracks_are_skipped_with_a_warning(media, tmp_path):
    result = export(media["mixed"], ["srt"], out_dir=tmp_path)
    assert len(result.files) == 1
    assert "Track 1 is made of images" in result.warnings[0]


def test_empty_track_is_reported_and_writes_nothing(media, tmp_path):
    result = export(media["empty"], ["srt", "txt"], out_dir=tmp_path)
    assert result.files == list(tmp_path.iterdir()) == []
    assert "Track 1 is empty" in result.warnings[0]


@pytest.mark.parametrize(
    ("video", "options", "message"),
    [
        ("none", {}, "No subtitle tracks"),
        ("image", {}, "made of images"),
        ("mkv", {"track_numbers": [9]}, "no subtitle track 9"),
        ("mkv", {"languages": ["fre"]}, "No matching subtitle tracks"),
        ("mkv", {"formats": ["docx"]}, "Unknown format: docx"),
        ("mkv", {"formats": []}, "Choose a format"),
    ],
)
def test_clear_errors(media, tmp_path, video, options, message):
    options = {"formats": ["srt"], **options}
    with pytest.raises(ExcerptaCueError, match=message):
        export(media[video], out_dir=tmp_path, **options)


def test_missing_and_invalid_files(tmp_path):
    with pytest.raises(ExcerptaCueError, match="File not found"):
        probe(tmp_path / "nope.mkv")
    (tmp_path / "fake.mkv").write_text("not a video")
    with pytest.raises(ExcerptaCueError, match="Could not read this file as a video") as error:
        probe(tmp_path / "fake.mkv")
    assert str(tmp_path) not in str(error.value)


def test_unfinished_download_gives_a_plain_warning(media, tmp_path):
    video = tmp_path / "cut.mkv"
    data = media["mkv"].read_bytes()
    video.write_bytes(data[: len(data) * 9 // 10])
    [warning] = export(video, ["txt"]).warnings
    assert "may be incomplete: File ended prematurely" in warning


def test_missing_ffmpeg_is_explained(monkeypatch, tmp_path):
    monkeypatch.delenv(ffmpeg_module.FFMPEG_DIR_ENV, raising=False)
    monkeypatch.setenv("PATH", str(tmp_path))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    with pytest.raises(ExcerptaCueError, match="winget install"):
        ffmpeg_module.find_tool("ffmpeg")


def test_find_videos(tmp_path):
    (tmp_path / "sub").mkdir()
    for name in ("b.MKV", "a.mp4", "notes.txt", "sub/c.mov"):
        (tmp_path / name).touch()
    assert [p.name for p in find_videos(tmp_path)] == ["a.mp4", "b.MKV"]
    assert len(find_videos(tmp_path, recursive=True)) == 3


def test_cli_list(media, capsys):
    assert main(["list", str(media["mixed"])]) == 0
    assert "2: eng | text | subrip" in capsys.readouterr().out
    assert main(["list", "--json", str(media["mixed"])]) == 0
    assert [row["kind"] for row in json.loads(capsys.readouterr().out)] == ["image", "text"]


def test_cli_batch_keeps_same_named_videos_apart_and_reports_failures(media, tmp_path, capsys):
    for key in ("mkv", "mp4", "none"):
        shutil.copy(media[key], tmp_path)
    out = tmp_path / "out"
    code = main(["export", str(tmp_path), "-f", "txt", "-l", "eng", "-o", str(out), "--overwrite"])
    assert code == 1
    assert sorted(p.name for p in out.iterdir()) == ["talk.eng (2).txt", "talk.eng.txt"]
    errors = capsys.readouterr().err
    assert "No subtitle tracks in none.mkv" in errors
    assert "2 of 3 videos exported" in errors


def test_inspect_reports_length_and_size(media):
    info = inspect(media["mkv"])
    assert info.duration == pytest.approx(5, abs=0.2)
    assert info.size == media["mkv"].stat().st_size


def test_progress_reaches_the_end(media, tmp_path):
    seen = []
    export(media["mkv"], ["srt"], out_dir=tmp_path, on_progress=seen.append)
    assert seen == sorted(seen)
    assert 0 < seen[-1] <= 1


def test_cancel_writes_nothing(media, tmp_path):
    cancel = Event()
    cancel.set()
    with pytest.raises(Cancelled):
        export(media["mkv"], ["srt"], out_dir=tmp_path, cancel=cancel)
    assert list(tmp_path.iterdir()) == []


def test_read_track_matches_exported_files(media, tmp_path):
    texts = read_track(media["styled"], 1)
    assert texts.keys() == FORMATS.keys()
    for file, key in zip(export(media["styled"], FORMATS, out_dir=tmp_path).files, FORMATS):
        assert file.read_bytes().decode(FORMATS[key].encoding) == texts[key], key


def test_read_track_can_stop_early(media):
    assert read_track(media["mkv"], 1, limit_seconds=2)["txt"] == "Hello from ExcerptaCue\n"
    assert read_track(media["empty"], 1) == {}


def test_programs_in_the_current_folder_are_never_run(monkeypatch, tmp_path):
    for name in ("ffmpeg.exe", "ffprobe.exe"):
        (tmp_path / name).write_bytes(b"planted")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PATH", ".;;" + ffmpeg_module.os.environ["PATH"])
    for name in ("ffmpeg", "ffprobe"):
        found = Path(ffmpeg_module.find_tool(name))
        assert found.is_absolute() and found.parent != tmp_path


@pytest.mark.parametrize("name", ["list.mkv", "list.mp4"])
def test_playlists_posing_as_videos_are_refused(media, tmp_path, name):
    shutil.copy(media["mkv"], tmp_path / "private.mkv")
    (tmp_path / name).write_text("ffconcat version 1.0\nfile private.mkv\n")
    with pytest.raises(ExcerptaCueError, match="Could not read this file as a video"):
        probe(tmp_path / name)
