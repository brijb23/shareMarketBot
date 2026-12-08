"""Synthetic regression tests for the reported signal bugs."""

from src.enhanced_fundamental_analyzer import (
    EnhancedFundamentalAnalyzer,
    StockCategory,
)
from nifty50_weekly_integrated_analysis import IntegratedAnalysisEngine


def _fundamentals(category):
    return EnhancedFundamentalAnalyzer.analyze(
        symbol="SYNTH",
        category=category,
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


def test_fundamental_score_is_normalized_to_zero_to_100():
    for category in (StockCategory.TECH_IT, StockCategory.INDUSTRIALS):
        analysis = _fundamentals(category)

        assert analysis.overall_score == 100
        assert analysis.grade == "A+"


def test_breakout_range_uses_twenty_sessions_before_today():
    import pandas as pd

    history = pd.DataFrame(
        {
            "High": list(range(100, 120)) + [500],
            "Low": list(range(80, 100)) + [1],
        }
    )

    prior_high, prior_low = IntegratedAnalysisEngine._previous_20d_range(history, 500)

    assert prior_high == 119
    assert prior_low == 80
