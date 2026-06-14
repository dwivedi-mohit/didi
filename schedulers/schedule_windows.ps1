# Register Windows Task Scheduler for daily ETL
# Run as Administrator

$TaskName = "SIOP-ETL-Daily"
$ScriptPath = "E:\DIDI PROJECT 3\schedulers\run_pipeline.bat"
$TaskUser = "SYSTEM"
$Trigger = New-ScheduledTaskTrigger -Daily -At "06:00AM"
$Action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c `"$ScriptPath`""
$Settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -DontStopOnIdleEnd

Register-ScheduledTask -TaskName $TaskName -Trigger $Trigger -Action $Action -User $TaskUser -Settings $Settings -RunLevel Highest -Force

Write-Host "Scheduled task '$TaskName' created for daily 06:00 run"
