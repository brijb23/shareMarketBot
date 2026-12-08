"""Small helpers for normalizing market data returned by yfinance."""

import pandas as pd


def flatten_yfinance_columns(data):
    """Flatten yfinance MultiIndex columns, preferring the price-field level."""
    if isinstance(data.columns, pd.MultiIndex):
        close_levels = [
            level
            for level in range(data.columns.nlevels)
            if "Close" in data.columns.get_level_values(level)
        ]
        if close_levels:
            data.columns = data.columns.get_level_values(close_levels[0])
        else:
            data.columns = [
                "_".join(str(part) for part in column if str(part))
                for column in data.columns
            ]
    return data


def yfinance_dividend_yield_percent(value):
    """Return yfinance 0.2.66 dividendYield unchanged; it is already percent."""
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None
