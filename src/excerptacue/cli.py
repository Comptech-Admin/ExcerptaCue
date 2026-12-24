"""Command line for the engine."""

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from . import __version__
from .engine import export, find_videos
from .errors import ExcerptaCueError
from .formats import FORMATS
from .probe import probe


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="excerptacue", description="Extract embedded text subtitles from videos."
    )
    parser.add_argument("--version", action="version", version=f"ExcerptaCue {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    list_command = commands.add_parser("list", help="show the subtitle tracks in a video")
    list_command.add_argument("video", type=Path)
    list_command.add_argument("--json", action="store_true", help="print as JSON")

    export_command = commands.add_parser("export", help="save subtitles to files")
    export_command.add_argument("paths", type=Path, nargs="+", help="videos or folders")
    export_command.add_argument(
        "-f", "--format", default="srt",
        help=f"one or more, separated by commas: {', '.join(FORMATS)} (default: srt)",
    )  # fmt: skip
    export_command.add_argument(
        "-t", "--track", type=int, action="append", default=[], help="track number; repeatable"
    )
    export_command.add_argument(
        "-l", "--lang", action="append", default=[], help="language code such as eng; repeatable"
    )
    export_command.add_argument("-o", "--out", type=Path, help="output folder (default: same folder as the video)")
    export_command.add_argument(
        "-r", "--recursive", action="store_true", help="include subfolders"
    )
    export_command.add_argument(
        "--overwrite", action="store_true", help="replace existing files instead of numbering"
    )
    return parser


def _list(args: argparse.Namespace) -> int:
    tracks = probe(args.video)
    if args.json:
        rows = [{**asdict(track), "kind": track.kind} for track in tracks]
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return 0
    if not tracks:
        print("No subtitle tracks found.")
    for track in tracks:
        flags = [name for name in ("default", "forced") if getattr(track, name)]
        parts = [track.language, track.kind, track.codec, track.title, *flags]
        print(f"{track.number}: " + " | ".join(part for part in parts if part))
    return 0


def _export(args: argparse.Namespace) -> int:
    formats = [key.strip().lower() for key in args.format.split(",") if key.strip()]
    videos: list[Path] = []
    for path in args.paths:
        videos += find_videos(path, recursive=args.recursive) if path.is_dir() else [path]
    # The same video can be named directly and again through its folder.
    videos = list(dict.fromkeys(video.resolve() for video in videos))
    if not videos:
        raise ExcerptaCueError("No videos found.")

    failures = 0
    reserved: set[Path] = set()
    for video in videos:
        try:
            result = export(
                video,
                formats,
                track_numbers=args.track,
                languages=args.lang,
                out_dir=args.out,
                overwrite=args.overwrite,
                reserved=reserved,
            )
        except ExcerptaCueError as error:
            failures += 1
            print(f"Error: {error}", file=sys.stderr)
            continue
        for warning in result.warnings:
            print(f"Warning: {video.name}: {warning}", file=sys.stderr)
        for file in result.files:
            print(file)
    if len(videos) > 1:
        print(f"{len(videos) - failures} of {len(videos)} videos exported.", file=sys.stderr)
    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    # Windows pipes default to a legacy code page that cannot print every title.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = _parser().parse_args(argv)
    try:
        return _list(args) if args.command == "list" else _export(args)
    except ExcerptaCueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
