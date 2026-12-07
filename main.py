#!/usr/bin/env python3
"""
BTC Ledger bot — aggressive momentum.
Trades harder and more often. Higher risk, higher potential reward.
"""
import json
import sys
from collections import defaultdict

history = defaultdict(list)
MAX_HISTORY = 6

def signal(asset, open_p, close_p):
    hist = history[asset]
    hist.append(close_p)
    if len(hist) > MAX_HISTORY:
        hist.pop(0)

    change = (close_p - open_p) / open_p

    # Strong momentum → bigger size
    if change > 0.006:
        return "buy", 80
    if change < -0.006:
        return "sell", 80

    # Medium momentum
    if change > 0.0025:
        return "buy", 50
    if change < -0.0025:
        return "sell", 50

    # Weak but clear direction with short history
    if len(hist) >= 3:
        recent = sum(hist[-3:]) / 3
        if close_p > recent * 1.0015:
            return "buy", 35
        if close_p < recent * 0.9985:
            return "sell", 35

    # Default small bias to stay active
    if change > 0.0005:
        return "buy", 25
    if change < -0.0005:
        return "sell", 25

    return "hold", 0

def decide(candle):
    try:
        asset = candle.get("asset", "")
        o = float(candle["open"])
        c = float(candle["close"])
        if o <= 0 or c <= 0:
            return {"action": "hold"}

        action, pct = signal(asset, o, c)
        if action == "hold" or pct < 20:
            return {"action": "hold"}
        return {"action": action, "pct": int(pct)}
    except Exception:
        return {"action": "hold"}

def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            candle = json.loads(line)
            print(json.dumps(decide(candle)), flush=True)
        except Exception:
            print(json.dumps({"action": "hold"}), flush=True)

if __name__ == "__main__":
    main()
