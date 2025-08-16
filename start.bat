@echo off
REM Start script for Deriv Trading Bot (Windows)

echo 🚀 Starting Deriv Trading Bot...
echo Time: %date% %time%
python --version

echo 📋 Validating configuration...

if "%DRY_RUN%"=="false" (
    if "%DERIV_API_TOKEN%"=="" (
        echo ❌ ERROR: DERIV_API_TOKEN is required for live trading
        exit /b 1
    )
)

echo ✅ Configuration validated
echo    - Market: %MARKET_SYMBOL%
echo    - Stake: %STAKE%
echo    - DRY_RUN: %DRY_RUN%

REM Create necessary directories
if not exist "logs" mkdir logs
if not exist "data" mkdir data

echo 🤖 Starting bot...
python deriv_digit_bot_embedded.py
