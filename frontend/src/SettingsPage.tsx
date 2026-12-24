import type { Settings } from "./api";

const themes = [
  ["dark", "Dark"],
  ["light", "Light"],
  ["auto", "Match This Device"],
] as const;

export function SettingsPage({ settings, onChange }: { settings: Settings; onChange: (update: Partial<Settings>) => void }) {
  return (
    <section className="card settings">
      <fieldset>
        <legend>Theme</legend>
        {themes.map(([value, label]) => (
          <label key={value}>
            <input type="radio" name="theme" checked={settings.theme === value} onChange={() => onChange({ theme: value })} />
            {label}
          </label>
        ))}
      </fieldset>
      <fieldset>
        <legend>When a File Already Exists</legend>
        <label>
          <input type="radio" name="exists" checked={!settings.overwrite} onChange={() => onChange({ overwrite: false })} />
          Keep Both (adds a number)
        </label>
        <label>
          <input type="radio" name="exists" checked={settings.overwrite} onChange={() => onChange({ overwrite: true })} />
          Replace It
        </label>
      </fieldset>
      <fieldset>
        <legend>Folders</legend>
        <label className="switch">
          <input
            type="checkbox"
            checked={settings.recursive}
            onChange={(event) => onChange({ recursive: event.target.checked })}
          />
          Include Subfolders
        </label>
      </fieldset>
    </section>
  );
}
