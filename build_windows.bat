@echo off
rem Bouwt MenuBouwer.exe voor Windows (de map dist\MenuBouwer meeleveren als ZIP).
cd /d "%~dp0"

python -m pip install --upgrade pip pyinstaller pywebview pillow || exit /b 1

python -m PyInstaller --noconfirm --clean --onedir ^
  --name MenuBouwer ^
  --windowed ^
  --icon "branding\app.ico" ^
  --exclude-module tkinter --exclude-module unittest --exclude-module pydoc ^
  --collect-all webview ^
  main.py || exit /b 1

rem Windows plakt een Zone.Identifier op gedownloade bestanden; pythonnet (nodig voor het venster)
rem weigert die zonder deze configuratie. Hij moet NA de build naast het exe-bestand staan.
copy /y "branding\MenuBouwer.exe.config" "dist\MenuBouwer\MenuBouwer.exe.config" || exit /b 1

echo.
echo Klaar: dist\MenuBouwer\MenuBouwer.exe
echo Even natrekken:
dist\MenuBouwer\MenuBouwer.exe --selftest selftest-exe.json
