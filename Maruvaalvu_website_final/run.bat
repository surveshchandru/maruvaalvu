@echo off
REM Maruvaalvu AI Chatbot - Windows Startup Script

echo ===================================
echo Maruvaalvu AI - Addiction Recovery Chatbot
echo ===================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://www.python.org
    pause
    exit /b 1
)

echo Python found!
echo.

REM Check if requirements are installed
echo Checking dependencies...
pip list | find "Flask" >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing required packages...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo Error: Failed to install requirements
        pause
        exit /b 1
    )
    echo Dependencies installed successfully!
) else (
    echo All dependencies are installed!
)

echo.
echo Starting Maruvaalvu AI Chatbot...
echo.
echo ===================================
echo Server will be available at:
echo http://localhost:5000
echo ===================================
echo.
echo Press Ctrl+C to stop the server
echo.

REM Run the Flask app
python app.py

pause
