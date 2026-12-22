"""A coin's open interest on eight exchanges, and 30 days beside the price.

Saves BTC-open-interest.csv and BTC-open-interest.png.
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


# Open interest by exchange
COIN = "BTC"
coin = get(f"/public/open-interest/coin/{COIN}")

now = pd.DataFrame(coin["venues"])[["venue", "oi", "share", "ch24h"]]
now.columns = ["exchange", "coins", "share %", "24h %"]
print(now.astype({"coins": int}).to_string(index=False))
print(f"\nTotal: {coin['oi']:,} {COIN}, worth ${coin['oiUsd']:,}")

# 30 days of history
history = get(f"/public/open-interest/coin/{COIN}/history", range="30d")
points = history["points"]

times = pd.to_datetime([p["t"] for p in points], unit="ms")
parts = pd.DataFrame(
    [p.get("parts") or p["v"] for p in points], index=times
)
# Add up only what is there in every bar, so nothing joins halfway
complete = parts.dropna(axis="columns")

data = pd.DataFrame({"price": [p["p"] for p in points]}, index=times)
data["oi"] = complete.sum(axis=1)
data.to_csv(f"{COIN}-open-interest.csv", index_label="time")

print(len(data), "bars saved. In the total:")
print(", ".join(complete.columns))
print(len(parts.columns) - len(complete.columns), "series began later")

# Open interest and the price
# A bar holds the reading at its start, so a day runs midnight to midnight
midnight = data[data.index.hour == 0]
change = (midnight.shift(-1) / midnight - 1).dropna() * 100

change.columns = ["price %", "oi %"]
change["positions"] = change["oi %"].gt(0).map(
    {True: "opened", False: "closed"}
)
print(change.tail(7).round(2))

# The chart
import matplotlib.pyplot as plt

plt.style.use("dark_background")
plt.rcParams["date.converter"] = "concise"

fig, (top, bottom) = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
top.plot(data.index, data["price"], color="lightgray")
top.set_title(f"{COIN} price, in dollars")
bottom.plot(data.index, data["oi"], color="#338ced")
bottom.set_title(f"{COIN} open interest, in coins")
for ax in (top, bottom):
    ax.yaxis.set_major_formatter("{x:,g}")
fig.tight_layout()
fig.savefig(f"{COIN}-open-interest.png", dpi=150)
