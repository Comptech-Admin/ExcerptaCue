import { useCallback, useEffect, useRef, useState } from "react";
import { api, errorText, type Format, type Job, type Settings, type Video } from "./api";
import { ExportBar } from "./ExportBar";
import { Help } from "./Help";
import { setLanguage, t } from "./i18n";
import { Preview } from "./Preview";
import { SettingsPage } from "./SettingsPage";
import { type Choice, matching, trackId } from "./tracks";
import { VideoList } from "./VideoList";

type Page = "extract" | "settings" | "help";
const IDLE: Job = { state: "idle", videos: [] };

export function App() {
  const [page, setPage] = useState<Page>("extract");
  const [version, setVersion] = useState("");
  const [systemLanguage, setSystemLanguage] = useState("en");
  const [formats, setFormats] = useState<Format[]>([]);
  const [settings, setSettings] = useState<Settings | null>(null);
  const [videos, setVideos] = useState<Video[]>([]);
  const [ticked, setTicked] = useState<ReadonlySet<string>>(new Set());
  const [choice, setChoice] = useState<Choice>("main");
  const [shown, setShown] = useState<string | null>(null);
  const [view, setView] = useState("txt");
  const [reading, setReading] = useState(false);
  const [dragging, setDragging] = useState(false);
  const [job, setJob] = useState<Job>(IDLE);
  const [toast, setToast] = useState("");

  const busy = job.state === "running";
  const say = useCallback((message: unknown) => setToast(typeof message === "string" ? message : errorText(message)), []);

  useEffect(() => {
    api.start().then((start) => {
      setVersion(start.version);
      setSystemLanguage(start.system_language);
      setFormats(start.formats);
      setSettings(start.settings);
      setView(start.settings.formats[0] ?? "txt");
    }, say);
  }, [say]);

  useEffect(() => {
    if (!toast) return;
    const timer = setTimeout(() => setToast(""), 4000);
    return () => clearTimeout(timer);
  }, [toast]);

  const theme = settings?.theme;
  useEffect(() => {
    if (!theme) return;
    const system = matchMedia("(prefers-color-scheme: light)");
    const apply = () => {
      const light = theme === "light" || (theme === "auto" && system.matches);
      document.documentElement.dataset.theme = light ? "light" : "dark";
    };
    apply();
    system.addEventListener("change", apply);
    return () => system.removeEventListener("change", apply);
  }, [theme]);

  function change(update: Partial<Settings>) {
    if (!settings) return;
    const next = { ...settings, ...update };
    setSettings(next);
    api.saveSettings(next).catch(say);
  }

  function pickFormat(key: string, on: boolean) {
    if (!settings) return;
    change({ formats: on ? [...settings.formats, key] : settings.formats.filter((other) => other !== key) });
    setJob(IDLE);
    // Ticking a format shows it. The preview itself never changes what is ticked.
    if (on) setView(key);
  }

  function tickMatching(list: Video[], next: Choice) {
    const ids = list.flatMap((video) => matching(video, next).map((track) => trackId(video, track)));
    setTicked(new Set(ids));
    setShown((current) => (current && ids.includes(current) ? current : (ids[0] ?? null)));
  }

  async function add(paths: string[]) {
    if (!paths.length || !settings || busy || reading) return;
    setReading(true);
    setPage("extract");
    try {
      const found = await api.scan(paths, settings.recursive);
      const known = new Set(videos.map((video) => video.path));
      const added = found.filter((video) => !known.has(video.path));
      if (!added.length) {
        say(found.length ? t("list.already_added") : t("list.none_found"));
        return;
      }
      const list = [...videos, ...added];
      setVideos(list);
      setJob(IDLE);
      if (choice === "custom") {
        // Keep what was ticked by hand, and give new videos a sensible start.
        const ids = added.flatMap((video) => matching(video, "main").map((track) => trackId(video, track)));
        setTicked(new Set([...ticked, ...ids]));
        setShown((current) => current ?? ids[0] ?? null);
      } else {
        tickMatching(list, choice);
      }
    } catch (error) {
      say(error);
    } finally {
      setReading(false);
    }
  }

  const choose = (kind: "videos" | "folder") => api.choose(kind).then(add).catch(say);

  // The native window sends full paths here; a web page cannot see them by itself.
  const latestAdd = useRef(add);
  latestAdd.current = add;
  useEffect(() => {
    const dropped = (event: Event) => void latestAdd.current((event as CustomEvent<string[]>).detail);
    const over = (event: DragEvent) => {
      event.preventDefault();
      setDragging(true);
    };
    const leave = (event: DragEvent) => {
      if (!event.relatedTarget) setDragging(false);
    };
    const drop = (event: DragEvent) => {
      event.preventDefault();
      setDragging(false);
    };
    addEventListener("paths-dropped", dropped);
    addEventListener("dragover", over);
    addEventListener("dragleave", leave);
    addEventListener("drop", drop);
    return () => {
      removeEventListener("paths-dropped", dropped);
      removeEventListener("dragover", over);
      removeEventListener("dragleave", leave);
      removeEventListener("drop", drop);
    };
  }, []);

  useEffect(() => {
    if (!busy) return;
    const timer = setInterval(() => api.exportStatus().then(setJob, say), 200);
    return () => clearInterval(timer);
  }, [busy, say]);

  function pickChoice(next: Choice) {
    setChoice(next);
    setJob(IDLE);
    if (next !== "custom") tickMatching(videos, next);
  }

  function tick(id: string, on: boolean) {
    const next = new Set(ticked);
    if (on) next.add(id);
    else next.delete(id);
    setTicked(next);
    setChoice("custom");
    setShown(id);
    setJob(IDLE);
  }

  function clear() {
    setVideos([]);
    setTicked(new Set());
    setShown(null);
    setChoice("main");
    setJob(IDLE);
  }

  function startExport() {
    if (!settings) return;
    const chosen = videos
      .map((video) => ({
        path: video.path,
        tracks: video.tracks.filter((track) => ticked.has(trackId(video, track))).map((track) => track.number),
      }))
      .filter((video) => video.tracks.length);
    api.startExport(chosen, settings).then(setJob, say);
  }

  if (settings) setLanguage(settings.language === "auto" ? systemLanguage : settings.language);
  if (!settings) return toast ? <div className="msg bad fatal">{toast}</div> : null;

  const subtitle = {
    extract: t(videos.length ? "page.extract.ready" : "page.extract.start"),
    settings: t("page.settings.note"),
    help: t("page.help.note", { version }),
  }[page];

  return (
    <div className={`shell${dragging ? " dragging" : ""}`}>
      <nav className="side">
        <div className="brand">
          ExcerptaCue<span>{t("app.tagline")}</span>
        </div>
        {(["extract", "settings"] as const).map((key) => (
          <button key={key} className={`nav${page === key ? " active" : ""}`} onClick={() => setPage(key)}>
            {t(`nav.${key}`)}
          </button>
        ))}
        <div className="version">{t("app.version", { version })}</div>
      </nav>

      <main>
        <div className="head">
          <div>
            <h1>{t(`page.${page}`)}</h1>
            <p className="sub">{subtitle}</p>
          </div>
          <button className="ghost round" aria-label={t("nav.help")} title={t("nav.help")} onClick={() => setPage("help")}>
            ?
          </button>
        </div>

        {page === "settings" && <SettingsPage settings={settings} systemLanguage={systemLanguage} onChange={change} />}
        {page === "help" && <Help onError={say} />}
        {page === "extract" && !videos.length && <Start reading={reading} onChoose={choose} />}
        {page === "extract" && videos.length > 0 && (
          <>
            {(job.state === "done" || job.state === "cancelled") && (
              <Result job={job} onOpen={() => api.openFolder().catch(say)} onStartOver={clear} />
            )}
            <section className="work">
              <VideoList
                videos={videos}
                ticked={ticked}
                shown={shown}
                choice={choice}
                job={job}
                reading={reading}
                onAdd={() => choose("videos")}
                onClear={clear}
                onChoice={pickChoice}
                onTick={tick}
                onShow={setShown}
              />
              <Preview videos={videos} shown={shown} formats={formats} view={view} exported={settings.formats.includes(view)} onView={setView} onSay={say} />
            </section>
            <ExportBar
              formats={formats}
              settings={settings}
              trackCount={ticked.size}
              busy={busy}
              onChange={(update) => {
                change(update);
                setJob(IDLE);
              }}
              onFormat={pickFormat}
              onChooseFolder={() =>
                api.choose("output").then(([folder]) => {
                  if (folder) change({ out_dir: folder });
                }, say)
              }
              onExport={startExport}
              onCancel={() => api.cancelExport().catch(say)}
            />
          </>
        )}
      </main>
      <div id="toast" role="status" className={toast ? "show" : ""}>
        {toast}
      </div>
    </div>
  );
}

function Start({ reading, onChoose }: { reading: boolean; onChoose: (kind: "videos" | "folder") => void }) {
  return (
    <section className="drop">
      <svg
        width="64"
        height="64"
        viewBox="0 0 64 64"
        fill="none"
        stroke="currentColor"
        strokeWidth="3"
        strokeLinecap="round"
        strokeLinejoin="round"
        aria-hidden="true"
      >
        <rect x="6" y="10" width="52" height="36" rx="7" />
        <path d="M16 36h12M34 36h14M32 46v12M25 52l7 7 7-7" />
      </svg>
      <h2>{t(reading ? "start.reading" : "start.title")}</h2>
      <p>{t("start.body")}</p>
      <div className="row">
        <button disabled={reading} onClick={() => onChoose("videos")}>
          {t("start.videos")}
        </button>
        <button className="ghost" disabled={reading} onClick={() => onChoose("folder")}>
          {t("start.folder")}
        </button>
      </div>
    </section>
  );
}

function Result({ job, onOpen, onStartOver }: { job: Job; onOpen: () => void; onStartOver: () => void }) {
  const saved = job.videos.reduce((total, video) => total + video.files.length, 0);
  const failed = job.videos.filter((video) => video.state === "failed").length;
  const warned = job.videos.filter((video) => video.warnings.length).length;
  const parts = [
    job.state === "cancelled" ? t("result.cancelled") : "",
    saved ? t("result.saved", { count: saved }) : t("result.none"),
    failed ? t("result.failed", { count: failed }) : "",
    warned ? t("result.warned", { count: warned }) : "",
    failed || warned ? t("result.see_list") : "",
  ];
  const tone = failed ? "bad" : saved && !warned && job.state === "done" ? "ok" : "warn";
  return (
    <div className={`msg done ${tone}`} role="status">
      <span>{parts.filter(Boolean).join(" ")}</span>
      {saved > 0 && (
        <button className="small" onClick={onOpen}>
          {t("result.open")}
        </button>
      )}
      <button className="small ghost" onClick={onStartOver}>
        {t("result.start_over")}
      </button>
    </div>
  );
}
