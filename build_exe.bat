@echo off
title Building Kisan Mandi EXE...
color 0A
echo ================================================
echo   Kisan Mandi - Build EXE
echo ================================================
echo.

REM ── Check Python ──────────────────────────────────────────────────
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Install Python and add it to PATH.
    pause & exit /b 1
)

REM ── Install dependencies ──────────────────────────────────────────
echo [1/5] Installing dependencies...
python -m pip install --quiet --upgrade pyinstaller
python -m pip install --quiet pywin32
python -m pip install --quiet reportlab
python -m pip install --quiet pillow
echo       Done.
echo.

REM ── Register pywin32 DLLs ─────────────────────────────────────────
echo [2/5] Configuring pywin32...
python -c "import win32api" >nul 2>&1
if errorlevel 1 (
    python -m pip install --quiet pywin32
    for /f "delims=" %%i in ('python -c "import sys; print(sys.prefix)"') do set PYPREFIX=%%i
    python "%PYPREFIX%\Scripts\pywin32_postinstall.py" -install >nul 2>&1
)
echo       Done.
echo.

REM ── Convert PNG icon to ICO ───────────────────────────────────────
echo [3/5] Converting icon...
set ICON_ARG=
if exist garlic.png (
    python -c "from PIL import Image; img=Image.open('garlic.png'); img.save('garlic.ico', sizes=[(256,256),(128,128),(64,64),(48,48),(32,32),(16,16)])" >nul 2>&1
    if exist garlic.ico set ICON_ARG=--icon "garlic.ico"
)
echo       Done.
echo.

REM ── Clean previous build ──────────────────────────────────────────
echo [4/5] Cleaning old build...
if exist build          rmdir /s /q build
if exist dist           rmdir /s /q dist
if exist KisanMandi.spec del /q KisanMandi.spec
echo       Done.
echo.

REM ── Build EXE ─────────────────────────────────────────────────────
echo [5/5] Building EXE (may take 1-2 minutes)...
echo.

REM DB stays next to the EXE at runtime — do NOT bundle it inside the exe

set ADD_ICO=
if exist garlic.ico set ADD_ICO=--add-data "garlic.ico;."

python -m PyInstaller ^
    --onefile ^
    --windowed ^
    --name "KisanMandi" ^
    %ICON_ARG% ^
    --add-data "garlic.png;." ^
    %ADD_ICO% ^
    --hidden-import win32print ^
    --hidden-import win32api ^
    --hidden-import win32con ^
    --hidden-import win32gui ^
    --hidden-import pywintypes ^
    --collect-all reportlab ^
    "kisan-mandi-v22.py"

if errorlevel 1 (
    echo.
    echo ERROR: Build failed. See output above.
    pause & exit /b 1
)

REM ── Copy icon next to EXE for runtime taskbar icon ──────────────
if exist garlic.ico  copy /y garlic.ico  dist\garlic.ico  >nul
if exist garlic.png  copy /y garlic.png  dist\garlic.png  >nul

echo.
echo ================================================
echo   BUILD SUCCESS!
echo   EXE is at:  dist\KisanMandi.exe
echo ================================================
echo.
explorer dist
pause
