import { type Key, type Message, messageText, t } from "./i18n";

export type Track = {
  number: number;
  language: string;
  title: string;
  codec: string;
  kind: "text" | "image" | "other";
  default: boolean;
  forced: boolean;
};
export type Video = { path: string; name: string; size: number; duration: number; tracks: Track[]; error: Message | null };
export type Format = { key: string; group: "text" | "subtitles" | "data" };
export type Settings = {
  language: string;
  theme: "dark" | "light" | "auto";
  overwrite: boolean;
  recursive: boolean;
  formats: string[];
  out_dir: string | null;
};
export type VideoStatus = {
  path: string;
  state: "waiting" | "running" | "done" | "failed" | "cancelled";
  progress: number;
  files: string[];
  warnings: Message[];
  error: Message | null;
};
export type Job = { state: "idle" | "running" | "done" | "cancelled"; videos: VideoStatus[] };
export type TrackText = { texts: Record<string, string>; shortened: boolean };

export type Start = { version: string; formats: Format[]; settings: Settings; system_language: string };

/** A problem to show the user, worded when it is shown so it follows the chosen language. */
export class AppError extends Error {
  constructor(readonly reason: Message | Key) {
    super(typeof reason === "string" ? reason : reason.key);
  }
}

export function errorText(error: unknown): string {
  if (!(error instanceof AppError)) return t("error.unknown");
  return typeof error.reason === "string" ? t(error.reason) : messageText(error.reason);
}

const token = new URLSearchParams(location.hash.slice(1)).get("token") ?? "";

async function call<T>(method: string, path: string, body?: unknown, signal?: AbortSignal): Promise<T> {
  const response = await fetch(`/api${path}`, {
    method,
    signal,
    headers: { "X-Token": token, "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new AppError(data?.error ?? "error.unknown");
  return data as T;
}

export const api = {
  start: () => call<Start>("GET", "/start"),
  help: (language: string) => call<Record<string, string>>("GET", `/help?language=${language}`),
  saveSettings: (settings: Settings) => call<Settings>("PUT", "/settings", settings),
  scan: (paths: string[], recursive: boolean) => call<Video[]>("POST", "/scan", { paths, recursive }),
  text: (path: string, track: number, preview: boolean, signal?: AbortSignal) =>
    call<TrackText>("POST", "/text", { path, track, preview }, signal),
  choose: (kind: "videos" | "folder" | "output") => call<string[]>("POST", "/choose", { kind }),
  startExport: (videos: { path: string; tracks: number[] }[], settings: Settings) =>
    call<Job>("POST", "/export", {
      videos,
      formats: settings.formats,
      out_dir: settings.out_dir,
      overwrite: settings.overwrite,
    }),
  exportStatus: () => call<Job>("GET", "/export"),
  cancelExport: () => call<Job>("POST", "/export/cancel"),
  openFolder: () => call<null>("POST", "/open-folder"),
};
