# ExcerptaCue: extract subtitles from video to text

**English** | [Español](README.es.md)

ExcerptaCue is a free Windows 11 app that extracts the subtitles stored inside MKV, MP4, and other videos, and saves them as SRT, plain text, and more. Drop in one video or a whole folder.

**[Download for Windows 11](https://github.com/Comptech-Admin/ExcerptaCue/releases/latest)** · [Website](https://comptech-admin.github.io/ExcerptaCue/)

![The ExcerptaCue window with three videos, their subtitle tracks, and a text preview](docs/images/window-en.png)

## What it does

- **Extracts embedded subtitles** from MKV, MP4, MOV, WebM, AVI, TS, and more.
- **Handles many videos at once.** Drop a folder and pick a language for all of them.
- **Shows the text before you save it**, or copies a whole transcript to paste into an AI chat.
- **Works on your computer.** Your videos are not uploaded anywhere, and they are never changed.
- **Needs nothing else installed.** FFmpeg is included.
- **Speaks English and Spanish**, and follows your Windows language.

## Output formats

| Format | Best for |
|---|---|
| SRT, WebVTT, ASS | Video players, editors, and web video |
| Plain text, text with timestamps, Markdown | Reading, notes, and AI chats |
| CSV, JSON | Spreadsheets and scripts |

## How to extract subtitles from a video

1. [Download the setup file](https://github.com/Comptech-Admin/ExcerptaCue/releases/latest) and run it. No administrator password is needed.
2. Drop a video or folder onto the window.
3. Tick the subtitle tracks and formats you want.
4. Press **Export**.

Windows may say it "protected your PC", because the app is not signed yet. Choose **More info**, then **Run anyway**.

More help: [Getting started](docs/help/0.2.0/getting-started.md), [formats](docs/help/0.2.0/formats.md), [command line](docs/help/0.2.0/command-line.md), [troubleshooting](docs/help/0.2.0/troubleshooting.md).

## Common questions

**Can it read subtitles that are part of the picture?** No. It reads text subtitle tracks only. Burned-in subtitles, and image subtitles from Blu-ray (PGS) and DVD (VobSub), are not supported.

**Can it create subtitles for a video that has none?** No. It extracts subtitles that are already inside the file.

**Does it translate subtitles?** No. It saves them in the languages the video contains.

## For developers

- [CONTRIBUTING.md](CONTRIBUTING.md): build it, test it, or add a language.
- [CHANGELOG.md](CHANGELOG.md): what changed in each version.
- [docs](docs/README.md): help for each version and the design decisions.

Built with Python, FastAPI, React, and FFmpeg.

## License

Copyright (C) 2026 Comptech-Admin. ExcerptaCue is free software under the [GNU General Public License, version 3](LICENSE). It comes with no warranty.

It includes FFmpeg under the GNU LGPL version 3, and other open source parts whose licenses ship with the app.
