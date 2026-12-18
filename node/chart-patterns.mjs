// Chart patterns found on an exchange: wedges, triangles, flags and the rest, strongest first.
//
// Endpoint: GET /public/detectors/patterns
// Docs:     https://coinbeacon.io/docs/api/price-action/chart-patterns
// Run:      node chart-patterns.mjs [TIMEFRAME] [EXCHANGE]      (4h and binance when you leave them out)

import { get, run } from './coinbeacon.mjs';

run(async () => {
  const timeframe = process.argv[2] ?? '4h';
  const exchange = process.argv[3] ?? 'binance';
  const data = await get('/public/detectors/patterns', { exchange, timeframe });

  console.log(`${data.total} chart patterns on ${data.exchange}, ${data.timeframe} chart. The first 15:\n`);
  for (const row of data.items.slice(0, 15)) {
    const pattern = row.item;
    const price = row.price === null ? '-' : row.price;
    console.log(
      `  ${row.symbol.padEnd(16)} ${pattern.type.padEnd(32)} ${pattern.direction.padEnd(7)} ${(pattern.status ?? '').padEnd(10)} price ${price}`,
    );
  }
});
