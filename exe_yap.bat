@echo off
cd /d "%~dp0"
py -m pip install pyinstaller cryptography
py -m PyInstaller --onefile --windowed --name DentLedger --icon logo.ico --add-data "logo.ico;." dis_lab_takip.py
pause
