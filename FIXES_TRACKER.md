# Fixes Tracker

| ID | Status (TODO/IN PROGRESS/DONE/BLOCKED) | Files changed | What changed | Test that proves it | Notes |
|---|---|---|---|---|---|
| F1 | DONE | src/enhanced_fundamental_analyzer.py; tests/test_signal_bug_fixes.py; FIXES_TRACKER.md | Normalize weighted component scores by total component weight to 0-100; audited all `overall_score` reads (decision engine thresholds, integrated logging) | `pytest -q tests/test_signal_bug_fixes.py::test_fundamental_score_is_normalized_to_zero_to_100` | Prior failing test showed score 10.0 and grade D; decision engine expects 55/75 |
| F2 | TODO | — | — | Synthetic breakout-boundary test | Phase 1 |
| F3 | TODO | — | — | Synthetic target and buy-zone tests | Phase 1 |
| F4 | TODO | — | — | Synthetic RSI tests including zero loss | Phase 1 |
| F5 | TODO | — | — | Synthetic MultiIndex index-frame tests | Phase 1 |
| F6 | TODO | — | — | Synthetic decision-path tests for BUY/HOLD/SELL | Validity definition requires user input |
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
