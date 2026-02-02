@echo off
REM Download Organizer - Manual Run Script
REM Run the organizer manually for testing

echo ========================================
echo  Download Organizer - Manual Run
echo ========================================
echo.

REM Get script directory
set SCRIPT_DIR=%~dp0
set PROJECT_ROOT=%SCRIPT_DIR%..
set PYTHON_SCRIPT=%PROJECT_ROOT%\src\main.py

REM Check if Python is installed
python --version >nul 2>&1
if %errorLevel% NEQ 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/
    pause
    exit /b 1
)

echo [OK] Python is installed
echo.

REM Run the organizer
echo Running organizer...
echo.
python "%PYTHON_SCRIPT%" --trigger Manual

echo.
echo ========================================
echo  Execution Complete
echo ========================================
echo Check the logs folder for details
echo.
pause
