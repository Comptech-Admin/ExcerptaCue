; Inno Setup recipe. Run it through build.py, which passes the version numbers.
; AppId identifies the app to Windows so new versions replace old ones. Never change it.
[Setup]
AppId={{6E0B7C1B-7C0F-4B5E-9C55-2D7A1E0C9A34}
AppName=ExcerptaCue
AppVersion={#Version}
AppVerName=ExcerptaCue {#Version}
VersionInfoVersion={#FileVersion}
DefaultDirName={autopf}\ExcerptaCue
DisableProgramGroupPage=yes
; Installs for this user only, so no administrator password is needed.
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.22000
OutputDir=..\dist
OutputBaseFilename=ExcerptaCue-{#Version}-Setup
SetupIconFile=..\build\excerptacue.ico
UninstallDisplayIcon={app}\ExcerptaCue.exe
WizardStyle=modern
; ffmpeg.exe and ffprobe.exe are nearly identical. A dictionary larger than one of
; them lets the second one compress to almost nothing.
Compression=lzma2/fast
LZMADictionarySize=524288
LZMAUseSeparateProcess=yes
SolidCompression=yes
CloseApplications=yes

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[InstallDelete]
; Clears files left by an older version. Settings live elsewhere and are kept.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "..\dist\ExcerptaCue\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs

[Icons]
Name: "{autoprograms}\ExcerptaCue"; Filename: "{app}\ExcerptaCue.exe"
Name: "{autodesktop}\ExcerptaCue"; Filename: "{app}\ExcerptaCue.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\ExcerptaCue.exe"; Description: "Open ExcerptaCue"; Flags: nowait postinstall skipifsilent
