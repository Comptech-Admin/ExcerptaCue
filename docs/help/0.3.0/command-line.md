# Command line

Everything the window does can also be done by typing commands, which is handy for scripts. Open a terminal in the folder where ExcerptaCue is installed, which is normally:

```powershell
cd "$env:LOCALAPPDATA\Programs\ExcerptaCue"
```

## See the tracks in a video

```powershell
.\excerptacue-cli list "D:\Videos\talk.mkv"
```

Each line shows the track number, language, kind, and type:

```
1: eng | text | subrip | default
2: spa | text | ass
```

## Save subtitles

```powershell
.\excerptacue-cli export "D:\Videos\talk.mkv" --format txt,srt
```

This saves every text track in the same folder as the video, for example `talk.eng.txt`.

| Option | What it does |
|---|---|
| `-f`, `--format` | One or more [formats](formats.md), separated by commas. Default: `srt` |
| `-l`, `--lang` | Only this language, for example `eng`. Repeat for more |
| `-t`, `--track` | Only this track number. Repeat for more |
| `-o`, `--out` | Save to this folder |
| `-r`, `--recursive` | Include subfolders |
| `--overwrite` | Replace existing files |

## Do a whole folder

```powershell
.\excerptacue-cli export "D:\Videos" --format md --lang eng --out "D:\Transcripts"
```

If one video fails, the rest still run.

## File names

- Names follow `video.language.format`. A missing language shows as `und` (undetermined).
- If two tracks share a language, the track number is added: `talk.eng.track2.srt`.
- Existing files are kept. The new file is numbered instead: `talk.eng (2).srt`.

The command line is in English only.
