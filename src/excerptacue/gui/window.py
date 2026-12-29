"""Opens the ExcerptaCue window."""

import ctypes
import json
import os
import secrets
import socket
import threading
import time
from pathlib import Path

import uvicorn
import webview
from webview.dom import DOMEventHandler

from .. import resources
from ..engine import VIDEO_SUFFIXES
from ..errors import ExcerptaCueError
from ..i18n import text
from . import settings as settings_store
from .jobs import ExportJob
from .server import create_app

BACKGROUND = {"dark": "#12181F", "light": "#F4F7F9"}


class NativeWindow:
    """File pickers and Explorer, which a web page cannot open by itself."""

    def __init__(self, window: webview.Window, language: str) -> None:
        self.window = window
        self.language = language

    def choose(self, kind: str) -> list[str]:
        if kind == "videos":
            patterns = ";".join(f"*{suffix}" for suffix in sorted(VIDEO_SUFFIXES))
            picked = self.window.create_file_dialog(
                webview.FileDialog.OPEN,
                allow_multiple=True,
                file_types=(
                    f"{text('dialog.videos', self.language)} ({patterns})",
                    f"{text('dialog.all_files', self.language)} (*.*)",
                ),
            )
        else:
            picked = self.window.create_file_dialog(webview.FileDialog.FOLDER)
        return list(picked or [])

    def open_folder(self, folder: Path) -> None:
        os.startfile(folder)


def _on_drop(window: webview.Window, event: dict) -> None:
    files = event.get("dataTransfer", {}).get("files", [])
    paths = [file["pywebviewFullPath"] for file in files if file.get("pywebviewFullPath")]
    if paths:
        detail = json.dumps({"detail": paths})
        window.run_js(f"window.dispatchEvent(new CustomEvent('paths-dropped', {detail}))")


def _start_server(app) -> tuple[uvicorn.Server, int]:
    listener = socket.create_server(("127.0.0.1", 0))
    # Without a console there is nowhere to log to, and uvicorn's default setup would fail.
    server = uvicorn.Server(uvicorn.Config(app, log_config=None, access_log=False))
    thread = threading.Thread(target=server.run, args=([listener],), daemon=True)
    thread.start()
    while not server.started:
        if not thread.is_alive():
            raise ExcerptaCueError("server_failed")
        time.sleep(0.01)
    return server, listener.getsockname()[1]


def main() -> None:
    settings_path = settings_store.default_path()

    def language() -> str:
        return settings_store.load(settings_path).language_shown()

    if not (resources.UI_DIR / "index.html").is_file():
        # Started without a console, so a message box is the only way to be seen.
        message = text("engine.window_not_built", language())
        ctypes.windll.user32.MessageBoxW(None, message, "ExcerptaCue", 0x10)
        raise SystemExit(1)

    token = secrets.token_urlsafe(32)
    job = ExportJob()
    app = create_app(
        token,
        job,
        lambda: NativeWindow(webview.windows[0], language()),
        settings_path,
        resources.UI_DIR,
    )
    server, port = _start_server(app)

    theme = settings_store.load(settings_path).theme
    # The token goes after "#", which is never sent over the network or logged.
    window = webview.create_window(
        "ExcerptaCue",
        f"http://127.0.0.1:{port}/#token={token}&theme={theme}",
        width=1240,
        height=820,
        min_size=(760, 600),
        background_color=BACKGROUND.get(theme, BACKGROUND["dark"]),
        text_select=True,
    )

    def watch_drops() -> None:
        handler = DOMEventHandler(lambda event: _on_drop(window, event), prevent_default=True)
        window.dom.document.events.drop += handler

    window.events.loaded += watch_drops
    webview.start()

    job.cancel()
    job.wait(5)
    server.should_exit = True


if __name__ == "__main__":
    main()
