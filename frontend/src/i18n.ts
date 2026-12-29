import type en from "../../src/excerptacue/locales/en.json";

/** Wording comes from one file per language, shared with the engine. */
export type Key = keyof typeof en;
type Text = string | { one: string; other: string };
type Texts = Record<Key, Text>;
type Params = Record<string, string | number>;

/** A message from the engine, sent as a key and its details so it can be shown in any language. */
export type Message = { key: string; params: Record<string, string | number | Message[]> };

const files = import.meta.glob<Texts>("../../src/excerptacue/locales/*.json", { eager: true, import: "default" });
const all = Object.fromEntries(Object.entries(files).map(([path, texts]) => [path.split("/").at(-1)!.replace(".json", ""), texts]));

/** Every language the app has, by its own name for itself. */
export const appLanguages = Object.entries(all)
  .map(([code, texts]) => ({ code, name: String(texts["language.name"]) }))
  .sort((a, b) => a.name.localeCompare(b.name));

let current = "en";
let plurals = new Intl.PluralRules(current);
let names = new Intl.DisplayNames([current], { type: "language", fallback: "none" });

/** App calls this before drawing, so everything below it is drawn in the new language. */
export function setLanguage(code: string) {
  if (code === current) return;
  current = code;
  plurals = new Intl.PluralRules(code);
  names = new Intl.DisplayNames([code], { type: "language", fallback: "none" });
  document.documentElement.lang = code;
}

export const currentLanguage = () => current;

export function t(key: Key, params: Params = {}): string {
  const text = all[current]?.[key] ?? all.en[key];
  const chosen = typeof text === "string" ? text : plurals.select(Number(params.count)) === "one" ? text.one : text.other;
  return chosen.replace(/\{(\w+)\}/g, (whole, name) => String(params[name] ?? whole));
}

export function messageText({ key, params }: Message): string {
  const shown = Object.entries(params).map(([name, value]) => [name, Array.isArray(value) ? value.map(messageText).join(" ") : value]);
  return t(`engine.${key}` as Key, Object.fromEntries(shown));
}

/** A video language's name, or its code when it has no known name. */
export function languageName(code: string): string {
  if (code === "und") return t("track.unnamed");
  try {
    return names.of(code) ?? code;
  } catch {
    return code; // not a valid language code
  }
}

/** For labels: many languages write language names in lower case, which looks wrong on its own. */
export function languageLabel(code: string): string {
  const name = languageName(code);
  return name === code ? code : name.charAt(0).toLocaleUpperCase(current) + name.slice(1);
}

export const compare = (a: string, b: string) => a.localeCompare(b, current);

export const measure = (value: number, unit: string, digits = 0) =>
  new Intl.NumberFormat(current, { style: "unit", unit, maximumFractionDigits: digits, minimumFractionDigits: digits }).format(value);
