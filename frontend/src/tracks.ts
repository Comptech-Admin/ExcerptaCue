import type { Track, Video } from "./api";

/** Which tracks to export: "main", "all", a language code, or "custom" when ticked by hand. */
export type Choice = string;

export const trackId = (video: Video, track: Track) => `${track.number}|${video.path}`;

const names = new Intl.DisplayNames(["en"], { type: "language", fallback: "none" });

export function languageName(code: string): string {
  if (code === "und") return "Language Not Named";
  try {
    return names.of(code) ?? code;
  } catch {
    return code; // not a valid language code
  }
}

export const textTracks = (video: Video) => video.tracks.filter((track) => track.kind === "text");

/** The track most people want: the default one, avoiding tracks that only cover foreign dialogue. */
function mainTrack(video: Video): Track | undefined {
  const tracks = textTracks(video);
  const full = tracks.filter((track) => !track.forced);
  return full.find((track) => track.default) ?? full[0] ?? tracks[0];
}

export function matching(video: Video, choice: Choice): Track[] {
  if (choice === "all") return textTracks(video);
  if (choice === "main") return [mainTrack(video)].filter((track) => track !== undefined);
  // Compare by name, since files use different codes for one language, such as fre and fra.
  return textTracks(video).filter((track) => languageName(track.language) === languageName(choice));
}

export function languages(videos: Video[]): [code: string, name: string][] {
  const byName = new Map<string, string>();
  for (const track of videos.flatMap(textTracks)) {
    const name = languageName(track.language);
    if (!byName.has(name)) byName.set(name, track.language);
  }
  return [...byName].map(([name, code]): [string, string] => [code, name]).sort((a, b) => a[1].localeCompare(b[1]));
}

const codecNames: Record<string, string> = {
  subrip: "SRT",
  srt: "SRT",
  ass: "ASS",
  ssa: "SSA",
  mov_text: "MP4 Text",
  webvtt: "WebVTT",
};

export function typeLabel(track: Track): string {
  if (track.kind === "image") return "Images, Not Supported";
  return track.kind === "other" ? "Not Supported" : (codecNames[track.codec] ?? track.codec.toUpperCase());
}

export const plural = (count: number, word: string) => `${count} ${word}${count === 1 ? "" : "s"}`;

export function details(video: Video): string {
  const seconds = Math.round(video.duration);
  const minutes = Math.round(seconds / 60);
  const length =
    seconds < 60 ? `${seconds} sec` : minutes < 60 ? `${minutes} min` : `${Math.floor(minutes / 60)} hr ${minutes % 60} min`;
  const megabytes = video.size / 1_000_000;
  const size = megabytes < 0.1 ? `${Math.ceil(video.size / 1000)} KB` : megabytes >= 1000 ? `${(megabytes / 1000).toFixed(1)} GB` : `${megabytes.toFixed(megabytes < 10 ? 1 : 0)} MB`;
  return seconds ? `${length}, ${size}` : size;
}
