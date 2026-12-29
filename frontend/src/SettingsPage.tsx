import type { Settings } from "./api";
import { appLanguages, t } from "./i18n";

const themes = ["dark", "light", "auto"] as const;

type Props = { settings: Settings; systemLanguage: string; onChange: (update: Partial<Settings>) => void };

export function SettingsPage({ settings, systemLanguage, onChange }: Props) {
  const systemName = appLanguages.find(({ code }) => code === systemLanguage)?.name ?? systemLanguage;
  return (
    <section className="card settings">
      <fieldset>
        <legend>
          <label htmlFor="language">{t("settings.language")}</label>
        </legend>
        <select id="language" value={settings.language} onChange={(event) => onChange({ language: event.target.value })}>
          <option value="auto">{t("settings.language.auto", { language: systemName })}</option>
          {appLanguages.map(({ code, name }) => (
            <option key={code} value={code} lang={code}>
              {name}
            </option>
          ))}
        </select>
      </fieldset>
      <fieldset>
        <legend>{t("settings.theme")}</legend>
        {themes.map((value) => (
          <label key={value}>
            <input type="radio" name="theme" checked={settings.theme === value} onChange={() => onChange({ theme: value })} />
            {t(`settings.theme.${value}`)}
          </label>
        ))}
      </fieldset>
      <fieldset>
        <legend>{t("settings.exists")}</legend>
        <label>
          <input type="radio" name="exists" checked={!settings.overwrite} onChange={() => onChange({ overwrite: false })} />
          {t("settings.exists.keep")}
        </label>
        <label>
          <input type="radio" name="exists" checked={settings.overwrite} onChange={() => onChange({ overwrite: true })} />
          {t("settings.exists.replace")}
        </label>
      </fieldset>
      <fieldset>
        <legend>{t("settings.folders")}</legend>
        <label className="switch">
          <input
            type="checkbox"
            checked={settings.recursive}
            onChange={(event) => onChange({ recursive: event.target.checked })}
          />
          {t("settings.folders.recursive")}
        </label>
      </fieldset>
    </section>
  );
}
