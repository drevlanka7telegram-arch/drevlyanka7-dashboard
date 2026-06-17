@echo off
REM Build script for Windows exe
echo Installing PyInstaller...
pip install pyinstaller
echo Building exe...
pyinstaller --onefile --noconsole --icon=icons/logo.png src/main.py
echo Build completed. Executable is in dist/main.exe
pause