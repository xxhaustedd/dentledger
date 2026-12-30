@echo off
cd /d "%~dp0"
py -m pip install pyinstaller cryptography fpdf2
py -m PyInstaller --noconfirm --onedir --windowed --name DentLedger --icon logo.ico --add-data "logo.ico;." --distpath dist_setup dis_lab_takip.py
pause
