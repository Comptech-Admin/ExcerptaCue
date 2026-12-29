# ExcerptaCue

A Windows 11 app that extracts embedded text subtitles from a video and exports them in the format you choose.

**Status:** Version 0.1.0, the first working version. See [CHANGELOG.md](CHANGELOG.md).

**Use it:** see [Getting started](docs/help/0.1.0/getting-started.md).

## Development

Needs Python 3.11+, Node.js, and FFmpeg (`winget install Gyan.FFmpeg`).

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
.\.venv\Scripts\python -m pytest
```

Build the window (again after each change in `frontend`):

```powershell
cd frontend
npm install
npm run build
```

Open it from the project folder:

```powershell
.\.venv\Scripts\excerptacue-gui
```

### Add or change a language

- Each language is one file in `src/excerptacue/locales`, such as `es.json`. English (`en.json`) is the reference.
- To add one, copy `en.json`, name it with the language code, and translate the text after each colon. Leave words in `{braces}` as they are.
- Rebuild the window and run the tests. They fail if a language is missing anything.
- For the setup screens, add the language to `packaging/installer.iss`.

### Package it

```powershell
.\.venv\Scripts\python -m pip install -e ".[build]"
.\.venv\Scripts\python packaging\build.py
```

This makes a standalone app in `dist\ExcerptaCue`, with FFmpeg inside. The first run downloads the pinned FFmpeg build (83 MB) into `vendor\`. If [Inno Setup](https://jrsoftware.org/isinfo.php) is installed, it also makes the setup file.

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

