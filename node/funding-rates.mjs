// A coin's funding rate on every exchange that lists it, highest first.
//
// Endpoint: GET /public/funding/coin/{base}
// Docs:     https://coinbeacon.io/docs/api/funding-rates/coin
// Run:      node funding-rates.mjs [COIN]      (BTC when you leave it out)

import { get, run } from './coinbeacon.mjs';

run(async () => {
  const coin = (process.argv[2] ?? 'BTC').toUpperCase();
  const data = await get(`/public/funding/coin/${coin}`);

  // Every rate is per 8 hours, so an exchange that settles hourly compares directly with one that settles every
  // eight hours.
  console.log(`${data.base} funding per 8 hours, on ${data.venues.length} contracts:\n`);
  for (const leg of data.venues) {
    const rate = `${leg.normalizedRate8hPercent.toFixed(4)}%`;
    console.log(
      `  ${leg.exchange.padEnd(18)} ${leg.symbol.padEnd(18)} ${rate.padStart(10)}   settles every ${leg.fundingIntervalHours}h`,
    );
  }

  const spread = data.spread;
  if (spread.spread8hPercent) {
    console.log(
      `\nHighest: ${spread.shortExchange} (${spread.shortRate8hPercent.toFixed(4)}%). ` +
        `Lowest: ${spread.longExchange} (${spread.longRate8hPercent.toFixed(4)}%).`,
    );
    console.log(
      `The gap is ${spread.spread8hPercent.toFixed(4)}% per 8 hours, ${spread.spreadAprPercent.toFixed(1)}% a year.`,
    );
  }
});
