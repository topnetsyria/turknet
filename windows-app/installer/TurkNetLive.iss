#define AppName "TurkNet Live"
#define AppVersion "1.0.0"
#define AppExe "TurkNetLive.exe"
[Setup]
AppId={{5E638843-9A14-4B72-A0D8-CADCF0A8B412}
AppName={#AppName}
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\TurkNet Live
DefaultGroupName=TurkNet Live
OutputDir=..\dist
OutputBaseFilename=TurkNetLive-Setup-1.0.0-win-x64
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
[Files]
Source: "..\publish\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autoprograms}\TurkNet Live"; Filename: "{app}\{#AppExe}"
Name: "{autodesktop}\TurkNet Live"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon
[Tasks]
Name: desktopicon; Description: "إنشاء اختصار على سطح المكتب"; GroupDescription: "اختصارات:"; Flags: unchecked
[Run]
Filename: "{app}\{#AppExe}"; Description: "تشغيل TurkNet Live"; Flags: nowait postinstall skipifsilent