"""Synthetic CSV and fundamental-data regression tests for Phase 2."""

import logging

import pandas as pd

import populate_fundamentals
import nifty50_weekly_integrated_analysis as integrated_module
from nifty50_weekly_integrated_analysis import IntegratedDataFetcher


def test_d1_profit_margin_is_saved_and_loaded_from_csv(monkeypatch, tmp_path):
    class SyntheticTicker:
        info = {"profitMargins": 0.125}
        financials = pd.DataFrame()
        cashflow = pd.DataFrame()

    monkeypatch.setattr(populate_fundamentals.yf, "Ticker", lambda ticker: SyntheticTicker())
    generated = populate_fundamentals.fetch_fundamental_data("SYNTH.NS")
    assert generated["net_profit_margin"] == 12.5

    pd.DataFrame([{
        "symbol": "SYNTH.NS",
        "date": "2026-01-01",
        "net_profit_margin": generated["net_profit_margin"],
        "roe": 20,
        "roce": 20,
        "debt_to_equity": 0.2,
        "revenue_cagr": 15,
        "profit_cagr": 12,
        "dividend_yield": 1.5,
        "pe_ratio": 20,
        "pb_ratio": 2,
    }]).to_csv(tmp_path / "SYNTH.NS.csv", index=False)
    monkeypatch.setattr(integrated_module.Config, "FUNDAMENTAL_DATA_DIR", tmp_path)

    loaded = IntegratedDataFetcher(logging.getLogger("synthetic-d1")).load_fundamental_data("SYNTH.NS")

    assert loaded["net_profit_margin"] == 12.5
