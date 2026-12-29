import type { Format, Settings } from "./api";
import { type Key, t } from "./i18n";

const groups = ["text", "subtitles", "data"] as const;
const label = (format: Format) => t(`format.${format.key}` as Key);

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
      ? t("export.summary", { count: trackCount, formats: chosen.map(label).join(", ") })
      : "";

  return (
    <section className="card options">
      <h2>{t("export.title")}</h2>
      {groups.map((group) => (
        <div key={group}>
          <div className="title">{t(`group.${group}`)}</div>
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
                  {label(format)}
                </label>
              ))}
          </div>
        </div>
      ))}
      <div className="save">
        <label htmlFor="save">{t("export.save_to")}</label>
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
          <option value="same">{t("export.same_folder")}</option>
          {settings.out_dir && <option value="folder">{t("export.folder", { name: folderName(settings.out_dir) })}</option>}
          <option value="choose">{t("export.choose_folder")}</option>
        </select>
        <span className="summary" role="status">
          {summary}
        </span>
        {busy ? (
          <button className="go ghost" onClick={onCancel}>
            {t("export.cancel")}
          </button>
        ) : (
          <button className="go" disabled={!files} onClick={onExport}>
            {files ? t("export.go", { count: files }) : t(trackCount ? "export.need_format" : "export.need_track")}
          </button>
        )}
      </div>
    </section>
  );
}
