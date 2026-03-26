# -*- coding: utf-8 -*-
"""
Created on Wed Mar 18 00:43:19 2026

@author: lukej
"""

"""
CS2 Skin Price Monitor
Monitors Steam Marketplace prices for CS2 skins and alerts on significant drops.
Optimized for Spyder/Anaconda.
"""

import requests
import json
import time
import os
from datetime import datetime

import matplotlib.pyplot as plt
import matplotlib.dates as mdates

# ─────────────────────────────────────────────
#  CONFIGURATION
# ─────────────────────────────────────────────
SKIN_NAME        = "USP-S | Desert Tactical (Factory New)"
MARKET_HASH_NAME = "USP-S%20%7C%20Desert%20Tactical%20%28Factory%20New%29"
DROP_ALERT_PCT   = 5         # Warn if price drops this % from peak
CHECK_INTERVAL   = 300         # Seconds between checks (5 minutes)
CURRENCY         = 1           # 1 = USD
HISTORY_FILE     = "price_history.json"
MAX_HISTORY      = 500         # Max data points to keep


# ─────────────────────────────────────────────
#  COLOURS FOR TERMINAL
# ─────────────────────────────────────────────
class C:
    RED    = "\033[91m"
    GREEN  = "\033[92m"
    YELLOW = "\033[93m"
    BLUE   = "\033[94m"
    CYAN   = "\033[96m"
    BOLD   = "\033[1m"
    RESET  = "\033[0m"


# ─────────────────────────────────────────────
#  LOAD / SAVE HISTORY
# ─────────────────────────────────────────────
def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            data = json.load(f)
            return data.get("prices", []), data.get("peak", 0.0)
    return [], 0.0


def save_history(prices, peak):
    with open(HISTORY_FILE, "w") as f:
        json.dump({"prices": prices[-MAX_HISTORY:], "peak": peak}, f, indent=2)


# ─────────────────────────────────────────────
#  FETCH PRICE FROM STEAM
# ─────────────────────────────────────────────
def fetch_price():
    url = (
        f"https://steamcommunity.com/market/priceoverview/"
        f"?appid=730&currency={CURRENCY}&market_hash_name={MARKET_HASH_NAME}"
    )
    try:
        r = requests.get(url, timeout=10, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json",
            "Accept-Language": "en-US,en;q=0.9",
            "Referer": "https://steamcommunity.com/market/"
        })
        data = r.json()
        if data.get("success"):
            raw = data.get("median_price") or data.get("lowest_price", "$0")
            price = float(raw.replace("$", "").replace(",", "").strip())
            volume = data.get("volume", "N/A")
            return price, volume
    except Exception as e:
        print(f"{C.RED}Error fetching price: {e}{C.RESET}")
    return None, None


# ─────────────────────────────────────────────
#  RECOMMENDATION ENGINE
# ─────────────────────────────────────────────
def get_recommendation(current, peak, history):
    if len(history) < 2:
        return "HOLD", C.YELLOW, "Not enough data yet — monitoring..."

    prices         = [h["price"] for h in history[-10:]]
    drop_from_peak = ((peak - current) / peak) * 100 if peak > 0 else 0
    recent_trend   = prices[-1] - prices[0]

    if drop_from_peak >= DROP_ALERT_PCT:
        return "⚠️  SELL", C.RED, f"Price dropped {drop_from_peak:.1f}% from peak — consider selling!"
    elif drop_from_peak >= DROP_ALERT_PCT * 0.5 and recent_trend < 0:
        return "⚡ WATCH", C.YELLOW, f"Down {drop_from_peak:.1f}% from peak and trending lower — stay alert."
    elif recent_trend > 0 and drop_from_peak < 5:
        return "🚀 HOLD", C.GREEN, "Price is rising or near peak — hold your position."
    elif recent_trend < 0:
        return "👀 MONITOR", C.CYAN, "Price is dipping slightly — watch closely."
    else:
        return "✅ HOLD", C.GREEN, "Price is stable — no action needed."


# ─────────────────────────────────────────────
#  PLOT PRICE CHART
# ─────────────────────────────────────────────
def plot_chart(history, peak):
    if len(history) < 2:
        return

    timestamps  = [datetime.fromisoformat(h["time"]) for h in history]
    prices      = [h["price"] for h in history]
    current     = prices[-1]
    alert_level = peak * (1 - DROP_ALERT_PCT / 100)

    fig, ax = plt.subplots(figsize=(12, 6))
    fig.patch.set_facecolor("#1a1a2e")
    ax.set_facecolor("#16213e")

    # Price line
    ax.plot(timestamps, prices, color="#00d4ff", linewidth=2, label="Price (USD)", zorder=3)
    ax.fill_between(timestamps, prices, alpha=0.15, color="#00d4ff")

    # Peak line
    ax.axhline(peak, color="#ffd700", linewidth=1.5, linestyle="--", label=f"Peak: ${peak:.2f}", zorder=2)

    # Alert threshold
    ax.axhline(alert_level, color="#ff4757", linewidth=1.5, linestyle=":",
               label=f"Sell Alert ({DROP_ALERT_PCT}% drop): ${alert_level:.2f}", zorder=2)

    # Current price marker
    ax.scatter([timestamps[-1]], [current], color="#ff6b6b", s=80, zorder=5)

    # Styling
    ax.set_title(f"CS2 Price Monitor — {SKIN_NAME}", color="white", fontsize=13, fontweight="bold", pad=15)
    ax.set_xlabel("Time", color="#aaaaaa", fontsize=10)
    ax.set_ylabel("Price (USD)", color="#aaaaaa", fontsize=10)
    ax.tick_params(colors="#aaaaaa")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%d %H:%M"))
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    for spine in ax.spines.values():
        spine.set_edgecolor("#333355")
    ax.grid(color="#2a2a4a", linestyle="--", linewidth=0.5)
    ax.legend(facecolor="#1a1a2e", edgecolor="#333355", labelcolor="white", fontsize=9)

    fig.tight_layout()

    # Save PNG
    chart_file = "price_chart.png"
    fig.savefig(chart_file, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    print(f"{C.CYAN}Chart saved → {chart_file}{C.RESET}")

    # Show in Spyder plots panel then close to free memory
    #plt.show()
    #plt.close(fig)


# ─────────────────────────────────────────────
#  PRINT DASHBOARD
# ─────────────────────────────────────────────
def print_dashboard(current, peak, volume, history, rec, rec_color, rec_msg):
    # Only clear console if running in a real terminal, not Spyder
    if os.environ.get("SPYDER_ARGS") is None:
        os.system("cls" if os.name == "nt" else "clear")

    drop_pct = ((peak - current) / peak * 100) if peak > 0 else 0.0
    alert_at = peak * (1 - DROP_ALERT_PCT / 100)

    print(f"\n{C.BOLD}{C.CYAN}{'═'*55}{C.RESET}")
    print(f"{C.BOLD}{C.CYAN}   CS2 SKIN PRICE MONITOR{C.RESET}")
    print(f"{C.CYAN}{'═'*55}{C.RESET}")
    print(f"  Skin    : {C.BOLD}{SKIN_NAME}{C.RESET}")
    print(f"  Updated : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{C.CYAN}{'─'*55}{C.RESET}")
    print(f"  {'Current Price':<20}: {C.BOLD}${current:.2f}{C.RESET}")
    print(f"  {'Peak Price':<20}: {C.YELLOW}${peak:.2f}{C.RESET}")
    print(f"  {'Drop from Peak':<20}: {C.RED if drop_pct >= DROP_ALERT_PCT else C.YELLOW}{drop_pct:.1f}%{C.RESET}")
    print(f"  {'Sell Alert At':<20}: ${alert_at:.2f}  ({DROP_ALERT_PCT}% below peak)")
    print(f"  {'Volume':<20}: {volume}")
    print(f"  {'Data Points':<20}: {len(history)}")
    print(f"{C.CYAN}{'─'*55}{C.RESET}")

    if len(history) >= 2:
        recent = [h["price"] for h in history[-5:]]
        trend  = "📈" if recent[-1] > recent[0] else "📉" if recent[-1] < recent[0] else "➡️"
        print(f"  Recent trend ({len(recent)} pts): {trend}  " + "  ".join([f"${p:.2f}" for p in recent]))

    print(f"{C.CYAN}{'─'*55}{C.RESET}")
    print(f"  {C.BOLD}Recommendation:{C.RESET} {rec_color}{C.BOLD}{rec}{C.RESET}")
    print(f"  {rec_color}{rec_msg}{C.RESET}")
    print(f"{C.CYAN}{'═'*55}{C.RESET}")
    print(f"\n  Next check in {CHECK_INTERVAL//60} min  |  Ctrl+C to quit\n")


# ─────────────────────────────────────────────
#  MAIN LOOP
# ─────────────────────────────────────────────
def main():
    print(f"\n{C.BOLD}{C.CYAN}Starting CS2 Skin Price Monitor...{C.RESET}\n")

    history, peak = load_history()

    while True:
        current, volume = fetch_price()

        if current is not None:
            if current > peak:
                peak = current

            history.append({"time": datetime.now().isoformat(), "price": current})
            history = history[-MAX_HISTORY:]
            save_history(history, peak)

            rec, rec_color, rec_msg = get_recommendation(current, peak, history)
            print_dashboard(current, peak, volume, history, rec, rec_color, rec_msg)

            # Plot every check
            plot_chart(history, peak)

            # Sell alert
            drop_pct = ((peak - current) / peak * 100) if peak > 0 else 0
            if drop_pct >= DROP_ALERT_PCT:
                print(f"\n{C.RED}{C.BOLD}🚨 ALERT: Price has dropped {drop_pct:.1f}% from peak! Consider selling! 🚨{C.RESET}\n")
                try:
                    import winsound
                    for _ in range(5):
                        winsound.Beep(1000, 500)
                        time.sleep(0.2)
                except ImportError:
                    pass

        else:
            print(f"{C.YELLOW}Could not fetch price — retrying in {CHECK_INTERVAL}s...{C.RESET}")

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{C.CYAN}Monitor stopped. Goodbye! 👋{C.RESET}\n")