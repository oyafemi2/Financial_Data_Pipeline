"""
Quality tests for the Financial Data Pipeline.

Two layers:
  1. Unit tests  — pure logic, no network, deterministic
  2. Integration — exercises extract -> transform -> load against
                   already-generated output in data/processed/

Run:
    pytest tests/ -v
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

# Make src/ importable when pytest is run from the repo root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from extract import fetch_crypto_prices       # noqa: E402
from transform import clean_prices, REQUIRED_COLUMNS  # noqa: E402
from load import save_snapshot                # noqa: E402

LATEST = Path("data/processed/latest.csv")
HISTORY = Path("data/processed/history.csv")


# ---------------------------------------------------------------------------
# 1. Transform — unit tests (no network)
# ---------------------------------------------------------------------------

class TestCleanPrices:
    def test_drops_missing_prices(self, sample_raw_df):
        out = clean_prices(sample_raw_df)
        assert out["price_usd"].notna().all()

    def test_drops_non_positive_prices(self, sample_raw_df):
        out = clean_prices(sample_raw_df)
        assert (out["price_usd"] > 0).all()

    def test_deduplicates_coins(self, sample_raw_df):
        out = clean_prices(sample_raw_df)
        assert out["coin"].is_unique

    def test_keeps_expected_coins(self, sample_raw_df):
        out = clean_prices(sample_raw_df)
        assert set(out["coin"]) == {"bitcoin", "ethereum"}

    def test_adds_utc_timestamp(self, sample_raw_df):
        out = clean_prices(sample_raw_df)
        assert "fetched_at" in out.columns
        assert out["fetched_at"].str.endswith("+00:00").all()

    def test_does_not_mutate_input(self, sample_raw_df):
        before = sample_raw_df.copy()
        clean_prices(sample_raw_df)
        pd.testing.assert_frame_equal(sample_raw_df, before)

    def test_raises_on_missing_columns(self):
        bad = pd.DataFrame({"coin": ["bitcoin"]})
        with pytest.raises(ValueError, match="Missing required columns"):
            clean_prices(bad)

    def test_empty_input_returns_empty(self):
        empty = pd.DataFrame(columns=["coin", "price_usd"])
        out = clean_prices(empty)
        assert out.empty


# ---------------------------------------------------------------------------
# 2. Load — unit tests using tmp_path
# ---------------------------------------------------------------------------

class TestSaveSnapshot:
    def test_writes_latest_and_history(self, sample_clean_df, tmp_out_dir):
        save_snapshot(sample_clean_df, out_dir=tmp_out_dir)
        out = Path(tmp_out_dir)
        assert (out / "latest.csv").exists()
        assert (out / "history.csv").exists()

    def test_history_header_written_once(self, sample_clean_df, tmp_out_dir):
        save_snapshot(sample_clean_df, out_dir=tmp_out_dir)
        save_snapshot(sample_clean_df, out_dir=tmp_out_dir)

        history = pd.read_csv(Path(tmp_out_dir) / "history.csv")
        # 2 runs x 2 rows = 4 data rows, one header
        assert len(history) == 4
        assert list(history.columns) == ["coin", "price_usd", "fetched_at"]

    def test_refuses_empty_dataframe(self, tmp_out_dir):
        empty = pd.DataFrame(columns=["coin", "price_usd", "fetched_at"])
        with pytest.raises(ValueError, match="empty DataFrame"):
            save_snapshot(empty, out_dir=tmp_out_dir)

    def test_latest_is_overwritten(self, sample_clean_df, tmp_out_dir):
        save_snapshot(sample_clean_df, out_dir=tmp_out_dir)
        newer = sample_clean_df.copy()
        newer["price_usd"] = newer["price_usd"] * 2
        save_snapshot(newer, out_dir=tmp_out_dir)

        latest = pd.read_csv(Path(tmp_out_dir) / "latest.csv")
        assert latest["price_usd"].tolist() == [190000.0, 6800.0]


# ---------------------------------------------------------------------------
# 3. Integration — checks on actual pipeline output
# ---------------------------------------------------------------------------

@pytest.mark.integration
class TestPipelineOutput:
    def test_latest_exists(self):
        assert LATEST.exists(), (
            "Run `python src/main.py` before the integration tests"
        )

    def test_latest_no_missing_prices(self):
        df = pd.read_csv(LATEST)
        assert df["price_usd"].notna().all()

    def test_latest_prices_positive(self):
        df = pd.read_csv(LATEST)
        assert (df["price_usd"] > 0).all()

    def test_latest_no_duplicate_coins(self):
        df = pd.read_csv(LATEST)
        assert df["coin"].is_unique

    def test_latest_has_required_columns(self):
        df = pd.read_csv(LATEST)
        assert {"coin", "price_usd", "fetched_at"}.issubset(df.columns)

    def test_history_has_header_once(self):
        lines = HISTORY.read_text().splitlines()
        headers = [i for i, line in enumerate(lines) if line.startswith("coin,")]
        assert len(headers) == 1, "history.csv should have exactly one header"


# ---------------------------------------------------------------------------
# 4. Extract — network test, opt-in only
# ---------------------------------------------------------------------------

@pytest.mark.network
def test_extract_returns_dataframe():
    """
    Hits the live CoinGecko API. Skipped by default.

    Run with: pytest -m network tests/
    """
    df = fetch_crypto_prices(coins=("bitcoin",))
    assert not df.empty
    assert set(df.columns) == {"coin", "price_usd"}
    assert (df["price_usd"] > 0).all()
