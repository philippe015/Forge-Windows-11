# Downloads are only promoted after verification by the caller.
function Get-RemainingBytes([long]$Budget,[long]$Partial) {
 return [long][Math]::Max(0,($Budget-[Math]::Max(0,$Partial)))
}
function Get-PartialLength([string]$Path) {
 if(Test-Path -LiteralPath $Path -PathType Leaf){return [long](Get-Item -LiteralPath $Path).Length}
 return [long]0
}
function Invoke-ForgeDownload([string]$Url,[string]$Path,[switch]$Resume){
 $part="$Path.part"
 if(Test-Path -LiteralPath $Path -PathType Leaf){return}
 $argsList=@('--fail','--location','--retry','3','--connect-timeout','30','--output',$part)
 if($Resume -and (Get-PartialLength $part) -gt 0){
  Write-Host "Reprise du téléchargement : $part"
  $argsList+=@('--continue-at','-')
 }elseif(Test-Path -LiteralPath $part){Remove-Item -LiteralPath $part -Force}
 & curl.exe @argsList $Url
 $code=$LASTEXITCODE
 if($code -eq 33 -and $Resume){
  # Server refused a range: keep the previous bytes, then start a clean attempt.
  $old="$part.range-refused-$([guid]::NewGuid().ToString('N'))"
  Move-Item -LiteralPath $part -Destination $old
  Write-Warning "Reprise refusée par le serveur. Ancien fichier conservé : $old. Relancez après contrôle de la place disque."
  throw 'Le serveur refuse la reprise. Relancez le téléchargement.'
 }
 if($code -ne 0){throw "Téléchargement interrompu (curl $code). Relancez la même opération pour reprendre un modèle. Fichier partiel : $part"}
 if((Get-PartialLength $part) -le 0){throw 'Téléchargement vide.'}
 Move-Item -LiteralPath $part -Destination $Path
}
function Assert-ForgeHash([string]$Path,[string]$Expected){
 if($Expected -notmatch '^[a-fA-F0-9]{64}$'){throw 'Empreinte SHA-256 de référence invalide.'}
 if((Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash -ne $Expected){
  $bad="$Path.sha256-invalid-$([guid]::NewGuid().ToString('N'))"
  Move-Item -LiteralPath $Path -Destination $bad
  throw "SHA-256 incorrect. Fichier non installé, conservé dans $bad. Relancez le téléchargement après contrôle."
 }
}
