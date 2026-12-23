import pandas as pd
import pytest

@pytest.fixture
def sample_raw_df():
    return pd.DataFrame({
        "coin": ["bitcoin", "ethereum", "bitcoin"],
        "price_usd": [95000.0, 3400.0, 95000.0],
    })
