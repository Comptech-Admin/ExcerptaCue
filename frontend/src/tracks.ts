import type { Track, Video } from "./api";
import { compare, languageLabel, languageName, measure, t } from "./i18n";

/** Which tracks to export: "main", "all", a language code, or "custom" when ticked by hand. */
export type Choice = string;

export const trackId = (video: Video, track: Track) => `${track.number}|${video.path}`;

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
    const name = languageLabel(track.language);
    if (!byName.has(name)) byName.set(name, track.language);
  }
  return [...byName].map(([name, code]): [string, string] => [code, name]).sort((a, b) => compare(a[1], b[1]));
}

const codecNames: Record<string, string> = {
  subrip: "SRT",
  srt: "SRT",
  ass: "ASS",
  ssa: "SSA",
  webvtt: "WebVTT",
};

export function typeLabel(track: Track): string {
  if (track.kind === "image") return t("track.images");
  if (track.kind === "other") return t("track.unsupported");
  if (track.codec === "mov_text") return t("track.mp4_text");
  return codecNames[track.codec] ?? track.codec.toUpperCase();
}

export function details(video: Video): string {
  const seconds = Math.round(video.duration);
  const minutes = Math.round(seconds / 60);
  const length =
    seconds < 60
      ? measure(seconds, "second")
      : minutes < 60
        ? measure(minutes, "minute")
        : `${measure(Math.floor(minutes / 60), "hour")} ${measure(minutes % 60, "minute")}`;
  const megabytes = video.size / 1_000_000;
  const size =
    megabytes < 0.1
      ? measure(Math.ceil(video.size / 1000), "kilobyte")
      : megabytes >= 1000
        ? measure(megabytes / 1000, "gigabyte", 1)
        : measure(megabytes, "megabyte", megabytes < 10 ? 1 : 0);
  return seconds ? `${length}, ${size}` : size;
}
