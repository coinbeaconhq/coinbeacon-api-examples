"""Crypto funding rates of eight exchanges, on one 8-hour basis.

Saves funding-gaps.csv, ONDO-funding.csv and ONDO-funding.png.
Needs an API key in the environment variable COINBEACON_API_KEY.
"""
import os

import pandas as pd
import requests

API = "https://api.coinbeacon.io"
HEADERS = {"X-API-Key": os.environ["COINBEACON_API_KEY"]}


def get(path, **params):
    response = requests.get(
        API + path, params=params, headers=HEADERS, timeout=30
    )
    response.raise_for_status()
    return response.json()


# One coin on every exchange
COIN = "ONDO"
coin = get(f"/public/funding/coin/{COIN}")

rates = pd.DataFrame(coin["venues"]).rename(
    columns={
        "fundingIntervalHours": "hours",
        "ratePercent": "each time %",
        "normalizedRate8hPercent": "per 8h %",
    }
)
columns = ["exchange", "symbol", "hours", "each time %", "per 8h %"]
print(rates[columns].round(4).to_string(index=False))

# The widest gaps between exchanges
coins = get("/public/funding/spread")["spreads"]

rows = []
for item in coins:
    # The USDT contract of each exchange, if anything is paid there now
    legs = [
        leg
        for leg in item["venues"]
        if leg["symbol"].endswith("USDT") and leg["ratePercent"] != 0
    ]
    if len(legs) < 4:
        continue
    high, low = legs[0], legs[-1]  # sorted, highest rate first
    rows.append(
        {
            "coin": item["baseAsset"],
            "high %": high["normalizedRate8hPercent"],
            "high on": high["exchange"],
            "low %": low["normalizedRate8hPercent"],
            "low on": low["exchange"],
        }
    )

gaps = pd.DataFrame(rows)
gaps["gap %"] = gaps["high %"] - gaps["low %"]
gaps = gaps.sort_values("gap %", ascending=False)
gaps.to_csv("funding-gaps.csv", index=False)

print(len(gaps), "coins compared. The ten widest gaps, per 8 hours:")
print(gaps.head(10).round(4).to_string(index=False))

# 30 days of one coin's rate
exchange = coin["history"]["exchange"]
points = pd.DataFrame(coin["history"]["points"])
times = pd.to_datetime(points["timestamp"], unit="ms").dt.floor("s")
history = points["normalizedRate8hPercent"].set_axis(times)
history.to_csv(f"{COIN}-funding.csv", index_label="time", header=["per 8h %"])

days = (history.index[-1] - history.index[0]) / pd.Timedelta("1D")
total = history.mean() * days * 3  # three 8-hour periods a day
print(f"{len(history)} readings from {exchange}")
print(f"Average rate per 8 hours: {history.mean():.4f}%")
print(f"Funding over {days:.0f} days: about {total:.1f}%")

# The chart
import matplotlib.pyplot as plt

plt.style.use("dark_background")
plt.rcParams["date.converter"] = "concise"

fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(history.index, history, color="#338ced")
ax.axhline(0, color="gray", linewidth=0.8)
ax.set_title(f"{COIN} funding rate on {exchange}, percent per 8 hours")
fig.savefig(f"{COIN}-funding.png", dpi=150, bbox_inches="tight")
