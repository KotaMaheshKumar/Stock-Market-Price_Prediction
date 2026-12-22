"""
Data Validation and Normalization Utilities
Ensures data quality and consistency across multiple exchanges
"""

import pandas as pd
import numpy as np
from typing import Optional, Tuple
from loguru import logger


class DataValidator:
    """
    Validates and normalizes stock market data from multiple exchanges.
    Ensures data quality, completeness, and consistency.
    """

    REQUIRED_COLUMNS = ["Open", "High", "Low", "Close", "Volume", "Adj Close"]
    EXPECTED_DTYPES = {
        "Open": ["float64", "float32"],
        "High": ["float64", "float32"],
        "Low": ["float64", "float32"],
        "Close": ["float64", "float32"],
        "Volume": ["int64", "float64"],
        "Adj Close": ["float64", "float32"],
    }

    @staticmethod
    def validate_dataframe(df: pd.DataFrame, ticker: str = "UNKNOWN") -> Tuple[bool, str]:
        """
        Validate stock data dataframe structure and content.
        
        Args:
            df: DataFrame to validate
            ticker: Ticker symbol for logging
            
        Returns:
            Tuple of (is_valid, message)
        """
        if df is None or df.empty:
            return False, f"{ticker}: DataFrame is empty or None"

        if not isinstance(df.index, pd.DatetimeIndex):
            return False, f"{ticker}: Index must be DatetimeIndex"

        missing_cols = set(DataValidator.REQUIRED_COLUMNS) - set(df.columns)
        if missing_cols:
            return False, f"{ticker}: Missing required columns: {missing_cols}"

        if len(df) < 1:
            return False, f"{ticker}: DataFrame has no rows"

        return True, f"{ticker}: Valid"

    @staticmethod
    def validate_column_types(df: pd.DataFrame, ticker: str = "UNKNOWN") -> Tuple[bool, list]:
        """
        Validate data types of OHLCV columns.
        
        Args:
            df: DataFrame to check
            ticker: Ticker symbol for logging
            
        Returns:
            Tuple of (is_valid, issues)
        """
        issues = []
        for col, expected_types in DataValidator.EXPECTED_DTYPES.items():
            if col in df.columns:
                dtype_str = str(df[col].dtype)
                if dtype_str not in expected_types:
                    issues.append(f"{ticker}.{col}: Expected {expected_types}, got {dtype_str}")

        return len(issues) == 0, issues

    @staticmethod
    def check_missing_values(df: pd.DataFrame, ticker: str = "UNKNOWN", max_missing_pct: float = 5.0) -> Tuple[bool, str]:
        """
        Check for excessive missing values.
        
        Args:
            df: DataFrame to check
            ticker: Ticker symbol for logging
            max_missing_pct: Maximum acceptable missing percentage
            
        Returns:
            Tuple of (is_valid, message)
        """
        missing_pct = (df.isnull().sum() / len(df) * 100).max()
        
        if missing_pct > max_missing_pct:
            return False, f"{ticker}: Missing values {missing_pct:.2f}% exceed threshold {max_missing_pct}%"
        
        return True, f"{ticker}: Missing values within acceptable range ({missing_pct:.2f}%)"

    @staticmethod
    def check_price_consistency(df: pd.DataFrame, ticker: str = "UNKNOWN") -> Tuple[bool, list]:
        """
        Check logical consistency of OHLC prices.
        High >= Open, High >= Close, High >= Low, Low <= Open, Low <= Close
        
        Args:
            df: DataFrame to validate
            ticker: Ticker symbol for logging
            
        Returns:
            Tuple of (is_valid, issues)
        """
        issues = []

        if not (df["High"] >= df["Low"]).all():
            invalid_count = (~(df["High"] >= df["Low"])).sum()
            issues.append(f"{ticker}: {invalid_count} rows where High < Low")

        if not (df["High"] >= df["Open"]).all():
            invalid_count = (~(df["High"] >= df["Open"])).sum()
            issues.append(f"{ticker}: {invalid_count} rows where High < Open")

        if not (df["High"] >= df["Close"]).all():
            invalid_count = (~(df["High"] >= df["Close"])).sum()
            issues.append(f"{ticker}: {invalid_count} rows where High < Close")

        if not (df["Low"] <= df["Open"]).all():
            invalid_count = (~(df["Low"] <= df["Open"])).sum()
            issues.append(f"{ticker}: {invalid_count} rows where Low > Open")

        if not (df["Low"] <= df["Close"]).all():
            invalid_count = (~(df["Low"] <= df["Close"])).sum()
            issues.append(f"{ticker}: {invalid_count} rows where Low > Close")

        return len(issues) == 0, issues

    @staticmethod
    def check_volume_validity(df: pd.DataFrame, ticker: str = "UNKNOWN") -> Tuple[bool, str]:
        """
        Check for realistic volume values.
        
        Args:
            df: DataFrame to check
            ticker: Ticker symbol for logging
            
        Returns:
            Tuple of (is_valid, message)
        """
        if (df["Volume"] < 0).any():
            return False, f"{ticker}: Found negative volume values"

        zero_volume_pct = (df["Volume"] == 0).sum() / len(df) * 100
        if zero_volume_pct > 50:
            return False, f"{ticker}: Over 50% zero volume values ({zero_volume_pct:.2f}%)"

        return True, f"{ticker}: Volume values are valid"

    @staticmethod
    def normalize_dataframe(df: pd.DataFrame, ticker: str = "UNKNOWN") -> pd.DataFrame:
        """
        Normalize and clean dataframe.
        - Forward fill missing values (limited)
        - Ensure proper data types
        - Remove rows with all NaN values
        
        Args:
            df: DataFrame to normalize
            ticker: Ticker symbol for logging
            
        Returns:
            Normalized DataFrame
        """
        df = df.copy()

        df = df.dropna(how="all")

        for col in DataValidator.REQUIRED_COLUMNS:
            if col in df.columns and df[col].isnull().any():
                df[col].fillna(method="ffill", limit=5, inplace=True)

        logger.info(f"{ticker}: Dataframe normalized")
        return df

    @staticmethod
    def full_validation(df: pd.DataFrame, ticker: str = "UNKNOWN", strict: bool = True) -> Tuple[bool, list]:
        """
        Run comprehensive validation on dataframe.
        
        Args:
            df: DataFrame to validate
            ticker: Ticker symbol for logging
            strict: If True, fail on any issue; if False, only warn
            
        Returns:
            Tuple of (is_valid, issues)
        """
        issues = []

        valid, msg = DataValidator.validate_dataframe(df, ticker)
        if not valid:
            return False, [msg]

        valid, dtype_issues = DataValidator.validate_column_types(df, ticker)
        if not valid:
            issues.extend(dtype_issues)

        valid, msg = DataValidator.check_missing_values(df, ticker)
        if not valid:
            issues.append(msg)

        valid, consistency_issues = DataValidator.check_price_consistency(df, ticker)
        if not valid:
            issues.extend(consistency_issues)

        valid, msg = DataValidator.check_volume_validity(df, ticker)
        if not valid:
            issues.append(msg)

        if strict and issues:
            return False, issues

        return len(issues) == 0, issues
