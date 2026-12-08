"""Synthetic tests for the GitHub Actions signal-distribution guard."""

import importlib.util
import json
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / ".github" / "scripts" / "check_signal_distribution.py"
SPEC = importlib.util.spec_from_file_location("check_signal_distribution", SCRIPT)
signal_check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(signal_check)


def test_r2_single_non_none_signal_covering_every_stock_fails():
    warnings, errors = signal_check.inspect_distribution(
        [{"Signal": "HOLD"}, {"Signal": "HOLD"}, {"Signal": "HOLD"}], "Signal"
    )

    assert not warnings
    assert errors == ["Signal=HOLD covers 100% of stocks"]


def test_r2_no_buy_trade_signal_is_warning_not_failure():
    warnings, errors = signal_check.inspect_distribution(
        [{"trade_signal": "NONE"}, {"trade_signal": "NONE"}],
        "trade_signal", allow_none=True,
    )

    assert not errors
    assert any("No BUY" in warning for warning in warnings)


def test_r2_mixed_trade_signals_are_accepted():
    warnings, errors = signal_check.inspect_distribution(
        [{"trade_signal": "BUY"}, {"trade_signal": "NONE"}],
        "trade_signal", allow_none=True,
    )

    assert not warnings
    assert not errors


def test_r2_output_check_reads_synthetic_analysis_files(tmp_path):
    outputs = {
        "NIFTY50_WEEKLY_20261208.json": {
            "Recommendations": [{"Signal": "BUY"}, {"Signal": "HOLD"}],
        },
        "NIFTY50_WEEKLY_ENHANCED_20261208.json": {
            "Recommendations": [{"Signal": "SELL"}, {"Signal": "HOLD"}],
        },
        "NIFTY50_INTEGRATED_WEEKLY_20261208.json": [
            {"trade_signal": "NONE"}, {"trade_signal": "NONE"},
        ],
    }
    for filename, data in outputs.items():
        (tmp_path / filename).write_text(json.dumps(data), encoding="utf-8")

    warnings, errors = signal_check.check_outputs(tmp_path)

    assert not errors
    assert any("No BUY trade signals" in warning for warning in warnings)
