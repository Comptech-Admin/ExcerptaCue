import type { Job, Video } from "./api";
import { type Choice, details, languageName, languages, matching, plural, trackId, typeLabel } from "./tracks";

type Props = {
  videos: Video[];
  ticked: ReadonlySet<string>;
  shown: string | null;
  choice: Choice;
  job: Job;
  reading: boolean;
  onAdd: () => void;
  onClear: () => void;
  onChoice: (choice: Choice) => void;
  onTick: (id: string, on: boolean) => void;
  onShow: (id: string) => void;
};

export function VideoList(props: Props) {
  const { videos, choice, job, reading } = props;
  const busy = job.state === "running";
  const finished = job.videos.filter((video) => video.state !== "waiting" && video.state !== "running").length;
  const title = busy ? `Exporting: ${finished} of ${job.videos.length} Done` : plural(videos.length, "Video");
  const isLanguage = !["main", "all", "custom"].includes(choice);
  const skipped = isLanguage ? videos.filter((video) => !matching(video, choice).length).length : 0;

  return (
    <div className="card pane list">
      <header>
        <h2>{reading ? "Reading Videos…" : title}</h2>
        <button className="small ghost" disabled={busy || reading} onClick={props.onAdd}>
          Add
        </button>
        <button className="small ghost" disabled={busy || reading} onClick={props.onClear}>
          Clear
        </button>
      </header>
      <div className="batch">
        <label htmlFor="choice">Select Tracks</label>
        <select id="choice" value={choice} disabled={busy} onChange={(event) => props.onChoice(event.target.value)}>
          <option value="main">Main Track of Each Video</option>
          <option value="all">All Languages</option>
          {languages(videos).map(([code, name]) => (
            <option key={code} value={code}>
              {name}
            </option>
          ))}
          <option value="custom">Custom</option>
        </select>
        {skipped > 0 && (
          <span className="note" role="status">
            {plural(skipped, "video")} without{" "}
            {choice === "und" ? "an unnamed track" : `${languageName(choice)} subtitles`} will be skipped.
          </span>
        )}
      </div>
      <div className="scroll">
        {videos.map((video) => (
          <VideoRow key={video.path} video={video} busy={busy} {...props} />
        ))}
      </div>
    </div>
  );
}

function VideoRow({ video, busy, ticked, shown, job, onTick, onShow }: Props & { video: Video; busy: boolean }) {
  const status = job.videos.find((item) => item.path === video.path);
  return (
    <div className="video">
      <div className="name" title={video.path}>
        {video.name}
      </div>
      {!video.error && (
        <div className="meta">
          {details(video)}
          {video.tracks.length ? "" : ". No subtitle tracks found."}
        </div>
      )}
      {video.error && <div className="msg bad">{video.error}</div>}
      {video.tracks.map((track) => {
        const id = trackId(video, track);
        const usable = track.kind === "text";
        const name = languageName(track.language);
        return (
          <div key={id} className={`track${id === shown ? " shown" : ""}`}>
            <input
              type="checkbox"
              aria-label={`Export ${name}, track ${track.number} of ${video.name}`}
              checked={ticked.has(id)}
              disabled={!usable || busy}
              onChange={(event) => onTick(id, event.target.checked)}
            />
            <button className="pick" disabled={!usable} title="Show in preview" onClick={() => onShow(id)}>
              {name}
              {track.title && <span> {track.title}</span>}
            </button>
            {track.forced && <span className="pill">Forced</span>}
            <span className="pill">{typeLabel(track)}</span>
          </div>
        );
      })}
      {status && busy && (
        <div
          className="bar"
          role="progressbar"
          aria-label={video.name}
          aria-valuemin={0}
          aria-valuemax={100}
          aria-valuenow={Math.round(status.progress * 100)}
        >
          <div className="fill" style={{ width: `${status.progress * 100}%` }} />
        </div>
      )}
      {status?.error && <div className="msg bad">{status.error}</div>}
      {status?.warnings.map((warning) => (
        <div key={warning} className="msg warn">
          {warning}
        </div>
      ))}
    </div>
  );
}
