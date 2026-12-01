# Local environment for the portable edition. No registry or global PATH changes.
function Set-ForgePortableEnvironment([string]$Root) {
 $Root=[IO.Path]::GetFullPath($Root)
 $cache=Join-Path $Root 'cache'
 $paths=@{
  HF_HOME='huggingface'; HF_HUB_CACHE='huggingface\hub'; HUGGINGFACE_HUB_CACHE='huggingface\hub';
  TRANSFORMERS_CACHE='huggingface\transformers'; TORCH_HOME='torch'; TORCH_EXTENSIONS_DIR='torch-extensions';
  PIP_CACHE_DIR='pip'; GRADIO_TEMP_DIR='gradio'; XDG_CACHE_HOME='xdg'; CUDA_CACHE_PATH='cuda';
  TEMP='temp'; TMP='temp'; PYTHONPYCACHEPREFIX='pycache'
 }
 foreach($key in $paths.Keys){
  $dir=Join-Path $cache $paths[$key]
  New-Item -ItemType Directory -Path $dir -Force | Out-Null
  [Environment]::SetEnvironmentVariable($key,$dir,'Process')
 }
 $env:GRADIO_ANALYTICS_ENABLED='False'
 $env:HF_HUB_DISABLE_TELEMETRY='1'
 $env:PIP_DISABLE_PIP_VERSION_CHECK='1'
 $env:PYTHONNOUSERSITE='1'
 $env:PYTHONHOME=$null
 $env:PYTHONPATH=$null
 $env:VIRTUAL_ENV=$null
 $env:VENV_DIR='-'
 $env:SKIP_VENV='1'
}
function Get-ForgePortablePython([string]$Root) {
 $python=Join-Path $Root 'Forge\system\python\python.exe'
 if(-not (Test-Path -LiteralPath $python -PathType Leaf)){throw 'Python embarqué absent. Installez le moteur officiel avec le gestionnaire nomade.'}
 return $python
}
function Test-ForgePortableStorage([string]$Root) {
 $drive=[IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Root))
 if($drive -match '^[A-Za-z]:\\$'){
  $info=New-Object IO.DriveInfo($drive)
  if($info.DriveFormat -in @('FAT','FAT32')){throw 'FAT32 ne permet pas les fichiers de plus de 4 Go. Utilisez un support NTFS (conseillé) ou exFAT. Sauvegardez vos données avant tout formatage.'}
 }
}
