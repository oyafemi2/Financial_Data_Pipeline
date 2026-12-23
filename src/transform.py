"""
Transformation layer: clean and enrich raw price data.

Public API:
    clean_prices(df) -> pd.DataFrame
"""

import logging

import pandas as pd

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = {"coin", "price_usd"}


def clean_prices(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean raw price data.

    Rules:
      - Input must contain 'coin' and 'price_usd' columns
      - Drop rows with missing prices
      - Drop rows with non-positive prices
      - Add a UTC fetch timestamp
      - Remove duplicate coins (keep first)

    Returns a new DataFrame; does not mutate the input.
    """
    if df.empty:
        logger.warning("clean_prices received an empty DataFrame")
        return df.copy()

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    before = len(df)

    cleaned = df.dropna(subset=["price_usd"]).copy()
    cleaned = cleaned[cleaned["price_usd"] > 0]
    cleaned = cleaned.drop_duplicates(subset=["coin"], keep="first")

    cleaned["fetched_at"] = pd.Timestamp.now(tz="UTC").isoformat()
    cleaned = cleaned.reset_index(drop=True)

    dropped = before - len(cleaned)
    logger.info("Cleaned data: %d rows in, %d out (%d dropped)",
                before, len(cleaned), dropped)
    return cleaned
