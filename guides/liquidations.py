"""Crypto liquidations on five futures exchanges: the last 24 hours and 7 days.

Saves BTC-liquidations.csv, liquidation-history.csv and liquidations.png.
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


# Totals for the last 24 hours
overview = get("/public/liquidations/overview")

rows = []
for venue in overview["venues"]:
    market = venue["market"]
    if market:  # empty when an exchange has sent nothing
        rows.append((venue["venue"], market["long24h"], market["short24h"]))

totals = pd.DataFrame(rows, columns=["exchange", "longs", "shorts"])
totals = totals.set_index("exchange")
totals.loc["all"] = totals.sum()
print(totals.map("${:,}".format))

# The liquidations of one coin
COIN = "BTC"
CONTRACTS = {
    "binance-futures": f"{COIN}USDT",
    "bybit-futures": f"{COIN}USDT",
    "okx-futures": f"{COIN}-USDT-SWAP",
    "gateio-futures": f"{COIN}_USDT",
    "htx-futures": f"{COIN}-USDT",
}

rows = []
for venue, symbol in CONTRACTS.items():
    data = get(f"/public/liquidations/{symbol}/prints", venue=venue)
    print(venue, symbol, data["count"])
    rows += [{"exchange": venue, **item} for item in data["items"]]

if not rows:
    raise SystemExit(f"No {COIN} liquidations in the last 24 hours")

trades = pd.DataFrame(rows).sort_values("ts")
trades["time"] = pd.to_datetime(trades["ts"], unit="ms").dt.floor("s")
trades["usd"] = trades["notionalUsd"].round().astype(int)
trades = trades[["time", "exchange", "side", "price", "usd"]]
trades.to_csv(f"{COIN}-liquidations.csv", index=False)

print(len(trades), "liquidations saved. The five largest:")
print(trades.nlargest(5, "usd").to_string(index=False))

# Seven days of history
history = get("/public/liquidations/history", range="7d")

longs = pd.DataFrame({v["venue"]: v["long"] for v in history["venues"]})
shorts = pd.DataFrame({v["venue"]: v["short"] for v in history["venues"]})

bars = pd.DataFrame(
    {"longs": longs.sum(axis=1), "shorts": shorts.sum(axis=1)}
)
# Bar 0 begins at "start", and each bar lasts "step" milliseconds
bars.index = pd.to_datetime(
    history["start"] + bars.index * history["step"], unit="ms"
)
bars.to_csv("liquidation-history.csv", index_label="time")

daily = bars.resample("1D").sum()[1:-1]  # whole days only
print(daily.map("${:,}".format))

# A chart of longs and shorts
import matplotlib.pyplot as plt

plt.style.use("dark_background")
plt.rcParams["date.converter"] = "concise"

times, millions = bars.index, bars / 1_000_000
hours = history["step"] // 3_600_000  # how long one bar lasts
width = hours / 24 * 0.75  # in days, with a gap between the bars
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.bar(times, millions["longs"], width, color="#338ced", label="Longs")
ax.bar(times, -millions["shorts"], width, color="#e76624", label="Shorts")
ax.set_title(f"Liquidations of all coins per {hours}h, in millions of dollars")
ax.yaxis.set_major_formatter(lambda value, _: f"{abs(value):g}")
ax.legend()
fig.savefig("liquidations.png", dpi=150, bbox_inches="tight")
