"""Comparaison de deux banques avec le S&P 500 sur les mêmes séances."""

import pandas as pd

TICKERS = ["^GSPC", "JPM", "GS"]


def align_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Garder les dates communes valides du tableau fourni par load_prices."""
    if not prices.columns.is_unique or not set(TICKERS).issubset(prices):
        raise ValueError("Colonnes attendues : ^GSPC, JPM et GS.")
    dates = prices.index
    if not isinstance(dates, pd.DatetimeIndex) or dates.hasnans or not dates.is_unique:
        raise ValueError("Les dates de séance doivent être valides et uniques.")

    data = prices[TICKERS].sort_index()
    valid = (data > 0) & (data < float("inf"))
    common = data.where(valid).dropna()
    if len(common) < 2:
        raise ValueError("Il faut au moins deux séances communes valides.")
    return common


def compute_metrics(prices: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Calculer les rendements en %, les bases et les écarts en points."""
    common = align_prices(prices)
    base100 = common / common.iloc[0] * 100
    cumulative = base100 - 100
    spread = cumulative[["JPM", "GS"]].sub(cumulative["^GSPC"], axis="index")
    return {
        "daily_return": common.pct_change(fill_method=None) * 100,
        "cum_return": cumulative,
        "base100": base100,
        "spread": spread,
    }
