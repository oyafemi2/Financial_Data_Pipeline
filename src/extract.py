"""
Extraction layer: fetch raw market data from external APIs.

Public API:
    fetch_crypto_prices(coins, vs_currency) -> pd.DataFrame
"""

import logging
import time

import pandas as pd
import requests

logger = logging.getLogger(__name__)

COINGECKO_URL = "https://api.coingecko.com/api/v3/simple/price"
REQUEST_TIMEOUT = 10
MAX_RETRIES = 3
RETRY_BACKOFF_SECONDS = 2


def fetch_crypto_prices(
    coins: tuple[str, ...] = ("bitcoin", "ethereum"),
    vs_currency: str = "usd",
) -> pd.DataFrame:
    """
    Fetch current prices for the given coins.

    Returns a DataFrame with columns: coin, price_usd
    Raises RuntimeError if the API call fails after retries.
    """
    params = {"ids": ",".join(coins), "vs_currencies": vs_currency}
    logger.info("Fetching prices: coins=%s currency=%s", coins, vs_currency)

    last_error: Exception | None = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = requests.get(
                COINGECKO_URL, params=params, timeout=REQUEST_TIMEOUT
            )
            resp.raise_for_status()
            data = resp.json()
            break
        except (requests.RequestException, ValueError) as exc:
            last_error = exc
            logger.warning(
                "Attempt %d/%d failed: %s", attempt, MAX_RETRIES, exc
            )
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_BACKOFF_SECONDS * attempt)
    else:
        raise RuntimeError(
            f"Failed to fetch prices after {MAX_RETRIES} attempts: {last_error}"
        )

    if not data:
        logger.warning("API returned empty payload for coins=%s", coins)
        return pd.DataFrame(columns=["coin", "price_usd"])

    rows = [
        {"coin": coin, "price_usd": price.get(vs_currency)}
        for coin, price in data.items()
    ]
    df = pd.DataFrame(rows)
    logger.info("Fetched %d rows", len(df))
    return df
