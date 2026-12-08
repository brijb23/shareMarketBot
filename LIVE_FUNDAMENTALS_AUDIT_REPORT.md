# Live fundamentals loader audit

Run date: 2026-12-08. Read-only yfinance loader; no fundamentals CSVs were written.
Sampling: random seed 20261208, 100 tickers from the configured universe after excluding tickers with an existing fundamentals CSV.
Loaded/classified: 100; unavailable: 0.
Status counts: VALID 26, WEAK 29, INVALID 45.
Rate limiting detected: NO.

| Ticker | Status | Missing fields |
|---|---|---|
| RUCHINFRA.NS | WEAK | debt_service_coverage |
| IMFA.NS | VALID | debt_service_coverage |
| FRETAIL.NS | INVALID | roe, roce, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, pe_ratio, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| BHARATFORG.NS | WEAK | debt_service_coverage |
| MAYASHEEL.NS | INVALID | roe, roce, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, pe_ratio, pb_ratio, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| JAINSTUDIO.NS | INVALID | roe, roce, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, pe_ratio, pb_ratio, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| SUBEXLTD.NS | WEAK | peg_ratio, debt_service_coverage |
| GRPLTD.NS | WEAK | debt_service_coverage |
| RUBICON.NS | INVALID | revenue_cagr_5yr, debt_service_coverage |
| PRECISION.NS | INVALID | roe, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| PRAMARA.NS | INVALID | roe, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, pe_ratio, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| VENUSPIPES.NS | VALID | debt_service_coverage |
| GOLDENTOBC.NS | INVALID | roe, roce, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, peg_ratio, current_ratio, debt_service_coverage, free_cash_flow |
| MAGNUM.NS | WEAK | profit_cagr_5yr, eps_cagr_5yr, pe_ratio, peg_ratio, debt_service_coverage |
| DIVINEHIRA.NS | INVALID | roe, roce, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, pe_ratio, pb_ratio, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| ICDSLTD.NS | INVALID | roe, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, pb_ratio, current_ratio, debt_service_coverage, free_cash_flow |
| BLUECHIP.NS | INVALID | roe, roce, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, pe_ratio, peg_ratio, debt_service_coverage |
| WINSOME.NS | INVALID | roe, roce, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, pe_ratio, peg_ratio, debt_service_coverage, free_cash_flow |
| RADIOWALLA.NS | INVALID | roe, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| DIVGIITTS.NS | VALID | debt_service_coverage |
| TGL.NS | INVALID | roe, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| VLEGOV.NS | INVALID | roe, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, pe_ratio, peg_ratio, debt_service_coverage, free_cash_flow |
| SWASTIK.NS | INVALID | roe, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, pe_ratio, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| SKIL.NS | INVALID | roe, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, pe_ratio, peg_ratio, current_ratio, debt_service_coverage, free_cash_flow |
| MAZDA.NS | INVALID | debt_to_equity, debt_service_coverage |
| MAANALU.NS | WEAK | debt_service_coverage |
| ASAHIINDIA.NS | WEAK | debt_service_coverage |
| JBCHEPHARM.NS | VALID | peg_ratio, dividend_yield, debt_service_coverage |
| KHFM.NS | INVALID | roe, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| SHAREINDIA.NS | VALID | debt_service_coverage, free_cash_flow |
| SPCL.NS | INVALID | roe, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| HCG.NS | WEAK | peg_ratio, debt_service_coverage |
| LEMERITE.NS | WEAK | pe_ratio, peg_ratio, debt_service_coverage |
| LTFOODS.NS | VALID | debt_service_coverage |
| URBANCO.NS | WEAK | profit_cagr_5yr, eps_cagr_5yr, pe_ratio, peg_ratio, debt_service_coverage |
| SAAKSHI.NS | INVALID | roe, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| ANTELOPUS.NS | INVALID | roe, debt_service_coverage, free_cash_flow |
| DCMFINSERV.NS | INVALID | roe, roce, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, pe_ratio, peg_ratio, debt_service_coverage, free_cash_flow |
| DHANUKA.NS | VALID | debt_service_coverage |
| SONACOMS.NS | VALID | debt_service_coverage |
| ASHOKA.NS | VALID | profit_cagr_5yr, eps_cagr_5yr, debt_service_coverage |
| GODREJPROP.NS | WEAK | debt_service_coverage |
| RESPONIND.NS | WEAK | debt_service_coverage |
| VAKRANGEE.NS | WEAK | debt_service_coverage |
| KRISHANA.NS | VALID | debt_service_coverage |
| CSBBANK.NS | VALID | roce, debt_to_equity, current_ratio, debt_service_coverage, free_cash_flow |
| INDRAMEDCO.NS | VALID | debt_service_coverage |
| IRCON.NS | WEAK | debt_service_coverage |
| ICIL.NS | WEAK | debt_service_coverage |
| JSL.NS | VALID | debt_service_coverage |
| RBMINFRA.NS | INVALID | roe, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| RANEHOLDIN.NS | VALID | debt_service_coverage |
| COSMOFIRST.NS | WEAK | debt_service_coverage |
| AMBUJACEM.NS | WEAK | debt_service_coverage |
| GARUDA.NS | VALID | debt_service_coverage |
| SHUBHLAXMI.NS | INVALID | roe, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| CREST.NS | VALID | debt_service_coverage |
| SRGHFL.NS | INVALID | roe, current_ratio, debt_service_coverage, free_cash_flow |
| AEROENTER.NS | VALID | debt_service_coverage |
| HARIOMPIPE.NS | VALID | debt_service_coverage |
| SUNLITE.NS | INVALID | roe, roce, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, pe_ratio, pb_ratio, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| AARTIPHARM.NS | INVALID | roe, current_ratio, debt_service_coverage, free_cash_flow |
| INDSWFTLAB.NS | WEAK | debt_service_coverage |
| RAJOOENG.NS | VALID | debt_service_coverage |
| PPLPHARMA.NS | WEAK | profit_cagr_5yr, eps_cagr_5yr, pe_ratio, peg_ratio, debt_service_coverage |
| JFLLIFE.NS | INVALID | roe, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| HAVELLS.NS | VALID | debt_service_coverage |
| BLUSPRING.NS | INVALID | revenue_cagr_5yr, peg_ratio, debt_service_coverage |
| HINDOILEXP.NS | WEAK | debt_service_coverage |
| MEDIASSIST.NS | WEAK | debt_service_coverage |
| NEULANDLAB.NS | VALID | debt_service_coverage |
| ELECTCAST.NS | WEAK | debt_service_coverage |
| PASUPTAC.NS | VALID | debt_service_coverage |
| SEPC.NS | WEAK | profit_cagr_5yr, eps_cagr_5yr, pe_ratio, peg_ratio, debt_service_coverage |
| TDPOWERSYS.NS | VALID | debt_service_coverage |
| VGINFOTECH.NS | INVALID | roe, roce, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, pe_ratio, pb_ratio, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| AURIGROW.NS | WEAK | profit_cagr_5yr, eps_cagr_5yr, peg_ratio, debt_service_coverage |
| SUNDROP.NS | WEAK | profit_cagr_5yr, eps_cagr_5yr, debt_service_coverage |
| ANUP.NS | VALID | debt_service_coverage |
| TSC.NS | INVALID | roe, roce, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, pe_ratio, pb_ratio, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| SPECTSTM.NS | WEAK | debt_service_coverage, free_cash_flow |
| SANDESH.NS | INVALID | debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, debt_service_coverage |
| LAXMIINDIA.NS | VALID | debt_service_coverage, free_cash_flow |
| AKUMS.NS | WEAK | debt_service_coverage |
| GCHOTELS.NS | INVALID | roe, roce, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, pe_ratio, pb_ratio, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| UNIVPHOTO.NS | INVALID | debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, debt_service_coverage |
| DCCL.NS | INVALID | roe, roce, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, pe_ratio, pb_ratio, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| TUNWAL.NS | INVALID | roe, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| HPTL.NS | INVALID | roe, roce, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, pe_ratio, pb_ratio, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| FORCAS.NS | INVALID | roe, roce, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, pe_ratio, pb_ratio, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| HOMESFY.NS | INVALID | roe, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, pe_ratio, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| ARVINDPORT.NS | INVALID | roe, roce, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, pe_ratio, pb_ratio, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| SMCGLOBAL.NS | WEAK | debt_service_coverage, free_cash_flow |
| MANKIND.NS | VALID | debt_service_coverage |
| KREBSBIO.NS | INVALID | roe, debt_to_equity, profit_cagr_5yr, eps_cagr_5yr, pe_ratio, peg_ratio, debt_service_coverage |
| PREMIER.NS | INVALID | roe, roce, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, pe_ratio, peg_ratio, debt_service_coverage |
| MOTOGENFIN.NS | INVALID | debt_to_equity, debt_service_coverage |
| MARSHALL.NS | INVALID | roe, profit_cagr_5yr, eps_cagr_5yr, pe_ratio, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
| ACI.NS | WEAK | debt_service_coverage |
| MCDHOLDING.NS | INVALID | roe, roce, debt_to_equity, revenue_cagr_5yr, profit_cagr_5yr, eps_cagr_5yr, net_profit_margin, pe_ratio, pb_ratio, peg_ratio, dividend_yield, current_ratio, debt_service_coverage, free_cash_flow |
