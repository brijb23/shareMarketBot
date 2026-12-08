"""Regression tests for F7/F8 signal policy corrections."""

from datetime import datetime
from types import SimpleNamespace

from src.enhanced_fundamental_analyzer import (
    EnhancedFundamentalAnalyzer,
    StockCategory,
)
from src.refactored_decision_engine import RefactoredDecisionEngine
from src.two_layer_output import InvestmentDecision
from src.enhanced_technical_analyzer import SetupType as TechnicalSetupType
from src.market_regime_filter import MarketRegimeType
from nifty50_weekly_integrated_analysis import IntegratedAnalysisEngine


def _fund_analysis(validity, score):
    analysis = EnhancedFundamentalAnalyzer.analyze(
        symbol="SYNTH.NS",
        category=StockCategory.INDUSTRIALS,
        pe_ratio=20,
        peg_ratio=1,
        roe=20,
        roce=20,
        debt_equity=0.2,
        current_ratio=2,
        profit_margin=20,
        revenue_growth=20,
        fcf=100,
    )
    analysis.validity = validity
    analysis.overall_score = score
    return analysis


def test_f7_investment_view_uses_validity_then_score_bands():
    cases = (
        ("INVALID", 99, InvestmentDecision.AVOID),
        ("WEAK", 54.99, InvestmentDecision.AVOID),
        ("VALID", 54.99, InvestmentDecision.AVOID),
        ("VALID", 55, InvestmentDecision.HOLD),
        ("VALID", 74.99, InvestmentDecision.HOLD),
        ("VALID", 75, InvestmentDecision.ACCUMULATE),
        ("VALID", 100, InvestmentDecision.ACCUMULATE),
    )
    for validity, score, expected in cases:
        view = RefactoredDecisionEngine._create_investment_view(
            "SYNTH.NS", _fund_analysis(validity, score), 100, datetime(2026, 1, 1)
        )
        assert view.decision == expected, (validity, score, view.decision)


def test_f8_raw_decision_buys_only_for_buy_trade_setup_status():
    engine = IntegratedAnalysisEngine.__new__(IntegratedAnalysisEngine)
    fundamentals = SimpleNamespace(validity="VALID")
    regime = SimpleNamespace(regime_type=MarketRegimeType.TRENDING)

    wait_setup = SimpleNamespace(
        setup_type=TechnicalSetupType.BREAKOUT_RETEST, confidence="WAIT"
    )
    buy_setup = SimpleNamespace(
        setup_type=TechnicalSetupType.BREAKOUT_RETEST, confidence="BUY"
    )
    no_setup = SimpleNamespace(
        setup_type=TechnicalSetupType.NO_TRADE, confidence="BUY"
    )

    assert engine._make_raw_decision(fundamentals, wait_setup, regime, 95) == "HOLD"
    assert engine._make_raw_decision(fundamentals, buy_setup, regime, 61) == "BUY"
    assert engine._make_raw_decision(fundamentals, buy_setup, regime, 60) == "HOLD"
    assert engine._make_raw_decision(fundamentals, no_setup, regime, 95) == "HOLD"


def test_f8_trade_levels_are_zero_unless_setup_status_is_buy():
    buy_setup = SimpleNamespace(
        status="BUY", target_zone_low=120.0, invalidation_level=90.0
    )
    wait_setup = SimpleNamespace(
        status="WAIT", target_zone_low=120.0, invalidation_level=90.0
    )

    assert IntegratedAnalysisEngine._trade_levels_for_result(None) == (0, 0)
    assert IntegratedAnalysisEngine._trade_levels_for_result(wait_setup) == (0, 0)
    assert IntegratedAnalysisEngine._trade_levels_for_result(buy_setup) == (120.0, 90.0)
