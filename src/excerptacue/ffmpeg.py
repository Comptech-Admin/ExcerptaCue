"""Locate and run the FFmpeg tools."""

import os
import re
import subprocess
import tempfile
from collections.abc import Callable
from pathlib import Path
from threading import Event, Thread

from . import resources
from .errors import Cancelled, ExcerptaCueError

# Folder holding ffmpeg.exe and ffprobe.exe; takes priority over any other copy.
FFMPEG_DIR_ENV = "EXCERPTACUE_FFMPEG_DIR"

# Stops a console window flashing up when a GUI calls the engine on Windows.
_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


# Only real video containers. Playlist types can point FFmpeg at other files on the computer.
READ_ONLY_VIDEO = [
    "-protocol_whitelist", "file",
    "-format_whitelist", "matroska,webm,mov,mp4,avi,mpegts,mpeg,ogg,asf,flv,mxf,nut,wtv",
]  # fmt: skip


def _in_folders(name: str, folders: list[str | Path]) -> str | None:
    # Not shutil.which: on Windows it looks in the current folder first, so an
    # ffmpeg.exe placed next to someone's videos would run instead of ours.
    file = f"{name}.exe" if os.name == "nt" else name
    paths = (Path(folder) / file for folder in folders if Path(folder).is_absolute())
    return next((str(path) for path in paths if path.is_file()), None)


def find_tool(name: str) -> str:
    override = os.environ.get(FFMPEG_DIR_ENV)
    if override:
        found = _in_folders(name, [override])
        if not found:
            raise ExcerptaCueError(
                "ffmpeg_missing_in_folder", tool=name, variable=FFMPEG_DIR_ENV, folder=override
            )
        return found

    # The packaged app carries its own copy.
    found = _in_folders(name, [resources.ROOT / "ffmpeg", *os.get_exec_path()])
    if found:
        return found

    # A program started before winget installed FFmpeg still has the old PATH.
    local = os.environ.get("LOCALAPPDATA")
    if local:
        packages = Path(local) / "Microsoft" / "WinGet" / "Packages"
        matches = sorted(packages.glob(f"Gyan.FFmpeg_*/ffmpeg-*/bin/{name}.exe"))
        if matches:
            return str(matches[-1])

    raise ExcerptaCueError("ffmpeg_missing", tool=name)


def problems(stderr: str, video: Path) -> list[str]:
    """FFmpeg's error lines without its internal "[mp4 @ 0000...]" labels or the file path."""
    lines = (re.sub(r"^(\[[^\]]*\] *)+", "", line) for line in stderr.strip().splitlines())
    return [line.removeprefix(f"{video}: ") for line in lines if line.strip()]


def run(name: str, args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [find_tool(name), *args],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        creationflags=_NO_WINDOW,
        check=False,
    )


def run_with_progress(
    args: list[str], on_seconds: Callable[[float], None], cancel: Event
) -> subprocess.CompletedProcess[str]:
    """Run ffmpeg, reporting how far into the video it is, until done or cancelled."""
    command = [find_tool("ffmpeg"), "-nostats", "-stats_period", "0.2", "-progress", "pipe:1"]
    # Errors go to a file: an unread pipe could fill up and stall ffmpeg.
    with tempfile.TemporaryFile() as errors:
        process = subprocess.Popen(
            [*command, *args],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=errors,
            encoding="utf-8",
            errors="replace",
            creationflags=_NO_WINDOW,
        )

        def read_progress() -> None:
            for line in process.stdout:
                key, _, value = line.strip().partition("=")
                if key == "out_time_us" and value.isdigit():
                    on_seconds(int(value) / 1_000_000)

        reader = Thread(target=read_progress, daemon=True)
        reader.start()
        while process.poll() is None:
            if cancel.wait(0.05):
                process.kill()
        reader.join()
        process.stdout.close()
        if cancel.is_set():
            raise Cancelled()
        errors.seek(0)
        stderr = errors.read().decode("utf-8", "replace")
    return subprocess.CompletedProcess(process.args, process.returncode, "", stderr)
