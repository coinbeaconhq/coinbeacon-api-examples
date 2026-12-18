// The one helper the examples share: a GET request to the CoinBeacon API.
//
// It reads your key from the COINBEACON_API_KEY environment variable, sends it in the X-API-Key header, and turns
// an error answer into a readable message. Copy it into your own project, or call fetch() yourself: there is nothing
// more to it. Server-side only: the API refuses requests from web pages on other sites.

export const API_BASE = 'https://api.coinbeacon.io';
const KEY_PAGE = 'https://app.coinbeacon.io/developer';

/** An answer that is not 2xx: its status, the API's message, and Retry-After if sent. */
export class ApiError extends Error {
  constructor(status, message, retryAfter) {
    super(`${status}: ${message}`);
    this.status = status;
    this.retryAfter = retryAfter;
  }
}

/** GET one endpoint, such as '/public/funding/coin/BTC', and return its JSON. */
export async function get(path, params = {}) {
  const key = (process.env.COINBEACON_API_KEY ?? '').trim();
  if (!key) {
    console.error(`Set COINBEACON_API_KEY first. Create a free key on the API page: ${KEY_PAGE}`);
    process.exit(1);
  }

  const query = new URLSearchParams(params).toString();
  const response = await fetch(`${API_BASE}${path}${query ? `?${query}` : ''}`, {
    headers: { 'X-API-Key': key },
    signal: AbortSignal.timeout(30_000),
  });
  if (!response.ok) {
    const text = await response.text();
    let message = text;
    try {
      const body = JSON.parse(text);
      message = Array.isArray(body.message) ? body.message.join('; ') : (body.message ?? text);
    } catch {
      // Not JSON: keep the text.
    }
    throw new ApiError(response.status, message, response.headers.get('retry-after'));
  }

  // Every keyed answer carries your balance, so you never have to guess what is left.
  const left = response.headers.get('x-credits-remaining');
  if (left !== null) console.error(`(credits left today: ${left})`);
  return response.json();
}

/** Run an example, printing an API error as one line instead of a stack trace. */
export function run(main) {
  main().catch((error) => {
    if (!(error instanceof ApiError)) throw error;
    const hint = error.retryAfter ? ` Try again in ${error.retryAfter} s.` : '';
    console.error(`CoinBeacon API error ${error.message}.${hint}`);
    process.exitCode = 1;
  });
}
