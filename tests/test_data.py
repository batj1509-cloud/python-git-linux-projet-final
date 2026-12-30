import sys
from unittest.mock import Mock

import pandas as pd
import pytest

from src.data import TICKERS, DataError, load_prices, normalize


@pytest.fixture(autouse=True)
def yahoo(monkeypatch):
    client = Mock()
    monkeypatch.setitem(sys.modules, "yfinance", client)
    return client.download


def test_sample(yahoo):
    df = load_prices()
    yahoo.assert_not_called()
    assert df.attrs["source"] == "ÉCHANTILLON SYNTHÉTIQUE"
    assert tuple(df.columns) == TICKERS
    assert isinstance(df.index, pd.DatetimeIndex)
    assert df.index.is_monotonic_increasing
    assert pd.isna(df.loc["2025-01-06", "JPM"])
    assert len(df.dropna()) == 4


def test_shifted_dates():
    df = load_prices().iloc[::-1]
    df["GS"] = df["GS"].shift(1)
    result = normalize(df)
    assert result.index.is_monotonic_increasing
    assert pd.isna(result.iloc[-1]["GS"])


@pytest.mark.parametrize("kind", ["empty", "duplicate", "missing", "invalid"])
def test_bad_input(kind):
    df = load_prices()
    cases = {
        "empty": df.iloc[:0],
        "duplicate": pd.concat([df, df]),
        "missing": df.drop(columns="GS"),
        "invalid": df.assign(JPM=-1),
    }
    with pytest.raises(DataError):
        normalize(cases[kind])


def test_live(yahoo):
    yahoo.return_value = {"Close": load_prices()}
    result = load_prices("live")
    assert result.attrs["source"] == "LIVE"
    yahoo.assert_called_once_with(
        list(TICKERS),
        period="1y",
        interval="1d",
        auto_adjust=True,
        progress=False,
        timeout=10,
    )


def test_outage(yahoo):
    yahoo.side_effect = TimeoutError()
    with pytest.raises(DataError, match="Yahoo"):
        load_prices("live")


def test_empty_live(yahoo):
    yahoo.return_value = {"Close": pd.DataFrame()}
    with pytest.raises(DataError, match="Yahoo"):
        load_prices("live")


def test_missing_sample(monkeypatch, tmp_path):
    monkeypatch.setattr("src.data.SAMPLE", tmp_path / "missing.csv")
    with pytest.raises(DataError, match="Échantillon"):
        load_prices()
