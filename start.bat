@echo off
rem Vanish: double-click this file to start. Options work too, e.g. start.bat --dry-run
chcp 65001 >nul
title Vanish
rem Some apps set NO_COLOR for child processes; this window should have colours.
set NO_COLOR=
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo.
    echo   Python was not found.
    echo   Install Python 3.8 or newer from https://www.python.org/downloads/
    echo   and tick "Add python.exe to PATH" during setup.
    echo.
    pause
    exit /b 1
)

python vanish.py %*
echo.
pause
