# Output formats

| Format | File | Best for |
|---|---|---|
| `srt` | `.srt` | Video players and editors |
| `vtt` | `.vtt` | Web video |
| `ass` | `.ass` | Keeping fonts, colors, and positions |
| `txt` | `.txt` | Clean text to paste into an AI chat |
| `timed` | `.timed.txt` | Text with the start time of each line |
| `md` | `.md` | A readable transcript with times |
| `csv` | `.csv` | Excel and other spreadsheets |
| `json` | `.json` | Scripts and other programs |

**How text is cleaned**
- `txt`, `timed`, `md`, `csv`, and `json` drop styling such as italics and colors.
- `txt`, `timed`, and `md` also join back-to-back repeats of the same line. A line that is really spoken twice is kept.
- `srt` keeps bold and italics. When converting from another type, it drops fonts and colors, because many players show those codes as text. Use `ass` to keep them.
- Drawn shapes in styled subtitles are left out of every format except `ass`.
