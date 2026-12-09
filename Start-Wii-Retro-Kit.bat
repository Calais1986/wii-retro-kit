@echo off
setlocal
cd /d "%~dp0"
py -3 -c "import sys; assert sys.version_info >= (3, 10)" >nul 2>nul
if not errorlevel 1 goto use_py
python -c "import sys; assert sys.version_info >= (3, 10)" >nul 2>nul
if not errorlevel 1 goto use_python
echo Python 3.10 or newer is required.
echo Download it from https://www.python.org/downloads/windows/
echo Install with Tcl/Tk support, then run this launcher again.
pause
exit /b 1

:use_py
py -3 installer.py %*
goto done

:use_python
python installer.py %*

:done
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" (
    echo.
    echo Wii Retro Kit stopped with error %RESULT%.
    pause
)
exit /b %RESULT%
