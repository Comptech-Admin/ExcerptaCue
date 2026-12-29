"""Builds the standalone app, and the installer when Inno Setup is available.

    python packaging/build.py [--ffmpeg FOLDER]

Results go to dist/. FOLDER holds ffmpeg.exe, ffprobe.exe, and any DLLs they need. Without it,
the pinned LGPL build below is used, and downloaded the first time.
"""

import argparse
import hashlib
import importlib.metadata as metadata
import os
import re
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

import make_icon
from packaging.requirements import Requirement

from excerptacue import resources

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build"
DIST = ROOT / "dist"
LICENSES = WORK / "licenses"

# A month-end build, because the project deletes its daily builds after about two weeks.
FFMPEG_NAME = "ffmpeg-n9.1-7-gb19b76de55-win64-lgpl-shared-9.1"
FFMPEG_URL = (
    "https://github.com/FFmpeg-Builds/FFmpeg-Builds/releases/download/"
    f"autobuild-2026-11-30-12-45/{FFMPEG_NAME}.zip"
)
FFMPEG_SHA256 = "6a8af335105d39a89a4314b03d913e5e2d37a54301ba3c88e9d4a02b04fdced7"
FFMPEG_NOTICE = f"""ExcerptaCue includes FFmpeg, unmodified, under the GNU LGPL version 3.
FFmpeg is a separate program in the "ffmpeg" folder, and you may replace it with your own build.

Build:         {FFMPEG_NAME}
Downloaded:    {FFMPEG_URL}
FFmpeg source: https://github.com/FFmpeg/FFmpeg/commit/b19b76de55
Build scripts: https://github.com/FFmpeg-Builds/FFmpeg-Builds
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Build ExcerptaCue for Windows.")
    parser.add_argument("--ffmpeg", type=Path)
    ffmpeg = (parser.parse_args().ffmpeg or fetch_ffmpeg()).resolve()

    version = resources.app_version()
    numbers = re.match(r"(\d+)\.(\d+)\.(\d+)", version)
    if not numbers:
        sys.exit(f"VERSION is not a version number: {version}")
    if not resources.help_pages():
        sys.exit(f"There is no help folder for version {version}.")  # the project's release rule
    file_version = f"{numbers[0]}.0"

    WORK.mkdir(exist_ok=True)
    npm = shutil.which("npm") or sys.exit("Node.js is needed to build the window.")
    subprocess.run([npm, "run", "build"], cwd=ROOT / "frontend", check=True)
    make_icon.save(WORK / "excerptacue.ico")
    write_version_info(version, file_version)
    collect_licenses(ffmpeg)

    subprocess.run(
        [sys.executable, "-m", "PyInstaller", "--noconfirm", "--log-level", "WARN",
         "--distpath", str(DIST), "--workpath", str(WORK / "pyinstaller"),
         str(ROOT / "packaging" / "excerptacue.spec")],
        env={**os.environ, "EXCERPTACUE_BUNDLE_FFMPEG": str(ffmpeg)},
        check=True,
    )  # fmt: skip
    print(f"Standalone app: {DIST / 'ExcerptaCue'}")

    compiler = find_inno_setup()
    if not compiler:
        print("Inno Setup was not found, so no installer was made.")
        return
    subprocess.run(
        [compiler, "/Qp", f"/DVersion={version}", f"/DFileVersion={file_version}",
         str(ROOT / "packaging" / "installer.iss")],
        check=True,
    )  # fmt: skip
    print(f"Installer: {DIST / f'ExcerptaCue-{version}-Setup.exe'}")


def fetch_ffmpeg() -> Path:
    """The pinned FFmpeg build, downloaded and checked the first time."""
    folder = ROOT / "vendor" / FFMPEG_NAME
    if not folder.is_dir():
        folder.parent.mkdir(exist_ok=True)
        archive = folder.with_suffix(".zip")
        print(f"Downloading {FFMPEG_URL}")
        urllib.request.urlretrieve(FFMPEG_URL, archive)
        if hashlib.sha256(archive.read_bytes()).hexdigest() != FFMPEG_SHA256:
            archive.unlink()
            sys.exit("The FFmpeg download does not match its fingerprint, so it was deleted.")
        with zipfile.ZipFile(archive) as files:
            files.extractall(folder.parent)
        archive.unlink()
    return folder / "bin"


def find_inno_setup() -> str | None:
    folders = [
        Path(os.environ[name]) / sub
        for name, sub in (("LOCALAPPDATA", "Programs"), ("ProgramFiles(x86)", ""), ("ProgramFiles", ""))
        if name in os.environ
    ]
    found = [str(exe) for folder in folders for exe in folder.glob("Inno Setup */ISCC.exe")]
    return shutil.which("iscc") or (found[0] if found else None)


def write_version_info(version: str, file_version: str) -> None:
    """The details Windows shows under Properties."""
    parts = tuple(map(int, file_version.split(".")))
    strings = {
        "FileDescription": "ExcerptaCue",
        "ProductName": "ExcerptaCue",
        "FileVersion": version,
        "ProductVersion": version,
    }
    entries = ", ".join(f"StringStruct({key!r}, {value!r})" for key, value in strings.items())
    (WORK / "version_info.txt").write_text(
        f"VSVersionInfo(ffi=FixedFileInfo(filevers={parts}, prodvers={parts}), kids=["
        f"StringFileInfo([StringTable('040904B0', [{entries}])]), "
        "VarFileInfo([VarStruct('Translation', [1033, 1200])])])\n",
        "utf-8",
    )


def collect_licenses(ffmpeg: Path) -> None:
    """Gather the license of everything that ships inside the app."""
    shutil.rmtree(LICENSES, ignore_errors=True)
    LICENSES.mkdir(parents=True)

    ffmpeg_license = next((p for p in (ffmpeg.parent, ffmpeg) if list(p.glob("LICENSE*"))), None)
    if not ffmpeg_license:
        sys.exit(f"No LICENSE file next to FFmpeg in {ffmpeg}. It must ship with the app.")
    shutil.copy(next(ffmpeg_license.glob("LICENSE*")), LICENSES / "FFmpeg.txt")
    if ffmpeg_license.name == FFMPEG_NAME:
        (LICENSES / "FFmpeg-notice.txt").write_text(FFMPEG_NOTICE, "utf-8")
        # The LGPL adds to the GPL, so its text has to come along too.
        shutil.copy(ROOT / "LICENSE", LICENSES / "FFmpeg-GPL-3.0.txt")
    for readme in ffmpeg_license.glob("README*"):
        shutil.copy(readme, LICENSES / "FFmpeg-build.txt")
    shutil.copy(ROOT / "LICENSE", LICENSES / "ExcerptaCue.txt")
    shutil.copy(ROOT / "frontend" / "src" / "fonts" / "OFL.txt", LICENSES / "Figtree.txt")
    shutil.copy(Path(sys.base_prefix) / "LICENSE.txt", LICENSES / "Python.txt")
    for package in ("react", "react-dom", "scheduler", "marked"):
        [file] = (ROOT / "frontend" / "node_modules" / package).glob("LICENSE*")
        shutil.copy(file, LICENSES / f"{package}.txt")

    for name in sorted(python_packages("excerptacue") - {"excerptacue"}):
        package = metadata.distribution(name)
        files = [f for f in package.files or [] if re.search(r"licen[cs]e|copying|notice", f.name, re.I)
                 and f.suffix not in (".py", ".pyc")]  # fmt: skip
        texts = [package.locate_file(file).read_text("utf-8", "replace") for file in files]
        declared = package.metadata.get("License-Expression") or package.metadata.get("License") or ""
        if not texts:
            texts = [f"License: {declared or 'see the project page'}"]
        home = package.metadata.get("Home-page") or "; ".join(package.metadata.get_all("Project-URL") or [])
        header = f"{package.metadata['Name']} {package.version}\n{home}\n\n"
        (LICENSES / f"{name}.txt").write_text(header + "\n\n".join(texts), "utf-8")


def python_packages(name: str, seen: set[str] | None = None) -> set[str]:
    """A package and everything it needs on this computer."""
    seen = set() if seen is None else seen
    key = re.sub(r"[-_.]+", "-", name).lower()
    if key in seen:
        return seen
    seen.add(key)
    for line in metadata.requires(name) or []:
        requirement = Requirement(line)
        if not requirement.marker or requirement.marker.evaluate({"extra": ""}):
            python_packages(requirement.name, seen)
    return seen


if __name__ == "__main__":
    main()
