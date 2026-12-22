"""
Unit Tests for Common Reference Live DataFrame
Tests validation, data processing, and integration
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

from common_reference_live_dataframe import CommonReferenceLiveDataFrame
from exchange_config import ExchangeConfig, ExchangeRegion
from data_validator import DataValidator


class TestDataValidator:
    """Test data validation utilities"""

    @pytest.fixture
    def sample_dataframe(self):
        """Create a valid sample DataFrame"""
        dates = pd.date_range(start="2025-01-01", periods=100)
        return pd.DataFrame({
            "Open": np.random.uniform(100, 110, 100),
            "High": np.random.uniform(110, 120, 100),
            "Low": np.random.uniform(90, 100, 100),
            "Close": np.random.uniform(100, 110, 100),
            "Volume": np.random.uniform(1000000, 2000000, 100),
            "Adj Close": np.random.uniform(100, 110, 100),
        }, index=dates)

    def test_validate_dataframe_valid(self, sample_dataframe):
        """Test validation of valid dataframe"""
        is_valid, message = DataValidator.validate_dataframe(sample_dataframe, "TEST")
        assert is_valid
        assert "Valid" in message

    def test_validate_dataframe_empty(self):
        """Test validation fails on empty dataframe"""
        empty_df = pd.DataFrame()
        is_valid, message = DataValidator.validate_dataframe(empty_df, "TEST")
        assert not is_valid

    def test_validate_dataframe_missing_columns(self):
        """Test validation fails with missing columns"""
        df = pd.DataFrame({"Open": [1, 2, 3]})
        is_valid, message = DataValidator.validate_dataframe(df, "TEST")
        assert not is_valid

    def test_check_price_consistency_valid(self, sample_dataframe):
        """Test price consistency check on valid data"""
        # Fix the data to be consistent
        sample_dataframe["High"] = sample_dataframe[["Open", "Close"]].max(axis=1) + 5
        sample_dataframe["Low"] = sample_dataframe[["Open", "Close"]].min(axis=1) - 5

        is_valid, issues = DataValidator.check_price_consistency(sample_dataframe, "TEST")
        assert is_valid
        assert len(issues) == 0

    def test_check_price_consistency_invalid(self):
        """Test price consistency detection"""
        df = pd.DataFrame({
            "Open": [100, 101],
            "High": [90, 95],  # Invalid: High < Open
            "Low": [80, 85],
            "Close": [99, 100],
        })
        df.index = pd.DatetimeIndex(["2025-01-01", "2025-01-02"])

        is_valid, issues = DataValidator.check_price_consistency(df, "TEST")
        assert not is_valid
        assert len(issues) > 0

    def test_check_volume_validity_negative(self):
        """Test negative volume detection"""
        df = pd.DataFrame({
            "Volume": [-1000, 1000000, 1000000],
        })
        df.index = pd.DatetimeIndex(["2025-01-01", "2025-01-02", "2025-01-03"])

        is_valid, message = DataValidator.check_volume_validity(df, "TEST")
        assert not is_valid

    def test_normalize_dataframe(self, sample_dataframe):
        """Test dataframe normalization"""
        sample_dataframe.iloc[0, 0] = np.nan
        original_nans = sample_dataframe.isnull().sum().sum()

        normalized = DataValidator.normalize_dataframe(sample_dataframe, "TEST")

        # Should have reduced NaNs (forward fill applied)
        assert normalized.isnull().sum().sum() <= original_nans


class TestExchangeConfig:
    """Test exchange configuration"""

    def test_get_all_exchanges(self):
        """Test retrieving all exchanges"""
        exchanges = ExchangeConfig.get_all_exchanges()
        assert len(exchanges) > 0
        assert "NYSE" in exchanges
        assert "NASDAQ" in exchanges

    def test_get_all_indices(self):
        """Test retrieving all indices"""
        indices = ExchangeConfig.get_all_indices()
        assert "SPY" in indices
        assert "^N225" in indices
        assert "^GDAXI" in indices

    def test_get_indices_by_region(self):
        """Test region-specific index retrieval"""
        us_indices = ExchangeConfig.get_indices_by_region(ExchangeRegion.US)
        assert "SPY" in us_indices
        assert len(us_indices) > 0

        asia_indices = ExchangeConfig.get_indices_by_region(ExchangeRegion.ASIA)
        assert "^N225" in asia_indices
        assert len(asia_indices) > 0

    def test_get_tickers_list(self):
        """Test getting all tickers"""
        tickers = ExchangeConfig.get_tickers_list()
        assert len(tickers) > 0
        assert "SPY" in tickers

    def test_get_tickers_by_region(self):
        """Test getting tickers by region"""
        us_tickers = ExchangeConfig.get_tickers_by_region(ExchangeRegion.US)
        assert len(us_tickers) > 0
        assert "SPY" in us_tickers


class TestCommonReferenceLiveDataFrame:
    """Test main CRLD class"""

    def test_initialization_default(self):
        """Test default initialization"""
        crld = CommonReferenceLiveDataFrame()
        assert crld.tickers is not None
        assert len(crld.tickers) > 0
        assert crld.cache_enabled is True
        assert crld.auto_refresh is False

    def test_initialization_custom_tickers(self):
        """Test initialization with custom tickers"""
        custom_tickers = ["SPY", "^N225"]
        crld = CommonReferenceLiveDataFrame(tickers=custom_tickers)
        assert crld.tickers == custom_tickers

    def test_initialization_custom_regions(self):
        """Test initialization with specific regions"""
        regions = [ExchangeRegion.US]
        crld = CommonReferenceLiveDataFrame(regions=regions)
        assert "SPY" in crld.tickers
        assert "^N225" not in crld.tickers  # Asia not included

    def test_initialization_auto_refresh(self):
        """Test initialization with auto-refresh"""
        crld = CommonReferenceLiveDataFrame(auto_refresh=False)
        assert crld.auto_refresh is False

    @pytest.mark.integration
    def test_fetch_live_data_real(self):
        """Test real data fetching (requires internet)"""
        crld = CommonReferenceLiveDataFrame(tickers=["SPY"])
        raw_data = crld.fetch_live_data(start_date="2025-01-01")
        
        assert len(raw_data) > 0
        assert "SPY" in raw_data
        assert not raw_data["SPY"].empty

    def test_fetch_live_data_empty_tickers(self):
        """Test fetch with no tickers"""
        crld = CommonReferenceLiveDataFrame(tickers=[])
        raw_data = crld.fetch_live_data()
        assert len(raw_data) == 0

    @pytest.mark.integration
    def test_build_live_dataframe_real(self):
        """Test building dataframe from real data"""
        crld = CommonReferenceLiveDataFrame(tickers=["SPY"])
        crld.fetch_live_data(start_date="2025-01-01")
        live_df = crld.build_live_dataframe()

        assert not live_df.empty
        assert len(live_df) > 0
        # Should have created multiple columns
        assert len(live_df.columns) > 1

    def test_build_live_dataframe_no_data(self):
        """Test building with no fetched data"""
        crld = CommonReferenceLiveDataFrame()
        live_df = crld.build_live_dataframe()
        assert live_df.empty

    @pytest.mark.integration
    def test_get_ticker_data_real(self):
        """Test retrieving specific ticker data"""
        crld = CommonReferenceLiveDataFrame(tickers=["SPY", "^N225"])
        crld.fetch_live_data(start_date="2025-01-01")

        spy_data = crld.get_ticker_data("SPY")
        assert spy_data is not None
        assert not spy_data.empty

    def test_get_ticker_data_nonexistent(self):
        """Test retrieving non-existent ticker"""
        crld = CommonReferenceLiveDataFrame()
        data = crld.get_ticker_data("NONEXISTENT")
        assert data is None

    @pytest.mark.integration
    def test_get_region_dataframe_real(self):
        """Test getting region-specific dataframe"""
        crld = CommonReferenceLiveDataFrame()
        crld.fetch_live_data(start_date="2025-01-01")
        crld.build_live_dataframe()

        us_df = crld.get_region_dataframe(ExchangeRegion.US)
        assert not us_df.empty
        # Should have US ticker columns
        assert any("spy" in col.lower() for col in us_df.columns)

    def test_get_region_dataframe_no_data(self):
        """Test getting region dataframe without data"""
        crld = CommonReferenceLiveDataFrame()
        us_df = crld.get_region_dataframe(ExchangeRegion.US)
        assert us_df.empty

    @pytest.mark.integration
    def test_get_market_correlation_real(self):
        """Test correlation calculation"""
        crld = CommonReferenceLiveDataFrame(tickers=["SPY", "^GDAXI"])
        crld.fetch_live_data(start_date="2025-01-01")
        crld.build_live_dataframe()

        corr = crld.get_market_correlation()
        assert not corr.empty
        # Correlation with itself should be 1.0
        assert corr.iloc[0, 0] == pytest.approx(1.0, abs=0.01)

    def test_get_market_correlation_no_data(self):
        """Test correlation with no data"""
        crld = CommonReferenceLiveDataFrame()
        corr = crld.get_market_correlation()
        assert corr.empty

    @pytest.mark.integration
    def test_get_summary_stats_real(self):
        """Test summary statistics"""
        crld = CommonReferenceLiveDataFrame(tickers=["SPY"])
        crld.fetch_live_data(start_date="2025-01-01")

        stats = crld.get_summary_stats()
        assert "SPY" in stats
        assert "current_price" in stats["SPY"]
        assert "pct_change" in stats["SPY"]

    def test_get_summary_stats_no_data(self):
        """Test summary with no data"""
        crld = CommonReferenceLiveDataFrame()
        stats = crld.get_summary_stats()
        assert len(stats) == 0

    def test_repr(self):
        """Test string representation"""
        crld = CommonReferenceLiveDataFrame(tickers=["SPY"])
        repr_str = repr(crld)
        assert "CommonReferenceLiveDataFrame" in repr_str
        assert "SPY" not in repr_str or "tickers" in repr_str


class TestIntegration:
    """Integration tests for complete workflow"""

    @pytest.mark.integration
    def test_complete_workflow(self):
        """Test complete workflow from initialization to analysis"""
        # Initialize
        crld = CommonReferenceLiveDataFrame(
            regions=[ExchangeRegion.US],
            cache_enabled=True
        )

        # Fetch data
        raw_data = crld.fetch_live_data(start_date="2025-01-01")
        assert len(raw_data) > 0

        # Build dataframe
        live_df = crld.build_live_dataframe()
        assert not live_df.empty

        # Get statistics
        stats = crld.get_summary_stats()
        assert len(stats) > 0

        # Export
        success = crld.export_to_csv("test_export.csv")
        assert success


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-m", "not integration"])
