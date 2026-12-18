"""Run one of the ready-made screens, such as the coins oversold on the 4-hour chart.

Endpoint: GET /public/screener?preset=...
Docs:     https://coinbeacon.io/docs/api/screener/run
Run:      python screener.py [PRESET]      (oversold-4h when you leave it out)

The other presets include volume-surge, near-ath, funding-negative and golden-cross-1d;
GET /public/screener/presets lists them all.
"""

import sys

from coinbeacon import get, run


def number(v) -> str:
    """1,574,090 rather than 1.57409e+06; small numbers to four significant digits."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return str(v)
    return f"{v:,.0f}" if abs(v) >= 1000 else f"{v:.4g}"


def main() -> None:
    preset = sys.argv[1] if len(sys.argv) > 1 else "oversold-4h"
    data = get("/public/screener", {"preset": preset})

    meta = data["meta"]
    print(f"{data['preset']['label']}: {data['preset']['description']}")
    print(f"{meta['matched']} of {meta['universe']} coins match.\n")

    # Each preset adds its own metric columns, such as "rsi@4h", next to the fixed ones.
    fixed = {"base", "name", "logo", "rank", "venue", "symbol", "quote", "price",
             "priceSource", "marketCap", "closedBar"}
    for row in data["rows"]:
        metrics = ", ".join(f"{k} {number(v)}" for k, v in row.items() if k not in fixed and v is not None)
        price = f"${row['price']:g}" if row["price"] is not None else "-"
        print(f"  {row['base']:<10} {price:>14}  {metrics}")


if __name__ == "__main__":
    run(main)
