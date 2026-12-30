[Setup]
AppId={{7B1E4C2A-9D35-4F7B-A6C1-2E8F5D0B93A4}
AppName=DentLedger
AppVersion=1.0.5
AppPublisher=xxhaustedd
DefaultDirName={autopf}\DentLedger
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
OutputDir=installer
OutputBaseFilename=DentLedger-Setup-1.0.5
SetupIconFile=logo.ico
UninstallDisplayIcon={app}\DentLedger.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "tr"; MessagesFile: "compiler:Languages\Turkish.isl"
#if FileExists(AddBackslash(SourcePath) + "Macedonian.isl")
Name: "mk"; MessagesFile: "Macedonian.isl"
#endif
#if FileExists(AddBackslash(SourcePath) + "Albanian.isl")
Name: "sq"; MessagesFile: "Albanian.isl"
#endif

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"

[Files]
Source: "dist_setup\DentLedger\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\DentLedger"; Filename: "{app}\DentLedger.exe"
Name: "{autodesktop}\DentLedger"; Filename: "{app}\DentLedger.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\DentLedger.exe"; Description: "{cm:LaunchProgram,DentLedger}"; Flags: nowait postinstall skipifsilent
