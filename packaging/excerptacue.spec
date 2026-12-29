# PyInstaller recipe. Run it through build.py, which prepares the files it needs.
import os
from pathlib import Path

root = Path(SPECPATH).parent
work = root / "build"
ffmpeg = Path(os.environ["EXCERPTACUE_BUNDLE_FFMPEG"])

datas = [
    (str(root / "VERSION"), "."),
    (str(root / "docs" / "help"), "docs/help"),
    (str(root / "src" / "excerptacue" / "locales"), "excerptacue/locales"),
    (str(root / "frontend" / "dist"), "frontend/dist"),
    (str(work / "licenses"), "licenses"),
]
binaries = [(str(ffmpeg / f"{name}.exe"), "ffmpeg") for name in ("ffmpeg", "ffprobe")]
binaries += [(str(dll), "ffmpeg") for dll in ffmpeg.glob("*.dll")]
unused = ["tkinter", "PIL", "pytest", "httpx", "numpy", "setuptools", "pkg_resources", "_distutils_hack"]

gui = Analysis(
    [str(root / "packaging" / "launch_gui.py")],
    pathex=[str(root / "src")],
    datas=datas,
    binaries=binaries,
    excludes=unused,
)
# PyInstaller also copies FFmpeg's DLLs to the top folder. Only the ones beside ffmpeg.exe are used.
ffmpeg_dlls = {dll.name for dll in ffmpeg.glob("*.dll")}
gui.binaries = [entry for entry in gui.binaries if entry[0] not in ffmpeg_dlls]
cli = Analysis([str(root / "packaging" / "launch_cli.py")], pathex=[str(root / "src")], excludes=unused)

# Leave out this project's own package details: they hold development notes and the build folder's path.
for part in (gui, cli):
    part.datas = [entry for entry in part.datas if not Path(entry[0]).parts[0].startswith("excerptacue-")]

options = {
    "exclude_binaries": True,
    "icon": str(work / "excerptacue.ico"),
    "version": str(work / "version_info.txt"),
    "upx": False,
}
gui_exe = EXE(PYZ(gui.pure), gui.scripts, name="ExcerptaCue", console=False, **options)
cli_exe = EXE(PYZ(cli.pure), cli.scripts, name="excerptacue-cli", console=True, **options)
COLLECT(gui_exe, cli_exe, gui.binaries, gui.datas, cli.binaries, cli.datas, name="ExcerptaCue", upx=False)
