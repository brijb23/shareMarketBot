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
        
        # Calculate growth rates from financials if available
        try:
            if not financials.empty and len(financials.columns) >= 2:
                # Revenue CAGR (using most recent 2 years)
                revenues = financials.loc['Total Revenue'] if 'Total Revenue' in financials.index else None
                if revenues is not None and len(revenues) >= 2:
                    revenue_cagr = ((revenues.iloc[0] / revenues.iloc[-1]) ** (1 / (len(revenues) - 1)) - 1) * 100
                else:
                    revenue_cagr = info.get('revenueGrowth', 0.10) * 100 if info.get('revenueGrowth') else 10.0
                
                # Net income for profit CAGR
                net_income = financials.loc['Net Income'] if 'Net Income' in financials.index else None
                if net_income is not None and len(net_income) >= 2:
                    profit_cagr = ((net_income.iloc[0] / net_income.iloc[-1]) ** (1 / (len(net_income) - 1)) - 1) * 100
                else:
                    profit_cagr = info.get('earningsGrowth', 0.10) * 100 if info.get('earningsGrowth') else 10.0
            else:
                revenue_cagr = info.get('revenueGrowth', 0.10) * 100 if info.get('revenueGrowth') else 10.0
                profit_cagr = info.get('earningsGrowth', 0.10) * 100 if info.get('earningsGrowth') else 10.0
        except Exception as e:
            revenue_cagr = info.get('revenueGrowth', 0.10) * 100 if info.get('revenueGrowth') else 10.0
            profit_cagr = info.get('earningsGrowth', 0.10) * 100 if info.get('earningsGrowth') else 10.0
        
        # Get cash flow data
        try:
            cashflow = stock.cashflow
            operating_cash_flow = cashflow.loc['Operating Cash Flow'].iloc[0] if not cashflow.empty and 'Operating Cash Flow' in cashflow.index else 1000000000
        except:
            operating_cash_flow = 1000000000
        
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
            'revenue_cagr': round(revenue_cagr, 1),
            'profit_cagr': round(profit_cagr, 1),
            'roce': calculate_roce(financials, balance_sheet),
            'roe': round(info.get('returnOnEquity', 0.15) * 100, 1) if info.get('returnOnEquity') else 15.0,
            'debt_to_equity': round(info.get('debtToEquity', 50) / 100, 1) if info.get('debtToEquity') else 0.5,
            'dividend_yield': yfinance_dividend_yield_percent(info.get('dividendYield')),
            'pe_ratio': round(info.get('trailingPE', 20), 6) if info.get('trailingPE') else 20.0,
            'pb_ratio': round(info.get('priceToBook', 1.5), 6) if info.get('priceToBook') else 1.5,
            'peg_ratio': round(info.get('pegRatio', 1.5), 10) if info.get('pegRatio') else 1.5,
            'operating_cash_flow': int(operating_cash_flow),
            'interest_coverage': round(info.get('interestCoverage', 5.0), 1) if info.get('interestCoverage') else 5.0,
            'margin_trend': 'Improving',  # Default, would need historical data to determine
            'net_profit': int(info.get('netIncomeToCommon', 5000000000)) if info.get('netIncomeToCommon') else 5000000000,
            'historical_pe_median': round(info.get('trailingPE', 20), 10) if info.get('trailingPE') else 20.0,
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
