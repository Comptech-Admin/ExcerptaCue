# ExcerptaCue: extract subtitles from video to text

**English** | [Español](README.es.md)

Many videos have subtitles stored inside the file. ExcerptaCue is a free Windows 11 app that saves them as text you can read, search, edit, or reuse.

### [Download for Windows 11](https://github.com/Comptech-Admin/ExcerptaCue/releases/latest) · [Visit the website](https://comptech-admin.github.io/ExcerptaCue/)

![The ExcerptaCue window with three videos, their subtitle tracks, and a text preview](docs/images/window-en.png)

## Get started

1. Open the [download page](https://github.com/Comptech-Admin/ExcerptaCue/releases/latest). Under **Assets**, choose the file that ends in **Setup.exe**, then run it.
2. Open ExcerptaCue and drop in a video or a whole folder.
3. Tick the subtitles and formats you want.
4. Press **Export**. The files are saved next to your video.

> **Windows may say it "protected your PC".** This happens because the app is not signed yet. If you downloaded it from this page, choose **More info**, then **Run anyway**.

You don't need an administrator password or any other software.

## Why use it

- **Your videos stay private.** Everything happens on your computer. Nothing is uploaded, and your videos are never changed.
- **See the text first.** Read it before you save, or copy it all with one click.
- **Do many videos at once.** Drop in a folder and pick one language for all of them.
- **Works with common videos,** including MKV, MP4, MOV, WebM, AVI, and TS.
- **In English and Spanish.** It follows your Windows language.

## Which format should I choose?

| I want to... | Choose |
|---|---|
| Read the text or paste it somewhere | **Plain Text** |
| See when each line is said | **With Timestamps** |
| Use subtitles in a video player or editor | **SRT** |
| Add subtitles to a web page | **WebVTT** |
| Keep fonts, colors, and positions | **ASS Styled** |
| Make formatted notes | **Markdown** |
| Open it in a spreadsheet | **CSV** |
| Use it in a program | **JSON** |

Not sure? Start with Plain Text. You can export more than one format at a time.

## Common questions

**Why does it find no subtitles in my video?** The words may be part of the picture, or the video may have no subtitles inside it. ExcerptaCue can only save subtitles stored as text, not as images like those on Blu-ray and DVD.

**Can it make subtitles by listening to the video?** No. It only saves subtitles that are already there.

**Can it translate subtitles?** No. It saves them in the languages the video already has.

**How do I update it?** Download and run the newest setup file. Your settings are kept.

**How do I remove it?** Open Windows Settings, then **Apps** and **Installed apps**, and uninstall ExcerptaCue.

## Get help

- [Getting started](docs/help/0.3.0/getting-started.md), [formats](docs/help/0.3.0/formats.md), and [troubleshooting](docs/help/0.3.0/troubleshooting.md)
- [Using it from the command line](docs/help/0.3.0/command-line.md)
- [Report a problem](https://github.com/Comptech-Admin/ExcerptaCue/issues/new/choose)

## For developers

Built with Python, FastAPI, React, and FFmpeg.

- [Build it, test it, or add a language](CONTRIBUTING.md)
- [What changed in each version](CHANGELOG.md)
- [Documentation and design decisions](docs/README.md)

## License

ExcerptaCue is free software under the [GNU General Public License, version 3](LICENSE). It comes with no warranty. Copyright (C) 2026 Comptech-Admin.

It includes FFmpeg, under the GNU LGPL version 3, and other open source parts. Their licenses come with the app.
