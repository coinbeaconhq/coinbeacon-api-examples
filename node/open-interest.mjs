// A coin's open interest across the futures exchanges, and each exchange's share.
//
// Endpoint: GET /public/open-interest/coin/{coin}
// Docs:     https://coinbeacon.io/docs/api/open-interest/coin
// Run:      node open-interest.mjs [COIN]      (BTC when you leave it out)

import { get, run } from './coinbeacon.mjs';

const usd = (n) => `$${Math.round(n).toLocaleString('en-US')}`;
const pct = (n) => `${n >= 0 ? '+' : ''}${n.toFixed(2)}%`;

run(async () => {
  const coin = (process.argv[2] ?? 'BTC').toUpperCase();
  const data = await get(`/public/open-interest/coin/${coin}`);

  console.log(
    `${data.coin} open interest: ${Math.round(data.oi).toLocaleString('en-US')} ${data.coin} (${usd(data.oiUsd)}), ` +
      `${pct(data.ch24h)} in 24 hours\n`,
  );
  for (const venue of data.venues) {
    // biggest first
    console.log(
      `  ${venue.venue.padEnd(18)} ${usd(venue.oiUsd).padStart(17)}  ${venue.share.toFixed(2).padStart(6)}%  24h ${pct(venue.ch24h)}`,
    );
  }
});
