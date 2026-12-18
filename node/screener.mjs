// Run one of the ready-made screens, such as the coins oversold on the 4-hour chart.
//
// Endpoint: GET /public/screener?preset=...
// Docs:     https://coinbeacon.io/docs/api/screener/run
// Run:      node screener.mjs [PRESET]      (oversold-4h when you leave it out)
//
// The other presets include volume-surge, near-ath, funding-negative and golden-cross-1d;
// GET /public/screener/presets lists them all.

import { get, run } from './coinbeacon.mjs';

/** 1,574,090 rather than 1574090.12; small numbers to four significant digits. */
const number = (v) =>
  typeof v !== 'number' ? String(v) : Math.abs(v) >= 1000 ? Math.round(v).toLocaleString('en-US') : String(Number(v.toPrecision(4)));

// Each preset adds its own metric columns, such as "rsi@4h", next to these fixed ones.
const FIXED = new Set(['base', 'name', 'logo', 'rank', 'venue', 'symbol', 'quote', 'price', 'priceSource', 'marketCap', 'closedBar']);

run(async () => {
  const preset = process.argv[2] ?? 'oversold-4h';
  const data = await get('/public/screener', { preset });

  console.log(`${data.preset.label}: ${data.preset.description}`);
  console.log(`${data.meta.matched} of ${data.meta.universe} coins match.\n`);
  for (const row of data.rows) {
    const metrics = Object.entries(row)
      .filter(([k, v]) => !FIXED.has(k) && v !== null)
      .map(([k, v]) => `${k} ${number(v)}`)
      .join(', ');
    const price = row.price === null ? '-' : `$${row.price}`;
    console.log(`  ${row.base.padEnd(10)} ${price.padStart(14)}  ${metrics}`);
  }
});
