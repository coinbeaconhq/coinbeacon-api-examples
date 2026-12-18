"""The one helper the examples share: a GET request to the CoinBeacon API.

It reads your key from the COINBEACON_API_KEY environment variable, sends it in the
X-API-Key header, and turns an error answer into a readable message. Copy it into your
own project, or call requests yourself: there is nothing more to it.
"""

import os
import sys

import requests

API_BASE = "https://api.coinbeacon.io"
KEY_PAGE = "https://app.coinbeacon.io/developer"


class ApiError(Exception):
    """An answer that is not 2xx: its status, the API's message, and Retry-After if sent."""

    def __init__(self, status: int, message: str, retry_after: str | None = None):
        super().__init__(f"{status}: {message}")
        self.status = status
        self.message = message
        self.retry_after = retry_after


def get(path: str, params: dict | None = None):
    """GET one endpoint, such as "/public/funding/coin/BTC", and return its JSON."""
    key = os.environ.get("COINBEACON_API_KEY", "").strip()
    if not key:
        sys.exit(f"Set COINBEACON_API_KEY first. Create a free key on the API page: {KEY_PAGE}")

    response = requests.get(
        API_BASE + path,
        params=params,
        headers={"X-API-Key": key},
        timeout=30,
    )
    if not response.ok:
        try:
            message = response.json().get("message", response.text)
        except ValueError:
            message = response.text
        if isinstance(message, list):
            message = "; ".join(map(str, message))
        raise ApiError(response.status_code, message, response.headers.get("Retry-After"))

    # Every keyed answer carries your balance, so you never have to guess what is left.
    left = response.headers.get("X-Credits-Remaining")
    if left is not None:
        print(f"(credits left today: {left})", file=sys.stderr)
    return response.json()


def run(main) -> None:
    """Run an example, printing an API error as one line instead of a traceback."""
    try:
        main()
    except ApiError as error:
        hint = f" Try again in {error.retry_after} s." if error.retry_after else ""
        sys.exit(f"CoinBeacon API error {error}.{hint}")
