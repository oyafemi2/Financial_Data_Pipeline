"""
Load layer: persist processed data to CSV files.

Public API:
    save_snapshot(df, out_dir) -> None
"""

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


def save_snapshot(df: pd.DataFrame, out_dir: str = "data/processed") -> None:
    """
    Write the latest snapshot and append to the history file.

    Files written:
      - <out_dir>/latest.csv   (overwritten each run)
      - <out_dir>/history.csv  (appended each run)

    Raises ValueError if df is empty — writing an empty snapshot
    would look like success but contain nothing.
    """
    if df.empty:
        raise ValueError("Refusing to save an empty DataFrame")

    path = Path(out_dir)
    path.mkdir(parents=True, exist_ok=True)

    latest = path / "latest.csv"
    history = path / "history.csv"

    df.to_csv(latest, index=False)
    logger.info("Wrote latest snapshot: %s (%d rows)", latest, len(df))

    history_exists = history.exists()
    df.to_csv(history, mode="a", header=not history_exists, index=False)
    logger.info("Appended to history: %s (header_written=%s)",
                history, not history_exists)
