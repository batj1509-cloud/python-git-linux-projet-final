"""Acquisition de clôtures ajustées sans alignement implicite."""

import logging
from pathlib import Path

import pandas as pd

TICKERS = ("^GSPC", "JPM", "GS")
SAMPLE = Path(__file__).resolve().parents[2] / "data/fixtures/prices.csv"


class DataError(ValueError):
    """Message affichable dans le dashboard."""


def normalize(prices):
    if (
        not isinstance(prices, pd.DataFrame)
        or not prices.columns.is_unique
        or not set(TICKERS).issubset(prices)
    ):
        raise DataError("Séries attendues : ^GSPC, JPM et GS.")
    frame = prices.loc[:, list(TICKERS)].copy()
    dates = pd.to_datetime(frame.index, errors="coerce")
    if dates.isna().any() or pd.api.types.is_numeric_dtype(frame.index):
        raise DataError("Dates invalides.")
    frame.index = dates.tz_localize(None).normalize().rename("Date")
    if not frame.index.is_unique:
        raise DataError("Dates en double.")
    frame = frame.sort_index().apply(pd.to_numeric, errors="coerce").astype(float)
    frame = frame.where((frame > 0) & (frame < float("inf")))
    if frame.isna().any().any():
        logging.getLogger(__name__).warning(
            "Clôtures absentes ou invalides : %s", frame.isna().sum().to_dict()
        )
    if len(frame.dropna()) < 2:
        raise DataError("Il faut au moins deux séances communes valides.")
    return frame


def load_prices(mode="sample"):
    if mode == "sample":
        try:
            raw = pd.read_csv(SAMPLE, index_col="Date")
        except (OSError, ValueError) as exc:
            raise DataError("Échantillon absent ou illisible.") from exc
    elif mode == "live":
        import yfinance as yf

        try:
            raw = yf.download(
                list(TICKERS),
                period="1y",
                interval="1d",
                auto_adjust=True,
                progress=False,
                timeout=10,
            )["Close"]
        except Exception as exc:
            raise DataError(
                "Yahoo Finance indisponible ou réponse incomplète."
            ) from exc
    else:
        raise DataError("Choisir sample ou live.")
    if mode == "live" and raw.empty:
        raise DataError("Yahoo Finance ne renvoie aucune séance.")
    frame = normalize(raw)
    frame.attrs["source"] = "LIVE" if mode == "live" else "ÉCHANTILLON SYNTHÉTIQUE"
    return frame
