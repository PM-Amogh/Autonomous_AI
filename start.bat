@echo off
title Autonomous AI System

:: Check if virtual environment exists
if not exist venv (
    echo ERROR: Virtual environment not found!
    echo Please run install.bat first.
    pause
    exit /b 1
)

:: Activate virtual environment
call venv\Scripts\activate.bat

:: Start the AI system
echo.
echo ============================================================
echo Starting Autonomous AI System...
echo ============================================================
echo.
python main.py

:: Deactivate on exit
deactivate
pause
