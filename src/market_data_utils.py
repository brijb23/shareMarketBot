"""Small helpers for normalizing market data returned by yfinance."""

from datetime import datetime, time
from zoneinfo import ZoneInfo

import pandas as pd

NSE_TIMEZONE = ZoneInfo("Asia/Kolkata")


def drop_partial_today_candle(data, now=None):
    """Drop today's daily candle while the NSE session is still in progress."""
    if data is None or data.empty:
        return data
    timestamp = pd.Timestamp(now) if now is not None else pd.Timestamp(datetime.now(NSE_TIMEZONE))
    if timestamp.tzinfo is None:
        timestamp = timestamp.tz_localize(NSE_TIMEZONE)
    else:
        timestamp = timestamp.tz_convert(NSE_TIMEZONE)
    session_active = (
        timestamp.weekday() < 5
        and time(9, 15) <= timestamp.time().replace(tzinfo=None) < time(15, 30)
    )
    if not session_active:
        return data

    index = pd.DatetimeIndex(pd.to_datetime(data.index))
    if index.tz is not None:
        index = index.tz_convert(NSE_TIMEZONE)
    keep = index.date < timestamp.date()
    return data.loc[keep].copy()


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
