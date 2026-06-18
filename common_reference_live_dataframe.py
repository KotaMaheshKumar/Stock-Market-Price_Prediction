"""
Common Reference Live DataFrame
Creates and maintains a unified, real-time dataframe for multiple global exchanges.

This module provides:
- Live data aggregation from multiple exchanges
- Data validation and normalization
- Real-time updates and caching
- Multi-market analysis capabilities
"""

import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from loguru import logger
import threading
import time

from exchange_config import ExchangeConfig, ExchangeRegion
from data_validator import DataValidator


class CommonReferenceLiveDataFrame:
    """
    Manages a unified live dataframe aggregating data from multiple global exchanges.
    
    Key Features:
    - Real-time data fetching from Yahoo Finance
    - Multi-exchange data consolidation (US, Europe, Asia)
    - Automatic data validation and normalization
    - Live updates with refresh mechanism
    - Correlation and relationship analysis
    - API-ready for distributed systems
    """

    def __init__(
        self,
        tickers: Optional[List[str]] = None,
        regions: Optional[List[ExchangeRegion]] = None,
        cache_enabled: bool = True,
        auto_refresh: bool = False,
        refresh_interval: int = 300  # 5 minutes
    ):
        """
        Initialize Common Reference Live DataFrame.
        
        Args:
            tickers: Custom list of tickers to include. If None, includes all configured.
            regions: List of regions to include (US, EUROPE, ASIA). If None, includes all.
            cache_enabled: Whether to cache data locally
            auto_refresh: Whether to automatically refresh data
            refresh_interval: Seconds between auto-refresh (default: 300)
        """
        self.cache_enabled = cache_enabled
        self.auto_refresh = auto_refresh
        self.refresh_interval = refresh_interval

        # Determine tickers to fetch
        if tickers:
            self.tickers = tickers
        elif regions:
            self.tickers = []
            for region in regions:
                self.tickers.extend(ExchangeConfig.get_tickers_by_region(region))
        else:
            self.tickers = ExchangeConfig.get_tickers_list()

        # Initialize data storage
        self.raw_data: Dict[str, pd.DataFrame] = {}  # Individual ticker data
        self.live_dataframe: Optional[pd.DataFrame] = None  # Unified dataframe
        self.metadata: Dict[str, Dict[str, Any]] = {}  # Ticker metadata
        self.last_update: Optional[datetime] = None
        self.lock = threading.Lock()

        logger.info(f"Initialized CommonReferenceLiveDataFrame with {len(self.tickers)} tickers")

        if auto_refresh:
            self._start_auto_refresh()

    def fetch_live_data(self, start_date: Optional[str] = None) -> Dict[str, pd.DataFrame]:
        """
        Fetch live data for all configured tickers from Yahoo Finance.
        
        Args:
            start_date: Start date for historical data (format: YYYY-MM-DD). 
                       If None, fetches last 1 year.
        
        Returns:
            Dictionary of ticker -> DataFrame
        """
        if start_date is None:
            start_date = (datetime.now() - timedelta(days=365)).strftime("%Y-%m-%d")

        today = datetime.now().strftime("%Y-%m-%d")
        tickers_str = " ".join(self.tickers)

        logger.info(f"Fetching live data for {len(self.tickers)} tickers from {start_date} to {today}")

        try:
            historical_data = yf.download(
                tickers_str,
                start=start_date,
                end=today,
                progress=False
            )

            raw_data = {}
            for ticker in self.tickers:
                try:
                    if len(self.tickers) == 1:
                        ticker_df = historical_data
                    else:
                        ticker_df = historical_data.xs(ticker, level="Ticker", axis=1)

                    if ticker_df.empty:
                        logger.warning(f"No data found for {ticker}")
                        continue

                    valid, issues = DataValidator.full_validation(ticker_df, ticker, strict=False)
                    if not valid:
                        logger.warning(f"{ticker} validation issues: {issues}")

                    normalized_df = DataValidator.normalize_dataframe(ticker_df, ticker)
                    raw_data[ticker] = normalized_df
                    self.metadata[ticker] = {
                        "region": self._get_ticker_region(ticker),
                        "exchange": self._get_ticker_exchange(ticker),
                        "last_price": normalized_df["Close"].iloc[-1] if not normalized_df.empty else None,
                        "fetch_time": datetime.now(),
                    }

                except Exception as e:
                    logger.error(f"Error processing ticker {ticker}: {str(e)}")
                    continue

            self.raw_data = raw_data
            self.last_update = datetime.now()
            logger.info(f"Successfully fetched data for {len(raw_data)} tickers")

            return raw_data

        except Exception as e:
            logger.error(f"Error fetching data: {str(e)}")
            return {}

    def build_live_dataframe(self) -> pd.DataFrame:
        """
        Build unified live dataframe from raw ticker data.
        Aggregates price changes, differences, and technical indicators.
        
        Returns:
            Unified DataFrame with all exchanges data
        """
        if not self.raw_data:
            logger.warning("No raw data available. Fetch data first using fetch_live_data()")
            return pd.DataFrame()

        logger.info("Building unified live dataframe...")

        # Use first ticker's index as reference
        first_ticker = list(self.raw_data.keys())[0]
        reference_index = self.raw_data[first_ticker].index
        live_df = pd.DataFrame(index=reference_index)

        # Add data for each ticker
        for ticker, df in self.raw_data.items():
            ticker_clean = ticker.replace("^", "").lower()

            # Price changes (Open to Open)
            live_df[f"{ticker_clean}_open_change"] = df["Open"] - df["Open"].shift(1)

            # Price changes (Close to Close)
            live_df[f"{ticker_clean}_close_change"] = df["Close"] - df["Close"].shift(1)

            # Intraday change (High - Low)
            live_df[f"{ticker_clean}_intraday_range"] = df["High"] - df["Low"]

            # Current price
            live_df[f"{ticker_clean}_price"] = df["Close"]

            # Volume indicator
            live_df[f"{ticker_clean}_volume"] = df["Volume"]

            # 7-day moving average
            live_df[f"{ticker_clean}_sma7"] = df["Close"].rolling(window=7).mean()

            # Price lag (previous day's close)
            live_df[f"{ticker_clean}_prev_close"] = df["Close"].shift(1)

        # Add metadata columns
        live_df["timestamp"] = live_df.index
        live_df["date"] = live_df.index.date

        # Remove rows with all NaN
        live_df = live_df.dropna(how="all")

        self.live_dataframe = live_df
        logger.info(f"Live dataframe built: {live_df.shape[0]} rows x {live_df.shape[1]} columns")

        return live_df

    def get_live_dataframe(self) -> Optional[pd.DataFrame]:
        """
        Get current live dataframe. Returns None if not built yet.
        
        Returns:
            Current live dataframe or None
        """
        return self.live_dataframe

    def get_ticker_data(self, ticker: str) -> Optional[pd.DataFrame]:
        """
        Get raw data for a specific ticker.
        
        Args:
            ticker: Ticker symbol
            
        Returns:
            DataFrame for ticker or None if not available
        """
        return self.raw_data.get(ticker)

    def get_region_dataframe(self, region: ExchangeRegion) -> pd.DataFrame:
        """
        Get subset of live dataframe for a specific region.
        
        Args:
            region: ExchangeRegion (US, EUROPE, ASIA)
            
        Returns:
            Filtered dataframe for region
        """
        if self.live_dataframe is None:
            return pd.DataFrame()

        tickers = ExchangeConfig.get_tickers_by_region(region)
        tickers_clean = [t.replace("^", "").lower() for t in tickers]

        # Get columns related to these tickers
        relevant_cols = [col for col in self.live_dataframe.columns
                        if any(ticker in col for ticker in tickers_clean)]
        relevant_cols.extend(["timestamp", "date"])

        return self.live_dataframe[[col for col in relevant_cols if col in self.live_dataframe.columns]]

    def get_market_correlation(self) -> pd.DataFrame:
        """
        Calculate correlation matrix between all ticker prices.
        Useful for understanding market relationships.
        
        Returns:
            Correlation matrix
        """
        if self.live_dataframe is None:
            return pd.DataFrame()

        price_cols = [col for col in self.live_dataframe.columns if "_price" in col]
        return self.live_dataframe[price_cols].corr()

    def get_summary_stats(self) -> Dict[str, Dict[str, float]]:
        """
        Get summary statistics for all indices.
        
        Returns:
            Dictionary with ticker statistics
        """
        summary = {}
        for ticker, df in self.raw_data.items():
            if df.empty:
                continue

            last_price = df["Close"].iloc[-1]
            prev_price = df["Close"].iloc[-2] if len(df) > 1 else last_price
            pct_change = ((last_price - prev_price) / prev_price * 100) if prev_price != 0 else 0

            summary[ticker] = {
                "current_price": float(last_price),
                "previous_price": float(prev_price),
                "price_change": float(last_price - prev_price),
                "pct_change": float(pct_change),
                "high_52w": float(df["High"].tail(252).max()),
                "low_52w": float(df["Low"].tail(252).min()),
                "avg_volume": float(df["Volume"].tail(20).mean()),
                "last_update": self.metadata.get(ticker, {}).get("fetch_time"),
            }

        return summary

    def refresh(self, start_date: Optional[str] = None) -> bool:
        """
        Refresh live data and rebuild dataframe.
        Thread-safe operation.
        
        Args:
            start_date: Optional start date for historical data
            
        Returns:
            True if successful, False otherwise
        """
        with self.lock:
            try:
                self.fetch_live_data(start_date)
                self.build_live_dataframe()
                logger.info("Data refresh completed successfully")
                return True
            except Exception as e:
                logger.error(f"Error during refresh: {str(e)}")
                return False

    def _start_auto_refresh(self) -> None:
        """Start background thread for automatic data refresh."""
        def refresh_loop():
            while self.auto_refresh:
                time.sleep(self.refresh_interval)
                logger.info("Auto-refresh triggered")
                self.refresh()

        thread = threading.Thread(target=refresh_loop, daemon=True)
        thread.start()
        logger.info(f"Auto-refresh started with interval: {self.refresh_interval}s")

    def _get_ticker_region(self, ticker: str) -> str:
        """Get region for a ticker"""
        all_indices = ExchangeConfig.get_all_indices()
        return self.metadata.get(ticker, {}).get("region", "UNKNOWN")

    def _get_ticker_exchange(self, ticker: str) -> str:
        """Get exchange for a ticker"""
        all_indices = ExchangeConfig.get_all_indices()
        if ticker in all_indices:
            return all_indices[ticker].get("exchange", "UNKNOWN")
        return "UNKNOWN"

    def export_to_csv(self, filename: str) -> bool:
        """
        Export live dataframe to CSV file.
        
        Args:
            filename: Output file path
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if self.live_dataframe is not None:
                self.live_dataframe.to_csv(filename)
                logger.info(f"Exported live dataframe to {filename}")
                return True
            else:
                logger.warning("No live dataframe available for export")
                return False
        except Exception as e:
            logger.error(f"Error exporting to CSV: {str(e)}")
            return False

    def __repr__(self) -> str:
        status = "Built" if self.live_dataframe is not None else "Not built"
        size = f"{self.live_dataframe.shape}" if self.live_dataframe is not None else "N/A"
        return (
            f"CommonReferenceLiveDataFrame("
            f"tickers={len(self.tickers)}, "
            f"status={status}, "
            f"shape={size}, "
            f"last_update={self.last_update})"
        )
