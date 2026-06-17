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

echo [1/4] Installing dependencies...
python -m pip install --quiet --upgrade pyinstaller
python -m pip install --quiet pywin32
python -m pip install --quiet reportlab
echo Done.
echo.

REM Run pywin32 post-install script (registers DLLs needed at runtime)
echo [2/4] Configuring pywin32...
python -c "import win32com.client" >nul 2>&1
python Scripts\pywin32_postinstall.py -install >nul 2>&1
echo Done.
echo.

echo [3/4] Cleaning previous build...
if exist build   rmdir /s /q build
if exist dist    rmdir /s /q dist
if exist KisanMandi.spec del /q KisanMandi.spec
echo Done.
echo.

echo [4/4] Building EXE...
echo.

python -m PyInstaller ^
    --onefile ^
    --windowed ^
    --name "KisanMandi" ^
    --hidden-import win32print ^
    --hidden-import win32api ^
    --hidden-import win32con ^
    --hidden-import win32gui ^
    --hidden-import pywintypes ^
    --hidden-import reportlab ^
    --hidden-import reportlab.pdfgen ^
    --hidden-import reportlab.lib ^
    --hidden-import reportlab.platypus ^
    --collect-all reportlab ^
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
