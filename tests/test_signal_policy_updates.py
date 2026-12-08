"""Regression tests for F7/F8 signal policy corrections."""

from datetime import datetime

from src.enhanced_fundamental_analyzer import (
    EnhancedFundamentalAnalyzer,
    StockCategory,
)
from src.refactored_decision_engine import RefactoredDecisionEngine
from src.two_layer_output import InvestmentDecision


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
