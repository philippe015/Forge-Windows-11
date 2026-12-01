# Deterministic original branding, generated at build time with Windows GDI+.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$dir=Join-Path $PSScriptRoot 'branding'
New-Item -ItemType Directory -Path $dir -Force | Out-Null
function Color([string]$hex){[Drawing.ColorTranslator]::FromHtml($hex)}
function DrawBrand([int]$w,[int]$h,[string]$file,[bool]$large){
 $bmp=New-Object Drawing.Bitmap($w,$h)
 $g=[Drawing.Graphics]::FromImage($bmp)
 $cyan=New-Object Drawing.SolidBrush((Color '#40E4FF'))
 $pink=New-Object Drawing.SolidBrush((Color '#F38BD7'))
 $white=New-Object Drawing.SolidBrush((Color '#E5EDF8'))
 $line=New-Object Drawing.Pen((Color '#233B52'),1)
 $accent=New-Object Drawing.Pen((Color '#40E4FF'),2)
 $big=New-Object Drawing.Font('Segoe UI',18,[Drawing.FontStyle]::Bold)
 $small=New-Object Drawing.Font('Segoe UI',9,[Drawing.FontStyle]::Regular)
 try{
  $g.SmoothingMode=[Drawing.Drawing2D.SmoothingMode]::AntiAlias
  $g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
  $g.Clear((Color '#090E19'))
  for($x=0;$x -lt $w;$x+=16){$g.DrawLine($line,$x,0,$x,$h)}
  for($y=0;$y -lt $h;$y+=16){$g.DrawLine($line,0,$y,$w,$y)}
  $g.DrawRectangle($accent,3,3,($w-7),($h-7))
  if($large){
   $g.FillRectangle($cyan,12,26,5,45)
   $g.DrawString('FORGE',$big,$white,[single]22,[single]25)
   $g.DrawString('CYBERPUNK',$small,$cyan,[single]23,[single]57)
   $g.DrawString('LOCAL AI / 01',$small,$white,[single]13,[single]105)
   $g.DrawLine($accent,12,130,($w-13),130)
   $g.DrawString('by Philou',$small,$pink,[single]13,[single]($h-62))
   $g.DrawString('Cyberpunk',$small,$pink,[single]13,[single]($h-43))
  }else{
   $g.FillRectangle($cyan,12,12,5,($h-24))
   $g.FillRectangle($cyan,17,12,($w-29),5)
   $g.FillRectangle($pink,17,25,([Math]::Max(5,$w-35)),5)
  }
  $bmp.Save((Join-Path $dir $file),[Drawing.Imaging.ImageFormat]::Bmp)
 }finally{
  foreach($obj in @($big,$small,$cyan,$pink,$white,$line,$accent,$g,$bmp)){$obj.Dispose()}
 }
}
DrawBrand 164 314 'wizard.bmp' $true
DrawBrand 55 55 'small.bmp' $false
# Reuse the small mark as a real Windows icon.
$img=New-Object Drawing.Bitmap((Join-Path $dir 'small.bmp'))
$iconHandle=$img.GetHicon()
$icon=[Drawing.Icon]::FromHandle($iconHandle)
$stream=[IO.File]::Create((Join-Path $dir 'philou.ico'))
try{$icon.Save($stream)}finally{$stream.Dispose();$icon.Dispose();$img.Dispose()}
