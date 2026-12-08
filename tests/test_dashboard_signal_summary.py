"""Synthetic tests for legacy and current integrated decision labels."""

from src.dashboard_utils import integrated_signal_summary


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
