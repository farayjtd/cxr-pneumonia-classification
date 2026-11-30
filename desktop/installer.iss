#define AppName "CXR Pneumonia Comparison Demo"
#define AppVersion "1.0.0"
#define ExeName "CXR Pneumonia Comparison Demo.exe"

[Setup]
AppId={{DB8B09C1-97A0-41E3-A468-180D53B427CB}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=CXR Research Demo
DefaultDirName={localappdata}\Programs\CXR Pneumonia Comparison Demo
DefaultGroupName={#AppName}
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\releases
OutputBaseFilename=CXR_Pneumonia_Comparison_Demo_Setup
Compression=lzma2/normal
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\{#ExeName}
DisableProgramGroupPage=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "..\dist\CXR Pneumonia Comparison Demo\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{userprograms}\{#AppName}"; Filename: "{app}\{#ExeName}"
Name: "{userdesktop}\{#AppName}"; Filename: "{app}\{#ExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#ExeName}"; Description: "Launch {#AppName}"; Flags: nowait postinstall skipifsilent
