# ExcerptaCue

A Windows 11 app that extracts embedded text subtitles from a video and exports them in the format you choose.

**Status:** Pre-alpha (version 0.0.0). The extraction engine works from the command line; there is no window yet. See [CHANGELOG.md](CHANGELOG.md).

**Use it:** see [Getting started](docs/help/0.1.0/getting-started.md).

## Development

Needs Python 3.11+ and FFmpeg.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
.\.venv\Scripts\python -m pytest
```

## Scope (v1)

- Drop a video onto the window, or use a file picker.
- List subtitle tracks: language, codec, text or image.
- Export text tracks to SRT, WebVTT, ASS/SSA, plain text, timestamped text, Markdown, CSV, or JSON.
- Batch mode for a folder of videos.

**Not in v1:** image-based tracks (PGS, VobSub) and burned-in subtitles, which need OCR. An optional AI step for beyond-subtitle output is planned for v2.

## Documentation

| Where | What |
|---|---|
| [CHANGELOG.md](CHANGELOG.md) | What changed in each version |
| [VERSION](VERSION) | Current version number |
| [docs/help/](docs/help/) | User help, one folder per version |
| [docs/adr/](docs/adr/) | Architecture decisions, one file each |

## Version rules

- Pre-1.0 releases are alpha or beta until the v1 scope is complete.
- A version is tagged only when its changelog entry and help pages exist.
- Commit messages follow Conventional Commits, for example `feat: add track picker`.

