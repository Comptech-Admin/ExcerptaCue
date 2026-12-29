# Getting started

## Install

1. Get the setup file from `https://github.com/Comptech-Admin/ExcerptaCue/releases` and run it. It installs for you only, so no administrator password is needed.
2. Windows may say it "protected your PC", because the app is new and not signed yet. If you got the file from someone you trust, choose **More info**, then **Run anyway**.
3. Open **ExcerptaCue** from the Start menu.

It needs Windows 11. To remove it, use Settings, Apps, Installed Apps.

## Export your first subtitles

1. **Drop videos or a folder** onto the window, or use Choose Videos or Choose Folder.
2. **Check the tracks.** The main track of each video is ticked for you.
3. **Tick formats** under Export As. See [Output formats](formats.md).
4. Press **Export**. The button shows how many files you will get.

Files save in the same folder as each video. To collect them in one place, set Save To to a folder.

## Change the language

- The app follows your Windows language when it has it, and uses English otherwise.
- To choose one yourself, open **Settings** and use **Language**. It changes at once.
- This changes the app's own wording. Your subtitles are never translated.

## Look before you export

- Click a track's name to see its text on the right.
- Use **View As** to see it in any format. This only changes the preview, never what you export.
- The label next to it says whether that format **Will Be Exported** or is **Preview Only**.
- The line beside the Export button lists exactly what you are about to export.
- Videos longer than 5 minutes show only the first 5 minutes. Exports always include everything.

## Copy text for an AI chat

Press **Copy Text**. It copies the whole track in the format you are looking at, with no file needed.

## Do many videos at once

- Drop a whole folder. Subfolders are included unless you turn that off in Settings.
- Use **Select Tracks** to tick the same kind of track in every video:
  - **Main Track of Each Video:** the one marked as default, or the first one.
  - **All Languages:** every text track.
  - **A language**, such as English. Videos without it are skipped, and you are told how many.
- Videos that do not name their language show as **Language Not Named**. Choosing English skips those, so use Main Track instead.
- If one video fails, the rest still run.

## File names

- Names follow `video.language.format`, such as `talk.eng.txt`. A missing language shows as `und` (undetermined).
- If two tracks share a language, the track number is added: `talk.eng.track2.srt`.
- Existing files are kept, and the new one is numbered: `talk.eng (2).srt`. To replace them instead, change it in Settings.
