@echo off
title KisanMandi - Build EXE
color 0A

echo ============================================
echo   KisanMandi - Build Script (Win7 Ready)
echo ============================================
echo.

:: ── Find Python 3.8 first (Windows 7 compatible) ─────────────────
set PYTHON=

:: Try py launcher with 3.8
py -3.8 --version >nul 2>&1
if not errorlevel 1 (
    set PYTHON=py -3.8
    echo [OK] Found Python 3.8 - Windows 7 compatible build.
    goto :found_python
)

:: Try python38 directly
python38 --version >nul 2>&1
if not errorlevel 1 (
    set PYTHON=python38
    echo [OK] Found Python 3.8 - Windows 7 compatible build.
    goto :found_python
)

:: Fallback: check if default python is 3.8
python --version 2>&1 | find "3.8" >nul
if not errorlevel 1 (
    set PYTHON=python
    echo [OK] Found Python 3.8 - Windows 7 compatible build.
    goto :found_python
)

:: No Python 3.8 found - warn user
echo.
echo ============================================
echo   WARNING: Python 3.8 NOT found!
echo ============================================
echo   The EXE will NOT work on Windows 7.
echo   To support Windows 7, install Python 3.8:
echo   https://www.python.org/downloads/release/python-3810/
echo ============================================
echo.
echo Falling back to default Python (Windows 10/11 only)...
echo.

:: Try default python
python --version >nul 2>&1
if not errorlevel 1 ( set PYTHON=python & goto :found_python )
py --version >nul 2>&1
if not errorlevel 1 ( set PYTHON=py & goto :found_python )

echo ERROR: No Python found at all. Install Python first.
pause
exit /b 1

:found_python
echo Using: %PYTHON%
echo.

:: ── Install PyInstaller ───────────────────────────────────────────
echo Installing PyInstaller...
%PYTHON% -m pip install pyinstaller pyinstaller-hooks-contrib --quiet
if errorlevel 1 (
    echo ERROR: Failed to install PyInstaller.
    pause
    exit /b 1
)
echo [OK] PyInstaller ready.

:: ── Clean old build files ─────────────────────────────────────────
echo.
echo Cleaning old build files...
if exist "build"           rmdir /s /q "build"
if exist "dist"            rmdir /s /q "dist"
if exist "KisanMandi.spec" del /q "KisanMandi.spec"
echo [OK] Cleaned.

:: ── Install pyinstaller + hooks for Windows 7 Tkinter fix ────────
%PYTHON% -m pip install pyinstaller pyinstaller-hooks-contrib --quiet

:: ── Find Python install dir for Tkinter DLLs ─────────────────────
for /f "delims=" %%i in ('%PYTHON% -c "import sys; print(sys.prefix)"') do set PYDIR=%%i
echo [OK] Python dir: %PYDIR%

:: ── Build EXE ────────────────────────────────────────────────────
echo.
echo Building EXE... (this may take 1-2 minutes)
echo.
%PYTHON% -m PyInstaller --onefile --windowed --name "KisanMandi" ^
    --collect-all tkinter ^
    --hidden-import tkinter ^
    --hidden-import tkinter.ttk ^
    --hidden-import _tkinter ^
    --add-binary "%PYDIR%\DLLs\tcl86t.dll;." ^
    --add-binary "%PYDIR%\DLLs\tk86t.dll;." ^
    --add-binary "%PYDIR%\DLLs\_tkinter.pyd;." ^
    kisan-mandi-v22.py

if errorlevel 1 (
    echo.
    echo ERROR: Build failed. Check errors above.
    pause
    exit /b 1
)

:: ── Copy DB next to EXE ──────────────────────────────────────────
echo.
echo Copying database...
if exist "mandi_data.db" (
    copy /y "mandi_data.db" "dist\mandi_data.db" >nul
    echo [OK] mandi_data.db copied to dist folder.
) else (
    echo WARNING: mandi_data.db not found - copy it manually to the dist folder.
)

:: ── Done ─────────────────────────────────────────────────────────
echo.
echo ============================================
echo   BUILD COMPLETE!
echo ============================================
echo.
echo Your files are ready in the  dist\  folder:
echo   dist\KisanMandi.exe
echo   dist\mandi_data.db
echo.
echo Both files must stay together in the same folder.
echo.
pause
