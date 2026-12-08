"""
Populate fundamental data CSV files using yfinance
"""
import yfinance as yf
import pandas as pd
from pathlib import Path
from datetime import datetime
import math
import time
from src.market_data_utils import yfinance_dividend_yield_percent

def _latest_statement_value(statement, row_names):
    if statement is None or statement.empty:
        return None
    for row_name in row_names:
        if row_name not in statement.index:
            continue
        for value in statement.loc[row_name].tolist():
            try:
                number = float(value)
            except (TypeError, ValueError):
                continue
            if math.isfinite(number):
                return number
    return None


def calculate_roce(financials, balance_sheet):
    """Calculate ROCE from EBIT / (total assets - current liabilities)."""
    ebit = _latest_statement_value(financials, ("EBIT", "Ebit"))
    total_assets = _latest_statement_value(balance_sheet, ("Total Assets",))
    current_liabilities = _latest_statement_value(
        balance_sheet, ("Current Liabilities", "Total Current Liabilities")
    )
    if ebit is None or total_assets is None or current_liabilities is None:
        return None
    capital_employed = total_assets - current_liabilities
    if capital_employed <= 0:
        return None
    return round(ebit / capital_employed * 100, 1)


def calculate_revenue_cagr(financials):
    """Calculate annual revenue CAGR from at least three annual observations."""
    if financials is None or financials.empty:
        return None
    revenue_row = next(
        (name for name in ("Total Revenue", "Operating Revenue") if name in financials.index),
        None,
    )
    if revenue_row is None:
        return None
    observations = []
    for column, value in financials.loc[revenue_row].items():
        period = pd.to_datetime(column, errors="coerce")
        number = _number_or_none(value)
        if pd.isna(period) or number is None:
            continue
        observations.append((period, number))
    observations.sort(key=lambda observation: observation[0])
    if len(observations) < 3:
        return None
    first_date, first_revenue = observations[0]
    last_date, last_revenue = observations[-1]
    years = (last_date - first_date).days / 365.25
    if years < 2 or first_revenue <= 0 or last_revenue <= 0:
        return None
    return round(((last_revenue / first_revenue) ** (1 / years) - 1) * 100, 1)


def _number_or_none(value, scale=1.0):
    try:
        number = float(value) * scale
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def fetch_fundamental_data(ticker):
    """Fetch fundamental data from yfinance for a given ticker"""
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        try:
            financials = stock.financials
        except Exception:
            financials = pd.DataFrame()
        try:
            balance_sheet = stock.balance_sheet
        except Exception:
            balance_sheet = pd.DataFrame()
        
        # Use the same multi-year revenue CAGR for CSV and live analysis.
        try:
            revenue_cagr = calculate_revenue_cagr(financials)
            if not financials.empty and len(financials.columns) >= 2:
                # Net income for profit CAGR
                net_income = financials.loc['Net Income'] if 'Net Income' in financials.index else None
                if net_income is not None and len(net_income) >= 2:
                    profit_cagr = ((net_income.iloc[0] / net_income.iloc[-1]) ** (1 / (len(net_income) - 1)) - 1) * 100
                else:
                    profit_cagr = _number_or_none(info.get('earningsGrowth'), 100)
            else:
                profit_cagr = _number_or_none(info.get('earningsGrowth'), 100)
        except Exception:
            revenue_cagr = None
            profit_cagr = _number_or_none(info.get('earningsGrowth'), 100)
        
        # Get cash flow data
        try:
            cashflow = stock.cashflow
            operating_cash_flow = cashflow.loc['Operating Cash Flow'].iloc[0] if not cashflow.empty and 'Operating Cash Flow' in cashflow.index else None
        except:
            operating_cash_flow = None
        
        # Extract fundamental metrics
        profit_margin = info.get('profitMargins')
        data = {
            'symbol': ticker,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'net_profit_margin': (
                round(float(profit_margin) * 100, 1)
                if profit_margin is not None
                else None
            ),
            'revenue_cagr': round(revenue_cagr, 1) if revenue_cagr is not None else None,
            'profit_cagr': round(profit_cagr, 1) if profit_cagr is not None else None,
            'roce': calculate_roce(financials, balance_sheet),
            'roe': _number_or_none(info.get('returnOnEquity'), 100),
            'debt_to_equity': _number_or_none(info.get('debtToEquity'), 0.01),
            'dividend_yield': yfinance_dividend_yield_percent(info.get('dividendYield')),
            'pe_ratio': _number_or_none(info.get('trailingPE')),
            'pb_ratio': _number_or_none(info.get('priceToBook')),
            'peg_ratio': _number_or_none(info.get('pegRatio')),
            'operating_cash_flow': _number_or_none(operating_cash_flow),
            'free_cash_flow': _number_or_none(info.get('freeCashflow')),
            'interest_coverage': _number_or_none(info.get('interestCoverage')),
            'margin_trend': None,
            'net_profit': _number_or_none(info.get('netIncomeToCommon')),
            'historical_pe_median': None,
        }
        
        return data
    
    except Exception as e:
        print(f"Error fetching {ticker}: {str(e)}")
        return None

def main():
    # Define data directory
    data_dir = Path('data/fundamentals')
    
    if not data_dir.exists():
        print(f"Error: {data_dir} does not exist")
        return
    
    # Get all existing CSV files
    csv_files = list(data_dir.glob('*.csv'))
    
    print(f"Found {len(csv_files)} CSV files to update")
    print("=" * 80)
    
    success_count = 0
    failed_count = 0
    failed_tickers = []
    
    for csv_file in csv_files:
        ticker = csv_file.stem  # Get filename without extension
        print(f"\nProcessing {ticker}... ", end='')
        
        # Fetch data from yfinance
        data = fetch_fundamental_data(ticker)
        
        if data:
            # Create DataFrame with the data
            df = pd.DataFrame([data])
            
            # Save to CSV
            df.to_csv(csv_file, index=False)
            print(f"✓ Updated (ROE={data['roe']}%, ROCE={data['roce']}%)")
            success_count += 1
        else:
            print(f"✗ Failed")
            failed_count += 1
            failed_tickers.append(ticker)
        
        # Add delay to avoid rate limiting
        time.sleep(0.5)
    
    print("\n" + "=" * 80)
    print(f"\nSummary:")
    print(f"  Success: {success_count}")
    print(f"  Failed:  {failed_count}")
    
    if failed_tickers:
        print(f"\nFailed tickers:")
        for ticker in failed_tickers:
            print(f"  - {ticker}")

if __name__ == "__main__":
    main()
