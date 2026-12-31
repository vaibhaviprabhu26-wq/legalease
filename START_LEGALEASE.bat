@echo off
setlocal
cd /d "%~dp0"

echo ==============================================
echo LegalEase - Start Server
echo ==============================================

if not exist "venv\Scripts\python.exe" (
  echo Virtual environment not found.
  echo Run SETUP_LEGALEASE.bat first.
  pause
  exit /b 1
)

call "venv\Scripts\python.exe" app.py
pause
