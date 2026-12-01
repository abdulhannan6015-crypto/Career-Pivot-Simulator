@echo off
setlocal
cd /d "%~dp0"
title Career Pivot Simulator

echo ==========================================
echo       Career Pivot Simulator
echo ==========================================
echo.

where py >nul 2>nul
if errorlevel 1 (
    echo ERROR: Python Launcher "py" was not found.
    echo Install Python from https://www.python.org/downloads/
    echo During installation, enable "Add Python to PATH".
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Creating project virtual environment...
    py -m venv .venv
    if errorlevel 1 goto :error
) else (
    echo [1/3] Virtual environment already exists.
)

echo.
echo [2/3] Installing/checking required packages...
".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto :error
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :error

echo.
echo [3/3] Starting Career Pivot Simulator...
echo Keep this window open while using the website.
echo Open your browser at: http://127.0.0.1:5000
echo Press CTRL+C to stop the server.
echo.
".venv\Scripts\python.exe" run.py
if errorlevel 1 goto :error
goto :eof

:error
echo.
echo Something went wrong. Please take a screenshot of this window.
pause
exit /b 1
