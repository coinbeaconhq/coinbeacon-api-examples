"""A coin's funding rate on every exchange that lists it, highest first.

Endpoint: GET /public/funding/coin/{base}
Docs:     https://coinbeacon.io/docs/api/funding-rates/coin
Run:      python funding_rates.py [COIN]      (BTC when you leave it out)
"""

import sys

from coinbeacon import get, run


def main() -> None:
    coin = sys.argv[1].upper() if len(sys.argv) > 1 else "BTC"
    data = get(f"/public/funding/coin/{coin}")

    # Every rate is per 8 hours, so an exchange that settles hourly compares directly
    # with one that settles every eight hours.
    print(f"{data['base']} funding per 8 hours, on {len(data['venues'])} contracts:\n")
    for leg in data["venues"]:
        rate = leg["normalizedRate8hPercent"]
        every = f"settles every {leg['fundingIntervalHours']:g}h"
        print(f"  {leg['exchange']:<18} {leg['symbol']:<18} {rate:>9.4f}%   {every}")

    spread = data["spread"]
    if spread.get("spread8hPercent"):
        print(
            f"\nHighest: {spread['shortExchange']} ({spread['shortRate8hPercent']:.4f}%). "
            f"Lowest: {spread['longExchange']} ({spread['longRate8hPercent']:.4f}%)."
        )
        print(
            f"The gap is {spread['spread8hPercent']:.4f}% per 8 hours, "
            f"{spread['spreadAprPercent']:.1f}% a year."
        )


if __name__ == "__main__":
    run(main)
