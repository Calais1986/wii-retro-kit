@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoLogo -NoProfile -ExecutionPolicy RemoteSigned -File "%~dp0installer.ps1" %*
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" echo Wii Retro Kit stopped with error %RESULT%.
if not "%RESULT%"=="0" if "%~1"=="" pause
exit /b %RESULT%
