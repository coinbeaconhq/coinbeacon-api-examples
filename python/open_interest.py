"""A coin's open interest across the futures exchanges, and each exchange's share.

Endpoint: GET /public/open-interest/coin/{coin}
Docs:     https://coinbeacon.io/docs/api/open-interest/coin
Run:      python open_interest.py [COIN]      (BTC when you leave it out)
"""

import sys

from coinbeacon import get, run


def main() -> None:
    coin = sys.argv[1].upper() if len(sys.argv) > 1 else "BTC"
    data = get(f"/public/open-interest/coin/{coin}")

    print(f"{data['coin']} open interest: {data['oi']:,.0f} {data['coin']} "
          f"(${data['oiUsd']:,.0f}), {data['ch24h']:+.2f}% in 24 hours\n")
    for venue in data["venues"]:  # biggest first
        print(f"  {venue['venue']:<18} ${venue['oiUsd']:>16,.0f}  {venue['share']:>6.2f}%  "
              f"24h {venue['ch24h']:+.2f}%")


if __name__ == "__main__":
    run(main)
