# Common Reference Live DataFrame - Integration Guide

## Quick Start

### Installation

```bash
# Install required dependencies
pip install -r requirements.txt
```

### Basic Usage

```python
from common_reference_live_dataframe import CommonReferenceLiveDataFrame

# Create instance with all global exchanges
crld = CommonReferenceLiveDataFrame()

# Fetch live data from Yahoo Finance
crld.fetch_live_data(start_date="2025-06-18")

# Build unified dataframe
live_df = crld.build_live_dataframe()

# Access the data
print(live_df.head())
print(crld.get_summary_stats())
```

---

## Feature Components

### 1. **Common Reference Live DataFrame** (`common_reference_live_dataframe.py`)
Main class that orchestrates data aggregation, validation, and analysis.

**Key Methods:**
- `fetch_live_data()` - Fetch raw data from Yahoo Finance
- `build_live_dataframe()` - Create unified dataframe
- `get_live_dataframe()` - Access current dataframe
- `get_ticker_data()` - Get specific ticker data
- `get_region_dataframe()` - Extract region-specific data
- `get_market_correlation()` - Calculate price correlations
- `get_summary_stats()` - Get summary statistics
- `refresh()` - Update data (thread-safe)
- `export_to_csv()` - Export for external analysis

### 2. **Exchange Configuration** (`exchange_config.py`)
Centralized configuration for global stock exchanges.

**Key Features:**
- US Market: NYSE, NASDAQ (5 indices)
- European Market: XETRA, EURONEXT (4 indices)
- Asian Market: TSE, HKEX, ASX (4+ indices)
- Timezone and trading hour metadata
- Region-based grouping

**Key Classes:**
- `ExchangeRegion` - Enum for regions
- `ExchangeMetadata` - Exchange details
- `ExchangeConfig` - Central configuration

### 3. **Data Validator** (`data_validator.py`)
Comprehensive data quality assurance.

**Key Methods:**
- `validate_dataframe()` - Structure validation
- `validate_column_types()` - Type checking
- `check_missing_values()` - Missing data detection
- `check_price_consistency()` - OHLC logic validation
- `check_volume_validity()` - Volume sanity checks
- `normalize_dataframe()` - Clean and prepare data
- `full_validation()` - Comprehensive validation

### 4. **Examples** (`examples.py`)
Comprehensive usage examples and patterns.

**Included Examples:**
1. Basic usage (all exchanges)
2. Region-specific analysis
3. Custom ticker selection
4. Correlation analysis
5. Regional dataframe extraction
6. Export and persistence
7. Market summary
8. Configuration exploration

### 5. **Tests** (`test_crld.py`)
Unit and integration tests.

**Test Classes:**
- `TestDataValidator` - Validation tests
- `TestExchangeConfig` - Configuration tests
- `TestCommonReferenceLiveDataFrame` - CRLD tests
- `TestIntegration` - End-to-end workflow tests

---

## Integration with Stock Market Price Prediction

### How It Enhances the Existing Project

**Before**: Individual data sources for US, Europe, and Asia

```python
# Old approach - separate data fetching
us_data = fetch_us_indices()
eu_data = fetch_european_indices()
asia_data = fetch_asian_indices()
# ... manual cleaning and alignment ...
```

**After**: Unified, validated, analysis-ready data

```python
# New approach - unified data
crld = CommonReferenceLiveDataFrame()
crld.fetch_live_data()
live_df = crld.build_live_dataframe()
# Data is validated, normalized, and ready to use
```

### Supporting the Multi-Regression Model

The CRLD directly supports the existing multi-regression model mentioned in README:

```python
from common_reference_live_dataframe import CommonReferenceLiveDataFrame
from exchange_config import ExchangeRegion

# Initialize CRLD
crld = CommonReferenceLiveDataFrame()
crld.fetch_live_data()
crld.build_live_dataframe()

# Extract features for regression model
live_df = crld.get_live_dataframe()

# Features: All global market changes
X = live_df[[col for col in live_df.columns if 'change' in col]]

# Target: SPY price change
y = live_df['spy_close_change']

# Fit multi-regression model
from sklearn.linear_model import LinearRegression
model = LinearRegression()
model.fit(X, y)

# Predict SPY movement based on global markets
predictions = model.predict(X)
```

### LSTM Integration

```python
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense
from common_reference_live_dataframe import CommonReferenceLiveDataFrame

# Get data
crld = CommonReferenceLiveDataFrame(tickers=["SPY", "^N225", "^GDAXI", "^FCHI"])
crld.fetch_live_data()
crld.build_live_dataframe()

live_df = crld.get_live_dataframe()

# Prepare sequences for LSTM
sequence_length = 60
X = []
y = []

for i in range(len(live_df) - sequence_length):
    X.append(live_df.iloc[i:i+sequence_length].values)
    y.append(live_df.iloc[i+sequence_length]['spy_price'])

X = np.array(X)
y = np.array(y)

# Build and train LSTM
model = Sequential([
    LSTM(50, activation='relu', input_shape=(sequence_length, live_df.shape[1])),
    Dense(25, activation='relu'),
    Dense(1)
])

model.compile(optimizer='adam', loss='mse')
model.fit(X, y, epochs=50, batch_size=32)

# Make predictions
predictions = model.predict(X[-1:])
```

---

## Advanced Usage Patterns

### Pattern 1: Real-Time Monitoring
```python
crld = CommonReferenceLiveDataFrame(
    auto_refresh=True,
    refresh_interval=300  # 5 minutes
)
crld.fetch_live_data()
crld.build_live_dataframe()

# Data automatically updates in background
while True:
    live_df = crld.get_live_dataframe()
    stats = crld.get_summary_stats()
    
    # Process latest data
    print(stats)
    time.sleep(60)
```

### Pattern 2: Regional Analysis
```python
from exchange_config import ExchangeRegion

crld = CommonReferenceLiveDataFrame()
crld.fetch_live_data()
crld.build_live_dataframe()

# Analyze each region separately
for region in [ExchangeRegion.US, ExchangeRegion.EUROPE, ExchangeRegion.ASIA]:
    regional_df = crld.get_region_dataframe(region)
    print(f"\n{region.value} Market Analysis:")
    print(f"Shape: {regional_df.shape}")
    print(regional_df.describe())
```

### Pattern 3: Portfolio Monitoring
```python
crld = CommonReferenceLiveDataFrame(tickers=["SPY", "DIA", "^IXIC", "^GDAXI", "^N225"])
crld.fetch_live_data()

summary = crld.get_summary_stats()

portfolio_value = 0
for ticker, stats in summary.items():
    shares = 100  # Assume 100 shares of each
    position_value = stats['current_price'] * shares
    portfolio_value += position_value
    
    print(f"{ticker}: ${position_value:.2f} ({stats['pct_change']:+.2f}%)")

print(f"\nTotal Portfolio Value: ${portfolio_value:.2f}")
```

### Pattern 4: Market Correlation Hedging
```python
crld = CommonReferenceLiveDataFrame()
crld.fetch_live_data()
crld.build_live_dataframe()

# Get correlation matrix
corr_matrix = crld.get_market_correlation()

# Find uncorrelated assets for hedging
print("Correlation Matrix:")
print(corr_matrix)

# Identify negatively correlated pairs for hedging
uncorrelated = corr_matrix[corr_matrix < 0.5]
print("\nPotential Hedging Pairs:")
print(uncorrelated)
```

### Pattern 5: Data Persistence
```python
import pickle

crld = CommonReferenceLiveDataFrame()
crld.fetch_live_data()
crld.build_live_dataframe()

# Save to pickle
with open('live_market_data.pkl', 'wb') as f:
    pickle.dump(crld, f)

# Load later
with open('live_market_data.pkl', 'rb') as f:
    crld = pickle.load(f)

# Or export to CSV for use in other tools
crld.export_to_csv('live_market_data.csv')
```

---

## API Reference Summary

### CommonReferenceLiveDataFrame

```python
class CommonReferenceLiveDataFrame:
    def __init__(self, tickers=None, regions=None, cache_enabled=True, 
                 auto_refresh=False, refresh_interval=300)
    
    def fetch_live_data(self, start_date=None) -> Dict[str, pd.DataFrame]
    
    def build_live_dataframe(self) -> pd.DataFrame
    
    def get_live_dataframe(self) -> Optional[pd.DataFrame]
    
    def get_ticker_data(self, ticker: str) -> Optional[pd.DataFrame]
    
    def get_region_dataframe(self, region: ExchangeRegion) -> pd.DataFrame
    
    def get_market_correlation(self) -> pd.DataFrame
    
    def get_summary_stats(self) -> Dict[str, Dict[str, float]]
    
    def refresh(self, start_date=None) -> bool
    
    def export_to_csv(self, filename: str) -> bool
```

### ExchangeConfig

```python
class ExchangeConfig:
    # Class attributes
    US_EXCHANGES: Dict[str, ExchangeMetadata]
    EUROPEAN_EXCHANGES: Dict[str, ExchangeMetadata]
    ASIAN_EXCHANGES: Dict[str, ExchangeMetadata]
    
    US_MARKET_INDICES: Dict[str, Dict]
    EUROPEAN_MARKET_INDICES: Dict[str, Dict]
    ASIAN_MARKET_INDICES: Dict[str, Dict]
    
    # Class methods
    @classmethod
    def get_all_exchanges(cls) -> Dict[str, ExchangeMetadata]
    
    @classmethod
    def get_all_indices(cls) -> Dict[str, Dict]
    
    @classmethod
    def get_indices_by_region(cls, region: ExchangeRegion) -> Dict[str, Dict]
    
    @classmethod
    def get_tickers_list(cls) -> List[str]
    
    @classmethod
    def get_tickers_by_region(cls, region: ExchangeRegion) -> List[str]
```

### DataValidator

```python
class DataValidator:
    @staticmethod
    def validate_dataframe(df, ticker="UNKNOWN") -> Tuple[bool, str]
    
    @staticmethod
    def validate_column_types(df, ticker="UNKNOWN") -> Tuple[bool, list]
    
    @staticmethod
    def check_missing_values(df, ticker="UNKNOWN", max_missing_pct=5.0) -> Tuple[bool, str]
    
    @staticmethod
    def check_price_consistency(df, ticker="UNKNOWN") -> Tuple[bool, list]
    
    @staticmethod
    def check_volume_validity(df, ticker="UNKNOWN") -> Tuple[bool, str]
    
    @staticmethod
    def normalize_dataframe(df, ticker="UNKNOWN") -> pd.DataFrame
    
    @staticmethod
    def full_validation(df, ticker="UNKNOWN", strict=True) -> Tuple[bool, list]
```

---

## Troubleshooting

### Issue: "No module named 'yfinance'"
```bash
pip install yfinance
```

### Issue: "No data found for ticker"
- Ticker may be invalid
- Market may be closed
- Internet connection issue

### Issue: "Memory error with large datasets"
```python
# Fetch data in smaller chunks
for start_year in range(2020, 2026):
    start_date = f"{start_year}-01-01"
    end_date = f"{start_year}-12-31"
    crld.fetch_live_data(start_date=start_date)
    # Process data
```

### Issue: "Slow data fetch"
```python
# Use fewer tickers or specific regions
crld = CommonReferenceLiveDataFrame(
    regions=[ExchangeRegion.US]  # Only US
)
```

---

## Performance Characteristics

| Operation | Time | Memory |
|-----------|------|--------|
| Fetch 13 indices (1 year) | 30-60s | ~50 MB |
| Build dataframe | <5s | <10 MB |
| Validate data | <1s | <5 MB |
| Calculate correlation | <1s | <5 MB |
| Export to CSV | <2s | <5 MB |
| Full workflow | 40-70s | ~80 MB |

---

## Support and Documentation

- **Feature Documentation**: See `README_FEATURE.md`
- **Examples**: Run `python examples.py`
- **Tests**: Run `pytest test_crld.py -v`
- **Configuration**: Edit `exchange_config.py` to add exchanges/indices

---

## Next Steps

1. Run the examples: `python examples.py`
2. Test the integration: `pytest test_crld.py -v`
3. Integrate with your models and trading strategies
4. Monitor live data with auto-refresh enabled
5. Export data for external analysis

