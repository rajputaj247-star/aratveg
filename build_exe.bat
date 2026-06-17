@echo off
title Building Kisan Mandi EXE...
echo ================================================
echo   Amarjeet Trading Co. - Build EXE
echo ================================================
echo.

REM Check Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python and add it to PATH.
    pause
    exit /b 1
)

REM Install / upgrade PyInstaller if needed
echo [1/3] Checking PyInstaller...
pip install --quiet --upgrade pyinstaller
if errorlevel 1 (
    echo ERROR: Failed to install PyInstaller.
    pause
    exit /b 1
)

REM Install reportlab if needed (used for PDF export)
echo [2/3] Checking reportlab...
pip install --quiet reportlab

echo.
echo [3/3] Building EXE...
echo.

pyinstaller ^
    --onefile ^
    --windowed ^
    --name "KisanMandi" ^
    --add-data "mandi_data.db;." ^
    "kisan-mandi-v22.py"

if errorlevel 1 (
    echo.
    echo ERROR: Build failed. See output above.
    pause
    exit /b 1
)

echo.
echo ================================================
echo   BUILD SUCCESS!
echo   EXE location: dist\KisanMandi.exe
echo ================================================
echo.

REM Open the dist folder
explorer dist

pause
