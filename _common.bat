@echo off
rem ============================================================
rem  Khoi tao moi truong chung, duoc cac tep bat khac goi.
rem  Dung ASCII vi cmd.exe co the giai ma sai dong UTF-8 khi
rem  doc bat o bang ma 65001. Van ban co dau duoc xuat
rem  tu trinh khoi chay Python.
rem ============================================================
chcp 65001 >nul
cd /d "%~dp0"

set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"

rem ---- 1. dung lai duong dan adb do 01 luu ----
if exist "%~dp0_env.local.bat" call "%~dp0_env.local.bat"

rem ---- 2. tim python ----
set "PYEXE="
if exist "%~dp0.venv\Scripts\python.exe" set "PYEXE=%~dp0.venv\Scripts\python.exe"
if not defined PYEXE for /f "delims=" %%I in ('where python.exe 2^>nul') do if not defined PYEXE set "PYEXE=%%I"
if defined PYEXE "%PYEXE%" -c "import sys" >nul 2>&1 || set "PYEXE="
if not defined PYEXE if exist "E:\anaconda\python.exe" set "PYEXE=E:\anaconda\python.exe"
if not defined PYEXE if exist "E:\Python\python.exe" set "PYEXE=E:\Python\python.exe"
if not defined PYEXE if exist "%ProgramData%\anaconda3\python.exe" set "PYEXE=%ProgramData%\anaconda3\python.exe"
if not defined PYEXE if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" set "PYEXE=%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
if not defined PYEXE if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set "PYEXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not defined PYEXE if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" set "PYEXE=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
if not defined PYEXE if exist "C:\Python313\python.exe" set "PYEXE=C:\Python313\python.exe"
if not defined PYEXE if exist "C:\Python312\python.exe" set "PYEXE=C:\Python312\python.exe"

if not defined PYEXE (
  echo.
  echo   [X] Khong tim thay python.exe. Chay 01 de cai Python bang winget.
  echo       Cai thu cong Python 3.12/3.13 va chon "Add python.exe to PATH".
  echo.
  exit /b 1
)

rem ---- 3. tim adb ----
set "ADB="
if defined ADB_PATH if exist "%ADB_PATH%" set "ADB=%ADB_PATH%"
if not defined ADB for /f "delims=" %%I in ('where adb.exe 2^>nul') do if not defined ADB set "ADB=%%I"
if not defined ADB if exist "%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe" set "ADB=%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe"
if not defined ADB if exist "E:\MuMu\MuMuPlayer\nx_main\adb.exe" set "ADB=E:\MuMu\MuMuPlayer\nx_main\adb.exe"
if not defined ADB if exist "E:\MuMu\MuMuPlayer\nx_device\12.0\shell\adb.exe" set "ADB=E:\MuMu\MuMuPlayer\nx_device\12.0\shell\adb.exe"
if not defined ADB if exist "C:\Program Files\Netease\MuMuPlayer-12.0\shell\adb.exe" set "ADB=C:\Program Files\Netease\MuMuPlayer-12.0\shell\adb.exe"
if not defined ADB if exist "C:\Program Files\Netease\MuMu\nx_main\adb.exe" set "ADB=C:\Program Files\Netease\MuMu\nx_main\adb.exe"
if not defined ADB if exist "C:\Program Files (x86)\Netease\MuMuPlayer-12.0\shell\adb.exe" set "ADB=C:\Program Files (x86)\Netease\MuMuPlayer-12.0\shell\adb.exe"

if defined ADB (
  set "ADB_PATH=%ADB%"
  for %%D in ("%ADB%") do set "PATH=%%~dpD;%PATH%"
  "%ADB%" start-server >nul 2>&1
) else (
  echo   [!] Khong tim thay adb.exe. Hay chay 01 truoc khi thao tac voi thiet bi.
)

rem ---- 4. thu muc trang thai ----
if not exist "multiline-ultra-report" mkdir "multiline-ultra-report" >nul 2>&1

echo   Python : %PYEXE%
if defined ADB (echo   adb    : %ADB%) else (echo   adb    : KHONG TIM THAY)
echo   ------------------------------------------------------------
exit /b 0
