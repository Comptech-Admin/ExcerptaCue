export type Track = {
  number: number;
  language: string;
  title: string;
  codec: string;
  kind: "text" | "image" | "other";
  default: boolean;
  forced: boolean;
};
export type Video = { path: string; name: string; size: number; duration: number; tracks: Track[]; error: string };
export type Format = { key: string; label: string; group: "text" | "subtitles" | "data" };
export type Settings = {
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
  warnings: string[];
  error: string;
};
export type Job = { state: "idle" | "running" | "done" | "cancelled"; videos: VideoStatus[] };
export type TrackText = { texts: Record<string, string>; shortened: boolean };

const token = new URLSearchParams(location.hash.slice(1)).get("token") ?? "";

async function call<T>(method: string, path: string, body?: unknown, signal?: AbortSignal): Promise<T> {
  const response = await fetch(`/api${path}`, {
    method,
    signal,
    headers: { "X-Token": token, "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new Error(data?.error ?? "Something went wrong. Please try again.");
  return data as T;
}

export const api = {
  start: () => call<{ version: string; formats: Format[]; settings: Settings }>("GET", "/start"),
  help: () => call<Record<string, string>>("GET", "/help"),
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
