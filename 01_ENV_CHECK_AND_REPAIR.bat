@echo off
setlocal
title Plan A - 01 Environment check and repair
fltmc >nul 2>&1
if not errorlevel 1 goto :elevated
echo   Requesting administrator rights - choose "Yes" in the UAC prompt...
powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Process -FilePath '%~f0' -Verb RunAs" >nul 2>&1
exit /b

:elevated
call "%~dp0_common.bat"
if not errorlevel 1 goto :have_python

echo   [*] python.exe was not found. Installing Python 3.12 with winget...
where winget >nul 2>&1
if errorlevel 1 goto :no_python
winget install --id Python.Python.3.12 -e --silent --accept-source-agreements --accept-package-agreements
echo.
echo   [i] After installation, close this window and double-click step 01 again.
echo   Press any key to continue...
pause >nul
exit /b 1

:no_python
echo   [X] winget is not available for automatic Python installation.
echo       Install Python 3.12 or 3.13 from python.org, select "Add python.exe to PATH",
echo       then run step 01 again.
echo.
echo   Press any key to continue...
pause >nul
exit /b 1

:have_python
"%PYEXE%" "%~dp0plan_a_launcher.py" --stage envcheck
set "RC=%ERRORLEVEL%"
echo.
echo   Press any key to continue...
pause >nul
exit /b %RC%
