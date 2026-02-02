# Download Organizer - Windows Task Scheduler Setup Script
# This script automatically creates scheduled tasks for the organizer

# Requires Administrator privileges
#Requires -RunAsAdministrator

Write-Host "========================================" -ForegroundColor Cyan
Write-Host " Download Organizer - Task Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Configuration
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$PythonScript = Join-Path $ProjectRoot "src\main.py"
$LogPath = Join-Path $ProjectRoot "logs"

# Task names
$TaskNameStartup = "DownloadOrganizerStartup"
$TaskNameDaily = "DownloadOrganizerDaily"

# Function to check if Python is installed
function Test-PythonInstalled {
    try {
        $pythonVersion = python --version 2>&1
        if ($pythonVersion -match "Python (\d+\.\d+\.\d+)") {
            Write-Host "[OK] Python is installed: $pythonVersion" -ForegroundColor Green
            return $true
        }
    }
    catch {
        Write-Host "[ERROR] Python is not installed or not in PATH" -ForegroundColor Red
        Write-Host "Please install Python from https://www.python.org/" -ForegroundColor Yellow
        return $false
    }
}

# Function to verify project structure
function Test-ProjectStructure {
    if (-not (Test-Path $PythonScript)) {
        Write-Host "[ERROR] Main script not found: $PythonScript" -ForegroundColor Red
        return $false
    }
    Write-Host "[OK] Project structure verified" -ForegroundColor Green
    return $true
}

# Function to create startup task
function New-StartupTask {
    param($PythonPath, $ScriptPath)

    Write-Host "`nCreating startup task: $TaskNameStartup" -ForegroundColor Yellow

    try {
        # Create task action
        $Action = New-ScheduledTaskAction `
            -Execute $PythonPath `
            -Argument "`"$ScriptPath`" --trigger Startup" `
            -WorkingDirectory (Split-Path -Parent $ScriptPath)

        # Create startup trigger (2 minutes after boot)
        $Trigger = New-ScheduledTaskTrigger -AtStartup
        $Trigger.Delay = "PT2M"  # 2 minutes delay

        # Create task principal (run with highest privileges)
        $Principal = New-ScheduledTaskPrincipal `
            -UserId "$env:USERDOMAIN\$env:USERNAME" `
            -LogonType Interactive `
            -RunLevel Highest

        # Create task settings
        $Settings = New-ScheduledTaskSettingsSet `
            -AllowStartIfOnBatteries `
            -DontStopIfGoingOnBatteries `
            -StartWhenAvailable `
            -ExecutionTimeLimit (New-TimeSpan -Minutes 10)

        # Register the task
        Register-ScheduledTask `
            -TaskName $TaskNameStartup `
            -Action $Action `
            -Trigger $Trigger `
            -Principal $Principal `
            -Settings $Settings `
            -Description "Organizes download folder on system startup" `
            -Force | Out-Null

        Write-Host "[SUCCESS] Startup task created successfully" -ForegroundColor Green
        return $true
    }
    catch {
        Write-Host "[ERROR] Failed to create startup task: $_" -ForegroundColor Red
        return $false
    }
}

# Function to create daily task
function New-DailyTask {
    param($PythonPath, $ScriptPath)

    Write-Host "`nCreating daily task: $TaskNameDaily" -ForegroundColor Yellow

    try {
        # Create task action
        $Action = New-ScheduledTaskAction `
            -Execute $PythonPath `
            -Argument "`"$ScriptPath`" --trigger Scheduled" `
            -WorkingDirectory (Split-Path -Parent $ScriptPath)

        # Create daily trigger at 13:00 (1:00 PM)
        $Trigger = New-ScheduledTaskTrigger -Daily -At "13:00"

        # Create task principal
        $Principal = New-ScheduledTaskPrincipal `
            -UserId "$env:USERDOMAIN\$env:USERNAME" `
            -LogonType Interactive `
            -RunLevel Highest

        # Create task settings
        $Settings = New-ScheduledTaskSettingsSet `
            -AllowStartIfOnBatteries `
            -DontStopIfGoingOnBatteries `
            -StartWhenAvailable `
            -ExecutionTimeLimit (New-TimeSpan -Minutes 10)

        # Register the task
        Register-ScheduledTask `
            -TaskName $TaskNameDaily `
            -Action $Action `
            -Trigger $Trigger `
            -Principal $Principal `
            -Settings $Settings `
            -Description "Organizes download folder daily at 1:00 PM" `
            -Force | Out-Null

        Write-Host "[SUCCESS] Daily task created successfully" -ForegroundColor Green
        return $true
    }
    catch {
        Write-Host "[ERROR] Failed to create daily task: $_" -ForegroundColor Red
        return $false
    }
}

# Function to verify tasks
function Test-TasksCreated {
    Write-Host "`n----------------------------------------" -ForegroundColor Cyan
    Write-Host " Verifying Task Installation" -ForegroundColor Cyan
    Write-Host "----------------------------------------" -ForegroundColor Cyan

    $task1 = Get-ScheduledTask -TaskName $TaskNameStartup -ErrorAction SilentlyContinue
    $task2 = Get-ScheduledTask -TaskName $TaskNameDaily -ErrorAction SilentlyContinue

    if ($task1) {
        Write-Host "[OK] $TaskNameStartup is installed" -ForegroundColor Green
        Write-Host "    Status: $($task1.State)" -ForegroundColor Gray
    }
    else {
        Write-Host "[FAIL] $TaskNameStartup is NOT installed" -ForegroundColor Red
    }

    if ($task2) {
        Write-Host "[OK] $TaskNameDaily is installed" -ForegroundColor Green
        Write-Host "    Status: $($task2.State)" -ForegroundColor Gray
        Write-Host "    Next Run: $((Get-ScheduledTaskInfo -TaskName $TaskNameDaily).NextRunTime)" -ForegroundColor Gray
    }
    else {
        Write-Host "[FAIL] $TaskNameDaily is NOT installed" -ForegroundColor Red
    }
}

# Main execution
Write-Host "Checking prerequisites..." -ForegroundColor Cyan

# Check Python
if (-not (Test-PythonInstalled)) {
    Write-Host "`nSetup failed. Please install Python first." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Check project structure
if (-not (Test-ProjectStructure)) {
    Write-Host "`nSetup failed. Project structure is incomplete." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Get Python path
$PythonPath = (Get-Command python).Source

Write-Host "`nPython Path: $PythonPath" -ForegroundColor Gray
Write-Host "Script Path: $PythonScript" -ForegroundColor Gray

# Create tasks
Write-Host "`n----------------------------------------" -ForegroundColor Cyan
Write-Host " Creating Scheduled Tasks" -ForegroundColor Cyan
Write-Host "----------------------------------------" -ForegroundColor Cyan

$startupSuccess = New-StartupTask -PythonPath $PythonPath -ScriptPath $PythonScript
$dailySuccess = New-DailyTask -PythonPath $PythonPath -ScriptPath $PythonScript

# Verify installation
Test-TasksCreated

# Final summary
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host " Installation Complete" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

if ($startupSuccess -and $dailySuccess) {
    Write-Host "`n[SUCCESS] All tasks installed successfully!" -ForegroundColor Green
    Write-Host "`nYour download folder will be organized:" -ForegroundColor White
    Write-Host "  - Automatically on system startup" -ForegroundColor White
    Write-Host "  - Every day at 1:00 PM" -ForegroundColor White
    Write-Host "`nTo test immediately, run:" -ForegroundColor Yellow
    Write-Host "  schtasks /run /tn `"$TaskNameDaily`"" -ForegroundColor Cyan
}
else {
    Write-Host "`n[WARNING] Some tasks failed to install" -ForegroundColor Yellow
    Write-Host "Please check the errors above" -ForegroundColor Yellow
}

Write-Host "`nPress Enter to exit..." -ForegroundColor Gray
Read-Host
