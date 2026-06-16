@echo off
echo ============================================
echo  Kisan Mandi - Build EXE (Nuitka)
echo ============================================

:: Step 1: Install required packages
echo.
echo [1/3] Installing required packages...
pip install nuitka reportlab

:: Step 2: Build the EXE
echo.
echo [2/3] Building EXE with Nuitka (this may take 5-10 minutes)...

python -m nuitka ^
  --onefile ^
  --windows-disable-console ^
  --windows-product-name="Kisan Mandi" ^
  --output-filename=KisanMandi.exe ^
  --include-package=reportlab ^
  --include-package=sqlite3 ^
  --include-package=tkinter ^
  "kisan-mandi-v22.py"

:: Step 3: Done
echo.
echo [3/3] Done!
echo.
echo Your EXE is: KisanMandi.exe (in the same folder)
echo.
echo IMPORTANT: Copy mandi_data.db to the same folder as KisanMandi.exe
echo.
pause
