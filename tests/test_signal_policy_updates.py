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
        setup_type=TechnicalSetupType.BREAKOUT_RETEST, confidence="WAIT", status="WAIT"
    )
    buy_setup = SimpleNamespace(
        setup_type=TechnicalSetupType.BREAKOUT_RETEST, confidence="BUY", status="BUY"
    )
    no_setup = SimpleNamespace(
        setup_type=TechnicalSetupType.NO_TRADE, confidence="BUY", status="WAIT"
    )

    assert engine._make_raw_decision(fundamentals, wait_setup, regime) == "HOLD"
    assert engine._make_raw_decision(fundamentals, buy_setup, regime) == "BUY"
    assert engine._make_raw_decision(fundamentals, no_setup, regime) == "HOLD"
    assert engine._make_raw_decision(
        fundamentals, buy_setup, SimpleNamespace(regime_type=MarketRegimeType.RISK_OFF)
    ) == "HOLD"
    assert engine._make_raw_decision(fundamentals, buy_setup, None) == "HOLD"


def test_f8_trade_levels_are_zero_unless_setup_status_is_buy():
    buy_setup = SimpleNamespace(
        status="BUY", target_zone_low=120.0, invalidation_level=90.0
    )
    wait_setup = SimpleNamespace(
        status="WAIT", target_zone_low=120.0, invalidation_level=90.0
    )

    assert IntegratedAnalysisEngine._trade_levels_for_result(None, "BUY") == (0, 0)
    assert IntegratedAnalysisEngine._trade_levels_for_result(wait_setup, "BUY") == (0, 0)
    assert IntegratedAnalysisEngine._trade_levels_for_result(buy_setup, "NONE") == (0, 0)
    assert IntegratedAnalysisEngine._trade_levels_for_result(buy_setup, "BUY") == (120.0, 90.0)


def test_f10_trade_signal_requires_buy_setup_valid_fundamentals_and_known_safe_regime():
    buy_setup = SimpleNamespace(status="BUY")
    valid = SimpleNamespace(validity="VALID")
    trending = SimpleNamespace(regime_type=MarketRegimeType.TRENDING)

    assert IntegratedAnalysisEngine._trade_signal_for_result(buy_setup, valid, trending) == "BUY"
    assert IntegratedAnalysisEngine._trade_signal_for_result(
        SimpleNamespace(status="WAIT"), valid, trending
    ) == "NONE"
    assert IntegratedAnalysisEngine._trade_signal_for_result(
        buy_setup, SimpleNamespace(validity="INVALID"), trending
    ) == "NONE"
    assert IntegratedAnalysisEngine._trade_signal_for_result(
        buy_setup, valid, SimpleNamespace(regime_type=MarketRegimeType.RISK_OFF)
    ) == "NONE"
    assert IntegratedAnalysisEngine._trade_signal_for_result(buy_setup, valid, None) == "NONE"


def test_f10_report_hides_trade_setup_when_trade_signal_is_none():
    from src.two_layer_output import (
        ConfidenceReport,
        InvestmentView,
        TwoLayerOutputFormatter,
        TradeSetup,
    )

    view = InvestmentView(
        symbol="SYNTH.NS", decision=InvestmentDecision.HOLD,
        thesis_summary="Synthetic", fundamental_strengths=[], fundamental_risks=[],
        invalidation_condition="Synthetic", fund_score=70, sector="synthetic",
        analysis_date="2026-01-01",
    )
    report = ConfidenceReport(
        total_score=50, grade="C", rr_component=0, structure_component=0,
        thesis_component=0, drawdown_component=0,
        win_scenario=(None, "Target"), base_scenario=(None, "Partial"),
        worst_scenario=(None, "Stop"), setup_type="breakout",
        uncertainty_statement="Synthetic",
    )
    setup = TradeSetup(
        status="BUY", buy_zone_low=100, buy_zone_high=101, buy_zone_basis="synthetic",
        invalidation_level=95, invalidation_reason="synthetic", target_zone_low=110,
        target_zone_high=115, target_basis="synthetic", rr_ratio=2,
        volume_confirmation=True, breakout_confirmed=True, warning=None,
    )

    text = TwoLayerOutputFormatter.format_report(
        "SYNTH.NS", view, setup, report, trade_signal="NONE"
    )

    assert "TRADE SETUP (Tactical Entry)" not in text
    assert "TRADE SIGNAL: NONE" in text
