"""Synthetic tests for the GitHub Actions signal-distribution guard."""

import importlib.util
import json
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / ".github" / "scripts" / "check_signal_distribution.py"
SPEC = importlib.util.spec_from_file_location("check_signal_distribution", SCRIPT)
signal_check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(signal_check)


def test_r4_100_percent_single_signal_is_warning_not_failure():
    warnings, errors = signal_check.inspect_distribution(
        [{"Signal": "HOLD"}, {"Signal": "HOLD"}, {"Signal": "HOLD"}], "Signal"
    )

    assert warnings == ["Signal=HOLD covers 100% of stocks"]
    assert not errors


def test_r2_no_buy_trade_signal_is_warning_not_failure():
    warnings, errors = signal_check.inspect_distribution(
        [{"trade_signal": "NONE"}, {"trade_signal": "NONE"}],
        "trade_signal",
    )

    assert not errors
    assert any("No BUY" in warning for warning in warnings)


def test_r2_mixed_trade_signals_are_accepted():
    warnings, errors = signal_check.inspect_distribution(
        [{"trade_signal": "BUY"}, {"trade_signal": "NONE"}],
        "trade_signal",
    )

    assert not warnings
    assert not errors


def test_r4_distribution_check_reads_only_explicit_run_outputs(tmp_path):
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
    stale = tmp_path / "NIFTY50_WEEKLY_OLD.json"
    stale.write_text('{"Recommendations": []}', encoding="utf-8")

    run_outputs = [tmp_path / filename for filename in outputs]
    warnings, errors = signal_check.check_output_files(run_outputs)

    assert not errors
    assert any("No BUY trade signals" in warning for warning in warnings)
    assert not any(stale.name in warning or stale.name in error for warning in warnings for error in errors)


def test_r4_runner_commits_successful_outputs_before_reporting_other_failure(tmp_path):
    import sys

    scripts_dir = str(SCRIPT.parent)
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    import run_daily_analyses

    output_dir = tmp_path / "nifty50_analysis"
    output_dir.mkdir()
    stale = output_dir / "NIFTY50_WEEKLY_STALE.json"
    stale.write_text('{"Recommendations": []}', encoding="utf-8")
    manifest = tmp_path / "temp" / "manifest.txt"

    commands = [
        ("standard", ["standard"], "NIFTY50_WEEKLY_"),
        ("enhanced", ["enhanced"], "NIFTY50_WEEKLY_ENHANCED_"),
    ]

    def fake_run(command, cwd, check):
        if command[0] == "standard":
            (output_dir / "NIFTY50_WEEKLY_TODAY.json").write_text(
                json.dumps({"Recommendations": [{"Signal": "BUY"}]}), encoding="utf-8"
            )
            return type("Completed", (), {"returncode": 0})()
        return type("Completed", (), {"returncode": 2})()

    result = run_daily_analyses.run_analyses(
        tmp_path,
        output_dir,
        manifest,
        commands,
        run_process=fake_run,
    )

    assert result["analysis_failed"] is True
    assert result["outputs"] == ["nifty50_analysis/NIFTY50_WEEKLY_TODAY.json"]
    assert manifest.read_text(encoding="utf-8").splitlines() == result["outputs"]
    assert stale.name not in manifest.read_text(encoding="utf-8")
    assert any("100%" in warning for warning in result["warnings"])


def test_r4_zero_exit_without_output_is_a_failure(tmp_path):
    import sys

    scripts_dir = str(SCRIPT.parent)
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    import run_daily_analyses

    result = run_daily_analyses.run_analyses(
        tmp_path,
        tmp_path / "outputs",
        tmp_path / "manifest.txt",
        [("standard", ["noop"], "NIFTY50_WEEKLY_")],
        run_process=lambda *args, **kwargs: type("Completed", (), {"returncode": 0})(),
    )
    assert result["analysis_failed"] is True
    assert not result["outputs"]
