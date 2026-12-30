import pandas as pd
import pytest


@pytest.fixture
def prices():
    """Trois séances synthétiques, sans accès réseau."""
    return pd.DataFrame(
        {"^GSPC": [100, 110, 103], "JPM": [200, 220, 208], "GS": [400, 396, 420]},
        index=pd.to_datetime(["2025-01-02", "2025-01-03", "2025-01-07"]),
    )
