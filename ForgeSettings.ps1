param(
 [Parameter(Mandatory=$true)][string]$Webui,
 [ValidateSet('fr','en','photo','photo-default','sdxl-base')][string]$Action='fr',
 [int]$VramMiB=8192,
 [switch]$SelfTest
)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Web.Extensions
$serializer=New-Object System.Web.Script.Serialization.JavaScriptSerializer
$serializer.MaxJsonLength=67108864
$serializer.RecursionLimit=200
$utf8=New-Object System.Text.UTF8Encoding($false)
function Read-Map([string]$File) {
 if(-not (Test-Path -LiteralPath $File)){return $serializer.DeserializeObject('{}')}
 $raw=[IO.File]::ReadAllText($File)
 if([string]::IsNullOrWhiteSpace($raw)){return $serializer.DeserializeObject('{}')}
 $map=$serializer.DeserializeObject($raw)
 if($map -isnot [System.Collections.IDictionary]){throw "JSON invalide : $File"}
 return ,$map
}
function Write-Map([string]$File,$Map,[string]$BackupSuffix){
 $parent=Split-Path -Parent $File
 New-Item -ItemType Directory -Path $parent -Force | Out-Null
 $tmp=Join-Path $parent ('.forge-fr-'+[guid]::NewGuid().ToString('N')+'.tmp')
 try {
  [IO.File]::WriteAllText($tmp,$serializer.Serialize($Map),$utf8)
  if(Test-Path -LiteralPath $File){
   $backup=$File+$BackupSuffix
   if(-not (Test-Path -LiteralPath $backup)){Copy-Item -LiteralPath $File -Destination $backup}
   # Windows PowerShell 5.1 marshals a null string as an empty path.
   # Pass a real backup path to File.Replace; retain the permanent backup above.
   $rollback=Join-Path $parent ('.forge-rollback-'+[guid]::NewGuid().ToString('N')+'.bak')
   [IO.File]::Replace($tmp,$File,$rollback)
   Remove-Item -LiteralPath $rollback -Force -ErrorAction SilentlyContinue
  }else{[IO.File]::Move($tmp,$File)}
 }finally{if(Test-Path -LiteralPath $tmp){Remove-Item -LiteralPath $tmp -Force}}
}
function Apply-Settings([string]$Root,[string]$Mode,[int]$Memory){
 if(-not (Test-Path -LiteralPath (Join-Path $Root 'launch.py'))){throw 'Forge incomplet : launch.py absent.'}
 if($Mode -eq 'sdxl-base'){
  $checkpoint='sd_xl_base_1.0.safetensors'
  $file=Join-Path $Root ('models\Stable-diffusion\'+$checkpoint)
  if(-not (Test-Path -LiteralPath $file -PathType Leaf)){throw 'Checkpoint officiel SDXL absent. Téléchargez-le avant activation.'}
  $config=Join-Path $Root 'config.json'
  $map=Read-Map $config
  if($map.ContainsKey('sd_model_checkpoint') -and $map['sd_model_checkpoint'] -eq $checkpoint){Write-Host 'SDXL Base déjà sélectionné.';return}
  $map['sd_model_checkpoint']=$checkpoint
  Write-Map $config $map '.before-forge-sdxl'
  Write-Host 'SDXL Base 1.0 sélectionné pour le prochain démarrage. Les autres paramètres sont conservés.'
  return
 }
 if($Mode -in @('fr','en')){
  $config=Join-Path $Root 'config.json'
  $map=Read-Map $config
  if($Mode -eq 'fr'){
   $dict=Read-Map (Join-Path $PSScriptRoot 'fr_FR_Forge_Windows.json')
   if($dict.Count -lt 1000){throw 'Dictionnaire FR incomplet.'}
   Write-Map (Join-Path $Root 'localizations\fr_FR_Forge_Windows.json') $dict '.before-forge-fr'
   $map['localization']='fr_FR_Forge_Windows'
  }else{$map['localization']='None'}
  Write-Map $config $map '.before-forge-fr'
  Write-Host 'Langue enregistrée. Relancez Forge pour appliquer.'
  return
 }
 $ui=Join-Path $Root 'ui-config.json'
 if($Mode -eq 'photo-default' -and (Test-Path -LiteralPath $ui)){Write-Host 'Réglages personnels conservés.';return}
 $map=Read-Map $ui
 $size=if($Memory -lt 7000){512}elseif($Memory -lt 11000){768}else{1024}
 $steps=if($Memory -lt 7000){22}else{28}
 $values=@{
  'txt2img/Width/value'=$size
  'txt2img/Height/value'=$size
  'txt2img/CFG Scale/value'=6
  'txt2img/Batch count/value'=1
  'txt2img/Batch size/value'=1
  'txt2img/Hires. fix/value'=$false
  'customscript/sampler.py/txt2img/Sampling method/value'='DPM++ 2M'
  'customscript/sampler.py/txt2img/Schedule type/value'='Karras'
  'customscript/sampler.py/txt2img/Sampling steps/value'=$steps
  'txt2img/Prompt/value'='photorealistic photograph, natural lighting, realistic textures, fine detail, accurate colors'
  'txt2img/Negative prompt/value'='cartoon, illustration, CGI, plastic skin, blurry, distorted anatomy, oversaturated, watermark'
 }
 foreach($key in $values.Keys){$map[$key]=$values[$key]}
 Write-Map $ui $map '.before-forge-photo'
 Write-Host "Profil photoréaliste : $size x $size, $steps étapes, CFG 6, DPM++ 2M Karras."
}
if($SelfTest){
 $test=Join-Path ([IO.Path]::GetTempPath()) ('forge-settings-'+[guid]::NewGuid().ToString('N'))
 New-Item -ItemType Directory -Path $test | Out-Null
 try {
  New-Item -ItemType File -Path (Join-Path $test 'launch.py') | Out-Null
  Apply-Settings $test 'fr' 8192
  $config=Join-Path $test 'config.json'
  $m=Read-Map $config
  if($m['localization'] -ne 'fr_FR_Forge_Windows'){throw 'FR test failed'}
  $m['personal']=@('keep',42)
  Write-Map $config $m '.test'
  Apply-Settings $test 'fr' 8192
  Apply-Settings $test 'en' 8192
  $m=Read-Map $config
  if($m['localization'] -ne 'None' -or $m['personal'][1] -ne 42){throw 'Preservation test failed'}
  if(-not (Test-Path -LiteralPath ($config+'.before-forge-fr'))){throw 'Language backup missing'}
  if(@(Get-ChildItem -LiteralPath $test -Recurse -Force -Filter '.forge-rollback-*.bak').Count){throw 'Temporary backup not cleaned'}
  Apply-Settings $test 'photo-default' 8192
  $ui=Join-Path $test 'ui-config.json'
  $m=Read-Map $ui
  if($m['txt2img/Width/value'] -ne 768 -or $m['txt2img/CFG Scale/value'] -ne 6){throw 'Photo profile test failed'}
  $m['txt2img/Width/value']=640
  Write-Map $ui $m '.test'
  Apply-Settings $test 'photo-default' 16384
  $m=Read-Map $ui
  if($m['txt2img/Width/value'] -ne 640){throw 'Existing settings overwritten'}
  Apply-Settings $test 'photo' 16384
  $m=Read-Map $ui
  if($m['txt2img/Width/value'] -ne 1024){throw 'Explicit profile failed'}
  if(-not (Test-Path -LiteralPath ($ui+'.before-forge-photo'))){throw 'Backup missing'}
  $missing=$false
  try{Apply-Settings $test 'sdxl-base' 8192}catch{$missing=$true}
  if(-not $missing){throw 'Missing SDXL checkpoint accepted'}
  $models=Join-Path $test 'models\Stable-diffusion'
  New-Item -ItemType Directory -Path $models -Force | Out-Null
  New-Item -ItemType File -Path (Join-Path $models 'sd_xl_base_1.0.safetensors') | Out-Null
  $m=Read-Map $config
  $m['sd_model_checkpoint']='existing-model.safetensors'
  Write-Map $config $m '.test'
  Apply-Settings $test 'sdxl-base' 8192
  $m=Read-Map $config
  if($m['sd_model_checkpoint'] -ne 'sd_xl_base_1.0.safetensors' -or $m['personal'][1] -ne 42 -or $m['localization'] -ne 'None'){throw 'SDXL selection preservation failed'}
  if(-not (Test-Path -LiteralPath ($config+'.before-forge-sdxl'))){throw 'SDXL selection backup missing'}
  $previous=Read-Map ($config+'.before-forge-sdxl')
  if($previous['sd_model_checkpoint'] -ne 'existing-model.safetensors'){throw 'Previous model backup incorrect'}
  [IO.File]::WriteAllText($config,'{bad json',$utf8)
  $failed=$false
  try{Apply-Settings $test 'fr' 8192}catch{$failed=$true}
  if(-not $failed -or [IO.File]::ReadAllText($config) -ne '{bad json'){throw 'Invalid config preservation failed'}
  Write-Host 'Settings tests passed.'
 }finally{Remove-Item -LiteralPath $test -Recurse -Force}
}else{Apply-Settings $Webui $Action $VramMiB}
