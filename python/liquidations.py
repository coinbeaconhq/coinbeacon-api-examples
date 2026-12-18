"""The largest of the latest liquidations on Binance futures, and which side they hit.

Endpoint: GET /public/liquidations/tape
Docs:     https://coinbeacon.io/docs/api/liquidations/tape
Run:      python liquidations.py [HOW_MANY]      (10 when you leave it out)
"""

import sys
from datetime import datetime, timezone

from coinbeacon import get, run


def main() -> None:
    top = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    data = get("/public/liquidations/tape")
    prints = data["items"]  # newest first, up to 200
    if not prints:
        print("No liquidations on the tape right now.")
        return

    oldest = datetime.fromtimestamp(min(p["ts"] for p in prints) / 1000, timezone.utc)
    longs = sum(p["notionalUsd"] for p in prints if p["side"] == "long")
    shorts = sum(p["notionalUsd"] for p in prints if p["side"] == "short")
    print(f"{len(prints)} liquidations since {oldest:%H:%M:%S} UTC: "
          f"longs ${longs:,.0f}, shorts ${shorts:,.0f}\n")

    print(f"The {min(top, len(prints))} largest:")
    for p in sorted(prints, key=lambda p: p["notionalUsd"], reverse=True)[:top]:
        when = datetime.fromtimestamp(p["ts"] / 1000, timezone.utc)
        print(f"  {when:%H:%M:%S}  {p['symbol']:<16} {p['side']:<6} "
              f"${p['notionalUsd']:>12,.0f}  at {p['price']:g}")


if __name__ == "__main__":
    run(main)
