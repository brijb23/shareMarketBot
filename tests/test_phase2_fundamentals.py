"""Synthetic CSV and fundamental-data regression tests for Phase 2."""

import logging

import pandas as pd

import populate_fundamentals
import nifty50_weekly_integrated_analysis as integrated_module
from nifty50_weekly_integrated_analysis import IntegratedDataFetcher
from nifty50_weekly_integrated_analysis import (
    calculate_market_breadth,
    map_sector_to_stock_category,
)
from src.enhanced_fundamental_analyzer import EnhancedFundamentalAnalyzer, StockCategory
from src.confidence_quantifier import ConfidenceQuantifier, SetupType as ConfidenceSetupType
from src.two_layer_output import (
    ConfidenceReport,
    InvestmentDecision,
    InvestmentView,
    TwoLayerOutputFormatter,
)


def test_d1_profit_margin_is_saved_and_loaded_from_csv(monkeypatch, tmp_path):
    class SyntheticTicker:
        info = {"profitMargins": 0.125}
        financials = pd.DataFrame()
        cashflow = pd.DataFrame()

    monkeypatch.setattr(populate_fundamentals.yf, "Ticker", lambda ticker: SyntheticTicker())
    generated = populate_fundamentals.fetch_fundamental_data("SYNTH.NS")
    assert generated["net_profit_margin"] == 12.5

    pd.DataFrame([{
        "symbol": "SYNTH.NS",
        "date": "2026-01-01",
        "net_profit_margin": generated["net_profit_margin"],
        "roe": 20,
        "roce": 20,
        "debt_to_equity": 0.2,
        "revenue_cagr": 15,
        "profit_cagr": 12,
        "dividend_yield": 1.5,
        "pe_ratio": 20,
        "pb_ratio": 2,
    }]).to_csv(tmp_path / "SYNTH.NS.csv", index=False)
    monkeypatch.setattr(integrated_module.Config, "FUNDAMENTAL_DATA_DIR", tmp_path)

    loaded = IntegratedDataFetcher(logging.getLogger("synthetic-d1")).load_fundamental_data("SYNTH.NS")

    assert loaded["net_profit_margin"] == 12.5


def test_d2_roce_uses_ebit_over_capital_employed_not_roa(monkeypatch):
    class SyntheticTicker:
        info = {"returnOnAssets": 0.70}
        financials = pd.DataFrame(
            {"2025-03-31": [30.0]}, index=["EBIT"]
        )
        balance_sheet = pd.DataFrame(
            {"2025-03-31": [200.0, 50.0]},
            index=["Total Assets", "Current Liabilities"],
        )
        cashflow = pd.DataFrame()

    monkeypatch.setattr(populate_fundamentals.yf, "Ticker", lambda ticker: SyntheticTicker())

    result = populate_fundamentals.fetch_fundamental_data("SYNTH.NS")

    assert result["roce"] == 20.0


def test_d2_financial_score_excludes_roce_and_debt_equity():
    def analyze(roce, debt_equity):
        return EnhancedFundamentalAnalyzer.analyze(
            symbol="BANK.NS",
            category=StockCategory.FINANCIALS,
            pe_ratio=20,
            peg_ratio=1,
            roe=20,
            roce=roce,
            debt_equity=debt_equity,
            current_ratio=2,
            profit_margin=20,
            revenue_growth=20,
            fcf=100,
        )

    assert analyze(5, 5).overall_score == analyze(40, 0.1).overall_score


def test_d3_yfinance_dividend_yield_is_already_percent(monkeypatch):
    class SyntheticTicker:
        info = {"dividendYield": 2.14}
        financials = pd.DataFrame()
        balance_sheet = pd.DataFrame()
        cashflow = pd.DataFrame()

    monkeypatch.setattr(populate_fundamentals.yf, "Ticker", lambda ticker: SyntheticTicker())

    result = populate_fundamentals.fetch_fundamental_data("SYNTH.NS")

    assert result["dividend_yield"] == 2.14


def test_d4_missing_csv_metrics_stay_missing_and_coverage_is_reported(monkeypatch, tmp_path):
    pd.DataFrame([{"symbol": "SYNTH.NS", "date": "2026-01-01"}]).to_csv(
        tmp_path / "SYNTH.NS.csv", index=False
    )
    monkeypatch.setattr(integrated_module.Config, "FUNDAMENTAL_DATA_DIR", tmp_path)
    loaded = IntegratedDataFetcher(logging.getLogger("synthetic-d4")).load_fundamental_data(
        "SYNTH.NS"
    )

    assert pd.isna(loaded["roe"])
    assert pd.isna(loaded["pe_ratio"])
    assert pd.isna(loaded["revenue_cagr_5yr"])
    assert loaded["data_coverage"]["available"] == 0
    assert loaded["data_coverage"]["total"] > 0
    assert "roe" in loaded["data_coverage"]["missing"]


def test_d4_missing_optional_score_metrics_are_excluded_and_reweighted():
    analysis = EnhancedFundamentalAnalyzer.analyze(
        symbol="SYNTH.NS",
        category=StockCategory.INDUSTRIALS,
        pe_ratio=float("nan"),
        peg_ratio=float("nan"),
        roe=20,
        roce=float("nan"),
        debt_equity=0.2,
        current_ratio=float("nan"),
        profit_margin=float("nan"),
        revenue_growth=20,
        fcf=float("nan"),
    )

    assert analysis.overall_score == 100
    assert analysis.validity == "VALID"
    assert all(
        component.weight == 0 or component.assessment != "Missing"
        for component in analysis.components
    )


def test_d4_missing_required_metrics_make_fundamentals_invalid():
    analysis = EnhancedFundamentalAnalyzer.analyze(
        symbol="SYNTH.NS",
        category=StockCategory.INDUSTRIALS,
        pe_ratio=20,
        peg_ratio=1,
        roe=float("nan"),
        roce=18,
        debt_equity=None,
        current_ratio=2,
        profit_margin=15,
        revenue_growth=12,
        fcf=100,
    )

    assert analysis.validity == "INVALID"
    assert analysis.overall_score >= 55


def test_d5_sector_mapping_uses_exact_labels_and_neutral_default():
    assert map_sector_to_stock_category("IT") == StockCategory.TECH_IT
    assert map_sector_to_stock_category("Information Technology") == StockCategory.TECH_IT
    assert map_sector_to_stock_category("Hospitality") == StockCategory.INDUSTRIALS
    assert map_sector_to_stock_category("IT Services") == StockCategory.INDUSTRIALS
    assert map_sector_to_stock_category(None) == StockCategory.INDUSTRIALS


def test_d6_breadth_uses_only_latest_completed_session():
    dates = pd.to_datetime(["2026-02-02", "2026-02-03", "2026-02-04"])
    price_cache = {
        "ADV.NS": pd.DataFrame({"Close": [10, 11, 1]}, index=dates),
        "DEC.NS": pd.DataFrame({"Close": [11, 10, 100]}, index=dates),
        "FLAT.NS": pd.DataFrame({"Close": [10, 10, 999]}, index=dates),
    }

    breadth = calculate_market_breadth(price_cache, session_date="2026-02-04")

    assert breadth == {"advances": 1, "declines": 1, "unchanged": 1, "total": 3}


def test_d7_confidence_does_not_score_or_publish_unbacked_win_rates():
    confidence = ConfidenceQuantifier.quantify(
        setup_type=ConfidenceSetupType.BREAKOUT_RETEST,
        sector="general",
        volatility_regime="normal",
        fund_score=90,
        tech_score=90,
        rr_ratio=4,
        structure_signals=5,
        breakout_confirmed=True,
        thesis_clear=True,
        invalidation_defined=True,
        current_price_in_zone=True,
        volume_confirmed=True,
    )

    assert not hasattr(confidence, "win_rate_score")
    assert confidence.total_confidence <= 80
    assert confidence.win_scenario[0] is None
    baseline = ConfidenceQuantifier._get_baseline(
        ConfidenceSetupType.BREAKOUT_RETEST, "general", "normal"
    )
    assert not hasattr(baseline, "win_rate")
    assert not hasattr(baseline, "sample_size")

    report = ConfidenceReport(
        total_score=confidence.total_confidence,
        grade=confidence.confidence_grade,
        rr_component=confidence.rr_score,
        structure_component=confidence.structure_score,
        thesis_component=confidence.thesis_clarity_score,
        drawdown_component=confidence.drawdown_score,
        win_scenario=confidence.win_scenario,
        base_scenario=confidence.base_scenario,
        worst_scenario=confidence.worst_scenario,
        setup_type="breakout_retest",
        uncertainty_statement="Synthetic confidence report",
    )
    view = InvestmentView(
        symbol="SYNTH.NS",
        decision=InvestmentDecision.HOLD,
        thesis_summary="Synthetic thesis",
        fundamental_strengths=[],
        fundamental_risks=[],
        invalidation_condition="Synthetic invalidation",
        fund_score=80,
        sector="synthetic",
        analysis_date="2026-01-01",
    )
    output = TwoLayerOutputFormatter.format_report("SYNTH.NS", view, None, report).lower()
    assert "win rate" not in output
    assert "similar trades" not in output
    assert "win (" not in output


def test_d8_revenue_cagr_is_shared_and_requires_three_annual_points(monkeypatch, tmp_path):
    class SyntheticTicker:
        info = {
            "revenueGrowth": 0.99,
            "returnOnEquity": 0.2,
            "debtToEquity": 20,
            "trailingPE": 20,
        }
        financials = pd.DataFrame(
            [[144.0, 121.0, 100.0]],
            index=["Operating Revenue"],
            columns=pd.to_datetime(["2025-03-31", "2024-03-31", "2023-03-31"]),
        )
        balance_sheet = pd.DataFrame()
        cashflow = pd.DataFrame()

    monkeypatch.setattr(populate_fundamentals.yf, "Ticker", lambda ticker: SyntheticTicker())
    generated = populate_fundamentals.fetch_fundamental_data("SYNTH.NS")
    assert generated["revenue_cagr"] == 20.0

    csv_path = tmp_path / "SYNTH.NS.csv"
    pd.DataFrame([{
        "symbol": "SYNTH.NS", "date": "2026-01-01",
        "revenue_cagr": generated["revenue_cagr"],
    }]).to_csv(csv_path, index=False)
    monkeypatch.setattr(integrated_module.Config, "FUNDAMENTAL_DATA_DIR", tmp_path)
    csv_loaded = IntegratedDataFetcher(logging.getLogger("synthetic-d8-csv")).load_fundamental_data(
        "SYNTH.NS"
    )
    assert csv_loaded["revenue_cagr_5yr"] == 20.0

    csv_path.unlink()
    monkeypatch.setattr(integrated_module.yf, "Ticker", lambda ticker: SyntheticTicker())
    live_loaded = IntegratedDataFetcher(logging.getLogger("synthetic-d8-live")).load_fundamental_data(
        "SYNTH.NS"
    )
    assert live_loaded["revenue_cagr_5yr"] == 20.0

    class TwoYearTicker(SyntheticTicker):
        financials = SyntheticTicker.financials.iloc[:, :2]

    monkeypatch.setattr(populate_fundamentals.yf, "Ticker", lambda ticker: TwoYearTicker())
    assert populate_fundamentals.fetch_fundamental_data("SHORT.NS")["revenue_cagr"] is None
    monkeypatch.setattr(integrated_module.yf, "Ticker", lambda ticker: TwoYearTicker())
    short_live = IntegratedDataFetcher(logging.getLogger("synthetic-d8-short")).load_fundamental_data(
        "SHORT.NS"
    )
    assert pd.isna(short_live["revenue_cagr_5yr"])


def test_d9_synthetic_live_fallback_is_read_only(monkeypatch, tmp_path):
    class SyntheticTicker:
        info = {
            "sector": "Technology",
            "returnOnEquity": 0.2,
            "debtToEquity": 20,
            "revenueGrowth": 0.99,
            "profitMargins": 0.12,
        }
        financials = pd.DataFrame(
            [[144.0, 121.0, 100.0]],
            index=["Operating Revenue"],
            columns=pd.to_datetime(["2025-03-31", "2024-03-31", "2023-03-31"]),
        )
        balance_sheet = pd.DataFrame()
        cashflow = pd.DataFrame()

    monkeypatch.setattr(integrated_module.Config, "FUNDAMENTAL_DATA_DIR", tmp_path)
    monkeypatch.setattr(integrated_module.yf, "Ticker", lambda ticker: SyntheticTicker())
    loaded = IntegratedDataFetcher(logging.getLogger("synthetic-d9")).load_fundamental_data(
        "NONCSV.NS"
    )

    assert loaded["revenue_cagr_5yr"] == 20.0
    assert loaded["data_coverage"]["available"] > 0
    assert not (tmp_path / "NONCSV.NS.csv").exists()
