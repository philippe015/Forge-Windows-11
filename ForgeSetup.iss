[Setup]
AppId=ForgeWindows11Community
AppName=Forge Windows 11 Cyberpunk
AppVersion=0.14.0
AppPublisher=Philou Cyberpunk (édition communautaire)
DefaultDirName={localappdata}\Forge-Windows-11
DefaultGroupName=Forge Windows 11
PrivilegesRequired=lowest
MinVersion=10.0.22000
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=dist
OutputBaseFilename=Forge-Windows-11-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern dark
WizardImageFile=branding\wizard.bmp
WizardSmallImageFile=branding\small.bmp
SetupIconFile=branding\philou.ico
UninstallDisplayName=Forge Windows 11 - Gestionnaire
[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"
[Tasks]
Name: "desktopicon"; Description: "Créer un raccourci sur le Bureau"; Flags: checkedonce
[Files]
Source: "Manager.ps1"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "Backend.ps1"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "localization_fr.py"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "fr_FR_Forge_Windows.json"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "LICENSE-Language-Diffusion.txt"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "creation_core.py"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "forge_fr_assistant.py"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "ForgeSettings.ps1"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "photo_presets_core.py"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "forge_photo_presets.py"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "studio_core.py"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "forge_studio.py"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "cyberpunk.css"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "branding\philou.ico"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "DownloadSupport.ps1"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "Diagnostic.ps1"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "benchmark_core.py"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "forge_performance.py"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "photo_intelligence_core.py"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "forge_photo_intelligence.py"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "creative_studio_core.py"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "forge_creative_studio.py"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "intelligence_core.py"; DestDir: "{app}\manager"; Flags: ignoreversion
Source: "forge_intelligence.py"; DestDir: "{app}\manager"; Flags: ignoreversion
[Icons]
Name: "{group}\Forge IA locale"; Filename: "{sys}\WindowsPowerShell\v1.0\powershell.exe"; Parameters: "-NoProfile -STA -ExecutionPolicy Bypass -File ""{app}\manager\Manager.ps1"" -Destination ""{app}"""; WorkingDir: "{app}"
Name: "{userdesktop}\Forge IA locale - Gestionnaire"; Filename: "{sys}\WindowsPowerShell\v1.0\powershell.exe"; Parameters: "-NoProfile -STA -ExecutionPolicy Bypass -File ""{app}\manager\Manager.ps1"" -Destination ""{app}"""; WorkingDir: "{app}"; Tasks: desktopicon
[Run]
Filename: "{sys}\WindowsPowerShell\v1.0\powershell.exe"; Parameters: "-NoProfile -STA -ExecutionPolicy Bypass -File ""{app}\manager\Manager.ps1"" -Destination ""{app}"""; Description: "Ouvrir Forge Cyberpunk — by Philou Cyberpunk"; Flags: postinstall nowait skipifsilent
[Code]
function InitializeUninstall(): Boolean;
begin
  Result := MsgBox('Le gestionnaire sera supprimé. Le moteur Forge, les modèles et les images resteront sur le disque. Continuer ?', mbConfirmation, MB_YESNO) = IDYES;
end;
