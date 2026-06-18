"""
Global Exchange Configuration
Defines metadata and mapping for stock exchanges worldwide
"""

from dataclasses import dataclass
from typing import List, Dict
from enum import Enum


class ExchangeRegion(Enum):
    """Stock exchange regions"""
    US = "US"
    EUROPE = "EUROPE"
    ASIA = "ASIA"
    OTHER = "OTHER"


@dataclass
class ExchangeMetadata:
    """Metadata for a stock exchange"""
    code: str
    name: str
    region: ExchangeRegion
    timezone: str
    opening_time: str  # HH:MM format
    closing_time: str  # HH:MM format
    trading_days: List[str]  # Mon, Tue, Wed, Thu, Fri
    currency: str


class ExchangeConfig:
    """
    Centralized configuration for global stock exchanges and indices.
    Provides easy access to exchange metadata and ticker symbols.
    """

    # US Market Exchanges
    US_EXCHANGES = {
        "NYSE": ExchangeMetadata(
            code="NYSE",
            name="New York Stock Exchange",
            region=ExchangeRegion.US,
            timezone="America/New_York",
            opening_time="09:30",
            closing_time="16:00",
            trading_days=["Mon", "Tue", "Wed", "Thu", "Fri"],
            currency="USD"
        ),
        "NASDAQ": ExchangeMetadata(
            code="NASDAQ",
            name="National Association of Securities Dealers Automated Quotations",
            region=ExchangeRegion.US,
            timezone="America/New_York",
            opening_time="09:30",
            closing_time="16:00",
            trading_days=["Mon", "Tue", "Wed", "Thu", "Fri"],
            currency="USD"
        ),
    }

    # US Market Indices
    US_MARKET_INDICES = {
        "SPY": {"name": "SPDR S&P 500 ETF Trust", "exchange": "NYSE"},
        "DIA": {"name": "Dow Jones Industrial Average", "exchange": "NYSE"},
        "^IXIC": {"name": "Nasdaq Composite", "exchange": "NASDAQ"},
        "^GSPC": {"name": "S&P 500", "exchange": "NYSE"},
        "^DJI": {"name": "Dow Jones Industrial Average", "exchange": "NYSE"},
    }

    # European Market Exchanges
    EUROPEAN_EXCHANGES = {
        "XETRA": ExchangeMetadata(
            code="XETRA",
            name="Deutsche Börse XETRA",
            region=ExchangeRegion.EUROPE,
            timezone="Europe/Berlin",
            opening_time="08:00",
            closing_time="22:00",
            trading_days=["Mon", "Tue", "Wed", "Thu", "Fri"],
            currency="EUR"
        ),
        "EURONEXT": ExchangeMetadata(
            code="EURONEXT",
            name="Euronext Paris",
            region=ExchangeRegion.EUROPE,
            timezone="Europe/Paris",
            opening_time="09:00",
            closing_time="17:30",
            trading_days=["Mon", "Tue", "Wed", "Thu", "Fri"],
            currency="EUR"
        ),
    }

    # European Market Indices
    EUROPEAN_MARKET_INDICES = {
        "^GDAXI": {"name": "DAX Performance Index", "exchange": "XETRA"},
        "^FCHI": {"name": "CAC 40", "exchange": "EURONEXT"},
        "^FTSE": {"name": "FTSE 100", "exchange": "LSE"},
        "^IBEX": {"name": "IBEX 35", "exchange": "BME"},
    }

    # Asian Market Exchanges
    ASIAN_EXCHANGES = {
        "TSE": ExchangeMetadata(
            code="TSE",
            name="Tokyo Stock Exchange",
            region=ExchangeRegion.ASIA,
            timezone="Asia/Tokyo",
            opening_time="09:00",
            closing_time="15:00",
            trading_days=["Mon", "Tue", "Wed", "Thu", "Fri"],
            currency="JPY"
        ),
        "HKEX": ExchangeMetadata(
            code="HKEX",
            name="Hong Kong Exchanges and Clearing",
            region=ExchangeRegion.ASIA,
            timezone="Asia/Hong_Kong",
            opening_time="09:30",
            closing_time="16:00",
            trading_days=["Mon", "Tue", "Wed", "Thu", "Fri"],
            currency="HKD"
        ),
        "ASX": ExchangeMetadata(
            code="ASX",
            name="Australian Securities Exchange",
            region=ExchangeRegion.ASIA,
            timezone="Australia/Sydney",
            opening_time="10:00",
            closing_time="16:00",
            trading_days=["Mon", "Tue", "Wed", "Thu", "Fri"],
            currency="AUD"
        ),
    }

    # Asian Market Indices
    ASIAN_MARKET_INDICES = {
        "^N225": {"name": "Nikkei 225", "exchange": "TSE"},
        "^HSI": {"name": "Hang Seng Index", "exchange": "HKEX"},
        "^AORD": {"name": "S&P/ASX 200", "exchange": "ASX"},
        "000001.SS": {"name": "Shanghai Composite Index", "exchange": "SSE"},
    }

    @classmethod
    def get_all_exchanges(cls) -> Dict[str, ExchangeMetadata]:
        """Return all configured exchanges"""
        all_exchanges = {}
        all_exchanges.update(cls.US_EXCHANGES)
        all_exchanges.update(cls.EUROPEAN_EXCHANGES)
        all_exchanges.update(cls.ASIAN_EXCHANGES)
        return all_exchanges

    @classmethod
    def get_all_indices(cls) -> Dict[str, Dict]:
        """Return all configured indices"""
        all_indices = {}
        all_indices.update(cls.US_MARKET_INDICES)
        all_indices.update(cls.EUROPEAN_MARKET_INDICES)
        all_indices.update(cls.ASIAN_MARKET_INDICES)
        return all_indices

    @classmethod
    def get_indices_by_region(cls, region: ExchangeRegion) -> Dict[str, Dict]:
        """Get indices for a specific region"""
        if region == ExchangeRegion.US:
            return cls.US_MARKET_INDICES
        elif region == ExchangeRegion.EUROPE:
            return cls.EUROPEAN_MARKET_INDICES
        elif region == ExchangeRegion.ASIA:
            return cls.ASIAN_MARKET_INDICES
        else:
            return {}

    @classmethod
    def get_tickers_list(cls) -> List[str]:
        """Return list of all tickers"""
        return list(cls.get_all_indices().keys())

    @classmethod
    def get_tickers_by_region(cls, region: ExchangeRegion) -> List[str]:
        """Return list of tickers for a specific region"""
        return list(cls.get_indices_by_region(region).keys())
