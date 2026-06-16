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
  --windows-console-mode=disable ^
  --windows-product-name="KisanMandi" ^
  --windows-file-version=1.0.0.0 ^
  --windows-product-version=1.0.0.0 ^
  --output-filename=KisanMandi.exe ^
  --include-package=reportlab ^
  --include-package=sqlite3 ^
  --include-package=tkinter ^
  "kisan-mandi-v22.py"

:: Check if EXE was created
echo.
if exist KisanMandi.exe (
    echo [3/3] Done! KisanMandi.exe created successfully.
) else (
    echo [3/3] ERROR: KisanMandi.exe was NOT created. See errors above.
)

echo.
echo IMPORTANT: Copy mandi_data.db to the same folder as KisanMandi.exe
echo.
pause
