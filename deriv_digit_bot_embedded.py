#!/usr/bin/env python3
"""
Deriv (Binary.com) DIGITOVER bot using your success patterns (last 4 digits → next digit > 5).

How it works
------------
- Loads 4-digit patterns from a CSV (columns: Pattern, Success Count, Next Numbers).
- Subscribes to ticks and keeps a sliding window of the last 4 digits.
- If the current 4-digit window matches any pattern with success_count >= MIN_SUCCESS_COUNT,
  it triggers a trade signal: DIGITOVER with barrier=5, duration=1 tick.
- ADAPTIVE PATTERN REMOVAL: Any pattern that results in a loss is immediately removed from both 
  memory and the CSV file to prevent future losses from the same failing pattern.
- NEW PATTERN DISCOVERY: Continuously monitors all 4-digit sequences. When a new pattern 
  achieves 2 consecutive successes, it's automatically added to the CSV AND immediately 
  activated for trading in the current session.

Safety & Defaults
-----------------
- DRY_RUN = True by default (simulates trades; does NOT buy).
- Strongly recommended to use a VIRTUAL ACCOUNT token while testing.
- Risk controls: max daily loss, max consecutive losses, cooldown after a loss, one open contract at a time.
- Auto-removal of failing patterns for improved performance over time.
- Smart pattern discovery adds promising new patterns and activates them immediately.

Setup
-----
1) Install deps:    pip install websocket-client
2) Put your CSV (e.g., "100__Success_Patterns__All_Datasets_Combined_.csv") next to this file.
3) Edit the CONFIG section below (paste your API token, pick market symbol, stake, etc.).
4) Run:             python deriv_digit_bot.py

CSV format (assumed from your upload)
-------------------------------------
Pattern,Success Count,Next Numbers
(4, 7, 7, 4),2,"[7,7]"
...

This bot only uses the 'Pattern' and 'Success Count' columns.
"""

import os, ssl, json, time, csv, ast, signal, sys
from collections import deque
from datetime import datetime, timezone
from websocket import create_connection

# --------------- CONFIG ---------------
# Load from environment variables for cloud deployment
APP_ID = os.getenv("DERIV_APP_ID", "1089")  # 1089 is a public test app_id
YOUR_API_TOKEN = os.getenv("DERIV_API_TOKEN", "")  # <-- Set via environment variable

CSV_PATH = os.getenv("CSV_PATH", "Ranked_100__Success_Patterns__All_Datasets_Combined_ (1).csv")

MARKET_SYMBOL = os.getenv("MARKET_SYMBOL", "R_100")  # common choices: R_10, R_25, R_50, R_75, R_100
CONTRACT_TYPE = os.getenv("CONTRACT_TYPE", "DIGITOVER")  # This dataset implies next digit > 5, so we use DIGITOVER
BARRIER = os.getenv("BARRIER", "5")
DURATION = int(os.getenv("DURATION", "1"))
DURATION_UNIT = os.getenv("DURATION_UNIT", "t")  # one tick

STAKE = float(os.getenv("STAKE", "1"))  # USD per trade

# Risk controls
MAX_DAILY_LOSS = float(os.getenv("MAX_DAILY_LOSS", "1000.0"))
MAX_CONSECUTIVE_LOSSES = int(os.getenv("MAX_CONSECUTIVE_LOSSES", "5"))
COOLDOWN_AFTER_LOSS_SEC = int(os.getenv("COOLDOWN_AFTER_LOSS_SEC", "20"))
MAX_TRADES = int(os.getenv("MAX_TRADES", "2000"))

# Pattern filter
MIN_SUCCESS_COUNT = int(os.getenv("MIN_SUCCESS_COUNT", "1"))  # only patterns seen at least this many times
# --------------------------------------

# Safety default: simulate by default (override with DRY_RUN=false environment variable)
DRY_RUN = os.getenv("DRY_RUN", "true").lower() == "true"

# -------- Utility functions --------
def now_iso():
    return datetime.now(timezone.utc).isoformat()

def extract_last_digit(quote) -> int:
    """
    Robust extraction of last digit from a tick 'quote' which may be a str or number.
    """
    s = str(quote)
    digits = [c for c in s if c.isdigit()]
    if not digits:
        raise ValueError(f"Cannot extract digits from quote: {quote}")
    return int(digits[-1])

def load_patterns(csv_path, min_hits=1):
    """
    Load 4-digit patterns from CSV. Returns (patterns_set, meta_dict, all_rows)
    patterns_set: set[tuple[int,int,int,int]]
    meta_dict: dict[tuple]-> {"success_count":int, "next_numbers": str}
    all_rows: list of all CSV rows for rewriting CSV
    """
    patterns = set()
    meta = {}
    all_rows = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        for row in r:
            all_rows.append(row)  # Store all rows for CSV rewriting
            p_str = row.get("Pattern", "").strip()
            sc = int(row.get("Success Count", "0"))
            nn = row.get("Next Numbers", "").strip()
            try:
                seq = tuple(ast.literal_eval(p_str))
            except Exception as e:
                print(f"[WARN] Skipping bad pattern {p_str}: {e}")
                continue
            if len(seq) != 4:
                # only use 4-digit patterns in this bot
                continue
            if sc >= min_hits:
                patterns.add(seq)
                meta[seq] = {"success_count": sc, "next_numbers": nn}
    return patterns, meta, all_rows

def remove_pattern_from_csv(csv_path, failed_pattern, all_rows):
    """
    Remove a failed pattern from the CSV file and return updated rows.
    """
    failed_pattern_str = str(failed_pattern)
    updated_rows = []
    removed = False
    
    for row in all_rows:
        p_str = row.get("Pattern", "").strip().strip('"')  # Remove quotes
        if p_str == failed_pattern_str:
            print(f"[{now_iso()}] Removing failed pattern {failed_pattern} from CSV")
            removed = True
            continue  # Skip this row (remove it)
        updated_rows.append(row)
    
    if removed:
        # Rewrite the CSV file
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            if updated_rows:
                fieldnames = updated_rows[0].keys()
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(updated_rows)
            else:
                # If no rows left, create empty CSV with headers
                writer = csv.DictWriter(f, fieldnames=["Pattern", "Success Count", "Next Numbers"])
                writer.writeheader()
        
        print(f"[{now_iso()}] Updated CSV file: removed pattern {failed_pattern}")
    
    return updated_rows

def add_pattern_to_csv(csv_path, new_pattern, success_count, next_numbers, all_rows):
    """
    Add a new successful pattern to the CSV file and return updated rows.
    """
    new_pattern_str = str(new_pattern)
    
    # Check if pattern already exists
    for row in all_rows:
        p_str = row.get("Pattern", "").strip().strip('"')
        if p_str == new_pattern_str:
            print(f"[{now_iso()}] Pattern {new_pattern} already exists in CSV")
            return all_rows
    
    # Add new pattern
    new_row = {
        "Pattern": f'"{new_pattern_str}"',
        "Success Count": str(success_count),
        "Next Numbers": str(next_numbers)
    }
    
    all_rows.append(new_row)
    
    # Rewrite the CSV file
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        if all_rows:
            fieldnames = all_rows[0].keys()
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(all_rows)
        else:
            writer = csv.DictWriter(f, fieldnames=["Pattern", "Success Count", "Next Numbers"])
            writer.writeheader()
    
    print(f"[{now_iso()}] Added new successful pattern {new_pattern} to CSV (success_count={success_count})")
    return all_rows

def graceful_exit(signum, frame):
    print(f"\n[{now_iso()}] Received signal {signum}. Exiting gracefully.")
    sys.exit(0)

signal.signal(signal.SIGINT, graceful_exit)
signal.signal(signal.SIGTERM, graceful_exit)

# -------------- Main --------------
def main():
    # Validate configuration for cloud deployment
    if not YOUR_API_TOKEN and not DRY_RUN:
        print("[ERROR] DERIV_API_TOKEN environment variable is required for live trading.")
        sys.exit(1)
    
    if not os.path.exists(CSV_PATH):
        print(f"[ERROR] CSV file not found: {CSV_PATH}")
        sys.exit(1)
    
    print(f"[{now_iso()}] Starting Deriv Trading Bot...")
    print(f"[{now_iso()}] Configuration:")
    print(f"  - Market: {MARKET_SYMBOL}")
    print(f"  - Stake: ${STAKE}")
    print(f"  - DRY_RUN: {DRY_RUN}")
    print(f"  - Min Success Count: {MIN_SUCCESS_COUNT}")
    print(f"  - Max Daily Loss: ${MAX_DAILY_LOSS}")
    
    patterns, meta, all_csv_rows = load_patterns(CSV_PATH, MIN_SUCCESS_COUNT)
    if not patterns:
        print(f"[ERROR] No patterns loaded from {CSV_PATH}. Check file path and 'MIN_SUCCESS_COUNT'.")
        sys.exit(1)
    print(f"[{now_iso()}] Loaded {len(patterns)} patterns (min hits = {MIN_SUCCESS_COUNT}).")
    
    # Track removed patterns for logging
    removed_patterns = set()
    
    # Track new patterns for potential addition to CSV
    new_pattern_tracker = {}  # pattern -> {"streak": int, "next_numbers": list, "last_observed": tick_time}
    added_patterns = set()    # Patterns added to CSV and activated in this session (for statistics)

    # Connect WS
    ws = create_connection(f"wss://ws.derivws.com/websockets/v3?app_id={APP_ID}", sslopt={"cert_reqs": ssl.CERT_NONE})
    # Authorize only if we will buy
    if not DRY_RUN:
        ws.send(json.dumps({"authorize": YOUR_API_TOKEN}))
        auth = json.loads(ws.recv())
        if "error" in auth:
            print("[ERROR] authorize:", auth["error"]["message"])
            sys.exit(1)
        loginid = auth.get("authorize", {}).get("loginid", "")
        is_virtual = str(loginid).startswith("VRTC")
        print(f"[{now_iso()}] Authorized as {loginid}. Virtual? {is_virtual}")
        if not is_virtual:
            print("[WARN] You are NOT on a virtual account! Consider testing with a virtual account first.")
    else:
        print(f"[{now_iso()}] DRY_RUN=True → no real purchases will be made.")

    # Subscribe to ticks
    ws.send(json.dumps({"ticks": MARKET_SYMBOL, "subscribe": 1}))
    print(f"[{now_iso()}] Subscribed to {MARKET_SYMBOL} ticks.")

    window = deque(maxlen=4)
    open_contract_id = None
    matched_pattern = None  # Store the pattern that triggered current trade
    last_loss_time = 0
    pnl_today = 0.0
    consecutive_losses = 0
    trades = 0
    last_trade_ts = 0
    
    # For tracking new patterns
    previous_window = None  # Store previous 4-digit window for new pattern evaluation

    # Prepare trade log
    log_path = "trades_log.csv"
    if not os.path.exists(log_path):
        with open(log_path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["time_utc","market","window","matched","action","contract_id","price","profit","pnl_today","note"])

    while True:
        raw = ws.recv()
        msg = json.loads(raw)

        # Handle tick
        if "tick" in msg:
            tick = msg["tick"]
            d = extract_last_digit(tick["quote"])
            tick_time = tick.get("epoch", time.time())
            
            # Track new patterns if we have a previous window
            if previous_window is not None and len(previous_window) == 4:
                prev_pattern = tuple(previous_window)
                
                # Only track patterns not already in CSV and not already added this session
                if prev_pattern not in patterns and prev_pattern not in removed_patterns and prev_pattern not in added_patterns:
                    # Check if this pattern would have been successful (next digit > 5)
                    was_successful = d > 5
                    
                    if prev_pattern not in new_pattern_tracker:
                        new_pattern_tracker[prev_pattern] = {
                            "streak": 0, 
                            "next_numbers": [], 
                            "last_observed": tick_time
                        }
                    
                    # Update pattern tracking
                    tracker = new_pattern_tracker[prev_pattern]
                    tracker["next_numbers"].append(d)
                    tracker["last_observed"] = tick_time
                    
                    if was_successful:
                        tracker["streak"] += 1
                        print(f"[{now_iso()}] New pattern {prev_pattern} success #{tracker['streak']} (next digit: {d})")
                        
                        # Add to CSV if 2 consecutive successes
                        if tracker["streak"] >= 2:
                            success_count = tracker["streak"]
                            next_numbers = tracker["next_numbers"]
                            all_csv_rows = add_pattern_to_csv(CSV_PATH, prev_pattern, success_count, next_numbers, all_csv_rows)
                            
                            # Add to active patterns for immediate use in current session
                            patterns.add(prev_pattern)
                            meta[prev_pattern] = {"success_count": success_count, "next_numbers": str(next_numbers)}
                            
                            added_patterns.add(prev_pattern)
                            print(f"[{now_iso()}] Pattern {prev_pattern} is now ACTIVE for trading in current session!")
                            
                            # Remove from tracker as it's now added
                            del new_pattern_tracker[prev_pattern]
                    else:
                        # Reset streak on failure
                        if tracker["streak"] > 0:
                            print(f"[{now_iso()}] New pattern {prev_pattern} failed after {tracker['streak']} successes (next digit: {d})")
                        tracker["streak"] = 0
            
            # Store current window for next iteration
            previous_window = list(window) if len(window) == 4 else None
            
            window.append(d)

            # Wait until we have 4 digits in the window
            if len(window) < 4:
                continue

            # Only trade if no open contract and risk gates allow
            if open_contract_id is None:
                # risk gates
                if pnl_today <= -MAX_DAILY_LOSS:
                    print(f"[{now_iso()}] Max daily loss ({MAX_DAILY_LOSS}) reached. Stopping.")
                    break
                if consecutive_losses >= MAX_CONSECUTIVE_LOSSES:
                    print(f"[{now_iso()}] Max consecutive losses ({MAX_CONSECUTIVE_LOSSES}) reached. Stopping.")
                    break
                if (time.time() - last_loss_time) < COOLDOWN_AFTER_LOSS_SEC and consecutive_losses > 0:
                    continue
                if trades >= MAX_TRADES:
                    print(f"[{now_iso()}] Max trades ({MAX_TRADES}) reached. Stopping.")
                    break

                seq = tuple(window)
                matched = seq in patterns
                if matched:
                    # avoid firing multiple times on same tick
                    tick_time = tick.get("epoch", time.time())
                    if tick_time == last_trade_ts:
                        continue
                    last_trade_ts = tick_time
                    matched_pattern = seq  # Store the matched pattern

                    # Build proposal
                    proposal = {
                        "proposal": 1,
                        "amount": STAKE,
                        "basis": "stake",
                        "contract_type": CONTRACT_TYPE,  # DIGITOVER
                        "currency": "USD",
                        "symbol": MARKET_SYMBOL,
                        "barrier": BARRIER,
                        "duration": DURATION,
                        "duration_unit": DURATION_UNIT
                    }

                    if DRY_RUN:
                        # Simulate: settle on the next incoming tick
                        # Note: true settlement uses Deriv engine; this is a simplified simulation.
                        # We will "predict" next digit and mark win if next digit > 5.
                        # Here we mark the intention; settlement will be computed when next tick arrives.
                        open_contract_id = "SIM"
                        open_price = 0.0
                        planned_action = "BUY_SIM"
                        with open(log_path, "a", newline="", encoding="utf-8") as f:
                            w = csv.writer(f)
                            w.writerow([now_iso(), MARKET_SYMBOL, list(seq), True, planned_action, open_contract_id, open_price, "", pnl_today, f"min_hits={MIN_SUCCESS_COUNT}"])
                        # The settlement will be handled in the next loop once a new tick comes.
                    else:
                        # Get price
                        ws.send(json.dumps(proposal))
                        pr = json.loads(ws.recv())
                        if "error" in pr:
                            note = pr["error"]["message"]
                            print(f"[{now_iso()}] Proposal error: {note}")
                            with open(log_path, "a", newline="", encoding="utf-8") as f:
                                w = csv.writer(f); w.writerow([now_iso(), MARKET_SYMBOL, list(seq), True, "PROPOSAL_ERR", "", "", "", pnl_today, note])
                            continue
                        price_id = pr["proposal"]["id"]
                        ask_price = float(pr["proposal"]["price"])

                        # Buy
                        ws.send(json.dumps({"buy": price_id, "price": ask_price}))
                        buy = json.loads(ws.recv())
                        if "error" in buy:
                            note = buy["error"]["message"]
                            print(f"[{now_iso()}] Buy error: {note}")
                            with open(log_path, "a", newline="", encoding="utf-8") as f:
                                w = csv.writer(f); w.writerow([now_iso(), MARKET_SYMBOL, list(seq), True, "BUY_ERR", "", "", "", pnl_today, note])
                            continue
                        open_contract_id = buy["buy"]["contract_id"]
                        trades += 1
                        with open(log_path, "a", newline="", encoding="utf-8") as f:
                            w = csv.writer(f)
                            w.writerow([now_iso(), MARKET_SYMBOL, list(seq), True, "BUY", open_contract_id, ask_price, "", pnl_today, f"min_hits={MIN_SUCCESS_COUNT}"])
                        print(f"[{now_iso()}] Bought contract {open_contract_id} after match {seq} (stake {STAKE}).")

            else:
                # Settlement branch
                if DRY_RUN and open_contract_id == "SIM":
                    # Evaluate with this new digit (the tick after the buy)
                    profit = STAKE if d > 5 else -STAKE
                    pnl_today += profit
                    if profit < 0:
                        consecutive_losses += 1
                        last_loss_time = time.time()
                        # Remove failing pattern
                        if matched_pattern and matched_pattern not in removed_patterns:
                            print(f"[{now_iso()}] Pattern {matched_pattern} failed (loss: {profit}). Removing from future consideration.")
                            patterns.discard(matched_pattern)  # Remove from active patterns
                            removed_patterns.add(matched_pattern)
                            # Remove from CSV
                            all_csv_rows = remove_pattern_from_csv(CSV_PATH, matched_pattern, all_csv_rows)
                    else:
                        consecutive_losses = 0
                    with open(log_path, "a", newline="", encoding="utf-8") as f:
                        w = csv.writer(f); w.writerow([now_iso(), MARKET_SYMBOL, "", "", "SETTLE_SIM", open_contract_id, "", profit, pnl_today, f"pattern={matched_pattern}, next_digit={d}, removed={'Yes' if profit < 0 else 'No'}"])
                    print(f"[{now_iso()}] SIM settled: pattern {matched_pattern} → next_digit={d}, profit {profit:.2f}, PnL today {pnl_today:.2f}.")
                    open_contract_id = None
                    matched_pattern = None  # Reset the matched pattern
                else:
                    # Wait for real settlement events
                    pass

        # Handle proposal open contract updates for real trades
        elif msg.get("proposal_open_contract"):
            poc = msg["proposal_open_contract"]
            if poc.get("contract_id") == open_contract_id and poc.get("is_sold"):
                profit = float(poc.get("profit", 0))
                pnl_today += profit
                if profit < 0:
                    consecutive_losses += 1
                    last_loss_time = time.time()
                    # Remove failing pattern
                    if matched_pattern and matched_pattern not in removed_patterns:
                        print(f"[{now_iso()}] Pattern {matched_pattern} failed (loss: {profit:.2f}). Removing from future consideration.")
                        patterns.discard(matched_pattern)  # Remove from active patterns
                        removed_patterns.add(matched_pattern)
                        # Remove from CSV
                        all_csv_rows = remove_pattern_from_csv(CSV_PATH, matched_pattern, all_csv_rows)
                else:
                    consecutive_losses = 0
                with open(log_path, "a", newline="", encoding="utf-8") as f:
                    w = csv.writer(f); w.writerow([now_iso(), MARKET_SYMBOL, "", "", "SETTLE", open_contract_id, "", profit, pnl_today, f"pattern={matched_pattern}, removed={'Yes' if profit < 0 else 'No'}"])
                print(f"[{now_iso()}] Settled {open_contract_id}: pattern {matched_pattern}, profit {profit:.2f}. PnL today {pnl_today:.2f}.")
                open_contract_id = None
                matched_pattern = None  # Reset the matched pattern

        elif "error" in msg:
            print(f"[{now_iso()}] WS error: {msg['error']['message']}")
            time.sleep(1)

    # Report final statistics
    print(f"\n[{now_iso()}] Session completed.")
    print(f"Total patterns removed due to failures: {len(removed_patterns)}")
    if removed_patterns:
        print("Removed patterns:", removed_patterns)
    print(f"New patterns discovered and activated: {len(added_patterns)}")
    if added_patterns:
        print("Added patterns (now active for trading):", added_patterns)
    print(f"New patterns still being tracked: {len(new_pattern_tracker)}")
    if new_pattern_tracker:
        for pattern, info in new_pattern_tracker.items():
            print(f"  {pattern}: {info['streak']} consecutive successes")
    remaining_patterns = len(patterns)
    print(f"Total active patterns for trading: {remaining_patterns}")

if __name__ == "__main__":
    print(">>> Tip: set DRY_RUN=true (default) while testing, and use a VIRTUAL account token for safety.")
    main()
