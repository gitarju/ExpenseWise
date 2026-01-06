[Setup]
; NOTE: The value of AppId uniquely identifies this application. Do not use the same AppId value in installers for other applications.
; (To generate a new GUID, click Tools | Generate GUID inside the IDE.)
AppId={{D865F2B4-4B2E-4A6F-9C1D-8F3E5A7B9C0D}
AppName=ExpenseWise
AppVersion=2.0
;AppVerName=ExpenseWise 2.0
AppPublisher=ExpenseWise Team
DefaultDirName={autopf}\ExpenseWise
; "ArchitecturesAllowed=x64compatible" specifies that Setup cannot run
; on anything but x64 and Windows 11 on Arm.
ArchitecturesAllowed=x64compatible
; "ArchitecturesInstallIn64BitMode=x64compatible" requests that the
; install be done in "64-bit mode" on x64 or Windows 11 on Arm,
; meaning it should use the native 64-bit Program Files directory and
; the 64-bit view of the registry.
ArchitecturesInstallIn64BitMode=x64compatible
DefaultGroupName=ExpenseWise
DisableProgramGroupPage=yes
; Uncomment the following line to run in non administrative install mode (install for current user only.)
;PrivilegesRequired=lowest
OutputDir=.
OutputBaseFilename=ExpenseWise_Setup_v2.0
Compression=lzma
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Files]
; NOTE: Don't use "Flags: ignoreversion" on any shared system files
Source: "dist\ExpenseWise\ExpenseWise.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\ExpenseWise\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\ExpenseWise"; Filename: "{app}\ExpenseWise.exe"
Name: "{autodesktop}\ExpenseWise"; Filename: "{app}\ExpenseWise.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Run]
Filename: "{app}\ExpenseWise.exe"; Description: "{cm:LaunchProgram,ExpenseWise}"; Flags: nowait postinstall skipifsilent
