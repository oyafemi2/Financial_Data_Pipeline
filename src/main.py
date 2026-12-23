"""
Entry point for the Financial Data Pipeline.

Orchestrates the ETL flow:
    extract -> transform -> load

Run locally:
    python src/main.py

Exit codes:
    0 = success
    1 = pipeline failure (exception raised)
"""

import logging
import sys
from pathlib import Path

from extract import fetch_crypto_prices
from transform import clean_prices
from load import save_snapshot

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
COINS = ("bitcoin", "ethereum")
VS_CURRENCY = "usd"
OUTPUT_DIR = Path("data/processed")


def run_pipeline() -> int:
    """Execute the full ETL pipeline. Returns number of rows processed."""
    logger.info("Starting pipeline: coins=%s currency=%s", COINS, VS_CURRENCY)

    # 1. Extract
    logger.info("Step 1/3: Extracting prices from CoinGecko...")
    raw_df = fetch_crypto_prices(coins=COINS, vs_currency=VS_CURRENCY)
    if raw_df.empty:
        raise ValueError("Extraction returned no data")
    logger.info("Extracted %d rows", len(raw_df))

    # 2. Transform
    logger.info("Step 2/3: Cleaning and transforming data...")
    clean_df = clean_prices(raw_df)
    if clean_df.empty:
        raise ValueError("All rows were dropped during cleaning")
    logger.info("Transformed data: %d rows remain", len(clean_df))

    # 3. Load
    logger.info("Step 3/3: Saving to %s...", OUTPUT_DIR)
    save_snapshot(clean_df, out_dir=str(OUTPUT_DIR))
    logger.info("Data saved successfully")

    return len(clean_df)


def main() -> int:
    """Wrap run_pipeline with error handling and exit codes."""
    try:
        rows = run_pipeline()
        logger.info("Pipeline completed successfully (%d rows)", rows)
        return 0
    except Exception as exc:  # noqa: BLE001
        logger.error("Pipeline failed: %s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
