# Output formats

| Format | Command name | File | Best for |
|---|---|---|---|
| SRT | `srt` | `.srt` | Video players and editors |
| WebVTT | `vtt` | `.vtt` | Web video |
| ASS Styled | `ass` | `.ass` | Keeping fonts, colors, and positions |
| Plain Text | `txt` | `.txt` | Clean text to paste into an AI chat |
| With Timestamps | `timed` | `.timed.txt` | Text with the start time of each line |
| Markdown | `md` | `.md` | A readable transcript with times |
| CSV | `csv` | `.csv` | Excel and other spreadsheets |
| JSON | `json` | `.json` | Scripts and other programs |

**How text is cleaned**
- Every text and data format drops styling such as italics and colors.
- Plain Text, With Timestamps, and Markdown also join back-to-back repeats of the same line. A line that is really spoken twice is kept.
- SRT keeps bold and italics. When converting from another type, it drops fonts and colors, because many players show those codes as text. Use ASS Styled to keep them.
- In CSV, a line that starts with `=`, `+`, `-`, or `@` gets an apostrophe in front, so a spreadsheet shows it as text and never runs it as a formula.
- Drawn shapes in styled subtitles are left out of every format except ASS Styled.
