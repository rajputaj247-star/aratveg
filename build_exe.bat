@echo off
echo ============================================
echo  Kisan Mandi - Build EXE
echo ============================================

:: Step 1: Install required packages
echo.
echo [1/3] Installing required packages...
pip install pyinstaller reportlab

:: Step 2: Build the EXE
echo.
echo [2/3] Building EXE with PyInstaller...
pyinstaller --onefile --windowed --name "KisanMandi" ^
  --collect-all reportlab ^
  --hidden-import reportlab ^
  --hidden-import reportlab.lib ^
  --hidden-import reportlab.platypus ^
  --hidden-import reportlab.pdfgen ^
  "kisan-mandi-v22.py"

:: Step 3: Done
echo.
echo [3/3] Done!
echo.
echo Your EXE is in the "dist" folder:
echo   dist\KisanMandi.exe
echo.
echo You can copy dist\KisanMandi.exe to any Windows computer and run it.
echo No Python installation needed on the target computer.
echo.
pause
