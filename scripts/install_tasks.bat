@echo off
REM Download Organizer - Easy Task Installation
REM Double-click this file to install scheduled tasks

echo ========================================
echo  Download Organizer - Task Setup
echo ========================================
echo.
echo This script will create Windows Scheduled Tasks to automatically
echo organize your downloads folder.
echo.
echo IMPORTANT: This requires Administrator privileges
echo.
pause

REM Check for admin rights
net session >nul 2>&1
if %errorLevel% NEQ 0 (
    echo [ERROR] This script requires Administrator privileges
    echo.
    echo Please right-click this file and select "Run as administrator"
    echo.
    pause
    exit /b 1
)

echo [OK] Running with Administrator privileges
echo.

REM Run PowerShell setup script
echo Starting PowerShell setup script...
echo.
powershell.exe -ExecutionPolicy Bypass -File "%~dp0setup_scheduler.ps1"

REM Check result
if %errorLevel% EQU 0 (
    echo.
    echo ========================================
    echo  Installation Successful!
    echo ========================================
) else (
    echo.
    echo ========================================
    echo  Installation Failed
    echo ========================================
    echo Please check the errors above
)

echo.
pause
