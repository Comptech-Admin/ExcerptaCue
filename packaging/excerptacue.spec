# PyInstaller recipe. Run it through build.py, which prepares the files it needs.
import os
from pathlib import Path

root = Path(SPECPATH).parent
work = root / "build"
ffmpeg = Path(os.environ["EXCERPTACUE_BUNDLE_FFMPEG"])

datas = [
    (str(root / "VERSION"), "."),
    (str(root / "docs" / "help"), "docs/help"),
    (str(root / "frontend" / "dist"), "frontend/dist"),
    (str(work / "licenses"), "licenses"),
]
binaries = [(str(ffmpeg / f"{name}.exe"), "ffmpeg") for name in ("ffmpeg", "ffprobe")]
unused = ["tkinter", "PIL", "pytest", "httpx", "numpy"]

gui = Analysis(
    [str(root / "packaging" / "launch_gui.py")],
    pathex=[str(root / "src")],
    datas=datas,
    binaries=binaries,
    excludes=unused,
)
cli = Analysis([str(root / "packaging" / "launch_cli.py")], pathex=[str(root / "src")], excludes=unused)

options = {
    "exclude_binaries": True,
    "icon": str(work / "excerptacue.ico"),
    "version": str(work / "version_info.txt"),
    "upx": False,
}
gui_exe = EXE(PYZ(gui.pure), gui.scripts, name="ExcerptaCue", console=False, **options)
cli_exe = EXE(PYZ(cli.pure), cli.scripts, name="excerptacue-cli", console=True, **options)
COLLECT(gui_exe, cli_exe, gui.binaries, gui.datas, cli.binaries, cli.datas, name="ExcerptaCue", upx=False)
