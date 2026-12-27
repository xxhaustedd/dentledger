# DentLedger

A desktop app for dental labs to track income, expenses and profit, built with Python and Tkinter. Works fully offline, with a Turkish, English, Macedonian and Albanian interface.

## Features
- Job records: doctor, job type, tooth count, cost/sale unit prices and date
- Cost and sale totals are automatically calculated as unit price × tooth count
- Automatic profit calculation
- Tracking of other income and expenses
- Monthly and yearly reports
- Record editing, search and date filtering
- Profit analysis by job type and doctor
- CSV export and printable doctor statements
- Local lab profile
- Password protection with encrypted records and auto-lock
- Debt tracking, profit chart, backup and restore

## Requirements
Python 3 with Tkinter and the `cryptography` package (`pip install cryptography`). The released .exe needs neither.

## Usage
    python dis_lab_takip.py

Records are stored encrypted in %APPDATA%\DentLedger and protected by a password.

## Download
Windows users can download `DentLedger-Setup-1.0.2.exe` from the [latest release](https://github.com/xxhaustedd/dentledger/releases/latest). No Python or internet needed.
