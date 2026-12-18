// Candles (OHLCV) for one market, with the last day's change and a simple moving average.
//
// Endpoint: GET /public/ohlcv/{exchange}/{symbol}/{timeframe}
// Docs:     https://coinbeacon.io/docs/api/candles/ohlcv
// Run:      node candles.mjs [SYMBOL] [TIMEFRAME] [EXCHANGE]      (BTCUSDT, 1h, binance)
//
// The price of this call grows with the candles you ask for, so limit asks for no more than the program uses.

import { get, run } from './coinbeacon.mjs';

run(async () => {
  const symbol = (process.argv[2] ?? 'BTCUSDT').toUpperCase();
  const timeframe = process.argv[3] ?? '1h';
  const exchange = process.argv[4] ?? 'binance';
  const data = await get(`/public/ohlcv/${exchange}/${symbol}/${timeframe}`, { limit: 48 });

  const bars = data.bars; // oldest first; the last one is still forming
  if (!bars.length) {
    console.log(`No candles for ${symbol} on ${exchange}.`);
    return;
  }

  console.log(`${data.symbol} on ${data.exchange}, ${data.timeframe} candles (UTC):\n`);
  for (const bar of bars.slice(-6)) {
    const opened = new Date(bar.openTime).toISOString().slice(0, 16).replace('T', ' ');
    console.log(
      `  ${opened}  open ${String(bar.open).padEnd(12)} high ${String(bar.high).padEnd(12)} ` +
        `low ${String(bar.low).padEnd(12)} close ${String(bar.close).padEnd(12)} volume ${bar.volume.toFixed(2)}`,
    );
  }

  const closes = bars.map((bar) => bar.close);
  const last20 = closes.slice(-20);
  const sma20 = last20.reduce((sum, c) => sum + c, 0) / last20.length;
  console.log(`\nLast close ${closes.at(-1)}, 20-candle average ${Number(sma20.toPrecision(8))}.`);
  if (closes.length > 24) {
    const change = (closes.at(-1) / closes.at(-25) - 1) * 100;
    console.log(`Change over the last 24 candles: ${change >= 0 ? '+' : ''}${change.toFixed(2)}%.`);
  }
});
