import pandas as pd
import pytest

from src.analytics.metrics import align_prices, compute_metrics


def test_three_series_sorted(prices):
    result = align_prices(prices.iloc[::-1])
    pd.testing.assert_frame_equal(result, prices)


def test_shifted_dates(prices):
    gs = prices["GS"].copy()
    gs.index = pd.to_datetime(["2025-01-03", "2025-01-07", "2025-01-08"])
    shifted = pd.concat([prices.drop(columns="GS"), gs], axis=1)
    result = align_prices(shifted)
    assert result.index.equals(prices.index[1:])
    assert result["GS"].tolist() == [400, 396]


@pytest.mark.parametrize("missing", [float("nan"), 0, -1, float("inf")])
def test_gap_removed_before_returns(prices, missing):
    prices["JPM"] = prices["JPM"].astype(float)
    prices.loc[prices.index[1], "JPM"] = missing
    returns = compute_metrics(prices)["daily_return"]
    assert returns.index.equals(prices.index[[0, 2]])
    assert returns.iloc[-1].tolist() == pytest.approx([3, 4, 5])


def test_base100(prices):
    base = compute_metrics(prices)["base100"]
    assert base.iloc[0].tolist() == [100, 100, 100]
    assert base.iloc[-1].tolist() == pytest.approx([103, 104, 105])


def test_returns_and_spreads(prices):
    metrics = compute_metrics(prices)
    daily = metrics["daily_return"]
    assert daily.iloc[0].isna().all()
    assert daily.iloc[1].tolist() == pytest.approx([10, 10, -1])
    assert daily.iloc[2]["JPM"] == pytest.approx(-12 / 220 * 100)
    assert metrics["cum_return"].iloc[-1].tolist() == pytest.approx([3, 4, 5])
    spread = metrics["spread"]
    assert spread.iloc[1]["GS"] == pytest.approx(-11)
    assert spread.iloc[-1].to_dict() == pytest.approx({"JPM": 1, "GS": 2})


def test_invalid_input(prices):
    with pytest.raises(ValueError, match="Colonnes"):
        align_prices(prices.drop(columns="GS"))
    with pytest.raises(ValueError, match="deux séances"):
        align_prices(prices.iloc[:1])
    with pytest.raises(ValueError, match="uniques"):
        align_prices(pd.concat([prices, prices]))
