; Script Inno Setup pour ParkinsonAide — compilé par parkinsonaide\installer\build.ps1
#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif

[Setup]
AppId={{6E2B7C1A-4F3D-4B8E-9A51-2D7C0F3E8B64}
AppName=ParkinsonAide
AppVersion={#AppVersion}
AppPublisher=ParkinsonAide
DefaultDirName={autopf}\ParkinsonAide
DefaultGroupName=ParkinsonAide
DisableProgramGroupPage=yes
; Installation pour l'utilisateur courant sans droits admin (choix « tous les utilisateurs » proposé)
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=..\..\dist
OutputBaseFilename=ParkinsonAide-Setup-{#AppVersion}
SetupIconFile=ParkinsonAide.ico
UninstallDisplayIcon={app}\ParkinsonAide.exe
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=yes

[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"
Name: "dutch"; MessagesFile: "compiler:Languages\Dutch.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[InstallDelete]
; Supprime les fichiers d'une version précédente (le bundle PyInstaller change de contenu)
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "..\..\dist\ParkinsonAide\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\ParkinsonAide"; Filename: "{app}\ParkinsonAide.exe"
Name: "{group}\{cm:UninstallProgram,ParkinsonAide}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\ParkinsonAide"; Filename: "{app}\ParkinsonAide.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\ParkinsonAide.exe"; Description: "{cm:LaunchProgram,ParkinsonAide}"; Flags: nowait postinstall skipifsilent
