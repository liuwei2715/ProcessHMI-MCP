@echo off
setlocal
set "PHMI_ROOT=%~dp0"
set "PHMI_SCRIPT=%TEMP%\ProcessHMI-Start-%RANDOM%-%RANDOM%.ps1"
copy /Y "%~dp0Start-Portal.ps1" "%PHMI_SCRIPT%" >nul || goto failed
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File "%PHMI_SCRIPT%"
if errorlevel 1 goto failed
exit /b 0
:failed
echo Startup failed. See the message above.
pause
