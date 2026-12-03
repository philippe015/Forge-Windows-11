$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
foreach($file in @('Backend.ps1','Manager.ps1','ForgeSettings.ps1','build-windows.ps1','PortableSupport.ps1','Launch-Portable.ps1','build-portable.ps1','build-branding.ps1','DownloadSupport.ps1','Diagnostic.ps1')){
 $tokens=$null;$errors=$null
 [void][System.Management.Automation.Language.Parser]::ParseFile((Join-Path $PSScriptRoot $file),[ref]$tokens,[ref]$errors)
 if($errors.Count){
  $details=($errors | ForEach-Object {"$($file):$($_.Extent.StartLineNumber):$($_.Extent.StartColumnNumber) [$($_.ErrorId)] $($_.Message)"}) -join [Environment]::NewLine
  throw $details
 }
}
$paths=@("${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe","$env:ProgramFiles\Inno Setup 6\ISCC.exe")
$iscc=$paths | Where-Object {Test-Path $_} | Select-Object -First 1
if(-not $iscc){$cmd=Get-Command ISCC.exe -ErrorAction SilentlyContinue;if($cmd){$iscc=$cmd.Source}}
if(-not $iscc){throw 'Installez Inno Setup 6 (https://jrsoftware.org/isdl.php).'}
& (Join-Path $PSScriptRoot 'build-branding.ps1')
& $iscc (Join-Path $PSScriptRoot 'ForgeSetup.iss')
if($LASTEXITCODE -ne 0){throw 'Compilation Inno Setup échouée.'}
Get-FileHash -Algorithm SHA256 (Join-Path $PSScriptRoot 'dist\Forge-Windows-11-Setup.exe')
