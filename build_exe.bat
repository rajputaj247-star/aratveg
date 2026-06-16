@echo off
echo ============================================
echo  Kisan Mandi - Build EXE
echo ============================================

:: Step 1: Install required packages
echo.
echo [1/3] Installing required packages...
pip install pyinstaller reportlab

:: Step 2: Find reportlab location and build EXE
echo.
echo [2/3] Building EXE with PyInstaller...

:: Clean previous builds
if exist build rmdir /s /q build
if exist dist  rmdir /s /q dist
if exist KisanMandi.spec del KisanMandi.spec

pyinstaller --onefile --windowed --name "KisanMandi" ^
  --collect-all reportlab ^
  --collect-data reportlab ^
  --hidden-import reportlab ^
  --hidden-import reportlab.lib ^
  --hidden-import reportlab.lib.colors ^
  --hidden-import reportlab.lib.enums ^
  --hidden-import reportlab.lib.fonts ^
  --hidden-import reportlab.lib.pagesizes ^
  --hidden-import reportlab.lib.styles ^
  --hidden-import reportlab.lib.units ^
  --hidden-import reportlab.lib.utils ^
  --hidden-import reportlab.pdfbase ^
  --hidden-import reportlab.pdfbase.pdfmetrics ^
  --hidden-import reportlab.pdfbase.ttfonts ^
  --hidden-import reportlab.pdfbase._fontdata ^
  --hidden-import reportlab.pdfbase._fontdata_enc_winansi ^
  --hidden-import reportlab.pdfbase._fontdata_enc_macroman ^
  --hidden-import reportlab.pdfbase._fontdata_enc_standard ^
  --hidden-import reportlab.pdfbase._fontdata_enc_symbol ^
  --hidden-import reportlab.pdfbase._fontdata_enc_zapfdingbats ^
  --hidden-import reportlab.pdfbase._fontdata_enc_pdfdoc ^
  --hidden-import reportlab.pdfbase._fontdata_widths_courier ^
  --hidden-import reportlab.pdfbase._fontdata_widths_courierbold ^
  --hidden-import reportlab.pdfbase._fontdata_widths_courieroblique ^
  --hidden-import reportlab.pdfbase._fontdata_widths_courierboldoblique ^
  --hidden-import reportlab.pdfbase._fontdata_widths_helvetica ^
  --hidden-import reportlab.pdfbase._fontdata_widths_helveticabold ^
  --hidden-import reportlab.pdfbase._fontdata_widths_helveticaoblique ^
  --hidden-import reportlab.pdfbase._fontdata_widths_helveticaboldoblique ^
  --hidden-import reportlab.pdfbase._fontdata_widths_timesroman ^
  --hidden-import reportlab.pdfbase._fontdata_widths_timesbold ^
  --hidden-import reportlab.pdfbase._fontdata_widths_timesitalic ^
  --hidden-import reportlab.pdfbase._fontdata_widths_timesbolditalic ^
  --hidden-import reportlab.pdfbase._fontdata_widths_symbol ^
  --hidden-import reportlab.pdfbase._fontdata_widths_zapfdingbats ^
  --hidden-import reportlab.pdfgen ^
  --hidden-import reportlab.pdfgen.canvas ^
  --hidden-import reportlab.platypus ^
  --hidden-import reportlab.platypus.tables ^
  --hidden-import reportlab.platypus.paragraph ^
  --hidden-import reportlab.platypus.flowables ^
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
