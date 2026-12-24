# ADR-0004: Packaging

- **Status:** Proposed
- **Date:** 2026-12-24

## Context

ADR-0001 chose PyInstaller with FFmpeg bundled. The app must install easily on a Windows 11 computer that has none of the developer tools.

## Decision

- **One command builds everything:** `packaging/build.py`. It stops if there is no help folder for the version, which enforces the release rule.
- **A folder of files, not one large .exe.** A single file would unpack itself at every start, which is slow.
- **Inno Setup makes the setup file.** It installs for the current user only, with no administrator password.
- **The licenses of everything included ship with the app**, in `_internal/licenses`.

## Open questions

- **Which FFmpeg to ship.** The build used now is licensed under GPL-3.0 and is about 460 MB of the 476 MB app. A smaller LGPL build would cut the size and ease the license terms. `build.py --ffmpeg FOLDER` accepts any build.
- **Code signing.** Without a certificate, Windows warns people the first time they run the setup file.

## Consequences

- The app relies on the WebView2 runtime, which is part of Windows 11.
- The setup file must be built on Windows.
