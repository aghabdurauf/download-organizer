# Quick Install Script
$ErrorActionPreference = "Stop"

$ProjectRoot = "E:\Abdul Rauf\Claude\download_organizer"
$PythonScript = "$ProjectRoot\src\main.py"
$PythonPath = (Get-Command python).Source

Write-Host "========================================" -ForegroundColor Cyan
Write-Host " Installing Scheduled Tasks" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Python Path: $PythonPath" -ForegroundColor Gray
Write-Host "Script Path: $PythonScript" -ForegroundColor Gray
Write-Host ""

try {
    # Create action
    $Action = New-ScheduledTaskAction `
        -Execute $PythonPath `
        -Argument "`"$PythonScript`" --trigger Scheduled" `
        -WorkingDirectory "$ProjectRoot\src"

    # Create startup trigger
    Write-Host "Creating DownloadOrganizerStartup..." -ForegroundColor Yellow
    $TriggerStartup = New-ScheduledTaskTrigger -AtStartup
    $TriggerStartup.Delay = "PT2M"

    $Principal = New-ScheduledTaskPrincipal `
        -UserId "$env:USERDOMAIN\$env:USERNAME" `
        -LogonType Interactive `
        -RunLevel Highest

    $Settings = New-ScheduledTaskSettingsSet `
        -AllowStartIfOnBatteries `
        -DontStopIfGoingOnBatteries `
        -StartWhenAvailable `
        -ExecutionTimeLimit (New-TimeSpan -Minutes 10)

    Register-ScheduledTask `
        -TaskName "DownloadOrganizerStartup" `
        -Action $Action `
        -Trigger $TriggerStartup `
        -Principal $Principal `
        -Settings $Settings `
        -Description "Organizes download folder on system startup" `
        -Force | Out-Null

    Write-Host "[SUCCESS] Startup task created" -ForegroundColor Green

    # Create daily trigger
    Write-Host "Creating DownloadOrganizerDaily..." -ForegroundColor Yellow
    $TriggerDaily = New-ScheduledTaskTrigger -Daily -At "13:00"

    Register-ScheduledTask `
        -TaskName "DownloadOrganizerDaily" `
        -Action $Action `
        -Trigger $TriggerDaily `
        -Principal $Principal `
        -Settings $Settings `
        -Description "Organizes download folder daily at 1:00 PM" `
        -Force | Out-Null

    Write-Host "[SUCCESS] Daily task created" -ForegroundColor Green
    Write-Host ""

    # Verify
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host " Verification" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan

    $tasks = Get-ScheduledTask -TaskName "DownloadOrganizer*"
    foreach ($task in $tasks) {
        Write-Host ""
        Write-Host "Task: $($task.TaskName)" -ForegroundColor White
        Write-Host "  State: $($task.State)" -ForegroundColor Gray
        $info = Get-ScheduledTaskInfo -TaskName $task.TaskName
        Write-Host "  Last Run: $($info.LastRunTime)" -ForegroundColor Gray
        Write-Host "  Next Run: $($info.NextRunTime)" -ForegroundColor Gray
    }

    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host " Installation Complete!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Cyan

} catch {
    Write-Host ""
    Write-Host "[ERROR] Installation failed: $_" -ForegroundColor Red
    exit 1
}
