@echo off
setlocal
title Plan A - 01 Kiem tra va sua moi truong
fltmc >nul 2>&1
if not errorlevel 1 goto :elevated
echo   Dang yeu cau quyen quan tri - hay chon "Yes" trong hop thoai UAC...
powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Process -FilePath '%~f0' -Verb RunAs" >nul 2>&1
exit /b

:elevated
call "%~dp0_common.bat"
if not errorlevel 1 goto :have_python

echo   [*] Khong tim thay python.exe. Dang thu cai Python 3.12 bang winget...
where winget >nul 2>&1
if errorlevel 1 goto :no_python
winget install --id Python.Python.3.12 -e --silent --accept-source-agreements --accept-package-agreements
echo.
echo   [i] Sau khi cai xong, dong cua so nay va nhap dup 01 de chay lai.
echo   Nhan phim bat ky de tiep tuc...
pause >nul
exit /b 1

:no_python
echo   [X] Khong co winget de tu dong cai Python.
echo       Cai Python 3.12 hoac 3.13 tu python.org, chon "Add python.exe to PATH",
echo       sau do chay lai 01.
echo.
echo   Nhan phim bat ky de tiep tuc...
pause >nul
exit /b 1

:have_python
"%PYEXE%" "%~dp0plan_a_launcher.py" --stage envcheck
set "RC=%ERRORLEVEL%"
echo.
echo   Nhan phim bat ky de tiep tuc...
pause >nul
exit /b %RC%
