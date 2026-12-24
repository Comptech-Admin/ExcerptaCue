"""Locate and run the FFmpeg tools."""

import os
import shutil
import subprocess
from pathlib import Path

from .errors import ExcerptaCueError

# Folder holding ffmpeg.exe and ffprobe.exe; takes priority over PATH.
FFMPEG_DIR_ENV = "EXCERPTACUE_FFMPEG_DIR"

# Stops a console window flashing up when a GUI calls the engine on Windows.
_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def find_tool(name: str) -> str:
    override = os.environ.get(FFMPEG_DIR_ENV)
    if override:
        found = shutil.which(name, path=override)
        if not found:
            raise ExcerptaCueError(f"{name} was not found in {FFMPEG_DIR_ENV}: {override}")
        return found

    found = shutil.which(name)
    if found:
        return found

    # A program started before winget installed FFmpeg still has the old PATH.
    local = os.environ.get("LOCALAPPDATA")
    if local:
        packages = Path(local) / "Microsoft" / "WinGet" / "Packages"
        matches = sorted(packages.glob(f"Gyan.FFmpeg_*/ffmpeg-*/bin/{name}.exe"))
        if matches:
            return str(matches[-1])

    raise ExcerptaCueError(
        f"{name} was not found. Install FFmpeg with: winget install Gyan.FFmpeg"
    )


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
