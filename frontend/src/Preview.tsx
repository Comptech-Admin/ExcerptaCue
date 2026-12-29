import { useEffect, useState } from "react";
import { api, AppError, errorText, type Format, type TrackText, type Video } from "./api";
import { type Key, languageLabel, t } from "./i18n";
import { trackId } from "./tracks";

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
  const [loaded, setLoaded] = useState<{ id: string; text?: TrackText; error?: unknown } | null>(null);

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
      (error) => {
        if (!stop.signal.aborted) setLoaded({ id: shown, error });
      },
    );
    return () => stop.abort();
  }, [shown, path, number]);

  const current = loaded?.id === shown ? loaded : null;
  const text = current?.text?.texts[view];

  let body: string;
  if (!found) body = t("preview.pick");
  else if (!current) body = t("preview.reading");
  else body = text ?? (current.error ? errorText(current.error) : t("preview.empty"));

  function copy() {
    if (!path || number === undefined) return;
    // The preview can be shortened, so copying always fetches the whole track. Passing a
    // promise keeps the browser's permission to copy alive while a long video is read.
    const whole = api.text(path, number, false).then(({ texts }) => {
      if (!texts[view]) throw new AppError("preview.empty");
      return new Blob([texts[view]], { type: "text/plain" });
    });
    onSay(t("copy.working"));
    navigator.clipboard
      .write([new ClipboardItem({ "text/plain": whole })])
      .then(() => onSay(t("copy.done")))
      .catch(() => whole.then(() => onSay(t("copy.failed")), onSay));
  }

  return (
    <div className="card pane preview">
      <header>
        <h2>{found ? t("preview.title_for", { language: languageLabel(found.track.language) }) : t("preview.title")}</h2>
        <button className="small ghost" disabled={!text} onClick={copy}>
          {t("preview.copy")}
        </button>
      </header>
      <div className="batch">
        <label htmlFor="view">{t("preview.view")}</label>
        <select id="view" value={view} onChange={(event) => onView(event.target.value)}>
          {formats.map((format) => (
            <option key={format.key} value={format.key}>
              {t(`format.${format.key}` as Key)}
            </option>
          ))}
        </select>
        <span className="pill">{t(exported ? "preview.exported" : "preview.only")}</span>
        {found && <span className="note">{found.video.name}</span>}
      </div>
      <div className="scroll" tabIndex={0} aria-label={t("preview.label")}>
        <pre className={text ? "" : "muted"}>{body}</pre>
        {text && current?.text?.shortened && (
          <p className="muted more">{t("preview.shortened")}</p>
        )}
      </div>
    </div>
  );
}
