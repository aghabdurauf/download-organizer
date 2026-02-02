@echo off
echo ========================================
echo  Download Organizer - Auto Installer
echo ========================================
echo.
echo This will install Windows Scheduled Tasks to automatically
echo organize your Downloads folder.
echo.
echo IMPORTANT: You will be prompted for Administrator permission.
echo Please click YES when the UAC prompt appears.
echo.
pause

echo.
echo Checking for administrator privileges...
net session >nul 2>&1
if %errorLevel% == 0 (
    echo [OK] Running with admin privileges
    goto :install
) else (
    echo [INFO] Requesting administrator privileges...
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)

:install
echo.
echo ========================================
echo  Installing Tasks
echo ========================================
echo.

cd /d "%~dp0"
powershell -ExecutionPolicy Bypass -File "%~dp0install_now.ps1"

if %errorLevel% == 0 (
    echo.
    echo ========================================
    echo  Verifying Installation
    echo ========================================
    echo.

    schtasks /query /tn "DownloadOrganizerStartup" >nul 2>&1
    if %errorLevel% == 0 (
        echo [OK] DownloadOrganizerStartup - INSTALLED
    ) else (
        echo [FAIL] DownloadOrganizerStartup - NOT FOUND
    )

    schtasks /query /tn "DownloadOrganizerDaily" >nul 2>&1
    if %errorLevel% == 0 (
        echo [OK] DownloadOrganizerDaily - INSTALLED
    ) else (
        echo [FAIL] DownloadOrganizerDaily - NOT FOUND
    )

    echo.
    echo ========================================
    echo  Testing Installation
    echo ========================================
    echo.
    echo Running organizer now to test...
    echo.

    python "%~dp0src\main.py" --trigger "Installation Test"

    echo.
    echo ========================================
    echo  Installation Complete!
    echo ========================================
    echo.
    echo Your downloads will now be organized:
    echo   - Automatically on system startup
    echo   - Every day at 1:00 PM
    echo.
    echo To test immediately, run:
    echo   schtasks /run /tn "DownloadOrganizerDaily"
    echo.
    echo Logs are saved to:
    echo   %~dp0logs\
    echo.
) else (
    echo.
    echo ========================================
    echo  Installation Failed
    echo ========================================
    echo.
    echo Please check the error messages above.
)

echo.
pause
