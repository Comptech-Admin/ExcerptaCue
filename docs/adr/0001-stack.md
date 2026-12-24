# ADR-0001: Stack

- **Status:** Accepted (approved by the project owner, 2026-12-24)
- **Date:** 2026-12-24

## Context

ExcerptaCue must run as a standalone Windows 11 program with a browser-style GUI, and must be fast for batch subtitle extraction.

## Decision

- **UI:** React with Vite and TypeScript, with its own dark and light themes.
- **Engine:** Python with FastAPI, bound to localhost. It calls FFmpeg and ffprobe.
- **Window:** pywebview, using the WebView2 runtime that ships with Windows 11.
- **Packaging:** PyInstaller, with FFmpeg bundled.

## Alternatives considered

- **Tauri instead of pywebview:** smaller installer and faster startup, but adds a Rust toolchain. Revisit if installer size becomes a problem.
- **Electron:** heavier, and the team has no reason to choose it.

## Consequences

- Two toolchains: Python and Node.
- FFmpeg is a licensed binary dependency and must be bundled with its license notice.
