# PowerShell script to set up automatic DIRECT calendar sync
# Run as Administrator

$projectPath = "C:\Users\Amatek\Documents\James Project"

# Direct calendar sync action (downloads from ICS URL + syncs to database)
$action1 = New-ScheduledTaskAction -Execute "python" -Argument "direct_calendar_sync.py" -WorkingDirectory $projectPath

# Alternative: Use batch file for better logging
$action2 = New-ScheduledTaskAction -Execute "sync_calendar_direct.bat" -WorkingDirectory $projectPath

# Hourly direct sync (downloads fresh calendar data)
$trigger1 = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Hours 1)
Register-ScheduledTask -TaskName "Hotel Direct Calendar Sync Hourly" -Action $action1 -Trigger $trigger1 -Description "Direct calendar sync every hour"

# Daily direct sync with batch file (includes logging)
$trigger2 = New-ScheduledTaskTrigger -Daily -At "02:00"
Register-ScheduledTask -TaskName "Hotel Direct Calendar Sync Daily" -Action $action2 -Trigger $trigger2 -Description "Direct calendar sync daily with logging"

Write-Host "✅ Automatic DIRECT sync setup complete!"
Write-Host "🔄 Hourly sync: Downloads fresh calendar data every hour"
Write-Host "🌙 Daily sync: Downloads fresh calendar data at 2 AM (with logging)"
Write-Host ""
Write-Host "📝 Note: This completely bypasses events.json and your old scripts"
Write-Host "📡 Data flows: Calendar ICS URL → Database (direct)"