# ADR-0002: Extraction engine

- **Status:** Proposed
- **Date:** 2026-12-24

## Context

ADR-0001 chose a Python engine that calls FFmpeg. This records how the engine uses it.

## Decision

- **The engine is a plain Python package with a command line.** It has no runtime dependencies. FastAPI is added with the window, as a thin layer on top.
- **One read per video.** All tracks and formats are extracted in a single FFmpeg run, because each run reads the whole file and videos can be many gigabytes.
- **FFmpeg writes the subtitle formats** (SRT, WebVTT, ASS), which keeps styling. ASS to ASS is copied unchanged.
- **Python writes the text formats** from FFmpeg's SRT output, after cleaning.
- **Existing files are never replaced** unless the user asks.
- **Batches run one video at a time**, since disk speed is the limit.

## Alternatives considered

- **One FFmpeg run per track and format:** simpler, but reads a large video many times.
- **A Python subtitle library:** another dependency for a small amount of parsing.

## Consequences

- FFmpeg writes ASS vector shapes as text when converting, so the engine removes them.
- There is no progress or cancel support yet. The window will need both.
