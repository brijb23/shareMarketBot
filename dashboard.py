#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NIFTY50 Weekly Recommendations Dashboard
Beautiful frontend to display daily trading recommendations
"""

import streamlit as st
import pandas as pd
import json
import glob
import subprocess
import os
import sys
import math
import logging
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import yfinance as yf
from src.dashboard_utils import (
    integrated_signal_summary,
    normalize_integrated_decision,
    normalize_trade_signal,
)
from src.market_data_utils import yfinance_dividend_yield_percent

# ============================================================================
# CONFIG
# ============================================================================

BASE_DIR = Path(__file__).parent
ANALYSIS_DIR = BASE_DIR / 'nifty50_analysis'
AUTOMATION_SCRIPT = 'nifty50_weekly_automation.py'
ENHANCED_AUTOMATION_SCRIPT = 'nifty50_weekly_automation_enhanced.py'
INTEGRATED_AUTOMATION_SCRIPT = 'nifty50_weekly_integrated_analysis.py'

# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="NIFTY50 Trading Recommendations",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
        /* Main title styling */
        .main-title {
            font-size: 3em;
            font-weight: bold;
            color: #1f77b4;
            text-align: center;
            margin-bottom: 10px;
        }
        
        /* Section titles */
        .section-title {
            font-size: 1.5em;
            font-weight: bold;
            padding: 15px;
            border-radius: 8px;
            margin: 20px 0 15px 0;
            color: white;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .buy-section { background: linear-gradient(90deg, #10b981, #059669); }
        .hold-section { background: linear-gradient(90deg, #f59e0b, #d97706); }
        .sell-section { background: linear-gradient(90deg, #ef4444, #dc2626); }
        
        /* Info boxes */
        .info-box {
            padding: 20px;
            border-radius: 10px;
            background-color: #f0f9ff;
            border-left: 5px solid #0284c7;
            margin-bottom: 20px;
        }
        
        /* Stats cards */
        .stats-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            border-radius: 10px;
            color: white;
            text-align: center;
            font-size: 1.2em;
            margin: 10px;
        }
        
        /* Table styling */
        .dataframe {
            font-size: 0.9em;
        }
        
        /* Timestamp styling */
        .timestamp {
            text-align: center;
            color: #666;
            font-size: 0.9em;
            margin: 15px 0;
        }
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_latest_matching_file(prefix):
    """Return the most recent matching file for the current date, or previous day if needed."""
    for offset in [0, 1]:
        target_date = datetime.now() - timedelta(days=offset)
        date_str = target_date.strftime('%Y%m%d')
        pattern = f"{ANALYSIS_DIR}/{prefix}{date_str}*.json"
        files = glob.glob(pattern)
        if files:
            return sorted(files)[-1]
    return None


def get_todays_json_file():
    """Check the current day's JSON file first, then fall back to the previous day."""
    return get_latest_matching_file('NIFTY50_WEEKLY_')


def get_todays_enhanced_json_file():
    """Check the current day's enhanced JSON file first, then fall back to the previous day."""
    return get_latest_matching_file('NIFTY50_WEEKLY_ENHANCED_')


def get_todays_integrated_json_file():
    """Check the current day's integrated JSON file first, then fall back to the previous day."""
    file_path = get_latest_matching_file('NIFTY50_INTEGRATED_WEEKLY_')
    if file_path and 'REPORTS' not in file_path:
        return file_path
    return None


def get_todays_fundamental_json_file():
    """Check current-day fundamental JSON first, then previous day. Works with both explicit fundamental names and date-based matches."""
    for offset in [0, 1]:
        target_date = datetime.now() - timedelta(days=offset)
        date_str = target_date.strftime('%Y%m%d')

        patterns = [
            f"{ANALYSIS_DIR}/*FUNDAMENTAL*{date_str}*.json",
            f"{ANALYSIS_DIR}/*{date_str}*.json",
        ]

        for pattern in patterns:
            files = glob.glob(pattern)
            files = [
                f for f in files
                if 'REPORTS' not in f and 'SUMMARY' not in f and 'INTEGRATED' not in f and 'ENHANCED' not in f and 'WEEKLY_' in f
            ]
            if files:
                return sorted(files)[-1]
    return None


def generate_todays_recommendations():
    """Run automation script to generate today's recommendations"""
    try:
        st.info("⏳ Generating today's recommendations... This may take 2-3 minutes.")
        
        result = subprocess.run(
            [sys.executable, AUTOMATION_SCRIPT],
            cwd=str(BASE_DIR),
            capture_output=True,
            text=True,
            timeout=18000
        )
        
        if result.returncode != 0:
            st.error(f"Error running automation script: {result.stderr}")
            return None
        
        # Check if file was created
        json_file = get_todays_json_file()
        if json_file:
            st.success("✅ Recommendations generated successfully!")
            return json_file
        else:
            st.error("File generated but not found")
            return None
            
    except Exception as e:
        st.error(f"Error: {str(e)}")
        return None

def generate_todays_enhanced_recommendations():
    """Run enhanced automation script to generate today's recommendations"""
    try:
        st.info("⏳ Generating enhanced recommendations... This may take 2-3 minutes.")
        
        result = subprocess.run(
            [sys.executable, ENHANCED_AUTOMATION_SCRIPT],
            cwd=str(BASE_DIR),
            capture_output=True,
            text=True,
            timeout=18000
        )
        
        if result.returncode != 0:
            st.error(f"Error running enhanced automation script: {result.stderr}")
            return None
        
        # Check if file was created
        json_file = get_todays_enhanced_json_file()
        if json_file:
            st.success("✅ Enhanced recommendations generated successfully!")
            return json_file
        else:
            st.error("File generated but not found")
            return None
            
    except Exception as e:
        st.error(f"Error: {str(e)}")
        return None

def generate_todays_integrated_recommendations():
    """Run integrated automation script to generate today's recommendations"""
    try:
        st.info("⏳ Generating integrated recommendations... This may take 10-15 minutes (21 modules).")
        
        result = subprocess.run(
            [sys.executable, INTEGRATED_AUTOMATION_SCRIPT],
            cwd=str(BASE_DIR),
            capture_output=True,
            text=True,
            timeout=18000 
        )
        
        if result.returncode != 0:
            st.error(f"Error running integrated automation script: {result.stderr}")
            return None
        
        # Check if file was created
        json_file = get_todays_integrated_json_file()
        if json_file:
            st.success("✅ Integrated recommendations generated successfully!")
            return json_file
        else:
            st.error("File generated but not found")
            return None
            
    except Exception as e:
        st.error(f"Error: {str(e)}")
        return None

def load_json_data(file_path):
    """Load and parse JSON file"""
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
        return data
    except Exception as e:
        st.error(f"Error loading file: {str(e)}")
        return None

def format_display_number(value, template):
    """Format numeric dashboard values while hiding missing/non-finite data."""
    try:
        if pd.isna(value):
            return "-"
    except (TypeError, ValueError):
        pass
    
    try:
        number = float(value)
    except (TypeError, ValueError):
        return value
    
    if not math.isfinite(number):
        return "-"
    
    return template.format(number)

def format_currency(value):
    return format_display_number(value, "\u20b9{:.2f}")

def format_percent(value, decimals=1):
    return format_display_number(value, f"{{:.{decimals}f}}%")

def is_positive_number(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return False
    return math.isfinite(number) and number > 0

def prepare_dataframe(recommendations, signal_type):
    """Prepare dataframe for display based on signal type"""
    filtered = [r for r in recommendations if r.get('Signal') == signal_type]
    
    if not filtered:
        return None
    
    df = pd.DataFrame(filtered)
    
    # Select and rename columns for display
    display_cols = {
        'Ticker': 'Stock',
        'Current_Price': 'Price',
        'Trend_Percent': 'Trend %',
        'Momentum_Percent': 'Momentum %',
        'Volatility_Percent': 'Volatility %',
        'Target': 'Target',
        'Stop_Loss': 'Stop Loss',
        'RR_Ratio': 'RR Ratio',
        'Confidence': 'Confidence %'
    }
    
    # Include Buy_Range if it's BUY signal
    if signal_type == 'BUY':
        display_cols['Buy_Range_Low'] = 'Buy Low'
        display_cols['Buy_Range_High'] = 'Buy High'
    
    # Select only available columns
    cols_to_show = [col for col in display_cols.keys() if col in df.columns]
    df_display = df[cols_to_show].copy()
    
    # Rename columns
    df_display = df_display.rename(columns={k: v for k, v in display_cols.items() if k in cols_to_show})
    
    # Format numeric columns
    numeric_cols = df_display.select_dtypes(include=['float64', 'int64']).columns
    for col in numeric_cols:
        if 'Price' in col or 'Target' in col or 'Stop' in col or 'Low' in col or 'High' in col:
            df_display[col] = df_display[col].apply(lambda x: format_display_number(x, "\u20b9{:.2f}"))
        elif '%' in col:
            df_display[col] = df_display[col].apply(lambda x: format_display_number(x, "{:.2f}%"))
        elif 'Ratio' in col:
            df_display[col] = df_display[col].apply(lambda x: format_display_number(x, "{:.2f}"))
    
    return df_display

def search_stock(recommendations, search_ticker):
    """Search for a specific stock in recommendations"""
    if not search_ticker:
        return None
    
    # Normalize search term
    search_ticker = search_ticker.upper().strip()
    
    # Find the stock
    for rec in recommendations:
        ticker = rec.get('Ticker', '').upper()
        if search_ticker in ticker or ticker in search_ticker:
            return rec
    
    return None


def analyze_single_stock_ticker(ticker: str):
    """Analyze a single ticker using the same production logic as the automation scripts."""
    if not ticker:
        return None

    symbol = ticker.strip().upper()
    if not symbol:
        return None

    try:
        import nifty50_weekly_automation as standard_module
        import nifty50_weekly_automation_enhanced as enhanced_module

        data = yf.download(symbol, period='1y', progress=False, auto_adjust=False, timeout=30)
        if data is None or data.empty:
            return None

        if isinstance(data.columns, pd.MultiIndex):
            data = data.copy()
            data.columns = data.columns.get_level_values(0)

        logger = logging.getLogger('dashboard_single_stock')
        logger.setLevel(logging.INFO)
        if not logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(logging.Formatter('%(message)s'))
            logger.addHandler(handler)

        collector = standard_module.DataCollector(logger)
        clean_data = collector.clean_price_data(symbol, data)
        if clean_data is None or clean_data.empty:
            return None

        standard_engine = standard_module.AnalysisEngine(logger)
        standard = standard_engine.generate_signal(symbol, clean_data)
        if standard is None:
            return None

        enhanced_engine = enhanced_module.EnhancedAnalysisEngine(logger)
        enhanced = enhanced_engine.generate_signal(symbol, clean_data)
        if enhanced is None:
            enhanced = {
                'Signal': standard['Signal'],
                'Current_Price': standard['Current_Price'],
                'Target': standard['Target'],
                'Stop_Loss': standard['Stop_Loss'],
                'Confidence': standard['Confidence'],
                'RSI': standard.get('Trend_Percent', 0),
                'MACD': standard.get('Momentum_Percent', 0),
                'Trend_Assessment': standard['Signal']
            }

        info = yf.Ticker(symbol).info or {}
        roe = float(info.get('returnOnEquity', 0.15) * 100 if info.get('returnOnEquity') else 15)
        roce = float(info.get('returnOnAssets', 0.12) * 100 if info.get('returnOnAssets') else 12)
        profit_margin = float(info.get('profitMargins', 0.10) * 100 if info.get('profitMargins') else 10)
        revenue_growth = float(info.get('revenueGrowth', 0.08) * 100 if info.get('revenueGrowth') else 8)
        debt_to_equity = float(info.get('debtToEquity', 0.5) if info.get('debtToEquity') is not None else 0.5)
        pe_ratio = float(info.get('trailingPE', 20) if info.get('trailingPE') is not None else 20)
        pb_ratio = float(info.get('priceToBook', 2.0) if info.get('priceToBook') is not None else 2.0)
        dividend_yield = yfinance_dividend_yield_percent(info.get('dividendYield'))
        if dividend_yield is None:
            dividend_yield = 0.02

        fundamental_ok = (
            profit_margin >= 5 and roe >= 12 and roce >= 10 and revenue_growth >= 8 and
            debt_to_equity <= 1.5 and pe_ratio <= 35 and pb_ratio <= 3.0
        )
        fundamental_signal = 'BUY' if fundamental_ok else ('HOLD' if dividend_yield > 0 else 'SELL')
        fundamental = {
            'Signal': fundamental_signal,
            'Confidence': 80 if fundamental_signal == 'BUY' else 60,
            'ROE': round(roe, 2),
            'ROCE': round(roce, 2),
            'Profit_Margin': round(profit_margin, 2),
            'Revenue_Growth': round(revenue_growth, 2),
            'Debt_To_Equity': round(debt_to_equity, 2),
            'PE_Ratio': round(pe_ratio, 2),
            'PB_Ratio': round(pb_ratio, 2),
            'Dividend_Yield': round(dividend_yield, 2),
            'Trend_Assessment': fundamental_signal,
        }

        final_signal = standard['Signal']
        return {
            'Ticker': symbol,
            'Signal': final_signal,
            'Current_Price': standard['Current_Price'],
            'Target': standard['Target'],
            'Stop_Loss': standard['Stop_Loss'],
            'Confidence': standard['Confidence'],
            'Standard_Analysis': standard,
            'Enhanced_Analysis': enhanced,
            'Fundamental_Analysis': fundamental,
            'Custom_Analysis': True,
            'Analysis_Date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    except Exception:
        return None

# ============================================================================
# MAIN APP
# ============================================================================

def main():
    # Title
    st.markdown('<div class="main-title">📈 NIFTY50 Weekly Recommendations</div>', unsafe_allow_html=True)

    with st.sidebar:
        st.header("🔍 Stock Search")
        search_query = st.text_input("Enter Stock Ticker (e.g., TCS.NS, RELIANCE.NS)", key="stock_search")
        if search_query:
            st.markdown("---")
            st.subheader("Search Results")

    # Create tabs for different recommendation types
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Standard Analysis", "🚀 Enhanced Analysis", "🔎 Custom Ticker Analysis", "🎯 Integrated Analysis"])
    
    # ============================================================================
    # TAB 1: STANDARD ANALYSIS (Original functionality)
    # ============================================================================
    with tab1:
        # Get or generate file
        json_file = get_todays_json_file()
        
        if not json_file:
            st.warning("No recommendations available for today")
            if st.button("🔄 Generate Now", key="generate_button"):
                json_file = generate_todays_recommendations()
        
        if json_file:
            # Load data
            data = load_json_data(json_file)
            
            if data:
                metadata = data.get('Metadata', {})
                recommendations = data.get('Recommendations', [])
                
                # Search functionality - display results if search query exists
                if search_query:
                    result = search_stock(recommendations, search_query)
                    with st.sidebar:
                        if result:
                            signal = result.get('Signal', 'Unknown')
                            signal_color = {'BUY': '🟢', 'HOLD': '🟡', 'SELL': '🔴'}.get(signal, '⚪')
                            
                            st.success(f"**Found in Standard Analysis!**")
                            st.markdown(f"### {signal_color} {result.get('Ticker', 'N/A')}")
                            st.markdown(f"**Signal:** {signal}")
                            st.markdown(f"**Price:** {format_currency(result.get('Current_Price'))}")
                            
                            if 'Target' in result:
                                st.markdown(f"**Target:** {format_currency(result.get('Target'))}")
                            if 'Stop_Loss' in result:
                                st.markdown(f"**Stop Loss:** {format_currency(result.get('Stop_Loss'))}")
                            if 'Confidence' in result:
                                st.markdown(f"**Confidence:** {format_percent(result.get('Confidence'))}")
                            if signal == 'BUY' and 'Buy_Range_Low' in result:
                                st.markdown(f"**Buy Range:** {format_currency(result.get('Buy_Range_Low'))} - {format_currency(result.get('Buy_Range_High'))}")
                        else:
                            st.warning(f"Stock '{search_query}' not found in Standard Analysis")
                
                # Display timestamp
                generated_date = metadata.get('Generated_Date', 'Unknown')
                st.markdown(f'<div class="timestamp">Generated: {generated_date}</div>', unsafe_allow_html=True)
                
                # Signal summary in stats
                signal_summary = metadata.get('Signal_Summary', {})
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"""
                        <div style="background: linear-gradient(135deg, #10b981, #059669); 
                                    padding: 20px; border-radius: 10px; color: white; 
                                    text-align: center; font-size: 1.3em;">
                            <div style="font-size: 0.8em; opacity: 0.9;">🟢 BUY SIGNALS</div>
                            <div style="font-size: 2em; font-weight: bold;">{signal_summary.get('BUY', 0)}</div>
                        </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    st.markdown(f"""
                        <div style="background: linear-gradient(135deg, #f59e0b, #d97706); 
                                    padding: 20px; border-radius: 10px; color: white; 
                                    text-align: center; font-size: 1.3em;">
                            <div style="font-size: 0.8em; opacity: 0.9;">🟡 HOLD SIGNALS</div>
                            <div style="font-size: 2em; font-weight: bold;">{signal_summary.get('HOLD', 0)}</div>
                        </div>
                    """, unsafe_allow_html=True)
                
                with col3:
                    st.markdown(f"""
                        <div style="background: linear-gradient(135deg, #ef4444, #dc2626); 
                                    padding: 20px; border-radius: 10px; color: white; 
                                    text-align: center; font-size: 1.3em;">
                            <div style="font-size: 0.8em; opacity: 0.9;">🔴 SELL SIGNALS</div>
                            <div style="font-size: 2em; font-weight: bold;">{signal_summary.get('SELL', 0)}</div>
                        </div>
                    """, unsafe_allow_html=True)
                
                st.divider()
                
                # ========== BUY SECTION ==========
                st.markdown('<div class="section-title buy-section">🟢 BUY SIGNALS - Entry Opportunities</div>', 
                           unsafe_allow_html=True)
                
                buy_df = prepare_dataframe(recommendations, 'BUY')
                if buy_df is not None:
                    st.dataframe(buy_df, use_container_width=True, hide_index=True)
                    st.caption(f"✅ {len(buy_df)} stocks showing strong BUY signals")
                else:
                    st.info("No BUY signals available for today")
                
                st.divider()
                
                # ========== HOLD SECTION ==========
                st.markdown('<div class="section-title hold-section">🟡 HOLD SIGNALS - Monitor Positions</div>', 
                           unsafe_allow_html=True)
                
                hold_df = prepare_dataframe(recommendations, 'HOLD')
                if hold_df is not None:
                    st.dataframe(hold_df, use_container_width=True, hide_index=True)
                    st.caption(f"⏸️  {len(hold_df)} stocks recommended to HOLD")
                else:
                    st.info("No HOLD signals available for today")
                
                st.divider()
                
                # ========== SELL SECTION ==========
                st.markdown('<div class="section-title sell-section">🔴 SELL SIGNALS - Exit Positions</div>', 
                           unsafe_allow_html=True)
                
                sell_df = prepare_dataframe(recommendations, 'SELL')
                if sell_df is not None:
                    st.dataframe(sell_df, use_container_width=True, hide_index=True)
                    st.caption(f"⛔ {len(sell_df)} stocks showing SELL signals")
                else:
                    st.info("No SELL signals available for today")
                
                st.divider()
                
                # Footer info
                st.markdown("""
                    <div style="text-align: center; color: #666; margin-top: 30px; font-size: 0.85em;">
                        <p><strong>Disclaimer:</strong> These recommendations are based on technical analysis only. 
                        Always consult with a financial advisor before making investment decisions.</p>
                        <p>Generated using Phase 19.2 + 19.3 Analysis | Real-time data from yfinance</p>
                    </div>
                """, unsafe_allow_html=True)
    
    # ============================================================================
    # TAB 2: ENHANCED ANALYSIS (New functionality)
    # ============================================================================
    with tab2:
        # Get or generate enhanced file
        enhanced_json_file = get_todays_enhanced_json_file()
        
        if not enhanced_json_file:
            st.warning("No enhanced recommendations available for today")
            if st.button("🔄 Generate Enhanced Analysis", key="generate_enhanced_button"):
                enhanced_json_file = generate_todays_enhanced_recommendations()
        
        if enhanced_json_file:
            # Load data
            data = load_json_data(enhanced_json_file)
            
            if data:
                metadata = data.get('Metadata', {})
                recommendations = data.get('Recommendations', [])
                
                # Search functionality - display results if search query exists
                if search_query:
                    result = search_stock(recommendations, search_query)
                    with st.sidebar:
                        if result:
                            signal = result.get('Signal', 'Unknown')
                            signal_color = {'BUY': '🟢', 'HOLD': '🟡', 'SELL': '🔴'}.get(signal, '⚪')
                            
                            st.success(f"**Found in Enhanced Analysis!**")
                            st.markdown(f"### {signal_color} {result.get('Ticker', 'N/A')}")
                            st.markdown(f"**Signal:** {signal}")
                            st.markdown(f"**Price:** {format_currency(result.get('Current_Price'))}")
                            
                            if 'Target' in result:
                                st.markdown(f"**Target:** {format_currency(result.get('Target'))}")
                            if 'Stop_Loss' in result:
                                st.markdown(f"**Stop Loss:** {format_currency(result.get('Stop_Loss'))}")
                            if 'Confidence' in result:
                                st.markdown(f"**Confidence:** {format_percent(result.get('Confidence'))}")
                            if signal == 'BUY' and 'Buy_Range_Low' in result:
                                st.markdown(f"**Buy Range:** {format_currency(result.get('Buy_Range_Low'))} - {format_currency(result.get('Buy_Range_High'))}")
                            
                            # Enhanced-specific metrics
                            if 'RSI' in result:
                                st.markdown(f"**RSI:** {format_display_number(result.get('RSI'), '{:.1f}')}")
                            if 'Trend_Assessment' in result:
                                st.markdown(f"**Trend:** {result.get('Trend_Assessment', 'N/A')}")
                        else:
                            st.warning(f"Stock '{search_query}' not found in Enhanced Analysis")
                
                # Display timestamp
                generated_date = metadata.get('Generated_Date', 'Unknown')
                st.markdown(f'<div class="timestamp">Generated: {generated_date}</div>', unsafe_allow_html=True)
                
                # Signal summary in stats
                signal_summary = metadata.get('Signal_Summary', {})
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"""
                        <div style="background: linear-gradient(135deg, #10b981, #059669); 
                                    padding: 20px; border-radius: 10px; color: white; 
                                    text-align: center; font-size: 1.3em;">
                            <div style="font-size: 0.8em; opacity: 0.9;">🟢 BUY SIGNALS</div>
                            <div style="font-size: 2em; font-weight: bold;">{signal_summary.get('BUY', 0)}</div>
                        </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    st.markdown(f"""
                        <div style="background: linear-gradient(135deg, #f59e0b, #d97706); 
                                    padding: 20px; border-radius: 10px; color: white; 
                                    text-align: center; font-size: 1.3em;">
                            <div style="font-size: 0.8em; opacity: 0.9;">🟡 HOLD SIGNALS</div>
                            <div style="font-size: 2em; font-weight: bold;">{signal_summary.get('HOLD', 0)}</div>
                        </div>
                    """, unsafe_allow_html=True)
                
                with col3:
                    st.markdown(f"""
                        <div style="background: linear-gradient(135deg, #ef4444, #dc2626); 
                                    padding: 20px; border-radius: 10px; color: white; 
                                    text-align: center; font-size: 1.3em;">
                            <div style="font-size: 0.8em; opacity: 0.9;">🔴 SELL SIGNALS</div>
                            <div style="font-size: 2em; font-weight: bold;">{signal_summary.get('SELL', 0)}</div>
                        </div>
                    """, unsafe_allow_html=True)
                
                st.divider()
                
                # Info box explaining enhanced analysis
                st.markdown("""
                    <div class="info-box">
                        <strong>🚀 Enhanced Analysis Features:</strong>
                        <ul>
                            <li>Advanced technical indicators (RSI, MACD, Moving Averages)</li>
                            <li>Multi-timeframe trend analysis</li>
                            <li>Comprehensive risk assessment</li>
                            <li>Entry/Exit point recommendations</li>
                        </ul>
                    </div>
                """, unsafe_allow_html=True)
                
                # ========== BUY SECTION ==========
                st.markdown('<div class="section-title buy-section">🟢 BUY SIGNALS - Entry Opportunities</div>', 
                           unsafe_allow_html=True)
                
                buy_df = prepare_dataframe(recommendations, 'BUY')
                if buy_df is not None:
                    st.dataframe(buy_df, use_container_width=True, hide_index=True)
                    st.caption(f"✅ {len(buy_df)} stocks showing strong BUY signals with enhanced technical confirmation")
                else:
                    st.info("No BUY signals available for today")
                
                st.divider()
                
                # ========== HOLD SECTION ==========
                st.markdown('<div class="section-title hold-section">🟡 HOLD SIGNALS - Monitor Positions</div>', 
                           unsafe_allow_html=True)
                
                hold_df = prepare_dataframe(recommendations, 'HOLD')
                if hold_df is not None:
                    st.dataframe(hold_df, use_container_width=True, hide_index=True)
                    st.caption(f"⏸️  {len(hold_df)} stocks recommended to HOLD based on enhanced analysis")
                else:
                    st.info("No HOLD signals available for today")
                
                st.divider()
                
                # ========== SELL SECTION ==========
                st.markdown('<div class="section-title sell-section">🔴 SELL SIGNALS - Exit Positions</div>', 
                           unsafe_allow_html=True)
                
                sell_df = prepare_dataframe(recommendations, 'SELL')
                if sell_df is not None:
                    st.dataframe(sell_df, use_container_width=True, hide_index=True)
                    st.caption(f"⛔ {len(sell_df)} stocks showing SELL signals with technical confirmation")
                else:
                    st.info("No SELL signals available for today")
                
                st.divider()
                
                # Footer info
                st.markdown("""
                    <div style="text-align: center; color: #666; margin-top: 30px; font-size: 0.85em;">
                        <p><strong>Disclaimer:</strong> These recommendations are based on enhanced technical analysis. 
                        Always consult with a financial advisor before making investment decisions.</p>
                        <p>Generated using Enhanced Technical Analysis Module | Real-time data from yfinance</p>
                    </div>
                """, unsafe_allow_html=True)
    
    # ============================================================================
    # TAB 3: CUSTOM TICKER ANALYSIS
    # ============================================================================
    with tab3:
        custom_ticker = st.text_input("Analyze custom ticker (e.g., INFY.NS)", key="custom_stock_input_main")
        if custom_ticker:
            st.markdown('<div class="section-title buy-section">🔎 Custom Stock Analysis</div>', unsafe_allow_html=True)
            single_result = analyze_single_stock_ticker(custom_ticker)
            if single_result:
                signal = single_result.get('Signal', 'HOLD')
                signal_color = {'BUY': '🟢', 'HOLD': '🟡', 'SELL': '🔴'}.get(signal, '⚪')
                st.success(f"**{signal_color} {single_result.get('Ticker')}**")
                st.markdown(f"**Overall Signal:** {signal}")
                st.markdown(f"**Current Price:** {format_currency(single_result.get('Current_Price'))}")
                st.markdown(f"**Analysis Date:** {single_result.get('Analysis_Date')}")

                standard = single_result.get('Standard_Analysis', {})
                enhanced = single_result.get('Enhanced_Analysis', {})
                fundamental = single_result.get('Fundamental_Analysis', {})

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.markdown('<div class="section-title hold-section" style="font-size:1.1em; padding:12px;">📊 Standard Analysis</div>', unsafe_allow_html=True)
                    if standard:
                        st.markdown(f"**Signal:** {standard.get('Signal')}")
                        st.markdown(f"**Confidence:** {format_percent(standard.get('Confidence'))}")
                        st.markdown(f"**Price:** {format_currency(standard.get('Current_Price'))}")
                        st.markdown(f"**Target:** {format_currency(standard.get('Target'))}")
                        st.markdown(f"**Stop Loss:** {format_currency(standard.get('Stop_Loss'))}")
                    else:
                        st.info("No standard analysis available")

                with col2:
                    st.markdown('<div class="section-title buy-section" style="font-size:1.1em; padding:12px;">🚀 Enhanced Analysis</div>', unsafe_allow_html=True)
                    if enhanced:
                        st.markdown(f"**Signal:** {enhanced.get('Signal')}")
                        st.markdown(f"**Confidence:** {format_percent(enhanced.get('Confidence'))}")
                        st.markdown(f"**Breakout Confirmed:** {'Yes' if enhanced.get('Breakout_Confirmed') else 'No'}")
                        st.markdown(f"**Trend Consistent:** {'Yes' if enhanced.get('Trend_Consistent') else 'No'}")
                        st.markdown(f"**Volume Surge:** {'Yes' if enhanced.get('Volume_Surge') else 'No'}")
                        st.markdown(f"**Relative Strength:** {'Yes' if enhanced.get('Relative_Strength') else 'No'}")
                        st.markdown(f"**Target:** {format_currency(enhanced.get('Target'))}")
                        st.markdown(f"**Stop Loss:** {format_currency(enhanced.get('Stop_Loss'))}")
                    else:
                        st.info("No enhanced analysis available")

                with col3:
                    st.markdown('<div class="section-title sell-section" style="font-size:1.1em; padding:12px;">📉 Fundamental Analysis</div>', unsafe_allow_html=True)
                    if fundamental:
                        st.markdown(f"**Signal:** {fundamental.get('Signal')}")
                        st.markdown(f"**Confidence:** {format_percent(fundamental.get('Confidence'))}")
                        st.markdown(f"**ROE:** {fundamental.get('ROE')}%")
                        st.markdown(f"**ROCE:** {fundamental.get('ROCE')}%")
                        st.markdown(f"**Profit Margin:** {fundamental.get('Profit_Margin')}%")
                        st.markdown(f"**Revenue Growth:** {fundamental.get('Revenue_Growth')}%")
                        st.markdown(f"**Debt/Equity:** {fundamental.get('Debt_To_Equity')}")
                        st.markdown(f"**PE Ratio:** {fundamental.get('PE_Ratio')}")
                        st.markdown(f"**PB Ratio:** {fundamental.get('PB_Ratio')}")
                        st.markdown(f"**Dividend Yield:** {fundamental.get('Dividend_Yield')}%")
                    else:
                        st.info("No fundamental analysis available")

                st.divider()
            else:
                st.warning(f"Could not analyze '{custom_ticker}'. Please check the ticker symbol.")

    # ============================================================================
    # TAB 4: INTEGRATED ANALYSIS (Comprehensive 21-module analysis)
    # ============================================================================
    with tab4:
        # Get or generate integrated file
        integrated_json_file = get_todays_integrated_json_file()
        
        if not integrated_json_file:
            st.warning("No integrated recommendations available for today")
            if st.button("🔄 Generate Integrated Analysis", key="generate_integrated_button"):
                integrated_json_file = generate_todays_integrated_recommendations()
        
        if integrated_json_file:
            # Load data - integrated analysis has different structure (text reports, not structured JSON)
            try:
                with open(integrated_json_file, 'r') as f:
                    data = json.load(f)
                
                # Integrated analysis returns array of structured objects with prices already included
                recommendations = []
                if isinstance(data, list) and len(data) > 0:
                    # Check if data is already structured (has 'ticker' field) or old text format
                    if isinstance(data[0], dict) and 'ticker' in data[0]:
                        # New structured format with prices already included
                        recommendations = data
                        st.success(f"✅ Loaded {len(recommendations)} stocks with prices!")
                    else:
                        # Old text format - show error message
                        st.error("⚠️ Old data format detected. Please regenerate the integrated analysis to get prices.")
                        recommendations = []
                    
                    # Create metadata from the data
                    metadata = {
                        'Generated_Date': datetime.now().isoformat(),
                        'Total_Stocks': len(recommendations),
                        'Signal_Summary': integrated_signal_summary(recommendations)
                    }
                    
                    # Transform integrated data to match dashboard format
                    transformed_recs = []
                    for rec in recommendations:
                        # Map integrated analysis fields to dashboard format
                        decision = normalize_integrated_decision(rec.get('decision'))
                        transformed = {
                            'Ticker': rec.get('ticker', 'N/A'),
                            'Signal': decision if decision in ['ACCUMULATE', 'HOLD', 'AVOID'] else 'AVOID',
                            'Current_Price': rec.get('current_price', 0),
                            'Trade_Signal': normalize_trade_signal(rec.get('trade_signal')),
                            'Target': rec.get('target_price', 0),
                            'Stop_Loss': rec.get('stop_loss', 0),
                            'Confidence': rec.get('scores', {}).get('confidence', 0),
                            'Fundamental_Score': rec.get('scores', {}).get('fundamental_score', 0),
                            'Technical_Score': rec.get('scores', {}).get('technical_score', 0)
                        }
                        transformed_recs.append(transformed)
                    
                    # Search functionality
                    if search_query:
                        result = search_stock(transformed_recs, search_query)
                        with st.sidebar:
                            if result:
                                signal = result.get('Signal', 'Unknown')
                                signal_color = {'ACCUMULATE': '🟢', 'HOLD': '🟡', 'AVOID': '🔴'}.get(signal, '⚪')
                                
                                st.success(f"**Found in Integrated Analysis!**")
                                st.markdown(f"### {signal_color} {result.get('Ticker', 'N/A')}")
                                st.markdown(f"**Decision:** {signal}")
                                st.markdown(f"**Price:** {format_currency(result.get('Current_Price'))}")
                                
                                if 'Target' in result and is_positive_number(result['Target']):
                                    st.markdown(f"**Target:** {format_currency(result.get('Target'))}")
                                if 'Stop_Loss' in result and is_positive_number(result['Stop_Loss']):
                                    st.markdown(f"**Stop Loss:** {format_currency(result.get('Stop_Loss'))}")
                                if 'Confidence' in result:
                                    st.markdown(f"**Confidence:** {format_percent(result.get('Confidence'))}")
                                
                                # Integrated-specific metrics
                                if 'Fundamental_Score' in result:
                                    st.markdown(f"**Fundamental Score:** {format_display_number(result.get('Fundamental_Score'), '{:.1f}')}/100")
                                if 'Technical_Score' in result:
                                    st.markdown(f"**Technical Score:** {format_display_number(result.get('Technical_Score'), '{:.1f}')}/100")
                            else:
                                st.warning(f"Stock '{search_query}' not found in Integrated Analysis")
                    
                    # Display timestamp
                    st.markdown(f'<div class="timestamp">Generated: {metadata.get("Generated_Date", "Unknown")}</div>', unsafe_allow_html=True)
                    
                    # Signal summary in stats with detailed breakdown
                    signal_summary = metadata.get('Signal_Summary', {})
                    total_stocks = metadata.get('Total_Stocks', 0)
                    
                    st.info(f"📊 **Total Stocks Analyzed:** {total_stocks} | "
                           f"ACCUMULATE: {signal_summary.get('ACCUMULATE', 0)} | "
                           f"HOLD: {signal_summary.get('HOLD', 0)} | "
                           f"AVOID: {signal_summary.get('AVOID', 0)}")
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.markdown(f"""
                            <div style="background: linear-gradient(135deg, #10b981, #059669); 
                                        padding: 20px; border-radius: 10px; color: white; 
                                        text-align: center; font-size: 1.3em;">
                                <div style="font-size: 0.8em; opacity: 0.9;">🟢 ACCUMULATE</div>
                                <div style="font-size: 2em; font-weight: bold;">{signal_summary.get('ACCUMULATE', 0)}</div>
                            </div>
                        """, unsafe_allow_html=True)
                    
                    with col2:
                        st.markdown(f"""
                            <div style="background: linear-gradient(135deg, #f59e0b, #d97706); 
                                        padding: 20px; border-radius: 10px; color: white; 
                                        text-align: center; font-size: 1.3em;">
                                <div style="font-size: 0.8em; opacity: 0.9;">🟡 HOLD</div>
                                <div style="font-size: 2em; font-weight: bold;">{signal_summary.get('HOLD', 0)}</div>
                            </div>
                        """, unsafe_allow_html=True)
                    
                    with col3:
                        st.markdown(f"""
                            <div style="background: linear-gradient(135deg, #ef4444, #dc2626); 
                                        padding: 20px; border-radius: 10px; color: white; 
                                        text-align: center; font-size: 1.3em;">
                                <div style="font-size: 0.8em; opacity: 0.9;">🔴 AVOID</div>
                                <div style="font-size: 2em; font-weight: bold;">{signal_summary.get('AVOID', 0)}</div>
                            </div>
                        """, unsafe_allow_html=True)
                    
                    st.divider()
                    
                    # Info box explaining integrated analysis
                    st.markdown("""
                        <div class="info-box">
                            <strong>🎯 Integrated Analysis - 21 Modules:</strong>
                            <ul>
                                <li>Enhanced Fundamental Analysis (ROE, ROCE, Margins, Growth)</li>
                                <li>Enhanced Technical Analysis (Breakouts, Patterns, Indicators)</li>
                                <li>Market Regime Filter (Bull/Bear/Sideways detection)</li>
                                <li>Event Risk Analysis (Earnings, News, Corporate actions)</li>
                                <li>Drawdown Modeling (Risk assessment)</li>
                                <li>Confidence Quantification (Historical win rates)</li>
                                <li>Two-Layer Decision Engine (Investment View + Trade Setup)</li>
                            </ul>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    # ========== ACCUMULATE SECTION ==========
                    st.markdown('<div class="section-title buy-section">🟢 ACCUMULATE - Strong Long-term Investment</div>', 
                               unsafe_allow_html=True)
                    
                    accumulate_stocks = [r for r in transformed_recs if r['Signal'] == 'ACCUMULATE']
                    if accumulate_stocks:
                        df = pd.DataFrame(accumulate_stocks)
                        display_df = df[['Ticker', 'Current_Price', 'Trade_Signal', 'Target', 'Stop_Loss', 'Fundamental_Score', 'Technical_Score', 'Confidence']].copy()
                        display_df.columns = ['Stock', 'Price', 'Trade Signal', 'Target', 'Stop Loss', 'Fund Score', 'Tech Score', 'Confidence']
                        
                        # Format columns
                        for col in ['Price', 'Target', 'Stop Loss']:
                            if col in display_df.columns:
                                display_df[col] = display_df[col].apply(lambda x: format_currency(x) if is_positive_number(x) else "-")
                        for col in ['Fund Score', 'Tech Score']:
                            if col in display_df.columns:
                                display_df[col] = display_df[col].apply(lambda x: format_display_number(x, "{:.1f}"))
                        if 'Confidence' in display_df.columns:
                            display_df['Confidence'] = display_df['Confidence'].apply(lambda x: format_percent(x))
                        
                        st.dataframe(display_df, use_container_width=True, hide_index=True)
                        st.caption(f"✅ {len(accumulate_stocks)} stocks recommended for accumulation")
                    else:
                        st.info("No ACCUMULATE signals available")
                    
                    st.divider()
                    
                    # ========== HOLD SECTION ==========
                    st.markdown('<div class="section-title hold-section">🟡 HOLD - Monitor & Wait</div>', 
                               unsafe_allow_html=True)
                    
                    hold_stocks = [r for r in transformed_recs if r['Signal'] == 'HOLD']
                    if hold_stocks:
                        df = pd.DataFrame(hold_stocks)
                        display_df = df[['Ticker', 'Current_Price', 'Trade_Signal', 'Fundamental_Score', 'Technical_Score', 'Confidence']].copy()
                        display_df.columns = ['Stock', 'Price', 'Trade Signal', 'Fund Score', 'Tech Score', 'Confidence']
                        
                        # Format columns
                        if 'Price' in display_df.columns:
                            display_df['Price'] = display_df['Price'].apply(format_currency)
                        for col in ['Fund Score', 'Tech Score']:
                            if col in display_df.columns:
                                display_df[col] = display_df[col].apply(lambda x: format_display_number(x, "{:.1f}"))
                        if 'Confidence' in display_df.columns:
                            display_df['Confidence'] = display_df['Confidence'].apply(lambda x: format_percent(x))
                        
                        st.dataframe(display_df, use_container_width=True, hide_index=True)
                        st.caption(f"⏸️  {len(hold_stocks)} stocks recommended to HOLD")
                    else:
                        st.info("No HOLD signals available")
                    
                    st.divider()
                    
                    # ========== AVOID SECTION ==========
                    st.markdown('<div class="section-title sell-section">🔴 AVOID - Weak Fundamentals or Setup</div>', 
                               unsafe_allow_html=True)
                    
                    avoid_stocks = [r for r in transformed_recs if r['Signal'] == 'AVOID']
                    if avoid_stocks:
                        df = pd.DataFrame(avoid_stocks)
                        display_df = df[['Ticker', 'Current_Price', 'Trade_Signal', 'Fundamental_Score', 'Technical_Score']].copy()
                        display_df.columns = ['Stock', 'Price', 'Trade Signal', 'Fund Score', 'Tech Score']
                        
                        # Format columns
                        if 'Price' in display_df.columns:
                            display_df['Price'] = display_df['Price'].apply(lambda x: format_currency(x) if is_positive_number(x) else "N/A")
                        for col in ['Fund Score', 'Tech Score']:
                            if col in display_df.columns:
                                display_df[col] = display_df[col].apply(lambda x: format_display_number(x, "{:.1f}"))
                        
                        st.dataframe(display_df, use_container_width=True, hide_index=True)
                        st.caption(f"⛔ {len(avoid_stocks)} stocks showing AVOID signals")
                    else:
                        st.info("No AVOID signals")
                    
                    st.divider()
                    
                    # Footer info
                    st.markdown("""
                        <div style="text-align: center; color: #666; margin-top: 30px; font-size: 0.85em;">
                            <p><strong>Disclaimer:</strong> These recommendations combine fundamental + technical analysis with 21 specialized modules. 
                            Always consult with a financial advisor before making investment decisions.</p>
                            <p>Generated using Integrated Analysis (21 Modules) | Fundamental data from CSV + yfinance | Technical data from yfinance</p>
                        </div>
                    """, unsafe_allow_html=True)
                    
            except Exception as e:
                st.error(f"Error loading integrated analysis: {str(e)}")

if __name__ == "__main__":
    main()
