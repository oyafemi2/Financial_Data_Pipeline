"""Shared fixtures for the test suite."""

import pandas as pd
import pytest


@pytest.fixture
def sample_raw_df():
    """Raw extract output: includes dirty rows the transform must clean."""
    return pd.DataFrame({
        "coin": ["bitcoin", "ethereum", "bitcoin", "solana", "dogecoin"],
        "price_usd": [95000.0, 3400.0, 95000.0, None, -1.0],
    })


@pytest.fixture
def sample_clean_df():
    """Expected output of clean_prices() on sample_raw_df."""
    return pd.DataFrame({
        "coin": ["bitcoin", "ethereum"],
        "price_usd": [95000.0, 3400.0],
    })


@pytest.fixture
def tmp_out_dir(tmp_path):
    """Isolated output directory for load tests."""
    return str(tmp_path / "processed")
