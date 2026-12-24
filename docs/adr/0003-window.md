# ADR-0003: How the window works

- **Status:** Proposed
- **Date:** 2026-12-24

## Context

ADR-0001 chose React, FastAPI on localhost, and pywebview. A local web server can be reached by other programs and web pages on the same computer, and this one can read the user's files.

## Decision

- **A secret token protects every API call.** It is made fresh at each start and given only to the window. The server listens on this computer only, on a random port.
- **pywebview supplies what a web page cannot do:** file pickers, opening Explorer, and the full paths of dropped files.
- **Settings are saved in** `%APPDATA%\ExcerptaCue\settings.json`. The browser's own storage is tied to the port, which changes every time.
- **Previews read only the first 5 minutes** of a video, so large files stay quick. Copy and export read everything.
- **One export runs at a time.** The window asks for progress five times a second.
- **The theme is imported from** `frontend/src/theme.css`, never copied.

## Alternatives considered

- **pywebview's built-in bridge instead of FastAPI:** no local server to protect, but harder to test, and it departs from ADR-0001.

## Consequences

- The React app must be built with Node before the window can open.
- The API has automated tests. The window itself is checked by hand.
