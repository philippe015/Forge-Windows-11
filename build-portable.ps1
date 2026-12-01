$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$dist=Join-Path $PSScriptRoot 'dist'
New-Item -ItemType Directory -Path $dist -Force | Out-Null
$stage=Join-Path ([IO.Path]::GetTempPath()) ('forge-portable-'+[guid]::NewGuid().ToString('N'))
try{
 $payload=Join-Path $stage 'Forge-Nomade'
 $manager=Join-Path $payload 'manager'
 New-Item -ItemType Directory -Path $manager -Force | Out-Null
 $files=@('Manager.ps1','Backend.ps1','ForgeSettings.ps1','localization_fr.py','fr_FR_Forge_Windows.json','LICENSE-Language-Diffusion.txt','creation_core.py','forge_fr_assistant.py','photo_presets_core.py','forge_photo_presets.py','studio_core.py','forge_studio.py','PortableSupport.ps1','Launch-Portable.ps1','README.md')
 foreach($file in $files){Copy-Item -LiteralPath (Join-Path $PSScriptRoot $file) -Destination $manager}
 Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'Lancer-Forge-Nomade.cmd') -Destination $payload
 Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'LIRE-MOI-NOMADE.md') -Destination $payload
 $zip=Join-Path $dist 'Forge-Windows-11-Nomade.zip'
 Compress-Archive -LiteralPath $payload -DestinationPath $zip -Force
 # Smoke test the actual archive in a path containing spaces, then relocate it.
 $check=Join-Path $stage 'Premiere extraction'
 Expand-Archive -LiteralPath $zip -DestinationPath $check
 $first=Join-Path $check 'Forge-Nomade'
 $second=Join-Path $stage 'Autre emplacement nomade'
 foreach($file in $files){if(-not (Test-Path -LiteralPath (Join-Path (Join-Path $first 'manager') $file))){throw "ZIP missing $file"}}
 . (Join-Path $first 'manager\PortableSupport.ps1')
 Set-ForgePortableEnvironment $first
 if($env:HF_HOME -ne (Join-Path $first 'cache\huggingface')){throw 'Cache not portable'}
 $savedTemp=$env:TEMP
 # Move after leaving the staging directory; no runtime launched.
 Move-Item -LiteralPath $first -Destination $second
 . (Join-Path $second 'manager\PortableSupport.ps1')
 Set-ForgePortableEnvironment $second
 if($env:HF_HOME -ne (Join-Path $second 'cache\huggingface') -or $env:TEMP -ne (Join-Path $second 'cache\temp')){throw 'Relocation failed'}
 $proc=Start-Process powershell.exe -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File',('"'+(Join-Path $second 'manager\Manager.ps1')+'"'),'-SelfTest' -Wait -PassThru
 if($proc.ExitCode -ne 0){throw 'Portable manager self-test failed'}
 Write-Host 'Portable ZIP smoke test passed'
}finally{Remove-Item -LiteralPath $stage -Recurse -Force -ErrorAction SilentlyContinue}
