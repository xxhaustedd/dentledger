@echo off
cd /d "%~dp0"
py -m pip install pyinstaller
py -m PyInstaller --onefile --windowed --name DentLedger dis_lab_takip.py
pause
