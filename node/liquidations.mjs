// The largest of the latest liquidations on Binance futures, and which side they hit.
//
// Endpoint: GET /public/liquidations/tape
// Docs:     https://coinbeacon.io/docs/api/liquidations/tape
// Run:      node liquidations.mjs [HOW_MANY]      (10 when you leave it out)

import { get, run } from './coinbeacon.mjs';

const usd = (n) => `$${Math.round(n).toLocaleString('en-US')}`;
const time = (ms) => new Date(ms).toISOString().slice(11, 19);

run(async () => {
  const top = Number(process.argv[2] ?? 10);
  const data = await get('/public/liquidations/tape');
  const prints = data.items; // newest first, up to 200
  if (!prints.length) {
    console.log('No liquidations on the tape right now.');
    return;
  }

  const oldest = Math.min(...prints.map((p) => p.ts));
  const total = (side) => prints.filter((p) => p.side === side).reduce((sum, p) => sum + p.notionalUsd, 0);
  console.log(
    `${prints.length} liquidations since ${time(oldest)} UTC: longs ${usd(total('long'))}, shorts ${usd(total('short'))}\n`,
  );

  console.log(`The ${Math.min(top, prints.length)} largest:`);
  for (const p of [...prints].sort((a, b) => b.notionalUsd - a.notionalUsd).slice(0, top)) {
    console.log(`  ${time(p.ts)}  ${p.symbol.padEnd(16)} ${p.side.padEnd(6)} ${usd(p.notionalUsd).padStart(13)}  at ${p.price}`);
  }
});
