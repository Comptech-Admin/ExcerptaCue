"""Runs one export at a time in the background."""

from dataclasses import asdict, dataclass, field
from pathlib import Path
from threading import Event, Lock, Thread

from ..engine import export
from ..errors import Cancelled, ExcerptaCueError
from ..i18n import Message


@dataclass
class VideoStatus:
    path: str
    tracks: list[int]
    state: str = "waiting"  # waiting, running, done, failed, or cancelled
    progress: float = 0.0
    files: list[str] = field(default_factory=list)
    warnings: list[dict] = field(default_factory=list)  # as Message.to_dict() gives them
    error: dict | None = None


class ExportJob:
    def __init__(self) -> None:
        self._lock = Lock()
        self._cancel = Event()
        self._thread: Thread | None = None
        self._videos: list[VideoStatus] = []
        self._state = "idle"  # idle, running, done, or cancelled

    def start(
        self,
        videos: list[tuple[str, list[int]]],
        formats: list[str],
        out_dir: str | None,
        overwrite: bool,
    ) -> None:
        with self._lock:
            if self._state == "running":
                raise ExcerptaCueError("export_running")
            self._state = "running"
            self._cancel = Event()
            self._videos = [VideoStatus(path, tracks) for path, tracks in videos]
        self._thread = Thread(target=self._run, args=(formats, out_dir, overwrite), daemon=True)
        self._thread.start()

    def cancel(self) -> None:
        self._cancel.set()

    def wait(self, timeout: float | None = None) -> None:
        if self._thread:
            self._thread.join(timeout)

    def status(self) -> dict:
        return {"state": self._state, "videos": [asdict(video) for video in self._videos]}

    def saved_folder(self) -> Path | None:
        files = [file for video in self._videos for file in video.files]
        return Path(files[0]).parent if files else None

    def _run(self, formats: list[str], out_dir: str | None, overwrite: bool) -> None:
        reserved: set[Path] = set()
        for video in self._videos:
            if self._cancel.is_set():
                video.state = "cancelled"
                continue
            video.state = "running"
            try:
                result = export(
                    Path(video.path),
                    formats,
                    track_numbers=video.tracks,
                    out_dir=Path(out_dir) if out_dir else None,
                    overwrite=overwrite,
                    reserved=reserved,
                    on_progress=lambda fraction, video=video: setattr(video, "progress", fraction),
                    cancel=self._cancel,
                )
            except Cancelled:
                video.state = "cancelled"
            except Exception as error:  # one bad video must not stop the batch
                video.state = "failed"
                known = isinstance(error, ExcerptaCueError)
                message = error.message if known else Message("unexpected", detail=str(error))
                video.error = message.to_dict()
            else:
                video.files = [str(file) for file in result.files]
                video.warnings = [warning.to_dict() for warning in result.warnings]
                video.progress = 1.0
                video.state = "done"
        self._state = "cancelled" if self._cancel.is_set() else "done"
