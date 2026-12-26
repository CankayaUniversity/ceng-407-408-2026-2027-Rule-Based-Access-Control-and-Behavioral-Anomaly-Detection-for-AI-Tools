@echo off
setlocal
cd /d "%~dp0"
title Demo - Starting
if not exist "desktop.py" (
  echo Extract the entire archive folder before opening Start.cmd.
  pause
  exit /b 1
)
echo Opening Demo... Please keep this window open.
set "PY=%USERPROFILE%\anaconda3\python.exe"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
set "QT_QPA_PLATFORM=windows"
"%PY%" -u desktop.py
if errorlevel 1 pause
