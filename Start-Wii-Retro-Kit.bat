@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel% equ 0 (
    py -3 installer.py
) else (
    python installer.py
)
if errorlevel 1 (
    echo.
    echo Install Python 3 with Tcl/Tk support and try again.
    pause
)
