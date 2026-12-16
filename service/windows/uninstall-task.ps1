Stop-ScheduledTask -TaskName "FortinetAutoLogin" -ErrorAction SilentlyContinue
Unregister-ScheduledTask -TaskName "FortinetAutoLogin" -Confirm:$false
Write-Host "Removed task 'FortinetAutoLogin'."
