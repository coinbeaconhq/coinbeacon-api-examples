"""Candles (OHLCV) for one market, with the last day's change and a simple moving average.

Endpoint: GET /public/ohlcv/{exchange}/{symbol}/{timeframe}
Docs:     https://coinbeacon.io/docs/api/candles/ohlcv
Run:      python candles.py [SYMBOL] [TIMEFRAME] [EXCHANGE]      (BTCUSDT, 1h, binance)

The price of this call grows with the candles you ask for, so limit asks for no more
than the program uses.
"""

import sys
from datetime import datetime, timezone

from coinbeacon import get, run


def main() -> None:
    symbol = sys.argv[1].upper() if len(sys.argv) > 1 else "BTCUSDT"
    timeframe = sys.argv[2] if len(sys.argv) > 2 else "1h"
    exchange = sys.argv[3] if len(sys.argv) > 3 else "binance"
    data = get(f"/public/ohlcv/{exchange}/{symbol}/{timeframe}", {"limit": 48})

    bars = data["bars"]  # oldest first; the last one is still forming
    if not bars:
        print(f"No candles for {symbol} on {exchange}.")
        return

    print(f"{data['symbol']} on {data['exchange']}, {data['timeframe']} candles (UTC):\n")
    for bar in bars[-6:]:
        opened = datetime.fromtimestamp(bar["openTime"] / 1000, timezone.utc)
        print(f"  {opened:%Y-%m-%d %H:%M}  open {bar['open']:<12g} high {bar['high']:<12g} "
              f"low {bar['low']:<12g} close {bar['close']:<12g} volume {bar['volume']:,.2f}")

    closes = [bar["close"] for bar in bars]
    sma20 = sum(closes[-20:]) / len(closes[-20:])
    print(f"\nLast close {closes[-1]:g}, 20-candle average {sma20:g}.")
    if len(closes) > 24:
        change = (closes[-1] / closes[-25] - 1) * 100
        print(f"Change over the last 24 candles: {change:+.2f}%.")


if __name__ == "__main__":
    run(main)
