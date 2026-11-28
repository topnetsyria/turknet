#define AppName "TurkNet Live"
#define AppVersion "1.0.0"
#define AppExe "TurkNetLive.exe"
[Setup]
AppId={{D5E02A90-3619-4806-8B0C-88EAF5A9F236}
AppName={#AppName}
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\TurkNet Live
DefaultGroupName=TurkNet Live
OutputDir=..\dist
OutputBaseFilename=TurkNetLive-Setup-1.0.0-win-x86
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x86compatible
ArchitecturesInstallIn64BitMode=
PrivilegesRequired=lowest
[Files]
Source: "..\publish-x86\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autoprograms}\TurkNet Live"; Filename: "{app}\{#AppExe}"
Name: "{autodesktop}\TurkNet Live"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon
[Tasks]
Name: desktopicon; Description: "إنشاء اختصار على سطح المكتب"; GroupDescription: "اختصارات:"; Flags: unchecked
[Run]
Filename: "{app}\{#AppExe}"; Description: "تشغيل TurkNet Live"; Flags: nowait postinstall skipifsilent