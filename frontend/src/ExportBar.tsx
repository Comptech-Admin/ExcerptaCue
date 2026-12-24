import type { Format, Settings } from "./api";
import { plural } from "./tracks";

const groups = [
  ["text", "Text"],
  ["subtitles", "Subtitles"],
  ["data", "Data"],
] as const;

/** The last part of a path; the whole path for a drive such as D:\\ */
const folderName = (path: string) => path.split(/[\\/]/).filter(Boolean).at(-1) ?? path;

type Props = {
  formats: Format[];
  settings: Settings;
  trackCount: number;
  busy: boolean;
  onChange: (update: Partial<Settings>) => void;
  onFormat: (format: string, on: boolean) => void;
  onChooseFolder: () => void;
  onExport: () => void;
  onCancel: () => void;
};

export function ExportBar({ formats, settings, trackCount, busy, onChange, onFormat, onChooseFolder, onExport, onCancel }: Props) {
  const files = trackCount * settings.formats.length;
  const chosen = formats.filter((format) => settings.formats.includes(format.key));
  const summary =
    trackCount && chosen.length
      ? `${plural(trackCount, "track")} as ${chosen.map((format) => format.label).join(", ")}`
      : "";

  return (
    <section className="card options">
      <h2>Export As</h2>
      {groups.map(([group, title]) => (
        <div key={group}>
          <div className="title">{title}</div>
          <div className="formats">
            {formats
              .filter((format) => format.group === group)
              .map((format) => (
                <label key={format.key} className="format">
                  <input
                    type="checkbox"
                    disabled={busy}
                    checked={settings.formats.includes(format.key)}
                    onChange={(event) => onFormat(format.key, event.target.checked)}
                  />
                  {format.label}
                </label>
              ))}
          </div>
        </div>
      ))}
      <div className="save">
        <label htmlFor="save">Save To</label>
        <select
          id="save"
          disabled={busy}
          title={settings.out_dir ?? undefined}
          value={settings.out_dir ? "folder" : "same"}
          onChange={(event) => {
            if (event.target.value === "same") onChange({ out_dir: null });
            if (event.target.value === "choose") onChooseFolder();
          }}
        >
          <option value="same">Same Folder as the Video</option>
          {settings.out_dir && <option value="folder">Folder: {folderName(settings.out_dir)}</option>}
          <option value="choose">Choose a Folder…</option>
        </select>
        <span className="summary" role="status">
          {summary}
        </span>
        {busy ? (
          <button className="go ghost" onClick={onCancel}>
            Cancel
          </button>
        ) : (
          <button className="go" disabled={!files} onClick={onExport}>
            {files ? `Export ${plural(files, "File")}` : trackCount ? "Choose a Format" : "Choose a Track"}
          </button>
        )}
      </div>
    </section>
  );
}
