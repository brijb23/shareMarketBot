"""Synthetic tests for F6 validity and the Phase 1 signal paths."""

from datetime import datetime
from types import SimpleNamespace

import numpy as np
import pandas as pd

from src.confidence_quantifier import SetupType as ConfidenceSetupType
from src.enhanced_fundamental_analyzer import (
    EnhancedFundamentalAnalyzer,
    StockCategory,
)
from src.enhanced_technical_analyzer import SetupType as TechnicalSetupType
from src.market_regime_filter import MarketRegimeType
from src.refactored_decision_engine import RefactoredDecisionEngine
from src.two_layer_output import InvestmentDecision
from nifty50_weekly_automation_enhanced import EnhancedAnalysisEngine
from nifty50_weekly_integrated_analysis import IntegratedAnalysisEngine


def _analyze_fundamentals(category=StockCategory.INDUSTRIALS, **overrides):
    values = {
        "symbol": "SYNTH.NS",
        "category": category,
        "pe_ratio": 20,
        "peg_ratio": 1,
        "roe": 20,
        "roce": 20,
        "debt_equity": 0.2,
        "current_ratio": 2,
        "profit_margin": 20,
        "revenue_growth": 20,
        "fcf": 100,
    }
    values.update(overrides)
    return EnhancedFundamentalAnalyzer.analyze(**values)


def test_fundamental_validity_requires_data_and_uses_normalized_score():
    assert _analyze_fundamentals().validity == "VALID"
    assert _analyze_fundamentals(roe=None).validity == "INVALID"
    assert _analyze_fundamentals(debt_equity=None).validity == "INVALID"
    assert _analyze_fundamentals(revenue_growth=float("nan")).validity == "INVALID"
    assert _analyze_fundamentals(
        StockCategory.FINANCIALS, debt_equity=None
    ).validity == "VALID"
    weak = _analyze_fundamentals(
        roe=5, roce=5, debt_equity=3, current_ratio=0.5,
        profit_margin=2, revenue_growth=1, fcf=-1,
    )
    assert weak.overall_score < 55
    assert weak.validity == "WEAK"


def test_raw_decision_applies_validity_then_setup_regime_and_confidence():
    engine = IntegratedAnalysisEngine.__new__(IntegratedAnalysisEngine)
    technical_setup = SimpleNamespace(
        setup_type=TechnicalSetupType.BREAKOUT_RETEST, confidence="BUY"
    )
    trending = SimpleNamespace(regime_type=MarketRegimeType.TRENDING)

    assert engine._make_raw_decision(
        SimpleNamespace(validity="INVALID"), technical_setup, trending
    ) == "AVOID"
    assert engine._make_raw_decision(
        SimpleNamespace(validity="WEAK"), technical_setup, trending
    ) == "HOLD"
    assert engine._make_raw_decision(
        SimpleNamespace(validity="VALID"), technical_setup,
        SimpleNamespace(regime_type=MarketRegimeType.RISK_OFF)
    ) == "HOLD"
    assert engine._make_raw_decision(
        SimpleNamespace(validity="VALID"),
        SimpleNamespace(setup_type=TechnicalSetupType.NO_TRADE), trending
    ) == "HOLD"
    assert engine._make_raw_decision(
        SimpleNamespace(validity="VALID"), technical_setup, trending
    ) == "HOLD"


def test_investment_view_respects_invalid_and_weak_validity():
    for validity, expected in (
        ("INVALID", InvestmentDecision.AVOID),
        ("WEAK", InvestmentDecision.ACCUMULATE),
    ):
        fund = _analyze_fundamentals()
        fund.validity = validity
        view = RefactoredDecisionEngine._create_investment_view(
            "SYNTH.NS", fund, 100, datetime(2026, 1, 1)
        )
        assert view.decision == expected


def test_integrated_setup_enum_maps_to_confidence_enum():
    mapping = IntegratedAnalysisEngine._confidence_setup_type

    assert mapping(TechnicalSetupType.NO_TRADE) is ConfidenceSetupType.NO_SETUP
    assert mapping(TechnicalSetupType.TREND_CONTINUATION) is ConfidenceSetupType.TREND_CONTINUATION_BUY
    assert mapping(TechnicalSetupType.BREAKOUT_RETEST) is ConfidenceSetupType.BREAKOUT_RETEST
    assert mapping(TechnicalSetupType.CONSOLIDATION_BREAKOUT) is ConfidenceSetupType.BREAKOUT_RETEST


def _enhanced_price_data(direction):
    count = 250
    if direction == "up":
        close = np.linspace(100, 130, count)
        recent_deltas = [2, -1.5, 2, -1.5, 2, -1.5, 2, -1.5, 2, -1.5, 2, -1.5, 2, 2]
        recent = [close[-15]]
        for delta in recent_deltas:
            recent.append(recent[-1] + delta)
        close[-15:] = recent
    elif direction == "down":
        close = np.linspace(130, 100, count)
    else:
        close = np.linspace(100, 120, count)
    return pd.DataFrame(
        {
            "Open": close * 0.998,
            "High": close * 1.002,
            "Low": close * 0.998,
            "Close": close,
            "Volume": [1000] * (count - 3) + [3000, 3000, 3000],
        },
        index=pd.date_range("2025-01-01", periods=count),
    )


def test_enhanced_pipeline_can_emit_buy_hold_and_sell(monkeypatch):
    import logging
    import nifty50_weekly_automation_enhanced as enhanced_module

    monkeypatch.setattr(
        enhanced_module.yf, "download",
        lambda *args, **kwargs: pd.DataFrame({"Close": [100.0] * 30}),
    )
    engine = EnhancedAnalysisEngine(logging.getLogger("synthetic-signals"))
    observed = {
        direction: engine.generate_signal(f"{direction}.NS", _enhanced_price_data(direction))
        for direction in ("up", "flat", "down")
    }
    summary = {
        direction: (
            row["Signal"], row["Trend_Assessment"], row["Breakout_Confirmed"],
            row["Volume_Surge_Confirmed"], row["Trend_Consistency_Confirmed"],
            row["RSI"], row["Relative_Strength_vs_Index"],
        )
        for direction, row in observed.items() if row
    }
    assert {row[0] for row in summary.values()} == {"BUY", "HOLD", "SELL"}, summary


def _integrated_price_data(breakout=False):
    count = 250
    close = np.linspace(100, 130, count)
    if breakout:
        recent_deltas = [2, -1.5, 2, -1.5, 2, -1.5, 2, -1.5, 2, -1.5, 2, -1.5, 2, 2]
        recent = [close[-15]]
        for delta in recent_deltas:
            recent.append(recent[-1] + delta)
        close[-15:] = recent
        close[-20] *= 0.85
    high = close * 1.001
    low = close * 0.999
    if breakout:
        high[-2] = close[-2] * 1.001
        low[-2] = close[-2] * 0.999
    volume = np.array([1000.0] * count)
    if breakout:
        volume[-1] = 3000
    return pd.DataFrame(
        {"Open": close * 0.999, "High": high, "Low": low, "Close": close, "Volume": volume},
        index=pd.date_range("2025-01-01", periods=count),
    )


def _integrated_fundamentals(score_case="strong", **overrides):
    if score_case == "strong":
        result = {
            "sector": "TECHNOLOGY", "net_profit_margin": 20.0, "roe": 20.0,
            "roce": 20.0, "revenue_cagr_5yr": 20.0, "eps_cagr_5yr": 20.0,
            "profit_cagr_5yr": 20.0, "debt_to_equity": 0.2,
            "current_ratio": 2.0, "debt_service_coverage": 3.0,
            "pe_ratio": 20.0, "pb_ratio": 1.5, "dividend_yield": 2.0,
            "pe_percentile": 50.0,
        }
    elif score_case == "weak":
        result = {
            "sector": "TECHNOLOGY", "net_profit_margin": 2.0, "roe": 5.0,
            "roce": 5.0, "revenue_cagr_5yr": 1.0, "eps_cagr_5yr": 1.0,
            "profit_cagr_5yr": 1.0, "debt_to_equity": 3.0,
            "current_ratio": 0.5, "debt_service_coverage": 0.5,
            "pe_ratio": 50.0, "pb_ratio": 5.0, "dividend_yield": 0.2,
            "pe_percentile": 90.0,
        }
    else:
        result = {
            "sector": "TECHNOLOGY", "net_profit_margin": 10.0, "roe": 15.0,
            "roce": 15.0, "revenue_cagr_5yr": 8.0, "eps_cagr_5yr": 8.0,
            "profit_cagr_5yr": 8.0, "debt_to_equity": 1.0,
            "current_ratio": 1.2, "debt_service_coverage": 2.0,
            "pe_ratio": 25.0, "pb_ratio": 2.0, "dividend_yield": 1.0,
            "pe_percentile": 60.0,
        }
    result.update(overrides)
    return result


def test_integrated_analyze_stock_acceptance_end_to_end():
    import logging

    market = _integrated_price_data()
    index = _integrated_price_data()
    engine = IntegratedAnalysisEngine(logging.getLogger("synthetic-integrated"), index)
    decision_engine = engine.refactored_decision_engine
    original_analyze = decision_engine.analyze_stock
    decision_inputs = []

    def capture_decision_inputs(*args, **kwargs):
        decision_inputs.append(kwargs)
        return original_analyze(*args, **kwargs)

    decision_engine.analyze_stock = capture_decision_inputs

    decisions = []
    for ticker, fundamentals in (
        ("TCS.NS", _integrated_fundamentals("strong")),
        ("HOLD.NS", _integrated_fundamentals("mid")),
        ("AVOID.NS", _integrated_fundamentals("strong", roe=float("nan"))),
    ):
        engine.data_fetcher.price_cache[ticker] = market.copy()
        engine.data_fetcher.fundamental_cache[ticker] = fundamentals
        decisions.append(engine.analyze_stock(ticker))

    breakout_ticker = "BREAK.NS"
    engine.data_fetcher.price_cache[breakout_ticker] = _integrated_price_data(breakout=True)
    engine.data_fetcher.fundamental_cache[breakout_ticker] = _integrated_fundamentals("strong")
    breakout = engine.analyze_stock(breakout_ticker)

    assert [result["decision"] for result in decisions] == ["ACCUMULATE", "HOLD", "AVOID"]
    assert all(result["trade_signal"] == "NONE" for result in decisions)
    assert all(result["target_price"] == 0 and result["stop_loss"] == 0 for result in decisions)
    assert all(result["trade_setup_status"] != "BUY" for result in decisions)
    assert breakout is not None
    assert breakout["trade_setup_status"] == "BUY", breakout
    assert breakout["trade_signal"] == "BUY", breakout
    assert breakout["target_price"] > breakout["current_price"]
    assert 0 < breakout["stop_loss"] < breakout["current_price"]
    assert decision_inputs[-1]["index_prices"] == index["Close"].tolist()
    assert decision_inputs[-1]["index_atr_values"]
    assert decision_inputs[-1]["market_breadth"] == {
        "advances": 4, "declines": 0, "unchanged": 0, "total": 4
    }
