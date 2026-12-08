# Fixes Tracker

| ID | Status (TODO/IN PROGRESS/DONE/BLOCKED) | Files changed | What changed | Test that proves it | Notes |
|---|---|---|---|---|---|
| F1 | DONE | src/enhanced_fundamental_analyzer.py; tests/test_signal_bug_fixes.py; FIXES_TRACKER.md | Normalize weighted component scores by total component weight to 0-100; audited all `overall_score` reads (decision engine thresholds, integrated logging) | `pytest -q tests/test_signal_bug_fixes.py::test_fundamental_score_is_normalized_to_zero_to_100` | Prior failing test showed score 10.0 and grade D; decision engine expects 55/75 |
| F2 | DONE | nifty50_weekly_integrated_analysis.py; tests/test_signal_bug_fixes.py; FIXES_TRACKER.md | Use high/low from the 20 completed sessions before the latest candle; fall back to current price when fewer than 20 prior sessions exist | `pytest -q tests/test_signal_bug_fixes.py::test_breakout_range_uses_twenty_sessions_before_today` | Synthetic last candle has extreme high/low and is excluded |
| F3 | DONE | src/enhanced_technical_analyzer.py; tests/test_signal_bug_fixes.py; FIXES_TRACKER.md | Set first target to prior high plus prior range and buy-zone high to entry × 1.01; kept existing R:R cutoffs | `pytest -q tests/test_signal_bug_fixes.py::test_breakout_setup_has_entry_relative_zone_and_range_target` | Prior test exposed a 106.05 zone ceiling and negative R:R below 110 entry |
| F4 | DONE | nifty50_weekly_integrated_analysis.py; tests/test_signal_bug_fixes.py; FIXES_TRACKER.md | Compute gain/loss rolling means from clipped full delta series; return 100 for gains with zero losses, 0 for losses with zero gains, and neutral 50 for flat or insufficient history | `pytest -q tests/test_signal_bug_fixes.py::test_rsi_handles_zero_loss_and_flat_prices` | Prior implementation returned NaN for a rising series |
| F5 | DONE | src/market_data_utils.py; nifty50_weekly_automation_enhanced.py; nifty50_weekly_integrated_analysis.py; tests/test_signal_bug_fixes.py; FIXES_TRACKER.md | Flatten yfinance index columns before filtering/returning; log at error level when usable index data or Close is unavailable | `pytest -q tests/test_signal_bug_fixes.py::test_enhanced_index_data_flattens_yfinance_columns tests/test_signal_bug_fixes.py::test_integrated_index_data_flattens_yfinance_columns` | Both regression tests failed on synthetic `(Close, ^NSEI)` MultiIndex frames before the fix |
| F6 | DONE | src/enhanced_fundamental_analyzer.py; src/refactored_decision_engine.py; nifty50_weekly_integrated_analysis.py; tests/test_f6_and_signal_acceptance.py; tests/test_signal_bug_fixes.py; FIXES_TRACKER.md | Added INVALID/WEAK/VALID based on required metrics and normalized score; routed validity into raw decisions and investment view; mapped technical setup enums to confidence enums; corrected emitted decision and setup levels | `pytest -q tests/test_signal_bug_fixes.py tests/test_f6_and_signal_acceptance.py` | Missing ROE/growth, or non-financial debt/equity, is INVALID; financials do not require debt/equity. Loader defaults still hide absent real data until D4 (not started). End-to-end synthetic tests cover Enhanced BUY/HOLD/SELL and Integrated ACCUMULATE/HOLD/AVOID plus BUY setup. |
| D1 | TODO | — | — | Synthetic CSV net-profit-margin round-trip test | Phase 2 |
| D2 | TODO | — | — | Synthetic ROCE and financial-sector scoring tests | Phase 2 |
| D3 | TODO | — | — | Synthetic dividend-yield unit test | Phase 2 |
| D4 | TODO | — | — | Synthetic missing-data scoring and coverage tests | Phase 2 |
| D5 | TODO | — | — | Synthetic exact sector-mapping tests | Phase 2 |
| D6 | TODO | — | — | Synthetic regime/index/breadth tests | Phase 2 |
| D7 | TODO | — | — | Test that output labels/removes assumed win rates | Phase 2 |
| R1 | TODO | — | — | Full test suite | Phase 3 |
| R2 | TODO | — | — | Workflow inspection plus failing-signal-concentration test | Phase 3 |
| R3 | TODO | — | — | Synthetic intraday-run candle selection test | Phase 3 |
