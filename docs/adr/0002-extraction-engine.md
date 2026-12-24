# ADR-0002: Extraction engine

- **Status:** Proposed
- **Date:** 2026-12-24

## Context

ADR-0001 chose a Python engine that calls FFmpeg. This records how the engine uses it.

## Decision

- **The engine is a plain Python package with a command line.** It does not depend on the window. FastAPI is a thin layer on top (see ADR-0003).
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
- Progress comes from FFmpeg's own reports, and cancelling stops FFmpeg at once.
