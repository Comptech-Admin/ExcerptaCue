import { marked } from "marked";
import { type MouseEvent, useEffect, useState } from "react";
import { api } from "./api";
import { t } from "./i18n";

/** Shows the help pages that ship with this version of the app. */
export function Help({ onError }: { onError: (error: unknown) => void }) {
  const [pages, setPages] = useState<Record<string, string>>({});
  const [name, setName] = useState("index.md");

  useEffect(() => {
    api.help().then(setPages, onError);
  }, [onError]);

  function follow(event: MouseEvent) {
    const link = (event.target as HTMLElement).closest("a");
    if (!link) return;
    event.preventDefault();
    const target = link.getAttribute("href") ?? "";
    if (target in pages) setName(target);
  }

  const page = pages[name];
  return (
    <section className="card pane help">
      {name !== "index.md" && (
        <header>
          <button className="small ghost" onClick={() => setName("index.md")}>
            {t("help.all")}
          </button>
        </header>
      )}
      {t("help.english_only") && <p className="msg warn notice">{t("help.english_only")}</p>}
      <div className="scroll" key={name} onClick={follow}>
        {/* Safe to insert: these pages are part of the app, not user content. */}
        {page && <article lang="en" dangerouslySetInnerHTML={{ __html: marked.parse(page, { async: false }) }} />}
      </div>
    </section>
  );
}
