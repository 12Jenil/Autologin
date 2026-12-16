# Registers a Task Scheduler job that runs the auto-login at logon.
# Run from the repo root in PowerShell:  .\service\windows\install-task.ps1
$repo   = (Resolve-Path "$PSScriptRoot\..\..").Path
$python = Join-Path $repo ".venv\Scripts\pythonw.exe"   # pythonw = no console window
$script = Join-Path $repo "fortinet_autologin.py"

$action   = New-ScheduledTaskAction -Execute $python -Argument "`"$script`"" -WorkingDirectory $repo
$trigger  = New-ScheduledTaskTrigger -AtLogOn
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
            -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) -ExecutionTimeLimit ([TimeSpan]::Zero)

Register-ScheduledTask -TaskName "FortinetAutoLogin" -Action $action -Trigger $trigger `
    -Settings $settings -Description "Fortinet captive portal auto-login" -Force
Start-ScheduledTask -TaskName "FortinetAutoLogin"
Write-Host "Installed and started task 'FortinetAutoLogin'."
