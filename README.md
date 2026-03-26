# CS2 Skin Price Monitor 🎮

Monitors the **USP-S | Desert Tactical (Factory New)** on the Steam Marketplace and alerts you when the price drops 20% from its tracked peak.

---

## Setup

### 1. Install Python dependencies
```bash
pip install requests matplotlib
```

### 2. Run the monitor
```bash
python cs2_monitor.py
```

---

## What it does

| Feature | Detail |
|---|---|
| ✅ Live price fetch | Pulls median price from Steam every 5 minutes |
| 📈 Peak tracker | Remembers the highest price seen since you started |
| ⚠️ Drop alert | Warns loudly if price drops 20% from peak |
| 📊 Price chart | Saves a chart (price_chart.png) every hour |
| 💾 Price history | Saves all data to price_history.json |
| 🤖 Recommendation | HOLD / WATCH / SELL advice based on trend |

---

## Recommendations explained

| Signal | Meaning |
|---|---|
| 🚀 HOLD | Price rising or near peak — stay in |
| ✅ HOLD | Price stable — no action needed |
| 👀 MONITOR | Small dip — watch closely |
| ⚡ WATCH | Approaching alert level and falling |
| ⚠️ SELL | 20% drop from peak — consider selling! |

---

## Customisation

Open `cs2_monitor.py` and edit the config section at the top:

```python
DROP_ALERT_PCT   = 20     # Change alert threshold %
CHECK_INTERVAL   = 300    # Change check frequency (seconds)
```

To monitor a different skin, update `SKIN_NAME` and `MARKET_HASH_NAME` (URL-encoded skin name from the Steam marketplace URL).

---

## Files generated

- `price_history.json` — all recorded price data points
- `price_chart.png` — latest price chart with peak and alert lines
