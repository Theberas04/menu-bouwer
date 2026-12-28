@echo off
rem Bouwt MenuBouwer.exe voor Windows (map dist\MenuBouwer meeleveren als ZIP).
cd /d "%~dp0"

python -m pip install --upgrade pip pyinstaller || exit /b 1

python -m PyInstaller --noconfirm --clean --onedir ^
  --name MenuBouwer ^
  --icon "branding\app.ico" ^
  --console ^
  --exclude-module tkinter --exclude-module unittest --exclude-module pydoc ^
  main.py || exit /b 1

echo.
echo Klaar: dist\MenuBouwer\MenuBouwer.exe
echo Even natrekken:
dist\MenuBouwer\MenuBouwer.exe --selftest selftest-exe.json
