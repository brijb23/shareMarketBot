# Backtest report

## Scope and execution

- Price history: Yahoo Finance through yfinance 0.2.66, daily bars from 2017-12-01 through 2026-12-08. The first 200 sessions are indicator warm-up; first eligible signal date is 2018-09-25. This gives more than eight years of signal history and includes the 2020 selloff and other declining periods.
- Universe: all 2,868 symbols in universes/stock_universe.py at run time. Yahoo returned bars for 2,557; 311 had no usable returned history. Of those with bars, 1,555 met the eight-year data requirement; 1,002 did not have enough history. Of the 1,555, 1,073 passed the liquidity filter on at least one session and were assigned a portfolio slot. Yahoo returned YFRateLimitError messages in multiple later batches as well as not-found/delisted errors; the downloaded batch files do not identify which of the 311 missing symbols were rate-limited, so those causes cannot be apportioned.
- Liquidity: a signal-day 20-session average of close × volume had to be at least ₹10 crore. The floor was fixed before evaluating results. Since downloaded OHLC was dividend-adjusted, this is an approximation of traded value; split/dividend adjustments can move values around the cutoff.
- No fundamentals were used. Applying the present-day fundamentals CSV to past dates would introduce look-ahead. Consequently, the breakout results below are technical EnhancedTechnicalAnalyzer setups with confidence == BUY; they are not a replay of F10's final trade_signal, which additionally requires point-in-time VALID fundamentals and a known non-RISK_OFF regime. Those historical inputs were not available here.
- Standard signals use the live AnalysisEngine.generate_signal decision method and its configured 0.5% trend and 1.0% momentum thresholds. The method's trend, momentum, volatility, and ATR inputs were calculated from data through that session's close. Only BUY signals were entered as long cash-equity trades; SELL is not treated as an overnight short.
- Breakout signals call the live EnhancedTechnicalAnalyzer.analyze implementation with the integrated script's prior-20-session high/low (excluding the signal candle), moving averages, RSI, MACD, ATR, volume, and higher-timeframe trend. A setup enters only when its returned confidence is BUY.
- Signals are formed at close and enter at the next session's open. Stops and targets use the levels returned/calculated by the live rules. At a later open that gaps through a stop or target, the exit is at that open. On the daily bar, if both stop and target are touched, the stop is assumed first. Unclosed positions exit at the final available close.
- Standard exits are 2×ATR stop and 5×ATR target. Breakout exits use the live structural invalidation and target levels. Random baselines choose seeded random liquid sessions (seed 20261208) and use the same exit formulas. Random trades cannot overlap within a ticker; where an exit or available sessions prevent matching the strategy's annual trade count, the resulting lower count is shown.
- One slot is ₹1 lakh per symbol that passed the liquidity filter at least once, with whole shares, no compounding, no interest on cash, and at most one open position per symbol. Portfolio returns and drawdowns are measured against the full slot capital (₹10.73 crore across 1,073 symbols); this means idle cash dampens both returns and drawdowns. Nifty buy-and-hold invests the full equivalent capital in the Nifty 50 price index.

## Costs

The same current resident-individual NSE equity-delivery schedule is applied to every year, rather than attempting to reconstruct historical rate changes. Brokerage is ₹0; STT 0.10% on each side; NSE transaction charge 0.00307% on each side; SEBI fee ₹10/crore on each side; stamp duty 0.015% on buys; and GST 18% on exchange and SEBI charges. Stock sells also include ₹15.34 DP charge per scrip. Slippage is an assumed 0.05% per side. The index benchmark includes proportional transaction taxes/fees and slippage, but no DP charge because it is an index proxy, not a specific ETF.

Rates are based on [Zerodha's equity delivery charge schedule](https://zerodha.com/charges) and its [NSE transaction charge details](https://support.zerodha.com/category/account-opening/resident-individual/ri-charges/articles/exchange-transaction-charges). The 5 bps slippage is an explicit fixed assumption, not a measured fill estimate.

## Aggregate results

Returns below are net of the listed costs. Strategy portfolio returns are on total fixed slot capital, not only on deployed capital.

| Rule | Trades | Portfolio return | Max drawdown |
|---|---:|---:|---:|
| Standard | 27,612 | +25.41% | -11.48% |
| Random entries, Standard exits | 13,026 | -3.23% | -15.51% |
| Breakout technical BUY setup | 1,277 | +1.00% | -0.62% |
| Random entries, breakout exits | 1,246 | +4.64% | -0.69% |
| Nifty 50 buy-and-hold | 1 holding period | +147.99% | -38.44% |

The Nifty comparison is a price-index comparison and excludes index dividends. Strategy returns also reflect substantial uninvested cash under the fixed-slot accounting, so these aggregate returns are not comparable to fully invested returns without considering exposure.

## Standard rule by signal year

Trade returns include costs. 2018 starts after the 200-session warm-up; 2026 ends on December 8.

| Year | Standard trades | Win % | Avg % | Median % | Max DD % | Random trades | Win % | Avg % | Median % | Max DD % |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2018 | 406 | 19.95 | -3.07 | -7.63 | -1.34 | 297 | 28.28 | -0.20 | -7.28 | -0.64 |
| 2019 | 1,313 | 28.03 | -1.04 | -6.35 | -2.98 | 688 | 30.81 | -0.40 | -6.27 | -1.73 |
| 2020 | 2,334 | 46.70 | 5.32 | -5.20 | -3.21 | 1,045 | 52.54 | 7.66 | 11.20 | -1.65 |
| 2021 | 3,886 | 39.11 | 2.31 | -6.68 | -4.20 | 1,663 | 30.97 | -0.11 | -7.47 | -3.89 |
| 2022 | 3,191 | 28.77 | -0.88 | -6.74 | -7.08 | 1,593 | 24.23 | -2.04 | -6.94 | -5.79 |
| 2023 | 4,231 | 51.86 | 4.97 | 7.54 | -2.78 | 1,819 | 49.70 | 4.73 | -2.15 | -2.89 |
| 2024 | 4,971 | 29.59 | -0.81 | -7.45 | -5.00 | 2,230 | 17.58 | -4.00 | -7.77 | -5.31 |
| 2025 | 3,557 | 26.68 | -1.45 | -6.59 | -6.16 | 1,812 | 21.47 | -2.75 | -6.22 | -7.81 |
| 2026 | 3,723 | 31.08 | -0.14 | -6.09 | -3.92 | 1,879 | 31.83 | -1.31 | -4.94 | -5.83 |

## Breakout rule by signal year

| Year | Breakout trades | Win % | Avg % | Median % | Max DD % | Random trades | Win % | Avg % | Median % | Max DD % |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2018 | 5 | 20.00 | 2.93 | -7.23 | -0.03 | 5 | 20.00 | 4.54 | -7.22 | -0.02 |
| 2019 | 39 | 30.77 | -0.73 | -5.60 | -0.09 | 39 | 30.77 | 1.46 | -5.21 | -0.06 |
| 2020 | 89 | 49.44 | 3.81 | -3.48 | -0.14 | 84 | 52.38 | 16.17 | 7.85 | -0.17 |
| 2021 | 165 | 41.82 | 2.08 | -6.18 | -0.16 | 163 | 33.74 | 4.31 | -5.89 | -0.37 |
| 2022 | 151 | 28.48 | -0.71 | -6.33 | -0.29 | 146 | 28.77 | 2.82 | -5.71 | -0.43 |
| 2023 | 212 | 51.89 | 4.33 | 6.20 | -0.18 | 208 | 59.62 | 11.16 | 13.02 | -0.18 |
| 2024 | 309 | 32.04 | -0.65 | -7.54 | -0.38 | 301 | 23.59 | 0.23 | -6.65 | -0.41 |
| 2025 | 144 | 31.94 | -0.43 | -5.79 | -0.35 | 142 | 26.76 | 0.98 | -4.74 | -0.52 |
| 2026 | 163 | 32.52 | -0.86 | -5.69 | -0.28 | 158 | 27.85 | -0.57 | -4.61 | -0.30 |

## Nifty 50 by calendar year

Annual return is the price-index close-to-close return. Drawdown is measured within each calendar year.

| Year | Nifty annual return % | Max DD % |
|---:|---:|---:|
| 2018 | 4.03 | -14.55 |
| 2019 | 12.75 | -11.45 |
| 2020 | 14.77 | -38.44 |
| 2021 | 23.79 | -10.08 |
| 2022 | 2.72 | -16.47 |
| 2023 | 19.42 | -7.06 |
| 2024 | 8.75 | -10.93 |
| 2025 | 10.05 | -8.71 |
| 2026 | -0.81 | -15.56 |

## Limitations and bias

- The stock list is the current configured list, not historical index/list membership. It carries survivorship and selection bias; delisted names missing from Yahoo and symbols added after 2018 are not properly represented in a point-in-time universe. The code's NIFTY50_STOCKS name is misleading: it contains 2,868 symbols.
- Price histories absent from Yahoo and rate-limited batches reduce coverage. The 311 no-history symbols were excluded, and any valid long-history symbols among them could change the results.
- Current fundamentals were deliberately not applied. The breakout results are setup-level rather than F10 final trade signals for the reason above.
- Fees are current rates held constant across 2018–2026. Real historical rates differed. Slippage is modeled, not calibrated.
- The ₹10 crore liquidity threshold uses adjusted close × volume and is approximate. No parameter was tuned against these results.
- This is a historical simulation, not a walk-forward or out-of-sample validation. No parameter was tuned and no performance claim should be inferred from it.
