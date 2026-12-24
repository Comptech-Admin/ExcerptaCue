# Troubleshooting

| Message | What it means | What to do |
|---|---|---|
| ffmpeg was not found | FFmpeg is not installed, or is somewhere unusual | Run `winget install Gyan.FFmpeg`, or set `EXCERPTACUE_FFMPEG_DIR` to the folder that holds `ffmpeg.exe` |
| No subtitle tracks | The video has no subtitles stored as a track | If you can see subtitles while it plays, they may be burned into the picture. That is not supported |
| Track is made of images | Blu-ray and DVD subtitles are pictures, not text | Not supported yet. Pick a text track if there is one |
| Track is empty | The track exists but has no text | Try another track |
| The video has errors, so subtitles may be incomplete | The file is damaged or not fully downloaded | Check the end of the transcript, or get a fresh copy of the video |
| Could not read this file as a video | The file is damaged or is not a video | Check that it plays |
| The window is not built yet | The window files are missing from the project folder | In the `frontend` folder, run `npm install`, then `npm run build` |
| Could not save | The folder is read-only, full, or the file is open | Close the file or choose another folder |
