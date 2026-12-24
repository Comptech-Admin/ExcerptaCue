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
- **FFmpeg is the LGPL-3.0 shared build of 9.1** from the FFmpeg-Builds project (formerly BtbN), which ffmpeg.org links to. `build.py` pins the exact file and checks its SHA-256 fingerprint. It replaced a GPL-3.0 build that was almost three times larger. Subtitle output from both was compared.

## Open questions

- **Code signing.** Without a certificate, Windows warns people the first time they run the setup file.

## Consequences

- The app relies on the WebView2 runtime, which is part of Windows 11.
- The setup file must be built on Windows.
