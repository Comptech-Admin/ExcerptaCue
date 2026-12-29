"""The local API behind the window.

It listens on this computer only, and every call needs a secret token made at
startup, so other programs and web pages cannot use it to reach the user's files.
"""

import secrets
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
from typing import Literal, Protocol

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .. import resources
from ..engine import find_videos, read_track
from ..errors import ExcerptaCueError
from ..formats import FORMATS
from ..i18n import system_language
from ..probe import inspect
from . import settings as settings_store
from .jobs import ExportJob
from .settings import Settings

# A preview reads only this much of the video, which keeps large files quick.
PREVIEW_SECONDS = 300


class Desktop(Protocol):
    def choose(self, kind: str) -> list[str]: ...
    def open_folder(self, folder: Path) -> None: ...


class ScanRequest(BaseModel):
    paths: list[str]
    recursive: bool = True


class TextRequest(BaseModel):
    path: str
    track: int
    preview: bool = False


class ExportVideo(BaseModel):
    path: str
    tracks: list[int]


class ExportRequest(BaseModel):
    videos: list[ExportVideo]
    formats: list[str]
    out_dir: str | None = None
    overwrite: bool = False


class ChooseRequest(BaseModel):
    kind: Literal["videos", "folder", "output"]


@lru_cache(maxsize=32)
def _texts(path: str, modified: int, track: int, preview: bool) -> tuple[dict[str, str], bool]:
    """A track in every format, and whether it stops early. Cached per version of the file."""
    video = Path(path)
    if preview and inspect(video).duration > PREVIEW_SECONDS:
        texts = read_track(video, track, limit_seconds=PREVIEW_SECONDS)
        if texts:
            return texts, True
    return read_track(video, track), False


def _scan_one(path: Path) -> dict:
    try:
        info = inspect(path)
    except ExcerptaCueError as error:
        return {"path": str(path), "name": path.name, "size": 0, "duration": 0,
                "tracks": [], "error": error.message.to_dict()}  # fmt: skip
    return {
        "path": str(info.path),
        "name": info.path.name,
        "size": info.size,
        "duration": info.duration,
        "error": None,
        "tracks": [
            {
                "number": track.number,
                "language": track.language,
                "title": track.title,
                "codec": track.codec,
                "kind": track.kind,
                "default": track.default,
                "forced": track.forced,
            }
            for track in info.tracks
        ],
    }


def create_app(
    token: str,
    job: ExportJob,
    get_desktop: Callable[[], Desktop],
    settings_path: Path,
    ui_dir: Path | None = None,
) -> FastAPI:
    def check_token(x_token: str = Header(default="")) -> None:
        if not secrets.compare_digest(x_token.encode(), token.encode()):
            raise HTTPException(403)

    app = FastAPI(openapi_url=None)

    @app.exception_handler(ExcerptaCueError)
    def show_error(request: Request, error: ExcerptaCueError) -> JSONResponse:
        return JSONResponse({"error": error.message.to_dict()}, status_code=400)

    api = FastAPI(openapi_url=None, dependencies=[Depends(check_token)])
    api.add_exception_handler(ExcerptaCueError, show_error)

    @api.get("/start")
    def start() -> dict:
        return {
            "version": resources.app_version(),
            "formats": [{"key": fmt.key, "group": fmt.group} for fmt in FORMATS.values()],
            "system_language": system_language(),
            "settings": settings_store.load(settings_path),
        }

    @api.get("/help")
    def help_pages(language: str = "en") -> dict[str, str]:
        return resources.help_pages(language)

    @api.put("/settings")
    def save_settings(settings: Settings) -> Settings:
        settings_store.save(settings_path, settings)
        return settings

    @api.post("/scan")
    def scan(request: ScanRequest) -> list[dict]:
        videos: list[Path] = []
        for path in map(Path, request.paths):
            videos += find_videos(path, recursive=request.recursive) if path.is_dir() else [path]
        unique = list(dict.fromkeys(video.resolve() for video in videos))
        with ThreadPoolExecutor(max_workers=4) as pool:
            return list(pool.map(_scan_one, unique))

    @api.post("/text")
    def text(request: TextRequest) -> dict:
        try:
            modified = Path(request.path).stat().st_mtime_ns
        except OSError:
            raise ExcerptaCueError("file_not_found", path=request.path) from None
        texts, shortened = _texts(request.path, modified, request.track, request.preview)
        return {"texts": texts, "shortened": shortened}

    @api.post("/export")
    def start_export(request: ExportRequest) -> dict:
        videos = [(video.path, video.tracks) for video in request.videos if video.tracks]
        if not videos or not request.formats:
            raise ExcerptaCueError("nothing_chosen")
        job.start(videos, request.formats, request.out_dir, request.overwrite)
        return job.status()

    @api.get("/export")
    def export_status() -> dict:
        return job.status()

    @api.post("/export/cancel")
    def cancel_export() -> dict:
        job.cancel()
        return job.status()

    @api.post("/open-folder")
    def open_folder() -> None:
        folder = job.saved_folder()
        if not folder or not folder.is_dir():
            raise ExcerptaCueError("folder_gone")
        get_desktop().open_folder(folder)

    @api.post("/choose")
    def choose(request: ChooseRequest) -> list[str]:
        return get_desktop().choose(request.kind)

    app.mount("/api", api)
    if ui_dir:
        app.mount("/", StaticFiles(directory=ui_dir, html=True))
    return app
