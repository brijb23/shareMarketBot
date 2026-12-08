"""Synthetic tests for legacy and current integrated decision labels."""

from src.dashboard_utils import integrated_signal_summary, normalize_trade_signal


def test_integrated_signal_summary_accepts_legacy_and_current_labels():
    recommendations = [
        {"decision": "InvestmentDecision.ACCUMULATE"},
        {"decision": "ACCUMULATE"},
        {"decision": "InvestmentDecision.HOLD"},
        {"decision": "HOLD"},
        {"decision": "InvestmentDecision.AVOID"},
        {"decision": "AVOID"},
    ]

    assert integrated_signal_summary(recommendations) == {
        "ACCUMULATE": 2,
        "HOLD": 2,
        "AVOID": 2,
    }


def test_f10_dashboard_trade_signal_defaults_to_none_and_preserves_buy():
    assert normalize_trade_signal("BUY") == "BUY"
    assert normalize_trade_signal("NONE") == "NONE"
    assert normalize_trade_signal(None) == "NONE"
