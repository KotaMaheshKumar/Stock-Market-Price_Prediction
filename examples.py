"""
Examples and Usage Guide for Common Reference Live DataFrame
Demonstrates various use cases and integration patterns
"""

from common_reference_live_dataframe import CommonReferenceLiveDataFrame
from exchange_config import ExchangeConfig, ExchangeRegion
import pandas as pd


def example_basic_usage():
    """
    Example 1: Basic usage - Fetch all global data and build dataframe
    """
    print("=" * 80)
    print("EXAMPLE 1: Basic Usage - All Global Exchanges")
    print("=" * 80)

    # Initialize with all available exchanges
    crld = CommonReferenceLiveDataFrame()

    # Fetch live data for last 1 year
    crld.fetch_live_data(start_date="2025-06-18")

    # Build unified dataframe
    live_df = crld.build_live_dataframe()

    print(f"\nDataFrame shape: {live_df.shape}")
    print(f"\nFirst few rows:")
    print(live_df.head())

    print(f"\nDataFrame info:")
    print(crld)


def example_region_specific():
    """
    Example 2: Region-specific analysis
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 2: Region-Specific Analysis")
    print("=" * 80)

    crld = CommonReferenceLiveDataFrame(regions=[ExchangeRegion.US])

    crld.fetch_live_data(start_date="2025-06-18")
    crld.build_live_dataframe()

    # Get summary statistics
    summary = crld.get_summary_stats()
    print("\nUS Market Summary Statistics:")
    for ticker, stats in summary.items():
        print(f"\n{ticker}:")
        for key, value in stats.items():
            if key != "last_update":
                print(f"  {key}: {value}")


def example_custom_tickers():
    """
    Example 3: Custom ticker selection
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 3: Custom Ticker Selection")
    print("=" * 80)

    custom_tickers = ["SPY", "^N225", "^GDAXI"]  # US, Asia, Europe
    crld = CommonReferenceLiveDataFrame(tickers=custom_tickers)

    crld.fetch_live_data(start_date="2025-06-18")
    crld.build_live_dataframe()

    print(f"\nFetched data for: {custom_tickers}")
    print(f"DataFrame shape: {crld.live_dataframe.shape}")

    # Get individual ticker data
    print(f"\nSPY Data (last 5 rows):")
    print(crld.get_ticker_data("SPY").tail())


def example_correlation_analysis():
    """
    Example 4: Multi-market correlation analysis
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 4: Correlation Analysis Between Markets")
    print("=" * 80)

    crld = CommonReferenceLiveDataFrame(
        regions=[ExchangeRegion.US, ExchangeRegion.EUROPE, ExchangeRegion.ASIA]
    )

    crld.fetch_live_data(start_date="2025-06-18")
    crld.build_live_dataframe()

    # Get correlation matrix
    correlation_matrix = crld.get_market_correlation()

    print("\nMarket Price Correlations:")
    print(correlation_matrix)

    print("\nHighest correlations:")
    # Find top correlations (excluding diagonal)
    corr_pairs = []
    for i in range(len(correlation_matrix.columns)):
        for j in range(i + 1, len(correlation_matrix.columns)):
            corr_pairs.append((
                correlation_matrix.columns[i],
                correlation_matrix.columns[j],
                correlation_matrix.iloc[i, j]
            ))

    corr_pairs.sort(key=lambda x: abs(x[2]), reverse=True)
    for ticker1, ticker2, corr in corr_pairs[:5]:
        print(f"  {ticker1} <-> {ticker2}: {corr:.4f}")


def example_regional_analysis():
    """
    Example 5: Extract and analyze specific region
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 5: Regional DataFrame Extraction")
    print("=" * 80)

    crld = CommonReferenceLiveDataFrame()

    crld.fetch_live_data(start_date="2025-06-18")
    crld.build_live_dataframe()

    # Get European market data
    europe_df = crld.get_region_dataframe(ExchangeRegion.EUROPE)

    print(f"\nEuropean Market Data:")
    print(f"Shape: {europe_df.shape}")
    print(f"Columns: {list(europe_df.columns)}")
    print(f"\nFirst few rows:")
    print(europe_df.head())


def example_export_data():
    """
    Example 6: Export live data for external analysis
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 6: Export and Persistence")
    print("=" * 80)

    crld = CommonReferenceLiveDataFrame(
        tickers=["SPY", "^GDAXI", "^N225"]
    )

    crld.fetch_live_data(start_date="2025-06-18")
    crld.build_live_dataframe()

    # Export to CSV
    export_file = "live_global_market_data.csv"
    success = crld.export_to_csv(export_file)

    if success:
        print(f"\nData exported to {export_file}")
        # Read back and display
        imported_df = pd.read_csv(export_file, index_col=0)
        print(f"Imported data shape: {imported_df.shape}")
        print(f"Sample data:")
        print(imported_df.head())


def example_market_summary():
    """
    Example 7: Comprehensive market summary
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 7: Comprehensive Market Summary")
    print("=" * 80)

    crld = CommonReferenceLiveDataFrame()

    crld.fetch_live_data(start_date="2025-06-18")
    crld.build_live_dataframe()

    summary = crld.get_summary_stats()

    print("\nGlobal Market Summary:")
    print("-" * 100)

    for ticker, stats in list(summary.items())[:5]:  # Show first 5
        print(f"\n{ticker}:")
        print(f"  Current Price: ${stats['current_price']:.2f}")
        print(f"  Price Change: ${stats['price_change']:.2f} ({stats['pct_change']:.2f}%)")
        print(f"  52W High: ${stats['high_52w']:.2f}")
        print(f"  52W Low: ${stats['low_52w']:.2f}")
        print(f"  Avg Volume (20D): {stats['avg_volume']:,.0f}")


def example_config_exploration():
    """
    Example 8: Explore exchange configuration
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 8: Exchange Configuration Exploration")
    print("=" * 80)

    print("\nAvailable US Indices:")
    for ticker, info in ExchangeConfig.US_MARKET_INDICES.items():
        print(f"  {ticker}: {info['name']}")

    print("\nAvailable European Indices:")
    for ticker, info in ExchangeConfig.EUROPEAN_MARKET_INDICES.items():
        print(f"  {ticker}: {info['name']}")

    print("\nAvailable Asian Indices:")
    for ticker, info in ExchangeConfig.ASIAN_MARKET_INDICES.items():
        print(f"  {ticker}: {info['name']}")

    print("\nExchanges by Region:")
    for region in [ExchangeRegion.US, ExchangeRegion.EUROPE, ExchangeRegion.ASIA]:
        exchanges = [ex for ex in ExchangeConfig.get_all_exchanges().values()
                    if ex.region == region]
        print(f"\n{region.value}:")
        for ex in exchanges:
            print(f"  {ex.code}: {ex.name} (TZ: {ex.timezone})")


if __name__ == "__main__":
    # Run all examples
    print("\n" + "=" * 80)
    print("COMMON REFERENCE LIVE DATAFRAME - EXAMPLES AND DEMONSTRATIONS")
    print("=" * 80)

    try:
        example_config_exploration()
        print("\n[Note: Online examples require internet connection to Yahoo Finance]")

        # Uncomment to run online examples
        # example_basic_usage()
        # example_region_specific()
        # example_custom_tickers()
        # example_correlation_analysis()
        # example_regional_analysis()
        # example_export_data()
        # example_market_summary()

    except Exception as e:
        print(f"\nError running examples: {str(e)}")
        import traceback
        traceback.print_exc()
