@echo off
setlocal
title Plan A - 06 Stage 3: remove 30GB and keep Ultra
fltmc >nul 2>&1
if not errorlevel 1 goto :elevated
echo   Requesting administrator rights - choose "Yes" in the UAC prompt...
powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Process -FilePath '%~f0' -Verb RunAs" >nul 2>&1
exit /b

:elevated
call "%~dp0_common.bat"
if errorlevel 1 goto :fail

"%PYEXE%" "%~dp0plan_a_launcher.py" --stage strip-base
set "RC=%ERRORLEVEL%"
echo.
echo   Press any key to continue...
pause >nul
exit /b %RC%

:fail
echo.
echo   [X] Environment initialization failed. Run step 01 first.
echo.
echo   Press any key to continue...
pause >nul
exit /b 1
