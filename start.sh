#!/bin/bash
# Start script for Deriv Trading Bot
# This script can be used for deployment platforms that need a startup script

set -e

echo "🚀 Starting Deriv Trading Bot..."
echo "Time: $(date)"
echo "Python version: $(python --version)"

# Validate environment
echo "📋 Validating configuration..."

if [ -z "$DERIV_API_TOKEN" ] && [ "$DRY_RUN" != "true" ]; then
    echo "❌ ERROR: DERIV_API_TOKEN is required for live trading"
    exit 1
fi

if [ ! -f "$CSV_PATH" ]; then
    echo "❌ ERROR: CSV file not found: $CSV_PATH"
    exit 1
fi

echo "✅ Configuration validated"
echo "   - Market: $MARKET_SYMBOL"
echo "   - Stake: $STAKE"
echo "   - DRY_RUN: $DRY_RUN"

# Create necessary directories
mkdir -p logs data

# Start the bot with output logging
echo "🤖 Starting bot with logging..."
exec python deriv_digit_bot_embedded.py 2>&1 | tee logs/bot.log
