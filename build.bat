@echo off
title KisanMandi - Build EXE
color 0A

echo ============================================
echo   KisanMandi - Build Script
echo ============================================
echo.

:: Step 1 - Check Python
python --version >nul 2>&1
if errorlevel 1 (
    py --version >nul 2>&1
    if errorlevel 1 (
        echo ERROR: Python not found. Install from https://python.org
        pause
        exit /b 1
    )
    set PYTHON=py
) else (
    set PYTHON=python
)
echo [OK] Python found.

:: Step 2 - Install PyInstaller if not present
echo.
echo Installing PyInstaller...
%PYTHON% -m pip install pyinstaller --quiet
echo [OK] PyInstaller ready.

:: Step 3 - Clean old build files
echo.
echo Cleaning old build files...
if exist "build"         rmdir /s /q "build"
if exist "dist"          rmdir /s /q "dist"
if exist "KisanMandi.spec" del /q "KisanMandi.spec"
echo [OK] Cleaned.

:: Step 4 - Build EXE
echo.
echo Building EXE... (this may take 1-2 minutes)
echo.
%PYTHON% -m PyInstaller --onefile --windowed --name "KisanMandi" kisan-mandi-v22.py

if errorlevel 1 (
    echo.
    echo ERROR: Build failed. Check errors above.
    pause
    exit /b 1
)

:: Step 5 - Copy DB next to EXE
echo.
echo Copying database...
if exist "mandi_data.db" (
    copy /y "mandi_data.db" "dist\mandi_data.db" >nul
    echo [OK] mandi_data.db copied to dist folder.
) else (
    echo WARNING: mandi_data.db not found - copy it manually to the dist folder.
)

:: Done
echo.
echo ============================================
echo   BUILD COMPLETE!
echo ============================================
echo.
echo Your files are ready in the  dist\  folder:
echo   - KisanMandi.exe
echo   - mandi_data.db
echo.
echo You can move the entire dist folder anywhere.
echo Both files must stay together.
echo.
pause
