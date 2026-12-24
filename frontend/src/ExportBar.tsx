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
  onChooseFolder: () => void;
  onExport: () => void;
  onCancel: () => void;
};

export function ExportBar({ formats, settings, trackCount, busy, onChange, onChooseFolder, onExport, onCancel }: Props) {
  const files = trackCount * settings.formats.length;
  const toggle = (key: string) =>
    onChange({
      formats: formats
        .map((format) => format.key)
        .filter((other) => (other === key) !== settings.formats.includes(other)),
    });

  return (
    <section className="card options">
      {groups.map(([group, title]) => (
        <div key={group}>
          <div className="title">{title}</div>
          <div className="chips">
            {formats
              .filter((format) => format.group === group)
              .map((format) => (
                <button
                  key={format.key}
                  className="chip"
                  disabled={busy}
                  aria-pressed={settings.formats.includes(format.key)}
                  onClick={() => toggle(format.key)}
                >
                  {format.label}
                </button>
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
          value={settings.out_dir ? "folder" : "beside"}
          onChange={(event) => {
            if (event.target.value === "beside") onChange({ out_dir: null });
            if (event.target.value === "choose") onChooseFolder();
          }}
        >
          <option value="beside">Beside Each Video</option>
          {settings.out_dir && <option value="folder">Folder: {folderName(settings.out_dir)}</option>}
          <option value="choose">Choose a Folder…</option>
        </select>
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
