param([string]$Destination,[switch]$SelfTest)
$ErrorActionPreference='Stop'
function Convert-GpuLine([string]$Line){
 $p=$Line.Split(',') | ForEach-Object {$_.Trim()}
 if($p.Count -ne 7){return $null}
 $nums=@()
 for($i=2;$i -lt 7;$i++){
  $n=0
  if([int]::TryParse($p[$i],[ref]$n)){$nums+=,$n}else{$nums+=,$null}
 }
 [pscustomobject]@{Name=$p[0];Driver=$p[1];Used=$nums[0];Total=$nums[1];Load=$nums[2];Temp=$nums[3];Free=$nums[4]}
}
if($SelfTest){
 $a=Convert-GpuLine 'NVIDIA RTX Test, 555.12, 4096, 8192, 75, 62, 4096'
 if($a.Total -ne 8192 -or $a.Free -ne 4096 -or $a.Temp -ne 62){throw 'GPU parsing failed'}
 $b=Convert-GpuLine 'GPU, 555.12, [N/A], 8192, [N/A], [N/A], [N/A]'
 if($null -ne $b.Load -or $b.Total -ne 8192){throw 'Unknown telemetry failed'}
 if($null -ne (Convert-GpuLine 'bad')){throw 'Invalid telemetry accepted'}
 exit 0
}
Add-Type -AssemblyName System.Windows.Forms,System.Drawing
[Windows.Forms.Application]::EnableVisualStyles()
$form=New-Object Windows.Forms.Form
$form.Text='FORGE // Performance & Stability — by Philou Cyberpunk'
$form.ClientSize=New-Object Drawing.Size(720,460)
$form.StartPosition='CenterScreen'
$form.BackColor=[Drawing.ColorTranslator]::FromHtml('#090E19')
$form.ForeColor=[Drawing.ColorTranslator]::FromHtml('#E5EDF8')
$form.Font=New-Object Drawing.Font('Segoe UI',11)
$title=New-Object Windows.Forms.Label
$title.Text='DIAGNOSTIC / TÉLÉMÉTRIE LOCALE'
$title.ForeColor=[Drawing.ColorTranslator]::FromHtml('#40E4FF')
$title.SetBounds(18,12,680,35)
$form.Controls.Add($title)
$view=New-Object Windows.Forms.TextBox
$view.Multiline=$true;$view.ReadOnly=$true;$view.ScrollBars='Vertical'
$view.BackColor=[Drawing.ColorTranslator]::FromHtml('#101827')
$view.ForeColor=$form.ForeColor
$view.SetBounds(18,54,684,290)
$form.Controls.Add($view)
$copy=New-Object Windows.Forms.Button
$copy.Text='Copier le diagnostic'
$copy.SetBounds(18,356,260,40)
$copy.Add_Click({if($view.Text){[Windows.Forms.Clipboard]::SetText($view.Text)}})
$form.Controls.Add($copy)
$note=New-Object Windows.Forms.Label
$note.Text='Mesures NVIDIA globales, tous programmes confondus. Aucun réglage GPU modifié.'
$note.SetBounds(18,408,684,45)
$form.Controls.Add($note)
$script:gpuProcess=$null
$script:lastStart=[DateTime]::MinValue
$script:gpuText='Recherche NVIDIA...'
$script:ramText='RAM : mesure indisponible'
$script:diskText='Disque : mesure indisponible'
$script:nextSystem=[DateTime]::MinValue
$smi=Get-Command nvidia-smi.exe -ErrorAction SilentlyContinue
if(-not $smi){$script:gpuText='nvidia-smi absent : vérifier le pilote NVIDIA.'}
function Start-GpuQuery{
 if(-not $smi){return}
 $psi=New-Object Diagnostics.ProcessStartInfo
 $psi.FileName=$smi.Source
 $psi.Arguments='--query-gpu=name,driver_version,memory.used,memory.total,utilization.gpu,temperature.gpu,memory.free --format=csv,noheader,nounits'
 $psi.UseShellExecute=$false;$psi.CreateNoWindow=$true;$psi.RedirectStandardOutput=$true
 $script:gpuProcess=[Diagnostics.Process]::Start($psi)
 $script:lastStart=[DateTime]::UtcNow
}
function Update-Telemetry{
 try{
  if($script:gpuProcess){
   if($script:gpuProcess.HasExited){
    $raw=$script:gpuProcess.StandardOutput.ReadToEnd()
    $code=$script:gpuProcess.ExitCode
    $script:gpuProcess.Dispose();$script:gpuProcess=$null
    if($code -eq 0){
     $lines=@()
     foreach($line in ($raw -split '\r?\n')){
      $gpu=Convert-GpuLine $line
      if($null -ne $gpu){
       $lines+=("$($gpu.Name) | pilote $($gpu.Driver)")
       if($null -ne $gpu.Used -and $null -ne $gpu.Total){$lines+=("VRAM : $($gpu.Used) / $($gpu.Total) Mio | libre : $($gpu.Free) Mio")}else{$lines+='VRAM : indisponible'}
       $lines+=("Charge GPU : "+$(if($null -eq $gpu.Load){'N/D'}else{"$($gpu.Load) %"})+" | Température : "+$(if($null -eq $gpu.Temp){'N/D'}else{"$($gpu.Temp) °C"}))
       if($null -ne $gpu.Free -and $gpu.Free -lt 1024){$lines+='Attention : moins de 1 Gio libre. Fermer les applications GPU inutiles.'}
       $lines+=''
      }
     }
     $script:gpuText=if($lines.Count){$lines -join [Environment]::NewLine}else{'Télémétrie NVIDIA indisponible'}
    }else{$script:gpuText="nvidia-smi a échoué ($code)."}
   }elseif(([DateTime]::UtcNow-$script:lastStart).TotalSeconds -gt 5){
    $script:gpuProcess.Kill();$script:gpuProcess.Dispose();$script:gpuProcess=$null
    $script:gpuText='Télémétrie NVIDIA : délai dépassé.'
   }
  }
  if(-not $script:gpuProcess -and ([DateTime]::UtcNow-$script:lastStart).TotalSeconds -ge 3){Start-GpuQuery}
  if([DateTime]::UtcNow -ge $script:nextSystem){
   $script:nextSystem=[DateTime]::UtcNow.AddSeconds(10)
   try{
    $os=Get-CimInstance Win32_OperatingSystem -OperationTimeoutSec 2
    $script:ramText=('RAM libre : {0:N1} / {1:N1} Gio' -f ($os.FreePhysicalMemory/1MB),($os.TotalVisibleMemorySize/1MB))
   }catch{$script:ramText='RAM : mesure indisponible'}
   try{
    $drive=New-Object IO.DriveInfo([IO.Path]::GetPathRoot([IO.Path]::GetFullPath($Destination)))
    $script:diskText=('Stockage libre : {0:N1} Gio ({1})' -f ($drive.AvailableFreeSpace/1GB),$drive.Name)
   }catch{$script:diskText='Disque : mesure indisponible'}
  }
  $view.Text=$script:gpuText+[Environment]::NewLine+$script:ramText+[Environment]::NewLine+$script:diskText+[Environment]::NewLine+'Mesures : '+(Get-Date -Format 'HH:mm:ss')
 }catch{$view.Text='Diagnostic indisponible : '+$_.Exception.Message}
}
$timer=New-Object Windows.Forms.Timer
$timer.Interval=1000
$timer.Add_Tick({Update-Telemetry})
$form.Add_FormClosed({$timer.Stop();if($script:gpuProcess){try{if(-not $script:gpuProcess.HasExited){$script:gpuProcess.Kill()}}catch{};$script:gpuProcess.Dispose();$script:gpuProcess=$null}})
$timer.Start()
try{[void]$form.ShowDialog()}finally{$timer.Dispose();$form.Dispose()}
