param([string]$Destination="$env:LOCALAPPDATA\Forge-Windows-11",[switch]$SelfTest,[switch]$Portable)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Windows.Forms,System.Drawing
[Windows.Forms.Application]::EnableVisualStyles()
function TestForgeReady([string]$Parent) {
 $engine=Join-Path $Parent 'Forge'
 return ((Test-Path -LiteralPath (Join-Path $engine 'run.bat') -PathType Leaf) -and (Test-Path -LiteralPath (Join-Path $engine 'update.bat') -PathType Leaf) -and (Test-Path -LiteralPath (Join-Path $engine 'webui\launch.py') -PathType Leaf))
}
function ForgeMissingMessage([string]$Parent) {
 $engine=Join-Path $Parent 'Forge'
 if(Test-Path -LiteralPath $engine){return "Installation Forge incomplète dans : $engine. Vérifiez le dossier parent ou utilisez Réparer après avoir sauvegardé vos données."}
 return "Forge absent dans : $engine. Cliquez sur Installer Forge ou choisissez le dossier parent d'une installation existante avec Parcourir."
}
if($SelfTest){foreach($file in @('Backend.ps1','localization_fr.py','fr_FR_Forge_Windows.json','LICENSE-Language-Diffusion.txt','creation_core.py','forge_fr_assistant.py','ForgeSettings.ps1','photo_presets_core.py','forge_photo_presets.py','studio_core.py','forge_studio.py')){if(-not (Test-Path (Join-Path $PSScriptRoot $file))){throw "Fichier absent : $file"}};
 $test=Join-Path ([IO.Path]::GetTempPath()) ('forge-path-test-'+[guid]::NewGuid().ToString('N'))
 try {
  New-Item -ItemType Directory -Path (Join-Path $test 'Forge\webui') -Force | Out-Null
  if(TestForgeReady $test){throw 'Incomplete Forge incorrectly recognized'}
  foreach($name in @('run.bat','update.bat','webui\launch.py')){New-Item -ItemType File -Path (Join-Path (Join-Path $test 'Forge') $name) | Out-Null}
  if(-not (TestForgeReady $test)){throw 'Complete Forge not recognized'}
 }finally{Remove-Item -LiteralPath $test -Recurse -Force}
 exit 0
}
if($Portable){
 $Destination=Split-Path -Parent $PSScriptRoot
 . (Join-Path $PSScriptRoot 'PortableSupport.ps1')
 try {Test-ForgePortableStorage $Destination;Set-ForgePortableEnvironment $Destination}
 catch {[void][Windows.Forms.MessageBox]::Show($_.Exception.Message,'Forge nomade','OK','Error');exit 1}
}
$Destination=[IO.Path]::GetFullPath($Destination)
$form=New-Object Windows.Forms.Form
$form.Text='Forge Windows 11 • v0.14.0 FR Cyberpunk';$form.ClientSize=New-Object Drawing.Size(680,755);$form.StartPosition='CenterScreen';$form.FormBorderStyle='FixedDialog';$form.MaximizeBox=$false;$form.AutoScroll=$true
$form.Font=New-Object Drawing.Font('Segoe UI',10)
if($Portable){$form.Text='Forge Windows 11 • v0.9.0 FR NOMADE'}else{$env:FORGE_PHILOU_CLASSIC='1'}
function Label($t,$x,$y,$width,$height){$l=New-Object Windows.Forms.Label;$l.Text=$t;$l.SetBounds($x,$y,$width,$height);$form.Controls.Add($l);return $l}
function Button($t,$x,$y,$width,$cb){$b=New-Object Windows.Forms.Button;$b.Text=$t;$b.SetBounds($x,$y,$width,34);$b.Add_Click($cb);$form.Controls.Add($b);return $b}
$title=Label 'FORGE  /  IA LOCALE' 18 12 640 35;$title.Font=New-Object Drawing.Font('Segoe UI',19,[Drawing.FontStyle]::Bold)
if($Portable){$title.Text='FORGE / NOMADE USB'}
$gpuLabel=Label 'GPU : détection...' 20 53 640 54
$dataHeading=Label 'Dossier de données (sélectionnez le dossier parent de Forge)' 20 109 630 25
$path=New-Object Windows.Forms.TextBox;$path.SetBounds(20,136,490,28);$path.Text=$Destination;$form.Controls.Add($path)
$browse=Button 'Parcourir...' 522 132 138 {$d=New-Object Windows.Forms.FolderBrowserDialog;try{if($d.ShowDialog() -eq 'OK'){$path.Text=$d.SelectedPath}}finally{$d.Dispose()}}
if($Portable){$path.ReadOnly=$true;$browse.Visible=$false}
$status=Label '' 20 170 640 30
$installHeading=Label 'Installation et maintenance' 20 207 640 24
$install=Button 'Installer Forge' 20 234 200 {StartTask 'Install'}
$update=Button 'Mettre à jour' 240 234 200 {StartTask 'Update'}
$repair=Button 'Réparer' 460 234 200 {if([Windows.Forms.MessageBox]::Show('La réparation relance la mise à jour ou sauvegarde le dossier incomplet avant réinstallation. Fermez Forge. Continuer ?','Réparer','YesNo','Warning') -eq 'Yes'){StartTask 'Repair'}}
$modelHeading=Label 'Modèles IA (licence à accepter avant téléchargement)' 20 279 640 24
$sdxl=Button 'SDXL 1.0 • 6,94 Go' 20 306 310 {AcceptModel 'SDXL' 'https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0'}
$sd15=Button 'SD 1.5 • 4,27 Go' 350 306 310 {AcceptModel 'SD15' 'https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5'}
$auto=New-Object Windows.Forms.CheckBox;$auto.Text='Mettre à jour Forge avant ce lancement (facultatif)';$auto.SetBounds(20,350,640,28);$form.Controls.Add($auto)
if($Portable){$auto.Text='Démarrage hors ligne (après préparation complète)'}
$launch=Button 'Lancer Forge' 20 390 200 {if(-not $Portable -and $auto.Checked){StartTask 'Update' $true}else{StartTask 'Launch' $true}}
$images=Button 'Ouvrir mes images' 240 390 200 {OpenData 'Forge\webui\outputs'}
$logs=Button 'Journal' 460 390 200 {OpenData 'maintenance.log'}
$fr=Button 'Activer le français' 20 442 310 {StartTask 'French'}
$en=Button 'Revenir à l''anglais' 350 442 310 {StartTask 'English'}
$assistant=Button 'Installer / actualiser Assistant FR' 20 490 310 {StartTask 'Assistant'}
$refiner=Button 'SDXL Refiner • 6,08 Go' 350 490 310 {AcceptModel 'Refiner' 'https://huggingface.co/stabilityai/stable-diffusion-xl-refiner-1.0'}
$versions=Button 'Vérifier les versions GitHub' 20 538 640 {Start-Process 'https://github.com/philippe015/Forge-Windows-11/releases'}
$photo=Button 'Appliquer le profil photoréaliste au démarrage' 20 587 640 {if([Windows.Forms.MessageBox]::Show('Fermez Forge. Appliquer les réglages photo aux valeurs par défaut ? Une sauvegarde sera créée.','Profil photo','YesNo','Question') -eq 'Yes'){StartTask 'Photo'}}
$presets=Button 'Installer / actualiser les presets et Studio FR' 20 635 640 {StartTask 'Presets'}
$models=Button 'Modèles photoréalistes (RealVisXL / Juggernaut / Realistic Vision)' 20 682 640 {PhotoModels}
$footer=Label 'Installation communautaire • Forge officiel par lllyasviel • local uniquement par défaut' 20 734 640 32
$themeOn=$null;$themeOff=$null
if(-not $Portable){
 $form.ClientSize=New-Object Drawing.Size(900,730)
 $form.Text='FORGE // Cyberpunk Edition — by Philou Cyberpunk • v0.14.0'
 $form.BackColor=[Drawing.ColorTranslator]::FromHtml('#090E19')
 $form.ForeColor=[Drawing.ColorTranslator]::FromHtml('#E5EDF8')
 $form.Font=New-Object Drawing.Font('Segoe UI',10)
 $title.Text='FORGE // INTELLIGENCE+'
 $title.SetBounds(24,16,630,42)
 $title.Font=New-Object Drawing.Font('Segoe UI',24,[Drawing.FontStyle]::Bold)
 $brand=Label 'by Philou Cyberpunk' 654 24 222 32
 $brand.TextAlign='MiddleRight'
 $brand.ForeColor=[Drawing.ColorTranslator]::FromHtml('#F38BD7')
 $gpuLabel.SetBounds(26,64,850,44)
 $dataHeading.SetBounds(26,113,850,24)
 $path.SetBounds(26,143,680,30)
 $browse.SetBounds(720,140,154,36)
 $status.SetBounds(26,184,850,30)
 $installHeading.Text='01 / MOTEUR & MAINTENANCE'
 $installHeading.SetBounds(26,224,410,28)
 $install.SetBounds(26,260,410,40)
 $update.SetBounds(26,310,200,38)
 $repair.SetBounds(236,310,200,38)
 $modelHeading.Text='02 / MODÈLES IA — licences'
 $modelHeading.SetBounds(464,224,410,28)
 $sdxl.Text='SDXL 1.0 OFFICIEL — installer et activer'
 $sdxl.SetBounds(464,260,410,40)
 $models.Text='Autres modèles photo'
 $models.SetBounds(464,310,200,38)
 $sd15.SetBounds(674,310,200,38)
 $refiner.SetBounds(464,358,410,38)
 $auto.SetBounds(26,358,410,42)
 $creationHeading=Label '03 / CRÉATION & STUDIO' 26 414 410 27
 $settingsHeading=Label '04 / INTERFACE & OUTILS' 464 414 410 27
 $launch.SetBounds(26,448,410,42)
 $presets.SetBounds(26,500,410,38)
 $assistant.SetBounds(26,548,410,38)
 $photo.SetBounds(26,596,410,38)
 $fr.SetBounds(464,448,200,38)
 $en.SetBounds(674,448,200,38)
 $themeOn=Button 'Thème Cyberpunk Forge' 464 496 200 {StartTask 'ThemeOn'}
 $themeOff=Button 'Thème Forge standard' 674 496 200 {StartTask 'ThemeOff'}
 $images.SetBounds(464,544,200,38)
 $logs.SetBounds(674,544,200,38)
 $versions.SetBounds(464,592,410,38)
 $footer.Text='PHILOU CYBERPUNK / ÉDITION COMMUNAUTAIRE  •  moteur Forge officiel : lllyasviel'
 $diagnostic=Button 'Diagnostic GPU / RAM / VRAM' 26 646 410 {OpenDiagnostic}
 $manual=Button 'Notice et nouveautés GitHub' 464 646 410 {Start-Process 'https://github.com/philippe015/Forge-Windows-11#readme'}
 $footer.SetBounds(26,696,850,24)
 foreach($control in $form.Controls){
  if($control -is [Windows.Forms.Button]){
   $control.FlatStyle='Flat'
   $control.BackColor=[Drawing.ColorTranslator]::FromHtml('#162236')
   $control.ForeColor=$form.ForeColor
   $control.FlatAppearance.BorderColor=[Drawing.ColorTranslator]::FromHtml('#40546C')
   $control.FlatAppearance.MouseOverBackColor=[Drawing.ColorTranslator]::FromHtml('#263D55')
  }elseif($control -is [Windows.Forms.TextBox]){
   $control.BackColor=[Drawing.ColorTranslator]::FromHtml('#101827')
   $control.ForeColor=$form.ForeColor
  }elseif($control -is [Windows.Forms.Label] -and $control -ne $brand){$control.ForeColor=$form.ForeColor}
 }
 foreach($heading in @($title,$installHeading,$modelHeading,$creationHeading,$settingsHeading)){
  $heading.ForeColor=[Drawing.ColorTranslator]::FromHtml('#40E4FF')
 }
 foreach($primary in @($launch,$install,$sdxl)){
  $primary.BackColor=[Drawing.ColorTranslator]::FromHtml('#123E52')
  $primary.FlatAppearance.BorderColor=[Drawing.ColorTranslator]::FromHtml('#40E4FF')
  $primary.Font=New-Object Drawing.Font('Segoe UI',10,[Drawing.FontStyle]::Bold)
 }
 $footer.ForeColor=[Drawing.ColorTranslator]::FromHtml('#AEBED0')
 $iconPath=Join-Path $PSScriptRoot 'philou.ico'
 if(Test-Path -LiteralPath $iconPath){$form.Icon=New-Object Drawing.Icon($iconPath)}
}
$controls=@($path,$browse,$install,$update,$repair,$sdxl,$sd15,$auto,$launch,$images,$logs,$fr,$en,$assistant,$refiner,$versions,$photo,$presets,$models)
if(-not $Portable){$controls+=@($themeOn,$themeOff)}
$script:process=$null;$script:launchAfter=$false;$script:errorFile=$null
function ErrorBox($message){[void][Windows.Forms.MessageBox]::Show([string]$message,'Forge','OK','Error')}
function RootPath {if([string]::IsNullOrWhiteSpace($path.Text)){throw 'Choisissez un dossier.'};if(-not [IO.Path]::IsPathRooted($path.Text)){throw 'Choisissez un chemin absolu.'};[IO.Path]::GetFullPath($path.Text)}
function RefreshStatus {
 try {
  $r=RootPath
  if(TestForgeReady $r){$status.Text='Installation Forge détectée.'}
  elseif(Test-Path -LiteralPath (Join-Path $r 'Forge')){$status.Text='Forge incomplet : vérifier le dossier ou utiliser Réparer.'}
  else{$status.Text='Forge absent : installer le moteur ou choisir son dossier parent.'}
 }catch{$status.Text='Dossier invalide.'}
}
function RequireForge {
 $r=RootPath
 if(TestForgeReady $r){return $true}
 [void][Windows.Forms.MessageBox]::Show((ForgeMissingMessage $r),'Installation Forge requise','OK','Information')
 return $false
}
function StartTask($action,[bool]$after=$false){
 try {
  if($script:process){return}
  $r=RootPath;$backend=Join-Path $PSScriptRoot 'Backend.ps1'
  if($action -notin @('Install','Repair','French','English') -and -not (RequireForge)){return}
  $script:errorFile=Join-Path ([IO.Path]::GetTempPath()) ('forge-error-'+[guid]::NewGuid().ToString('N')+'.txt')
  $cmd="& '"+$backend.Replace("'","''")+"' -Action '"+$action+"' -Destination '"+$r.Replace("'","''")+"' -ErrorFile '"+$script:errorFile.Replace("'","''")+"'; exit `$LASTEXITCODE"
  $encoded=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($cmd))
  $script:process=Start-Process -FilePath "$PSHOME\powershell.exe" -ArgumentList @('-NoProfile','-ExecutionPolicy','Bypass','-EncodedCommand',$encoded) -PassThru
  $script:launchAfter=$after
  foreach($c in $controls){$c.Enabled=$false};$status.Text='Opération en cours. Consultez la console.';$timer.Start()
 }catch{ErrorBox $_}
}
function AcceptModel($action,$url){
 try {
  if(-not (RequireForge)){return}
  if([Windows.Forms.MessageBox]::Show("Ouvrir la fiche du modèle et sa licence ?`n$url",'Licence','YesNo','Question') -ne 'Yes'){return}
  Start-Process $url
  $question=if($action -eq 'SDXL'){'Acceptez-vous la licence CreativeML Open RAIL++-M ? Le modèle SDXL Base officiel sera installé (6,94 Go) ou vérifié si le fichier existe déjà, puis sélectionné au prochain lancement. Fermez Forge avant de continuer.'}else{'Après lecture, acceptez-vous les conditions de la licence de ce modèle ?'}
  if([Windows.Forms.MessageBox]::Show($question,'Licence','YesNo','Question') -eq 'Yes'){StartTask $action}
 }catch{ErrorBox $_}
}
function PhotoModels {
 if(-not (RequireForge)){return}
 $dlg=New-Object Windows.Forms.Form
 $dlg.Text='Modèles photoréalistes';$dlg.ClientSize=New-Object Drawing.Size(490,290);$dlg.StartPosition='CenterParent';$dlg.Font=$form.Font
 if(-not $Portable){$dlg.BackColor=$form.BackColor;$dlg.ForeColor=$form.ForeColor}
 $list=New-Object Windows.Forms.ComboBox;$list.DropDownStyle='DropDownList';$list.SetBounds(18,25,454,32)
 [void]$list.Items.AddRange(@('RealVisXL V5.0 FP16 - SDXL - 6,94 Go','Juggernaut XL v9 - SDXL - 7,11 Go','Realistic Vision V6 - SD 1.5 + VAE - 2,47 Go'))
 $list.SelectedIndex=0;$dlg.Controls.Add($list)
 $info=New-Object Windows.Forms.Label;$info.SetBounds(18,75,454,120);$info.Text='Sélectionnez un modèle. Les fichiers sont vérifiés par SHA256. Pour Realistic Vision, le VAE associé est inclus. Aucun modèle existant ne sera écrasé.';$dlg.Controls.Add($info)
 $ok=New-Object Windows.Forms.Button;$ok.Text='Lire la licence et installer';$ok.SetBounds(18,215,454,40);$ok.DialogResult=[Windows.Forms.DialogResult]::OK;$dlg.Controls.Add($ok);$dlg.AcceptButton=$ok
 if(-not $Portable){
  $list.BackColor=[Drawing.ColorTranslator]::FromHtml('#162236');$list.ForeColor=$form.ForeColor
  $ok.FlatStyle='Flat';$ok.BackColor=[Drawing.ColorTranslator]::FromHtml('#123E52');$ok.ForeColor=$form.ForeColor
  $ok.FlatAppearance.BorderColor=[Drawing.ColorTranslator]::FromHtml('#40E4FF')
 }
 try {
  if($dlg.ShowDialog($form) -eq [Windows.Forms.DialogResult]::OK){
   switch($list.SelectedIndex){
    0 {AcceptModel 'RealVisXL' 'https://huggingface.co/SG161222/RealVisXL_V5.0'}
    1 {AcceptModel 'JuggernautXL' 'https://huggingface.co/RunDiffusion/Juggernaut-XL-v9'}
    2 {AcceptModel 'RealisticVision' 'https://huggingface.co/SG161222/Realistic_Vision_V6.0_B1_noVAE'}
   }
  }
 }finally{$dlg.Dispose()}
}
function LaunchForge {try{
 if($Portable){
  $scriptPath=Join-Path $PSScriptRoot 'Launch-Portable.ps1'
  $arguments=@('-NoProfile','-ExecutionPolicy','Bypass','-File',('"'+$scriptPath+'"'))
  if($auto.Checked){$arguments+='-Offline'}
  Start-Process -FilePath "$PSHOME\powershell.exe" -ArgumentList $arguments -WorkingDirectory (RootPath)
  return
 }
$r=Join-Path (RootPath) 'Forge';if(-not (Test-Path -LiteralPath (Join-Path $r 'run.bat'))){throw 'Installez Forge d’’abord.'};Start-Process -FilePath "$env:SystemRoot\System32\cmd.exe" -ArgumentList '/d /c run.bat' -WorkingDirectory $r}catch{ErrorBox $_}}
function OpenDiagnostic {
 try{
  $scriptPath=Join-Path $PSScriptRoot 'Diagnostic.ps1'
  $r=RootPath
  $cmd="& '"+$scriptPath.Replace("'","''")+"' -Destination '"+$r.Replace("'","''")+"'"
  $encoded=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($cmd))
  Start-Process -FilePath "$PSHOME\powershell.exe" -ArgumentList @('-NoProfile','-STA','-ExecutionPolicy','Bypass','-EncodedCommand',$encoded)
 }catch{ErrorBox $_}
}
function OpenData($rel){try{$file=Join-Path (RootPath) $rel;if(-not (Test-Path -LiteralPath $file)){throw 'Ce fichier ou dossier n’’existe pas encore.'};if($rel -eq 'maintenance.log'){Start-Process notepad.exe -ArgumentList ('"'+$file+'"')}else{Invoke-Item -LiteralPath $file}}catch{ErrorBox $_}}
$timer=New-Object Windows.Forms.Timer;$timer.Interval=500
$timer.Add_Tick({if($script:process -and $script:process.HasExited){$timer.Stop();$rc=$script:process.ExitCode;$script:process.Dispose();$script:process=$null;foreach($c in $controls){$c.Enabled=$true};RefreshStatus;if($rc -eq 0){$status.Text='Opération terminée.';if($script:launchAfter){LaunchForge}}else{$detail=if($script:errorFile -and (Test-Path -LiteralPath $script:errorFile)){Get-Content -LiteralPath $script:errorFile -Raw -Encoding UTF8}else{"Échec (code $rc). Consultez le journal."};ErrorBox $detail};if($script:errorFile){Remove-Item -LiteralPath $script:errorFile -Force -ErrorAction SilentlyContinue;$script:errorFile=$null};$script:launchAfter=$false}})
$path.Add_TextChanged({RefreshStatus})
$form.Add_FormClosing({param($sender,$e) if($script:process -and -not $script:process.HasExited){$e.Cancel=$true;ErrorBox 'Attendez la fin de l’’opération avant de fermer.'}})
try {
 $smi=Get-Command nvidia-smi.exe -ErrorAction SilentlyContinue
 if($smi){$gpu=@(& $smi.Source --query-gpu=name,memory.total --format=csv,noheader,nounits);if($LASTEXITCODE -ne 0){throw 'nvidia-smi indisponible'};$gpuLabel.Text=($gpu -join ' | ')+' Mio. Réglages mémoire automatiques de Forge.'}
 else {$names=@(Get-CimInstance Win32_VideoController | Where-Object Name -Match 'NVIDIA' | Select-Object -ExpandProperty Name);$gpuLabel.Text=if($names){($names -join ' | ')+' • VRAM non mesurée'}else{'Aucun GPU NVIDIA détecté.'}}
}catch{$gpuLabel.Text='GPU : détection indisponible.'}
RefreshStatus
[void]$form.ShowDialog();$timer.Dispose();$form.Dispose()
