import { useEffect, useState } from "react";
import { api, type Format, type TrackText, type Video } from "./api";
import { languageName, trackId } from "./tracks";

type Props = {
  videos: Video[];
  shown: string | null;
  formats: Format[];
  chosen: string[];
  onSay: (message: unknown) => void;
};

export function Preview({ videos, shown, formats, chosen, onSay }: Props) {
  const [tab, setTab] = useState("txt");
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

  const tabs = formats.filter((format) => chosen.includes(format.key));
  const active = tabs.find((format) => format.key === tab) ?? tabs[0];
  const current = loaded?.id === shown ? loaded : null;
  const text = active && current?.text?.texts[active.key];

  let body: string;
  if (!found) body = "Pick a track to see its text.";
  else if (!active) body = "Choose a format below to see a preview.";
  else if (!current) body = "Reading…";
  else body = text ?? current.error ?? "This track is empty.";

  function copy() {
    if (!active || !path || number === undefined) return;
    // The preview can be shortened, so copying always fetches the whole track. Passing a
    // promise keeps the browser's permission to copy alive while a long video is read.
    const whole = api.text(path, number, false).then(({ texts }) => {
      if (!texts[active.key]) throw new Error("This track is empty.");
      return new Blob([texts[active.key]], { type: "text/plain" });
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
      {tabs.length > 0 && (
        <div className="tabs">
          {tabs.map((format) => (
            <button
              key={format.key}
              className={format === active ? "active" : ""}
              aria-pressed={format === active}
              onClick={() => setTab(format.key)}
            >
              {format.label}
            </button>
          ))}
        </div>
      )}
      <div className="scroll" tabIndex={0} aria-label="Preview text">
        <pre className={text ? "" : "muted"}>{body}</pre>
        {text && current?.text?.shortened && (
          <p className="muted more">Showing the first 5 minutes. Copy and export include everything.</p>
        )}
      </div>
    </div>
  );
}
