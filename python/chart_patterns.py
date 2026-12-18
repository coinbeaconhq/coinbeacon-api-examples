"""Chart patterns found on an exchange: wedges, triangles, flags and the rest, strongest first.

Endpoint: GET /public/detectors/patterns
Docs:     https://coinbeacon.io/docs/api/price-action/chart-patterns
Run:      python chart_patterns.py [TIMEFRAME] [EXCHANGE]      (4h and binance when you leave them out)
"""

import sys

from coinbeacon import get, run


def main() -> None:
    timeframe = sys.argv[1] if len(sys.argv) > 1 else "4h"
    exchange = sys.argv[2] if len(sys.argv) > 2 else "binance"
    data = get("/public/detectors/patterns", {"exchange": exchange, "timeframe": timeframe})

    print(f"{data['total']} chart patterns on {data['exchange']}, {data['timeframe']} chart. "
          f"The first 15:\n")
    for row in data["items"][:15]:
        pattern = row["item"]
        price = f"{row['price']:g}" if row["price"] is not None else "-"
        print(f"  {row['symbol']:<16} {pattern['type']:<32} {pattern['direction']:<7} "
              f"{pattern.get('status', ''):<10} price {price}")


if __name__ == "__main__":
    run(main)
