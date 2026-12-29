# ADR-0005: Languages

- **Status:** Accepted
- **Date:** 2026-12-29

## Context

People outside the English-speaking world want to use ExcerptaCue. Its wording was spread through the window code and the engine.

## Decision

- **One JSON file per language**, in `src/excerptacue/locales`, used by both the window and the engine. Adding a file adds the language.
- **The engine sends messages as a key and details**, not finished sentences. The window words them, so messages already on screen change language too.
- **English is the reference.** Tests fail if another language lacks an entry or a `{placeholder}`.
- **The app follows the Windows display language** unless the user picks one, and falls back to English.
- **Language names, numbers, and units come from the browser engine** (`Intl`), so they need no translation.
- **Spanish is first**, written in neutral Latin American style.

## Alternatives considered

- **A translation library such as i18next:** more features than needed. Our own code for this is about 80 lines.
- **Translating in the engine:** messages on screen would stay in the old language after a change.

## Not translated yet

- The command line, headings inside exported files, and technical details from FFmpeg.
- Right-to-left languages need a mirrored layout first.

## Update, 2026-12-29

The help pages are translated too. Each version's help folder has a subfolder per language, and tests check that it has the same pages, examples, and layout as the English.

## Consequences

- Every new piece of wording needs an entry in every language file.
- Figtree lacks some scripts, such as Japanese, so Windows supplies the font for those.
- A native speaker should check each language before release.
