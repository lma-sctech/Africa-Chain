$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$launcher=Join-Path $PSHOME 'powershell.exe'
$me=[Security.Principal.WindowsIdentity]::GetCurrent().Name
$name='SC-Hub - Dev'
$options='-NoProfile -WindowStyle Hidden -ExecutionPolicy RemoteSigned -File "'+(Join-Path $PSScriptRoot 'start.ps1')+'"'
$action=New-ScheduledTaskAction -Execute $launcher -Argument $options -WorkingDirectory $root
$trigger=New-ScheduledTaskTrigger -AtLogOn -User $me
$principal=New-ScheduledTaskPrincipal -UserId $me -LogonType Interactive -RunLevel Limited
$settings=New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)
try {
 Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null
 Write-Output 'Scheduled task registered'
} catch {
 if ($_.Exception.Message -notmatch '0x80070005|denied|refus') {throw}
 $startup=[Environment]::GetFolderPath('Startup')
 $shortcut=(New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $startup 'SC-Hub Dev.lnk'))
 $shortcut.TargetPath=$launcher
 $shortcut.Arguments=$options
 $shortcut.WorkingDirectory=$root
 $shortcut.Save()
 Write-Output 'Task Scheduler refused registration. Per-user Startup shortcut installed.'
}
