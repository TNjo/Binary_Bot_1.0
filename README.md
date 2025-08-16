# 🤖 Deriv Binary Trading Bot

An automated trading bot for Deriv (Binary.com) that uses historical pattern analysis to predict digit outcomes and execute DIGITOVER trades.

## 🚨 **IMPORTANT SAFETY NOTICE**

⚠️ **USE AT YOUR OWN RISK** ⚠️
- This bot is for **EDUCATIONAL PURPOSES ONLY**
- **Always test with VIRTUAL ACCOUNT first**
- **DRY_RUN mode is enabled by default** (no real trades)
- Trading involves substantial risk of loss
- Past performance does not guarantee future results

---

## 📋 **Table of Contents**

- [Features](#-features)
- [Quick Start](#-quick-start)
- [Installation](#-installation)
- [Configuration](#️-configuration)
- [How It Works](#-how-it-works)
- [Risk Management](#️-risk-management)
- [File Structure](#-file-structure)
- [Troubleshooting](#-troubleshooting)
- [Legal Disclaimer](#️-legal-disclaimer)

---

## ✨ **Features**

- 🔍 **Pattern Recognition**: Uses historical 4-digit patterns from CSV data
- 🛡️ **Built-in Safety**: DRY_RUN mode, virtual account detection, risk controls
- 📊 **Real-time Trading**: WebSocket connection to Deriv API
- 📈 **Performance Tracking**: Detailed logging and P&L tracking
- ⚙️ **Configurable**: Adjustable stake, risk limits, pattern filters
- 🎯 **DIGITOVER Strategy**: Predicts when next digit will be > 5

---

## 🚀 **Quick Start**

### Method 1: One-Click Launch (Windows)
```bash
# Just double-click this file:
run.bat
```

### Method 2: Manual Commands
```bash
# Install dependencies
pip install -r requirements.txt

# Run the bot
python deriv_digit_bot_embedded.py
```

---

## 🔧 **Installation**

### Prerequisites
- **Python 3.7+** installed
- **Internet connection** for API access
- **Deriv account** (preferably virtual for testing)

### Step-by-Step Setup

1. **Download/Clone this project**
   ```bash
   git clone <repository-url>
   cd BinaryBot
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Get your API token**
   - Go to [Deriv API Token Page](https://app.deriv.com/account/api-token)
   - Generate a new token
   - **Use VIRTUAL account token for testing**

4. **Configure the bot**
   - Open `deriv_digit_bot_embedded.py`
   - Replace `YOUR_API_TOKEN = "mTpcAkemNjB4s3I"` with your token
   - Adjust other settings as needed

5. **Run the bot**
   - Windows: Double-click `run.bat`
   - Manual: `python deriv_digit_bot_embedded.py`

---

## ⚙️ **Configuration**

### Main Settings (Edit in `deriv_digit_bot_embedded.py`)

```python
# API Configuration
YOUR_API_TOKEN = "your_token_here"  # Your Deriv API token
MARKET_SYMBOL = "R_100"            # R_10, R_25, R_50, R_75, R_100

# Trading Parameters
STAKE = 1                          # USD per trade
CONTRACT_TYPE = "DIGITOVER"        # Always DIGITOVER for this strategy
BARRIER = "5"                      # Predict digit > 5
DURATION = 1                       # 1 tick duration

# Risk Management
MAX_DAILY_LOSS = 5.0              # Stop if lose more than $5/day
MAX_CONSECUTIVE_LOSSES = 5         # Stop after 5 losses in a row
COOLDOWN_AFTER_LOSS_SEC = 20      # Wait 20s after a loss
MAX_TRADES = 200                  # Maximum trades per session

# Pattern Filtering
MIN_SUCCESS_COUNT = 3             # Use patterns seen ≥3 times
```

### Safety Settings
```python
DRY_RUN = True    # Set to False for real trading (NOT recommended initially)
```

---

## 🧠 **How It Works**

### 1. **Pattern Loading**
- Loads 4-digit patterns from `100__Success_Patterns__All_Datasets_Combined_.csv`
- Filters patterns by `MIN_SUCCESS_COUNT` (minimum historical successes)
- Example pattern: `(4, 7, 7, 4)` with success count of 3

### 2. **Live Market Monitoring**
- Connects to Deriv WebSocket API
- Subscribes to tick data for chosen market (e.g., R_100)
- Maintains sliding window of last 4 digits

### 3. **Pattern Matching**
- Compares current 4-digit window against loaded patterns
- When match found → triggers trade signal

### 4. **Trade Execution**
- **DRY_RUN Mode**: Simulates trades, shows results
- **Live Mode**: Places actual DIGITOVER trades
- Predicts next digit will be > 5

### 5. **Risk Management**
- Stops trading if daily loss limit reached
- Implements cooldown periods after losses
- Prevents multiple simultaneous trades

### Example Flow:
```
Market ticks: ...8, 2, 9, 4, 7...
Current window: [2, 9, 4, 7]
✅ Pattern (2, 9, 4, 7) found in CSV
🤖 Place DIGITOVER trade (predict next > 5)
📊 Next tick: 8 → WIN! (8 > 5)
```

---

## 🛡️ **Risk Management**

### Built-in Safety Features

| Feature | Default | Purpose |
|---------|---------|---------|
| **DRY_RUN** | `True` | Simulate trades without real money |
| **Virtual Account Check** | Auto | Warns if using real account |
| **Daily Loss Limit** | $5.00 | Stop trading after losing $5 |
| **Consecutive Loss Limit** | 5 trades | Stop after 5 losses in a row |
| **Cooldown Period** | 20 seconds | Wait after each loss |
| **Max Trades** | 200 | Limit total trades per session |
| **Single Contract** | Enforced | Only one open position at a time |

### Recommended Testing Approach
1. ✅ Start with `DRY_RUN = True`
2. ✅ Use **virtual account** token
3. ✅ Test with small `STAKE` amounts
4. ✅ Monitor for several sessions
5. ✅ Only go live after consistent results

---

## 📁 **File Structure**

```
BinaryBot/
├── 📄 deriv_digit_bot_embedded.py          # Main trading bot
├── 📄 requirements.txt                      # Python dependencies
├── 📄 run.bat                              # Windows launcher
├── 📄 README.md                            # This documentation
├── 📊 100__Success_Patterns__All_Datasets_Combined_.csv  # Pattern data
└── 📋 trades_log.csv                       # Generated trading log
```

### Generated Files
- **`trades_log.csv`**: Detailed log of all trading activity
- **Console output**: Real-time trading updates

---

## 📊 **CSV Pattern Format**

Your pattern file should have these columns:

```csv
Pattern,Success Count,Next Numbers
"(4, 7, 7, 4)",2,"[7,7]"
"(1, 2, 3, 5)",3,"[6,8,9]"
...
```

**Columns used by bot:**
- **Pattern**: 4-digit tuple, e.g., `(4, 7, 7, 4)`
- **Success Count**: How many times this pattern led to success
- **Next Numbers**: (Not used by current bot version)

---

## 📈 **Performance Monitoring**

### Console Output
```
[2025-08-16T05:01:33] Loaded 236 patterns (min hits = 3).
[2025-08-16T05:01:33] DRY_RUN=True → no real purchases will be made.
[2025-08-16T05:01:33] Subscribed to R_100 ticks.
[2025-08-16T05:04:12] SIM settled: pattern (2, 9, 4, 7) → next_digit=8, profit 1.00, PnL today 1.00.
```

### Trade Log (trades_log.csv)
| time_utc | market | window | matched | action | profit | pnl_today | note |
|----------|--------|---------|---------|--------|---------|-----------|------|
| 2025-08-16T05:04:12 | R_100 | [2,9,4,7] | True | BUY_SIM | 1.00 | 1.00 | pattern=(2,9,4,7), next_digit=8 |

---

## 🛠 **Troubleshooting**

### Common Issues

**❌ "No patterns loaded"**
- Check if CSV file exists in same folder
- Verify `MIN_SUCCESS_COUNT` isn't too high
- Check CSV format matches expected structure

**❌ "WebSocket connection failed"**
- Check internet connection
- Verify API token is valid
- Ensure Deriv services are operational

**❌ "Authorization failed"**
- Double-check API token
- Ensure token has trading permissions
- Try regenerating token from Deriv

**❌ "Python not found" (Windows)**
- Install Python from [python.org](https://python.org)
- Make sure "Add to PATH" was checked during installation

### Debug Mode
Add this to enable verbose logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## 📞 **Support & Resources**

- **Deriv API Documentation**: [developers.deriv.com](https://developers.deriv.com)
- **Deriv Community**: [community.deriv.com](https://community.deriv.com)
- **Python WebSocket Docs**: [websocket-client.readthedocs.io](https://websocket-client.readthedocs.io)

---

## ⚖️ **Legal Disclaimer**

**IMPORTANT LEGAL NOTICES:**

🚨 **Risk Warning**: Trading binary options involves substantial risk and may result in loss of all invested capital. Only trade with money you can afford to lose.

🚨 **No Guarantees**: This software is provided "as is" without any guarantees of profitability or accuracy. Past performance does not indicate future results.

🚨 **Educational Purpose**: This bot is created for educational and research purposes. Users are responsible for compliance with local financial regulations.

🚨 **Liability**: The creators of this software accept no liability for any financial losses incurred through its use.

🚨 **Jurisdiction**: Trading may be restricted or prohibited in your jurisdiction. Check local laws before using.

**By using this software, you acknowledge that you understand and accept these risks.**

---

## 🎯 **Quick Commands Reference**

```bash
# Install dependencies
pip install -r requirements.txt

# Run bot (Windows)
run.bat

# Run bot (Manual)
python deriv_digit_bot_embedded.py

# Stop bot
Ctrl+C

# View logs
cat trades_log.csv    # Linux/Mac
type trades_log.csv   # Windows
```

---

**Happy Trading! 🚀** (But remember - always test first! 🧪)



