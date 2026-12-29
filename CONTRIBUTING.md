# Contributing

Bug reports, translations, and fixes are welcome.

- **Found a bug?** Open an issue with the version number, what you did, and the message you saw.
- **Speak another language?** See "Add or change a language" below. Corrections to the Spanish are welcome too.
- **Changing code?** Open an issue first for anything large. Run the tests, and add a line to `CHANGELOG.md`.
- Please do not attach copyrighted videos.
- Contributions are shared under the project's license, the GNU GPL version 3.

## Development

Needs Python 3.11+, Node.js, and FFmpeg (`winget install Gyan.FFmpeg`).

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
.\.venv\Scripts\python -m pytest
```

Build the window (again after each change in `frontend`):

```powershell
cd frontend
npm install
npm run build
```

Open it from the project folder:

```powershell
.\.venv\Scripts\excerptacue-gui
```

### Add or change a language

- Each language is one file in `src/excerptacue/locales`, such as `es.json`. English (`en.json`) is the reference.
- To add one, copy `en.json`, name it with the language code, and translate the text after each colon. Leave words in `{braces}` as they are.
- Rebuild the window and run the tests. They fail if a language is missing anything.
- Translate the help pages in the newest folder of `docs/help`, in a subfolder named with the language code, such as `es`. Keep the file names.
- For the setup screens, add the language to `packaging/installer.iss`.
- For the website, copy `site/text/en.json` the same way, and add a picture of the window as `docs/images/window-<code>.png`.

### Package it

```powershell
.\.venv\Scripts\python -m pip install -e ".[build]"
.\.venv\Scripts\python packaging\build.py
```

This makes a standalone app in `dist\ExcerptaCue`, with FFmpeg inside. The first run downloads the pinned FFmpeg build (83 MB) into `vendor\`. If [Inno Setup](https://jrsoftware.org/isinfo.php) is installed, it also makes the setup file.

### Change the website

The [website](https://comptech-admin.github.io/ExcerptaCue/) is made from `site`: one text file per language in `site/text`, and one shared page.

```powershell
.\.venv\Scripts\python site\build.py
```

This makes the pages in `build\site`. GitHub publishes them after each website change on `main`, after each new release, and once a day in case one was missed.

The Download button, version, file size, and help links always follow the latest published release. Attach the setup file before publishing a release: without it, the website keeps the previous download.
