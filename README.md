# CoinBeacon API examples

Short Python and Node.js programs for the [CoinBeacon API](https://coinbeacon.io/docs/api): crypto funding rates,
liquidations, open interest, screeners, chart patterns and candles, as JSON.

Each program in `python` and `node` makes one request and prints a readable answer. They are small on purpose, so you
can copy one into your own code and change it. The three in `guides` are [longer](#longer-programs): they save the data
as CSV files and draw a chart.

## Before you start

1. Create a free API key on the [API page](https://app.coinbeacon.io/developer). You sign in with a verified email
   address, name the key and copy it. The full key is shown once.
2. Put the key in your environment, never in your code:

   ```bash
   export COINBEACON_API_KEY="cb_live_..."          # macOS and Linux
   ```

   ```powershell
   $env:COINBEACON_API_KEY = "cb_live_..."          # Windows PowerShell
   ```

The API is server-side only. Run these on your computer or your server: a request from a web page on another site
is refused.

## Python

Python 3.10 or newer, with requests.

```bash
cd python
pip install -r requirements.txt
python funding_rates.py BTC
```

## Node.js

Node.js 22 or newer. No packages to install.

```bash
cd node
node funding-rates.mjs BTC
```

## The examples

| What it prints | Python | Node.js | Endpoint |
| --- | --- | --- | --- |
| A coin's funding rate on every exchange, highest first | [funding_rates.py](python/funding_rates.py) | [funding-rates.mjs](node/funding-rates.mjs) | [GET /public/funding/coin/{base}](https://coinbeacon.io/docs/api/funding-rates/coin) |
| The largest of the latest liquidations on Binance futures | [liquidations.py](python/liquidations.py) | [liquidations.mjs](node/liquidations.mjs) | [GET /public/liquidations/tape](https://coinbeacon.io/docs/api/liquidations/tape) |
| A coin's open interest on each futures exchange | [open_interest.py](python/open_interest.py) | [open-interest.mjs](node/open-interest.mjs) | [GET /public/open-interest/coin/{coin}](https://coinbeacon.io/docs/api/open-interest/coin) |
| A ready-made screen, such as coins oversold on the 4-hour chart | [screener.py](python/screener.py) | [screener.mjs](node/screener.mjs) | [GET /public/screener](https://coinbeacon.io/docs/api/screener/run) |
| Chart patterns on an exchange: wedges, triangles, flags | [chart_patterns.py](python/chart_patterns.py) | [chart-patterns.mjs](node/chart-patterns.mjs) | [GET /public/detectors/patterns](https://coinbeacon.io/docs/api/price-action/chart-patterns) |
| Candles for one market, with a moving average | [candles.py](python/candles.py) | [candles.mjs](node/candles.mjs) | [GET /public/ohlcv/{exchange}/{symbol}/{timeframe}](https://coinbeacon.io/docs/api/candles/ohlcv) |

All of them share one small helper, `coinbeacon.py` or `coinbeacon.mjs`: it sends your key in the `X-API-Key`
header and turns an error into one readable line. After each call it prints the credits you have left today, which
the API sends with every answer.

## Longer programs

Three Python programs that make two to seven requests each. They need Python 3.10 or newer, with requests, pandas and
matplotlib.

```bash
cd guides
pip install -r requirements.txt
python liquidations.py
```

| What it saves | Program | Endpoints |
| --- | --- | --- |
| Bitcoin's liquidations of the last 24 hours on five exchanges, and seven days of totals for all coins, with a chart of longs and shorts | [liquidations.py](guides/liquidations.py) | [all exchanges](https://coinbeacon.io/docs/api/liquidations/all-exchanges), [one contract](https://coinbeacon.io/docs/api/liquidations/prints), [history](https://coinbeacon.io/docs/api/liquidations/history) |
| The widest gaps in funding rates between eight exchanges, and 30 days of one coin's rate, with a chart | [funding_rates.py](guides/funding_rates.py) | [one coin](https://coinbeacon.io/docs/api/funding-rates/coin), [the gaps](https://coinbeacon.io/docs/api/funding-rates/spreads) |
| Bitcoin's open interest on eight exchanges, and 30 days of it beside the price, with a chart | [open_interest.py](guides/open_interest.py) | [one coin](https://coinbeacon.io/docs/api/open-interest/coin), [its history](https://coinbeacon.io/docs/api/open-interest/coin-history) |

Change `COIN` in a program for another coin.

## About the endpoints

Each endpoint's page lists its parameters, a real answer, every field, and what a call costs. The whole API is also
one file, [openapi.json](https://coinbeacon.io/openapi.json) (OpenAPI 3.0), which Postman, Insomnia and code
generators can import.

## Good to know

- Every call costs credits, and your plan sets how many you have a day. A refused call (401, 403 or 429) costs
  nothing. See [credits and limits](https://coinbeacon.io/docs/api#rate-limits).
- On the free plan the API is for non-commercial use: personal projects, research and your own tools. Commercial use
  needs a paid plan. See [plans and pricing](https://coinbeacon.io/docs/api#pricing).
- Credit the data sources where you show their data, and do not resell access or republish the data in bulk. The
  [API terms](https://coinbeacon.io/terms/api) say this in full.
- Every error has a JSON body whose `message` says what went wrong. A 429 carries `Retry-After`.

## License

The code in this repository is under the [MIT license](LICENSE). The data the API returns is covered by the
[API terms](https://coinbeacon.io/terms/api).
