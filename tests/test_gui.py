"""The window's local API, jobs, and settings. The window itself is not opened."""

import shutil
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from excerptacue import ExcerptaCueError, resources
from excerptacue.gui import jobs, settings
from excerptacue.gui.jobs import ExportJob
from excerptacue.gui.server import create_app


class FakeDesktop:
    def __init__(self):
        self.opened = []

    def choose(self, kind):
        return [f"picked {kind}"]

    def open_folder(self, folder):
        self.opened.append(folder)


class App:
    def __init__(self, folder: Path):
        self.job, self.desktop = ExportJob(), FakeDesktop()
        self.settings_path = folder / "config" / "settings.json"
        app = create_app("secret", self.job, lambda: self.desktop, self.settings_path)
        self.http = TestClient(app, headers={"X-Token": "secret"})

    def post(self, path, /, **body):
        return self.http.post(f"/api{path}", json=body)


@pytest.fixture
def app(tmp_path):
    return App(tmp_path)


def test_every_call_needs_the_token(app):
    for headers in ({"X-Token": ""}, {"X-Token": "wrong"}):
        assert app.http.get("/api/start", headers=headers).status_code == 403
        response = app.http.post("/api/scan", json={"paths": []}, headers=headers)
        assert response.status_code == 403


def test_settings_are_remembered_and_damage_is_survived(app):
    start = app.http.get("/api/start").json()
    assert start["settings"]["formats"] == ["txt", "md"]
    changed = {**start["settings"], "theme": "light", "formats": ["json", "srt", "gone"]}
    assert app.http.put("/api/settings", json=changed).status_code == 200
    loaded = app.http.get("/api/start").json()["settings"]
    assert (loaded["theme"], loaded["formats"]) == ("light", ["srt", "json"])
    app.settings_path.write_text("{broken")
    assert settings.load(app.settings_path) == settings.Settings()


def test_help_matches_the_running_version():
    assert "index.md" in resources.help_pages()


def test_scan_folder_and_unreadable_file(app, media, tmp_path):
    folder = tmp_path / "videos"
    (folder / "sub").mkdir(parents=True)
    shutil.copy(media["mixed"], folder)
    shutil.copy(media["mp4"], folder / "sub")
    (folder / "fake.mkv").write_text("not a video")
    videos = app.post("/scan", paths=[str(folder), str(folder / "mixed.mkv")]).json()
    assert [video["name"] for video in videos] == ["fake.mkv", "mixed.mkv", "talk.mp4"]
    assert videos[0]["error"]["key"] == "not_a_video"
    assert [track["kind"] for track in videos[1]["tracks"]] == ["image", "text"]
    assert len(app.post("/scan", paths=[str(folder)], recursive=False).json()) == 2


def test_text(app, media, monkeypatch):
    path = str(media["mkv"])
    full = app.post("/text", path=path, track=1).json()
    assert full["texts"]["txt"] == "Hello from ExcerptaCue\nCafé niño 日本\n"
    monkeypatch.setattr("excerptacue.gui.server.PREVIEW_SECONDS", 2)
    preview = app.post("/text", path=path, track=2, preview=True).json()
    assert (preview["texts"]["txt"], preview["shortened"]) == ("Hola de ExcerptaCue\n", True)
    missing = app.post("/text", path="nope.mkv", track=1)
    assert (missing.status_code, missing.json()) == (
        400,
        {"error": {"key": "file_not_found", "params": {"path": "nope.mkv"}}},
    )


def test_export_continues_past_a_bad_video(app, media, tmp_path):
    out = tmp_path / "out"
    videos = [
        {"path": str(media["none"]), "tracks": [1]},
        {"path": str(media["mkv"]), "tracks": [2]},
        {"path": str(media["mp4"]), "tracks": []},
    ]
    assert app.post("/open-folder").status_code == 400
    app.post("/export", videos=videos, formats=["txt", "srt"], out_dir=str(out))
    app.job.wait(20)
    status = app.http.get("/api/export").json()
    assert status["state"] == "done"
    assert [video["state"] for video in status["videos"]] == ["failed", "done"]
    assert status["videos"][0]["error"] == {"key": "no_tracks", "params": {"name": "none.mkv"}}
    assert sorted(file.name for file in out.iterdir()) == ["talk.spa.srt", "talk.spa.txt"]
    app.post("/open-folder")
    assert app.desktop.opened == [out]


def test_cancel_stops_the_batch(monkeypatch):
    def slow(video, formats, *, cancel, **options):
        assert cancel.wait(10)
        raise jobs.Cancelled()

    monkeypatch.setattr(jobs, "export", slow)
    job = ExportJob()
    job.start([("a", [1]), ("b", [1])], ["txt"], None, False)
    with pytest.raises(ExcerptaCueError, match="already running"):
        job.start([("c", [1])], ["txt"], None, False)
    time.sleep(0.05)
    job.cancel()
    job.wait(10)
    assert job.status()["state"] == "cancelled"
    assert [video["state"] for video in job.status()["videos"]] == ["cancelled", "cancelled"]


def test_nothing_to_export_is_explained(app):
    error = app.post("/export", videos=[], formats=["txt"]).json()["error"]
    assert error == {"key": "nothing_chosen", "params": {}}


def test_choose_uses_the_native_picker(app):
    assert app.post("/choose", kind="folder").json() == ["picked folder"]
