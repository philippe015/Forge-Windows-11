param(
 [Parameter(Mandatory=$true)][ValidateSet('Install','Update','Repair','SDXL','SD15','French','English','Assistant','Refiner','Photo','Presets','Launch','RealVisXL','JuggernautXL','RealisticVision','ThemeOn','ThemeOff')][string]$Action,
 [Parameter(Mandatory=$true)][string]$Destination,
 [string]$ErrorFile
)
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$Destination=[IO.Path]::GetFullPath($Destination)
$root=Join-Path $Destination 'Forge'
$ready=Join-Path $Destination 'installation.ok'
$log=Join-Path $Destination 'maintenance.log'
New-Item -ItemType Directory -Path $Destination -Force | Out-Null
$lock=$null
. (Join-Path $PSScriptRoot 'DownloadSupport.ps1')
function Download([string]$Url,[string]$Path) {
 Invoke-ForgeDownload $Url $Path
}
function FreeSpace([long]$Bytes){
 $drive=(Get-Item -LiteralPath $Destination).PSDrive
 if($null -ne $drive.Free -and $drive.Free -lt $Bytes){throw 'Espace disque insuffisant.'}
}
function ValidForge { (Test-Path -LiteralPath (Join-Path $root 'run.bat')) -and (Test-Path -LiteralPath (Join-Path $root 'update.bat')) -and (Test-Path -LiteralPath (Join-Path $root 'webui\launch.py')) }
function AssertStopped {
 $procs=Get-CimInstance Win32_Process -Filter "Name = 'python.exe' OR Name = 'pythonw.exe'"
 foreach($proc in $procs){
  if(($proc.ExecutablePath -and $proc.ExecutablePath.StartsWith($root+'\',[StringComparison]::OrdinalIgnoreCase)) -or ($proc.CommandLine -and $proc.CommandLine.IndexOf($root,[StringComparison]::OrdinalIgnoreCase) -ge 0)){throw 'Fermez Forge et sa console avant la maintenance.'}
 }
}
$languageFile=Join-Path $Destination 'forge-language.txt'
function SaveLanguage([string]$Language){
 [IO.File]::WriteAllText($languageFile,$Language,[Text.Encoding]::ASCII)
}
function SetForgeLanguage([string]$Language) {
 if(-not (ValidForge)){
  SaveLanguage $Language
  Write-Host 'Langue mémorisée : elle sera appliquée pendant l''installation de Forge.'
  return
 }
 AssertStopped
 & (Join-Path $PSScriptRoot 'ForgeSettings.ps1') -Webui (Join-Path $root 'webui') -Action $Language
 SaveLanguage $Language
}
function SetPhoto([string]$Mode){
 if(-not (ValidForge)){throw 'Installez Forge avant le profil photo.'}
 AssertStopped
 $memory=8192
 try {
  $smi=Get-Command nvidia-smi.exe -ErrorAction Stop
  $v=@(& $smi.Source --query-gpu=memory.total --format=csv,noheader,nounits | ForEach-Object {if($_ -match '^\s*\d+\s*$'){[int]$_.Trim()}})
  if($v.Count){$memory=($v | Measure-Object -Minimum).Minimum}
 }catch{}
 & (Join-Path $PSScriptRoot 'ForgeSettings.ps1') -Webui (Join-Path $root 'webui') -Action $Mode -VramMiB $memory
}
function InstallPresets {
 if(-not (ValidForge)){throw 'Installez Forge avant ses presets.'}
 $dir=Join-Path $root 'webui\extensions\forge-photo-presets-fr'
 $pairs=@(
  @('photo_presets_core.py','photo_presets_core.py'),
  @('forge_photo_presets.py','scripts\forge_photo_presets.py'),
  @('studio_core.py','studio_core.py'),
  @('forge_studio.py','scripts\forge_studio.py'),
  @('benchmark_core.py','benchmark_core.py'),
  @('forge_performance.py','scripts\forge_performance.py')
 )
 $changed=$false
 foreach($pair in $pairs){
  $source=Join-Path $PSScriptRoot $pair[0]
  $target=Join-Path $dir $pair[1]
  if(-not (Test-Path -LiteralPath $target) -or (Get-FileHash -LiteralPath $source).Hash -ne (Get-FileHash -LiteralPath $target).Hash){$changed=$true}
 }
 if(-not $changed){return}
 AssertStopped
 New-Item -ItemType Directory -Force -Path (Join-Path $dir 'scripts') | Out-Null
 foreach($pair in $pairs){Copy-Item -LiteralPath (Join-Path $PSScriptRoot $pair[0]) -Destination (Join-Path $dir $pair[1]) -Force}
 Write-Host 'Presets photo FR installés. Ils apparaissent dans Texte vers image.'
}
function SetCyberpunkTheme([string]$Mode='Auto'){
 if(-not (ValidForge)){throw 'Installez Forge avant son thème.'}
 $marker=Join-Path $Destination 'cyberpunk-theme.disabled'
 $dir=Join-Path $root 'webui\extensions\philou-cyberpunk-theme'
 $target=Join-Path $dir 'style.css'
 $source=Join-Path $PSScriptRoot 'cyberpunk.css'
 if($Mode -eq 'Auto'){
  if($env:FORGE_PHILOU_CLASSIC -ne '1' -or (Test-Path -LiteralPath $marker)){return}
  if(-not (Test-Path -LiteralPath $source)){return}
  if((Test-Path -LiteralPath $target) -and (Get-FileHash -LiteralPath $source).Hash -eq (Get-FileHash -LiteralPath $target).Hash){return}
 }
 AssertStopped
 if($Mode -eq 'Off'){
  if(Test-Path -LiteralPath $target){Remove-Item -LiteralPath $target -Force}
  [IO.File]::WriteAllText($marker,'disabled')
  Write-Host 'Thème Cyberpunk désactivé. Relancez Forge.'
  return
 }
 if(-not (Test-Path -LiteralPath $source)){throw 'Fichier de thème absent.'}
 New-Item -ItemType Directory -Path $dir -Force | Out-Null
 Copy-Item -LiteralPath $source -Destination $target -Force
 if(Test-Path -LiteralPath $marker){Remove-Item -LiteralPath $marker -Force}
 Write-Host 'Thème Cyberpunk installé. Relancez Forge.'
}
function InstallAssistant {
 AssertStopped
 if(-not (ValidForge)){throw 'Installez Forge avant son assistant.'}
 $paths=if($env:VENV_DIR -eq '-'){@((Join-Path $root 'system\python\python.exe'))}else{@((Join-Path $root 'webui\venv\Scripts\python.exe'),(Join-Path $root 'system\python\python.exe'))}
 $python=$paths | Where-Object {Test-Path -LiteralPath $_} | Select-Object -First 1
 if(-not $python){throw 'Python Forge introuvable.'}
 & $python -c "import sentencepiece"
 if($LASTEXITCODE -ne 0){
  & $python -m pip install --no-deps sentencepiece==0.2.0
  if($LASTEXITCODE -ne 0){throw 'Installation SentencePiece echouee.'}
 }
 $dir=Join-Path $root 'webui\extensions\forge-windows-fr'
 New-Item -ItemType Directory -Force -Path (Join-Path $dir 'scripts') | Out-Null
 Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'creation_core.py') -Destination $dir -Force
 Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'forge_fr_assistant.py') -Destination (Join-Path $dir 'scripts\forge_fr_assistant.py') -Force
 Write-Host 'Assistant FR installe. Relancez Forge.'
}
function UpdateForge {
 AssertStopped
 Push-Location -LiteralPath $root
 try { & cmd.exe /d /c update.bat; if($LASTEXITCODE -ne 0){throw "Mise à jour échouée ($LASTEXITCODE)."} } finally { Pop-Location }
 if(-not (ValidForge)){throw 'Installation incomplète après mise à jour.'}
 New-Item -ItemType File -Path $ready -Force | Out-Null
}
function InstallForge {
 if(ValidForge){ Write-Host 'Forge existe déjà : conservation de cette installation.'; return }
 if(Test-Path -LiteralPath $root){throw 'Dossier Forge incomplet. Utilisez Réparer, ou choisissez un autre dossier.'}
 FreeSpace 25GB
 if(-not [Environment]::Is64BitOperatingSystem -or [Environment]::OSVersion.Version.Build -lt 22000){throw 'Windows 11 x64 requis.'}
 if(-not (Get-CimInstance Win32_VideoController | Where-Object Name -Match 'NVIDIA')){throw 'Carte NVIDIA requise pour cette édition.'}
 $archive=Join-Path $Destination 'forge.7z'
 $stage=Join-Path $Destination ('extraction-'+[guid]::NewGuid().ToString('N'))
 if(-not (Test-Path -LiteralPath $archive)){
  Write-Host 'Téléchargement du paquet officiel Forge...'
  Download 'https://github.com/lllyasviel/stable-diffusion-webui-forge/releases/download/latest/webui_forge_cu121_torch231.7z' $archive
 }
 New-Item -ItemType Directory -Path $stage | Out-Null
 & tar.exe -xf $archive -C $stage
 if($LASTEXITCODE -ne 0){throw "Extraction échouée. Archive conservée : $archive"}
 $runs=@(Get-ChildItem -LiteralPath $stage -Filter run.bat -File -Recurse | Where-Object {Test-Path -LiteralPath (Join-Path $_.DirectoryName 'update.bat')})
 if($runs.Count -ne 1){throw 'Structure du paquet inattendue.'}
 Move-Item -LiteralPath $runs[0].DirectoryName -Destination $root
 UpdateForge
 Remove-Item -LiteralPath $archive -Force
 if((Test-Path -LiteralPath $stage) -and -not (Get-ChildItem -LiteralPath $stage -Force)){Remove-Item -LiteralPath $stage}
}
function AddModel([string]$Repo,[string]$Name,[string]$Hash,[long]$Bytes,[string]$LocalName=$Name){
 if(-not (ValidForge)){throw "Forge absent ou incomplet dans $root. Installez le moteur ou sélectionnez son dossier parent avant de télécharger un modèle."}
 $dir=Join-Path $root 'webui\models\Stable-diffusion'
 New-Item -ItemType Directory -Path $dir -Force | Out-Null
 $model=Join-Path $dir $LocalName
 if(Test-Path -LiteralPath $model){
  if((Get-FileHash -LiteralPath $model -Algorithm SHA256).Hash -eq $Hash){Write-Host 'Modèle déjà installé et vérifié.';return}
  throw 'Un fichier du même nom existe avec une empreinte différente. Aucun écrasement.'
 }
 $pending="$model.download"
 if($Hash -notmatch '^[a-fA-F0-9]{64}
 Move-Item -LiteralPath $pending -Destination $model
}
$rc=0
try {
 $lock=[IO.File]::Open((Join-Path $Destination 'maintenance.lock'),'OpenOrCreate','ReadWrite','None')
 Start-Transcript -Path $log -Append | Out-Null
 switch($Action){
  Install {
   $fresh=-not (ValidForge)
   InstallForge
   $lang='fr'
   if(Test-Path -LiteralPath $languageFile){$saved=[IO.File]::ReadAllText($languageFile).Trim();if($saved -in @('fr','en')){$lang=$saved}}
   if($fresh -or (Test-Path -LiteralPath $languageFile)){
    try{SetForgeLanguage $lang}catch{Write-Warning "Forge installé, mais langue non appliquée : $_"}
   }
   if($fresh){try{SetPhoto 'photo-default'}catch{Write-Warning "Forge installé, mais profil photo non appliqué : $_"}}
   try{InstallPresets}catch{Write-Warning "Forge installé, mais presets non appliqués : $_"}
   try{SetCyberpunkTheme}catch{Write-Warning "Forge installé, mais thème non appliqué : $_"}
  }
  Photo {SetPhoto 'photo'}
  Presets {InstallPresets}
  Launch {InstallPresets;SetCyberpunkTheme}
  ThemeOn {SetCyberpunkTheme 'On'}
  ThemeOff {SetCyberpunkTheme 'Off'}

  Assistant {InstallAssistant}
  French {SetForgeLanguage 'fr'}
  English {SetForgeLanguage 'en'}
  Update {if(-not (ValidForge)){throw 'Forge absent ou incomplet.'};UpdateForge;InstallPresets;SetCyberpunkTheme}
  Repair {
   AssertStopped
   if(ValidForge){UpdateForge}
   else {
    $backup=$null
    if(Test-Path -LiteralPath $root){$backup=Join-Path $Destination ('Forge-backup-'+[guid]::NewGuid().ToString('N'));Move-Item -LiteralPath $root -Destination $backup;Write-Host "Ancien dossier conservé : $backup"}
    try {InstallForge} catch {Write-Host 'Réinstallation échouée ; sauvegarde intacte.';throw}
    if($backup){Write-Host 'Restaurez manuellement models, outputs et paramètres depuis la sauvegarde si nécessaire.'}
   }
  }
  RealVisXL {AddModel 'SG161222/RealVisXL_V5.0' 'RealVisXL_V5.0_fp16.safetensors' '6a35a7855770ae9820a3c931d4964c3817b6d9e3c6f9c4dabb5b3a94e5643b80' 8GB}
  JuggernautXL {AddModel 'RunDiffusion/Juggernaut-XL-v9' 'Juggernaut-XL_v9_RunDiffusionPhoto_v2.safetensors' 'c9e3e68f89b8e38689e1097d4be4573cf308de4e3fd044c64ca697bdb4aa8bca' 8GB}
  RealisticVision {
   AddModel 'stabilityai/sd-vae-ft-mse-original' 'vae-ft-mse-840000-ema-pruned.safetensors' '735e4c3a447a3255760d7f86845f09f937809baa529c17370d83e4c3758f3c75' 1GB 'Realistic_Vision_V6.0_NV_B1_fp16.vae.safetensors'
   AddModel 'SG161222/Realistic_Vision_V6.0_B1_noVAE' 'Realistic_Vision_V6.0_NV_B1_fp16.safetensors' 'c48bfd159cd7a6507b128685e963c398fa72399cefafaf603781df50ce836cc7' 3GB
  }
  SDXL {
   AssertStopped
   AddModel 'stabilityai/stable-diffusion-xl-base-1.0' 'sd_xl_base_1.0.safetensors' '31e35c80fc4829d14f90153f4c74cd59c90b779f6afe05a74cd6120b893f7e5b' 9GB
   # Only activate after a successful verified download (or verified existing file).
   AssertStopped
   & (Join-Path $PSScriptRoot 'ForgeSettings.ps1') -Webui (Join-Path $root 'webui') -Action 'sdxl-base'
  }
  Refiner {AddModel 'stabilityai/stable-diffusion-xl-refiner-1.0' 'sd_xl_refiner_1.0.safetensors' '7440042bbdc8a24813002c09b6b69b64dc90fded4472613437b7f55f9b7d9c5f' 8GB}
  SD15 {AddModel 'stable-diffusion-v1-5/stable-diffusion-v1-5' 'v1-5-pruned-emaonly.safetensors' '6ce0161689b3853acaa03779ec93eafe75a02f4ced659bee03f50797806fa2fa' 6GB}
 }
 Write-Host 'Opération terminée.' -ForegroundColor Green
} catch {
 $detail=$_.Exception.Message
 Write-Host "ERREUR : $detail" -ForegroundColor Red
 if($ErrorFile){try{[IO.File]::WriteAllText($ErrorFile,$detail,[Text.Encoding]::UTF8)}catch{}}
 $rc=1
} finally {
 try {Stop-Transcript | Out-Null} catch {}
 if($lock){$lock.Dispose()}
}
exit $rc
){throw 'Empreinte SHA-256 de référence invalide.'}
 if(-not (Test-Path -LiteralPath $pending)){
  FreeSpace (Get-RemainingBytes $Bytes (Get-PartialLength "$pending.part"))
  Invoke-ForgeDownload "https://huggingface.co/$Repo/resolve/main/$Name" $pending -Resume
 }
 Assert-ForgeHash $pending $Hash
 Move-Item -LiteralPath $pending -Destination $model
}
$rc=0
try {
 $lock=[IO.File]::Open((Join-Path $Destination 'maintenance.lock'),'OpenOrCreate','ReadWrite','None')
 Start-Transcript -Path $log -Append | Out-Null
 switch($Action){
  Install {
   $fresh=-not (ValidForge)
   InstallForge
   $lang='fr'
   if(Test-Path -LiteralPath $languageFile){$saved=[IO.File]::ReadAllText($languageFile).Trim();if($saved -in @('fr','en')){$lang=$saved}}
   if($fresh -or (Test-Path -LiteralPath $languageFile)){
    try{SetForgeLanguage $lang}catch{Write-Warning "Forge installé, mais langue non appliquée : $_"}
   }
   if($fresh){try{SetPhoto 'photo-default'}catch{Write-Warning "Forge installé, mais profil photo non appliqué : $_"}}
   try{InstallPresets}catch{Write-Warning "Forge installé, mais presets non appliqués : $_"}
   try{SetCyberpunkTheme}catch{Write-Warning "Forge installé, mais thème non appliqué : $_"}
  }
  Photo {SetPhoto 'photo'}
  Presets {InstallPresets}
  Launch {InstallPresets;SetCyberpunkTheme}
  ThemeOn {SetCyberpunkTheme 'On'}
  ThemeOff {SetCyberpunkTheme 'Off'}

  Assistant {InstallAssistant}
  French {SetForgeLanguage 'fr'}
  English {SetForgeLanguage 'en'}
  Update {if(-not (ValidForge)){throw 'Forge absent ou incomplet.'};UpdateForge;InstallPresets;SetCyberpunkTheme}
  Repair {
   AssertStopped
   if(ValidForge){UpdateForge}
   else {
    $backup=$null
    if(Test-Path -LiteralPath $root){$backup=Join-Path $Destination ('Forge-backup-'+[guid]::NewGuid().ToString('N'));Move-Item -LiteralPath $root -Destination $backup;Write-Host "Ancien dossier conservé : $backup"}
    try {InstallForge} catch {Write-Host 'Réinstallation échouée ; sauvegarde intacte.';throw}
    if($backup){Write-Host 'Restaurez manuellement models, outputs et paramètres depuis la sauvegarde si nécessaire.'}
   }
  }
  RealVisXL {AddModel 'SG161222/RealVisXL_V5.0' 'RealVisXL_V5.0_fp16.safetensors' '6a35a7855770ae9820a3c931d4964c3817b6d9e3c6f9c4dabb5b3a94e5643b80' 8GB}
  JuggernautXL {AddModel 'RunDiffusion/Juggernaut-XL-v9' 'Juggernaut-XL_v9_RunDiffusionPhoto_v2.safetensors' 'c9e3e68f89b8e38689e1097d4be4573cf308de4e3fd044c64ca697bdb4aa8bca' 8GB}
  RealisticVision {
   AddModel 'stabilityai/sd-vae-ft-mse-original' 'vae-ft-mse-840000-ema-pruned.safetensors' '735e4c3a447a3255760d7f86845f09f937809baa529c17370d83e4c3758f3c75' 1GB 'Realistic_Vision_V6.0_NV_B1_fp16.vae.safetensors'
   AddModel 'SG161222/Realistic_Vision_V6.0_B1_noVAE' 'Realistic_Vision_V6.0_NV_B1_fp16.safetensors' 'c48bfd159cd7a6507b128685e963c398fa72399cefafaf603781df50ce836cc7' 3GB
  }
  SDXL {
   AssertStopped
   AddModel 'stabilityai/stable-diffusion-xl-base-1.0' 'sd_xl_base_1.0.safetensors' '31e35c80fc4829d14f90153f4c74cd59c90b779f6afe05a74cd6120b893f7e5b' 9GB
   # Only activate after a successful verified download (or verified existing file).
   AssertStopped
   & (Join-Path $PSScriptRoot 'ForgeSettings.ps1') -Webui (Join-Path $root 'webui') -Action 'sdxl-base'
  }
  Refiner {AddModel 'stabilityai/stable-diffusion-xl-refiner-1.0' 'sd_xl_refiner_1.0.safetensors' '7440042bbdc8a24813002c09b6b69b64dc90fded4472613437b7f55f9b7d9c5f' 8GB}
  SD15 {AddModel 'stable-diffusion-v1-5/stable-diffusion-v1-5' 'v1-5-pruned-emaonly.safetensors' '6ce0161689b3853acaa03779ec93eafe75a02f4ced659bee03f50797806fa2fa' 6GB}
 }
 Write-Host 'Opération terminée.' -ForegroundColor Green
} catch {
 $detail=$_.Exception.Message
 Write-Host "ERREUR : $detail" -ForegroundColor Red
 if($ErrorFile){try{[IO.File]::WriteAllText($ErrorFile,$detail,[Text.Encoding]::UTF8)}catch{}}
 $rc=1
} finally {
 try {Stop-Transcript | Out-Null} catch {}
 if($lock){$lock.Dispose()}
}
exit $rc
