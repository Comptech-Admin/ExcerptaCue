# Changelog

All notable changes to ExcerptaCue are recorded here.

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning: [Semantic Versioning](https://semver.org/) (MAJOR.MINOR.PATCH).

## [Unreleased]

## [0.3.0] - 2026-12-29

### Security
- The app now runs only its own copy of FFmpeg. Before, a program named `ffmpeg.exe` or `ffprobe.exe` in the folder the app was working in could run instead. Affects 0.2.1 and earlier, so please update.
- Playlist files posing as videos are refused, because they could make the app read other files on the computer.
- In CSV files, a line that starts like a formula gets an apostrophe in front, so spreadsheets never run it.
- Unused Python packaging tools are no longer included in the app.

### Added
- The help pages are available in Spanish. The app shows them in its own language.

## [0.2.1] - 2026-12-29

### Fixed
- The app no longer includes leftover development files. It works the same as 0.2.0.

### Added
- A website in English and Spanish that opens in the visitor's language. Its Download button follows the latest release.

## [0.2.0] - 2026-12-29

### Added
- The window and setup are available in Spanish as well as English.
- A Language setting. By default the app follows the Windows language.
- ADR-0005: how languages work.
- ExcerptaCue is now free software under the GNU GPL version 3.

### Changed
- File sizes and lengths are written the way the chosen language writes them.

## [0.1.0] - 2026-12-24

First working version.

### Added
- Project skeleton: git repository, versioning files, and docs structure.
- ADR-0001: stack choice (React, Python engine, pywebview window).
- Extraction engine: lists subtitle tracks and exports text tracks to SRT, WebVTT, ASS, plain text, timestamped text, Markdown, CSV, and JSON.
- Command line: `excerptacue list` and `excerptacue export`, including whole folders.
- Automated tests that build their own small videos.
- Help for version 0.1.0.
- ADR-0002: how the extraction engine works.
- The ExcerptaCue window: drop videos or folders, choose tracks and formats, preview, copy, and export, with progress and cancel.
- Batch controls: pick the main track, all languages, or one language for every video, and include subfolders.
- Remembered settings: theme, formats, output folder, subfolders, and what to do with existing files.
- In-app help that matches the running version.
- ADR-0003: how the window works.
- App icon.
- Clearer format choices: tick boxes choose what to export, and a separate View As list changes only the preview.
- Packaging: a standalone Windows app with FFmpeg inside, the licenses of everything it includes, and a setup file that installs without an administrator password.
- ADR-0004: how the app is packaged.
- The packaged app includes the LGPL-3.0 build of FFmpeg 9.1, which makes it much smaller.

## [0.0.0] - 2026-12-24

- Pre-alpha. Name locked as ExcerptaCue. No application code yet.
