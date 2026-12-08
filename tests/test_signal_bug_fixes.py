"""Synthetic regression tests for the reported signal bugs."""

from src.enhanced_fundamental_analyzer import (
    EnhancedFundamentalAnalyzer,
    StockCategory,
)
from src.enhanced_technical_analyzer import (
    BreakoutConfirmation,
    EnhancedTechnicalAnalyzer,
    SetupType,
    StructuralLevels,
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


def test_breakout_setup_has_entry_relative_zone_and_range_target():
    setup = EnhancedTechnicalAnalyzer._build_trade_setup(
        setup_type=SetupType.CONSOLIDATION_BREAKOUT,
        price=110,
        breakout=BreakoutConfirmation(True, [], [], 2.0, 60, True),
        levels=StructuralLevels(support_zone_low=90),
        atr=5,
        high_20=105,
        low_20=90,
        vwap=None,
    )

    assert setup.buy_zone_high == 111.1
    assert setup.target_zone_low == 120
    assert setup.rr_ratio is not None and setup.rr_ratio > 0


def test_rsi_handles_zero_loss_and_flat_prices():
    import pandas as pd

    engine = IntegratedAnalysisEngine.__new__(IntegratedAnalysisEngine)
    rising = engine._calculate_rsi(pd.Series(range(100, 116)), period=14)
    falling = engine._calculate_rsi(pd.Series(range(116, 100, -1)), period=14)
    flat = engine._calculate_rsi(pd.Series([100] * 16), period=14)

    assert rising == 100
    assert falling == 0
    assert flat == 50
