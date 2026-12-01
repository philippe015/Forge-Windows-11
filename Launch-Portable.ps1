param([switch]$Offline)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
. (Join-Path $PSScriptRoot 'PortableSupport.ps1')
$lock=$null
$rc=1
try{
 Test-ForgePortableStorage $root
 Set-ForgePortableEnvironment $root
 $lock=[IO.File]::Open((Join-Path $root 'maintenance.lock'),'OpenOrCreate','ReadWrite','None')
 $engine=Join-Path $root 'Forge'
 $webui=Join-Path $engine 'webui'
 $python=Get-ForgePortablePython $root
 if(-not (Test-Path -LiteralPath (Join-Path $webui 'launch.py'))){throw 'Moteur Forge absent ou incomplet.'}
 if(-not [Environment]::Is64BitOperatingSystem -or [Environment]::OSVersion.Version.Build -lt 22000){throw 'Windows 11 64 bits requis.'}
 $git=@((Join-Path $engine 'system\git\cmd\git.exe'),(Join-Path $engine 'system\git\bin\git.exe')) | Where-Object {Test-Path -LiteralPath $_ -PathType Leaf} | Select-Object -First 1
 if($git){$env:GIT=$git;$env:GIT_PYTHON_GIT_EXECUTABLE=$git;$env:PATH=(Split-Path -Parent $git)+';'+$env:PATH}
 $env:PATH=(Split-Path -Parent $python)+';'+$env:PATH
 $env:COMMANDLINE_ARGS=''
 $env:SD_WEBUI_RESTART='tmp/restart'
 $env:ERROR_REPORTING='FALSE'
 $argsList=@('--no-download-sd-model')
 if($Offline){
  $env:HF_HUB_OFFLINE='1';$env:TRANSFORMERS_OFFLINE='1';$env:PIP_NO_INDEX='1'
  $argsList+=@('--skip-prepare-environment','--skip-install')
  Write-Host 'Mode hors ligne demandé : les dépendances et modèles doivent déjà être présents.'
 }else{
  $env:HF_HUB_OFFLINE=$null;$env:TRANSFORMERS_OFFLINE=$null;$env:PIP_NO_INDEX=$null
 }
 & $python -c "import torch; assert torch.cuda.is_available(), 'CUDA indisponible'; print(torch.cuda.get_device_name(0))"
 if($LASTEXITCODE -ne 0){throw 'Python / PyTorch ou CUDA indisponible. Vérifiez le pilote NVIDIA et terminez la préparation en ligne. Aucun environnement virtuel externe ne sera utilisé.'}
 Push-Location -LiteralPath $webui
 try{
  do{
   $restart=Join-Path $webui 'tmp\restart'
   if(Test-Path -LiteralPath $restart){Remove-Item -LiteralPath $restart -Force}
   & $python launch.py @argsList
   $rc=$LASTEXITCODE
  }while($rc -eq 0 -and (Test-Path -LiteralPath $restart))
 }finally{Pop-Location}
 if($rc -ne 0){throw "Forge a quitté avec le code $rc."}
}catch{
 Write-Host ("ERREUR : "+$_.Exception.Message) -ForegroundColor Red
 $rc=1
}finally{if($lock){$lock.Dispose()}}
if($rc -ne 0){[void](Read-Host 'Appuyez sur Entrée pour fermer')}
exit $rc
