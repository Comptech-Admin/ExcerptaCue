"""Builds the website: one page per language in site/text, into build/site.

    python site/build.py

English is the root page and sends first-time visitors to their own language.
The version, size, and download link come from the latest published release on GitHub.
Needs only Python and an internet connection.
"""

import json
import os
import shutil
from dataclasses import dataclass
from datetime import date
from html import escape
from pathlib import Path
from string import Template
from urllib.request import Request, urlopen

HERE = Path(__file__).parent
ROOT = HERE.parent
PROJECT = "Comptech-Admin/ExcerptaCue"
REPO = f"https://github.com/{PROJECT}"
URL = "https://comptech-admin.github.io/ExcerptaCue/"


@dataclass(frozen=True)
class Release:
    version: str
    size_mb: int
    setup: str


def read_release(data: dict) -> Release:
    # A release without exactly one setup file stops the build, so the live site keeps its old link.
    [setup] = [asset for asset in data["assets"] if asset["name"].endswith("-Setup.exe")]
    version = data["tag_name"].removeprefix("v")
    return Release(version, round(setup["size"] / 1_000_000), setup["browser_download_url"])


def latest_release() -> Release:
    request = Request(f"https://api.github.com/repos/{PROJECT}/releases/latest")
    if token := os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", f"Bearer {token}")
    with urlopen(request, timeout=30) as response:
        return read_release(json.load(response))


def load() -> dict[str, dict]:
    paths = sorted((HERE / "text").glob("*.json"), key=lambda path: (path.stem != "en", path.stem))
    return {path.stem: json.loads(path.read_text("utf-8")) for path in paths}


def address(code: str) -> str:
    return URL if code == "en" else f"{URL}{code}/"


def page(code: str, languages: dict[str, dict], release: Release) -> str:
    text = languages[code]
    base = "" if code == "en" else "../"
    links = "".join(
        f'<link rel="alternate" hreflang="{other}" href="{address(other)}">\n' for other in languages
    )
    menu = "".join(
        f'<a href="{base}{"" if other == "en" else other + "/"}{"" if base or other != "en" else "./"}" '
        f'lang="{other}" hreflang="{other}" data-lang="{other}"'
        f'{" aria-current=true" if other == code else ""}>{entry["name"]}</a>'
        for other, entry in languages.items()
    )
    redirect = ""
    if code == "en":
        script = (HERE / "redirect.js").read_text("utf-8")
        redirect = f"<script>\n{script.replace('LANGUAGES', json.dumps(list(languages)))}</script>\n"
    app = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "ExcerptaCue",
        "description": text["description"],
        "url": address(code),
        "image": f"{URL}social-preview.png",
        "screenshot": f"{URL}window-{code}.png",
        "applicationCategory": "MultimediaApplication",
        "operatingSystem": "Windows 11",
        "softwareVersion": release.version,
        "downloadUrl": release.setup,
        "license": f"{REPO}/blob/main/LICENSE",
        "inLanguage": list(languages),
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
    }
    values = {key: value for key, value in text.items() if isinstance(value, str)}
    values |= {
        "code": code,
        "base": base,
        "address": address(code),
        "url": URL,
        "repo": REPO,
        "setup": release.setup,
        "release": release.version,
        "size": release.size_mb,
        "links": links,
        "menu": menu,
        "redirect": redirect,
        "app": json.dumps(app, ensure_ascii=False).replace("<", "\\u003c"),
        "steps": "".join(f"<li>{step}</li>" for step in text["steps"]),
        "features": "".join(
            f"<div><dt>{title}</dt><dd>{body}</dd></div>" for title, body in text["features"]
        ),
        "samples": "".join(
            f"<figure><figcaption><b>{title}</b> {use}</figcaption><pre>{escape(sample)}</pre></figure>"
            for title, use, sample in text["samples"]
        ),
        "questions": "".join(
            f"<details><summary>{question}</summary><p>{answer}</p></details>"
            for question, answer in text["questions"]
        ),
    }
    # The second pass fills addresses used inside the translated text.
    template = Template((HERE / "page.html").read_text("utf-8"))
    return Template(template.substitute(values)).substitute(values)


def build(out: Path, release: Release) -> None:
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    languages = load()
    for code in languages:
        folder = out if code == "en" else out / code
        folder.mkdir(exist_ok=True)
        (folder / "index.html").write_text(page(code, languages, release), "utf-8")
        shutil.copy(ROOT / f"docs/images/window-{code}.png", out)
    for file in (
        HERE / "style.css",
        HERE / "icon.svg",
        ROOT / "docs/images/social-preview.png",
        ROOT / "frontend/src/fonts/figtree-latin-wght-normal.woff2",
        ROOT / "frontend/src/fonts/OFL.txt",
    ):
        shutil.copy(file, out)
    today = date.today().isoformat()
    entries = "".join(
        f"<url><loc>{address(code)}</loc><lastmod>{today}</lastmod></url>\n" for code in languages
    )
    (out / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{entries}</urlset>\n',
        "utf-8",
    )


if __name__ == "__main__":
    newest = latest_release()
    build(ROOT / "build/site", newest)
    print(f"Built build/site for version {newest.version}")
