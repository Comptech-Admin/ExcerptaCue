import { useEffect, useState } from "react";
import { api, type Format, type TrackText, type Video } from "./api";
import { languageName, trackId } from "./tracks";

type Props = {
  videos: Video[];
  shown: string | null;
  formats: Format[];
  view: string;
  exported: boolean;
  onView: (format: string) => void;
  onSay: (message: unknown) => void;
};

export function Preview({ videos, shown, formats, view, exported, onView, onSay }: Props) {
  const [loaded, setLoaded] = useState<{ id: string; text?: TrackText; error?: string } | null>(null);

  const found = videos
    .flatMap((video) => video.tracks.map((track) => ({ video, track })))
    .find(({ video, track }) => trackId(video, track) === shown);
  const path = found?.video.path;
  const number = found?.track.number;

  useEffect(() => {
    if (!shown || !path || number === undefined) return;
    const stop = new AbortController();
    api.text(path, number, true, stop.signal).then(
      (text) => setLoaded({ id: shown, text }),
      (error: Error) => {
        if (!stop.signal.aborted) setLoaded({ id: shown, error: error.message });
      },
    );
    return () => stop.abort();
  }, [shown, path, number]);

  const current = loaded?.id === shown ? loaded : null;
  const text = current?.text?.texts[view];

  let body: string;
  if (!found) body = "Pick a track to see its text.";
  else if (!current) body = "Reading…";
  else body = text ?? current.error ?? "This track is empty.";

  function copy() {
    if (!path || number === undefined) return;
    // The preview can be shortened, so copying always fetches the whole track. Passing a
    // promise keeps the browser's permission to copy alive while a long video is read.
    const whole = api.text(path, number, false).then(({ texts }) => {
      if (!texts[view]) throw new Error("This track is empty.");
      return new Blob([texts[view]], { type: "text/plain" });
    });
    onSay("Copying…");
    navigator.clipboard
      .write([new ClipboardItem({ "text/plain": whole })])
      .then(() => onSay("Copied. Paste it into any AI chat."))
      .catch(() => whole.then(() => onSay("Could not copy. Please try again."), onSay));
  }

  return (
    <div className="card pane preview">
      <header>
        <h2>Preview{found && `: ${languageName(found.track.language)}`}</h2>
        <button className="small ghost" disabled={!text} onClick={copy}>
          Copy Text
        </button>
      </header>
      <div className="batch">
        <label htmlFor="view">View As</label>
        <select id="view" value={view} onChange={(event) => onView(event.target.value)}>
          {formats.map((format) => (
            <option key={format.key} value={format.key}>
              {format.label}
            </option>
          ))}
        </select>
        <span className="pill">{exported ? "Will Be Exported" : "Preview Only"}</span>
        {found && <span className="note">{found.video.name}</span>}
      </div>
      <div className="scroll" tabIndex={0} aria-label="Preview text">
        <pre className={text ? "" : "muted"}>{body}</pre>
        {text && current?.text?.shortened && (
          <p className="muted more">Showing the first 5 minutes. Copy and export include everything.</p>
        )}
      </div>
    </div>
  );
}
