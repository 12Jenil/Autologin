# Installs Fortinet AutoLogin as a Scheduled Task that runs at logon (Windows).
# Run in PowerShell:  powershell -ExecutionPolicy Bypass -File scripts\install-windows.ps1
$ErrorActionPreference = "Stop"

$RepoDir  = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$TaskName = "FortinetAutoLogin"

python -m venv "$RepoDir\.venv"
& "$RepoDir\.venv\Scripts\python.exe" -m pip install -q -r "$RepoDir\requirements.txt"

# pythonw.exe runs without a console window
$Action = New-ScheduledTaskAction `
    -Execute "$RepoDir\.venv\Scripts\pythonw.exe" `
    -Argument "`"$RepoDir\autologin.py`"" `
    -WorkingDirectory $RepoDir

$Trigger  = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$Settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit ([TimeSpan]::Zero) `
    -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1)

Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger `
    -Settings $Settings -Description "Fortinet captive portal auto login" -Force | Out-Null

Start-ScheduledTask -TaskName $TaskName
Write-Host "Installed and started. Log: $RepoDir\fortinet_autologin.log"
