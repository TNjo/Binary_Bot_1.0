@echo off
echo ============================================
echo       Deriv Trading Bot Launcher
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH!
    echo Please install Python from https://python.org
    pause
    exit /b 1
)

echo [INFO] Python found. Installing dependencies...
echo.

REM Install dependencies from requirements.txt
pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo ERROR: Failed to install dependencies!
    echo Make sure you have internet connection and pip is working.
    pause
    exit /b 1
)

echo.
echo [SUCCESS] Dependencies installed successfully!
echo.
echo ============================================
echo        Starting Trading Bot...
echo ============================================
echo.
echo REMINDER: Bot is in DRY_RUN mode by default (no real trades)
echo Press Ctrl+C to stop the bot at any time
echo.

REM Run the trading bot
python deriv_digit_bot_embedded.py

echo.
echo ============================================
echo           Bot has stopped
echo ============================================
pause



