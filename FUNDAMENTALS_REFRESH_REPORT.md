# Fundamentals CSV refresh report

Refresh date: 2026-12-08. The 54 existing CSV files were regenerated from yfinance; no files under `nifty50_analysis/` were used or changed.

Status counts: VALID 35, WEAK 17, INVALID 2 (total 54).

INVALID reason is the missing F6 required field set: ROE, revenue CAGR, and non-financial debt/equity.

| Stock | Status | INVALID reason | Missing fields (coverage set) |
|---|---|---|---|
| ADANIENT.NS | WEAK |  | eps_cagr_5yr, current_ratio, debt_service_coverage |
| ADANIPORTS.NS | VALID |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| APOLLOHOSP.NS | VALID |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| ARKADE.NS | WEAK |  | profit_cagr_5yr, eps_cagr_5yr, pe_ratio, peg_ratio, current_ratio, debt_service_coverage |
| ASIANPAINT.NS | VALID |  | eps_cagr_5yr, current_ratio, debt_service_coverage |
| AUROPHARMA.NS | WEAK |  | eps_cagr_5yr, current_ratio, debt_service_coverage |
| AXISBANK.NS | VALID |  | roce, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage, free_cash_flow |
| BAJAJFINSV.NS | VALID |  | roce, eps_cagr_5yr, current_ratio, debt_service_coverage |
| BANKBARODA.NS | VALID |  | roce, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage, free_cash_flow |
| BHARTIARTL.NS | VALID |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| BPCL.NS | WEAK |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| CGPOWER.NS | VALID |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| CIPLA.NS | WEAK |  | eps_cagr_5yr, current_ratio, debt_service_coverage |
| CMSINFO.NS | VALID |  | eps_cagr_5yr, current_ratio, debt_service_coverage |
| COALINDIA.NS | VALID |  | eps_cagr_5yr, current_ratio, debt_service_coverage |
| DIVISLAB.NS | VALID |  | eps_cagr_5yr, current_ratio, debt_service_coverage |
| EICHERMOT.NS | VALID |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| ETERNAL.NS | WEAK |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| GRASIM.NS | WEAK |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| HCC.NS | WEAK |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| HCLTECH.NS | VALID |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| HDFCBANK.NS | VALID |  | roce, debt_to_equity, eps_cagr_5yr, current_ratio, debt_service_coverage, free_cash_flow |
| HINDUNILVR.NS | VALID |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| HUDCO.NS | VALID |  | roce, eps_cagr_5yr, current_ratio, debt_service_coverage, free_cash_flow |
| ICICIBANK.NS | VALID |  | roce, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage, free_cash_flow |
| INDIGO.NS | WEAK |  | eps_cagr_5yr, pe_ratio, peg_ratio, current_ratio, debt_service_coverage |
| INFY.NS | VALID |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| JSWSTEEL.NS | VALID |  | eps_cagr_5yr, current_ratio, debt_service_coverage |
| KOTAKBANK.NS | VALID |  | roce, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage, free_cash_flow |
| LT.NS | VALID |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| LTIM.NS | INVALID | roe, revenue_cagr_5yr, debt_to_equity | roe, roce, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, pe_ratio, pb_ratio, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| LUPIN.NS | VALID |  | eps_cagr_5yr, current_ratio, debt_service_coverage |
| M&MFIN.NS | VALID |  | roce, eps_cagr_5yr, current_ratio, debt_service_coverage, free_cash_flow |
| MARUTI.NS | VALID |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| MRF.NS | VALID |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| NESTLEIND.NS | VALID |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| NTPC.NS | WEAK |  | eps_cagr_5yr, current_ratio, debt_service_coverage |
| Nuvama.NS | VALID |  | eps_cagr_5yr, current_ratio, debt_service_coverage, free_cash_flow |
| OLAELEC.NS | WEAK |  | profit_cagr_5yr, eps_cagr_5yr, pe_ratio, peg_ratio, current_ratio, debt_service_coverage |
| ONGC.NS | WEAK |  | eps_cagr_5yr, current_ratio, debt_service_coverage |
| PGHH.NS | VALID |  | eps_cagr_5yr, current_ratio, debt_service_coverage |
| POWERGRID.NS | WEAK |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| RELIANCE.NS | WEAK |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| SBIN.NS | VALID |  | roce, debt_to_equity, eps_cagr_5yr, current_ratio, debt_service_coverage, free_cash_flow |
| SUNPHARMA.NS | VALID |  | eps_cagr_5yr, current_ratio, debt_service_coverage |
| TATACONSUM.NS | WEAK |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| TATASTEEL.NS | WEAK |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| TCS | INVALID | roe, revenue_cagr_5yr, debt_to_equity | roe, roce, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, pe_ratio, pb_ratio, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| TCS.NS | VALID |  | eps_cagr_5yr, current_ratio, debt_service_coverage |
| TECHM.NS | VALID |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| TITAN.NS | VALID |  | eps_cagr_5yr, current_ratio, debt_service_coverage |
| ULTRACEMCO.NS | WEAK |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| VEDL.NS | VALID |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
| WIPRO.NS | VALID |  | profit_cagr_5yr, eps_cagr_5yr, current_ratio, debt_service_coverage |
