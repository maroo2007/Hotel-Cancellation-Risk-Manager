@echo off
title Hotel Cancellation Risk Manager
cd /d "%~dp0"
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY if exist "%USERPROFILE%\miniforge3\python.exe" set "PY=%USERPROFILE%\miniforge3\python.exe"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (
  echo Python was not found. Install Python 3.11 or newer from python.org, then run this file again.
  pause
  exit /b 1
)
echo Using: %PY%
echo Installing the app libraries (the first time takes a few minutes)...
%PY% -m pip install -r app\requirements.txt
echo.
echo Starting the app. Your browser opens at http://localhost:8501
echo Keep this window open while you use the app. Close it to stop.
%PY% -m streamlit run app\app.py --server.headless false
pause
