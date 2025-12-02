"""
Data Collection Module for Stock Market Analytics
Team: Puru Saluja, Vasu Singh

Handles fetching OHLCV data from Yahoo Finance and other sources.
"""

import pandas as pd
import numpy as np
import yfinance as yf
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import time
import warnings
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))
from utils.config import validate_config, get_config
from utils.helpers import Timer, print_section_header, save_dataframe

warnings.filterwarnings('ignore')

class StockDataCollector:
    """Collects and manages stock market data."""
    
    def __init__(self, config=None):
        """
        Initialize data collector.
        
        Args:
            config: Configuration object
        """
        self.config = config or validate_config()
        self.config.ensure_directories_exist()
        
    def fetch_ohlcv_data(self, symbols: List[str], start_date: str, end_date: str, 
                        delay: float = 0.1) -> Dict[str, pd.DataFrame]:
        """
        Fetch OHLCV data for multiple symbols.
        
        Args:
            symbols: List of stock symbols
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            delay: Delay between requests (seconds)
            
        Returns:
            Dictionary of symbol -> DataFrame
        """
        print_section_header(f"Fetching OHLCV Data for {len(symbols)} Symbols")
        
        data_dict = {}
        failed_symbols = []
        
        for i, symbol in enumerate(symbols):
            try:
                print(f"📊 Fetching {symbol} ({i+1}/{len(symbols)})...")
                
                # Fetch data using yfinance
                ticker = yf.Ticker(symbol)
                df = ticker.history(start=start_date, end=end_date)
                
                if len(df) == 0:
                    print(f"⚠️  No data for {symbol}")
                    failed_symbols.append(symbol)
                    continue
                
                # Clean column names - handle different column counts
                # yfinance returns columns: Open, High, Low, Close, Volume, Dividends, Stock Splits (and sometimes Capital Gains)
                # Just keep the columns we need - this is more robust
                required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
                
                # Check if all required columns exist
                if not all(col in df.columns for col in required_cols):
                    print(f"⚠️  {symbol}: Missing required columns. Has: {list(df.columns)}")
                    failed_symbols.append(symbol)
                    continue
                
                # Reset index to get date as column first
                df = df.reset_index()
                df['Date'] = pd.to_datetime(df['Date'])
                
                # Add symbol column
                df['Symbol'] = symbol
                
                # Add sector information
                df['Sector'] = self.config.get_sector_for_symbol(symbol)
                
                # Keep only OHLCV data - select only the columns we need
                df = df[['Date', 'Symbol', 'Sector', 'Open', 'High', 'Low', 'Close', 'Volume']]
                
                # Basic data validation
                if self._validate_ohlcv_data(df, symbol):
                    data_dict[symbol] = df
                    print(f"✅ {symbol}: {len(df)} records")
                else:
                    failed_symbols.append(symbol)
                    print(f"❌ {symbol}: Data validation failed")
                
                # Rate limiting
                time.sleep(delay)
                
            except Exception as e:
                print(f"❌ Error fetching {symbol}: {str(e)}")
                failed_symbols.append(symbol)
        
        print(f"\n📈 Successfully fetched: {len(data_dict)} symbols")
        if failed_symbols:
            print(f"❌ Failed to fetch: {len(failed_symbols)} symbols: {failed_symbols}")
            
        return data_dict
    
    def _validate_ohlcv_data(self, df: pd.DataFrame, symbol: str) -> bool:
        """
        Validate OHLCV data quality with automatic correction for minor issues.
        
        Args:
            df: DataFrame to validate
            symbol: Stock symbol
            
        Returns:
            True if data is valid
        """
        min_data_points = self.config.get('data.min_data_points', 100)
        
        # Check minimum data points
        if len(df) < min_data_points:
            return False
        
        # Check for required columns
        required_cols = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
        if not all(col in df.columns for col in required_cols):
            return False
        
        # Check for too many missing values
        missing_pct = df[['Open', 'High', 'Low', 'Close']].isnull().sum().max() / len(df)
        if missing_pct > 0.1:  # More than 10% missing
            return False
        
        # Check for negative prices
        if (df[['Open', 'High', 'Low', 'Close']] <= 0).any().any():
            return False
        
        # Check OHLC relationships and auto-correct minor violations
        # High should be >= all other prices, Low should be <= all other prices
        violation_count = 0
        
        for idx in df.index:
            prices = [df.at[idx, 'Open'], df.at[idx, 'High'], df.at[idx, 'Low'], df.at[idx, 'Close']]
            
            # Check if High is actually the highest
            if df.at[idx, 'High'] < max(prices):
                df.at[idx, 'High'] = max(prices)
                violation_count += 1
            
            # Check if Low is actually the lowest
            if df.at[idx, 'Low'] > min(prices):
                df.at[idx, 'Low'] = min(prices)
                violation_count += 1
        
        if violation_count > 0:
            violation_pct = (violation_count / len(df)) * 100
            if violation_pct > 1.0:  # More than 1% violations is suspicious
                print(f"⚠️  {symbol}: {violation_count} OHLC violations ({violation_pct:.2f}%) auto-corrected")
            # Still return True since we corrected them
        
        return True
    
    def combine_all_data(self, data_dict: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """
        Combine all individual DataFrames into one master DataFrame.
        
        Args:
            data_dict: Dictionary of symbol -> DataFrame
            
        Returns:
            Combined DataFrame
        """
        print_section_header("Combining All Stock Data")
        
        if not data_dict:
            raise ValueError("No data to combine")
        
        # Combine all DataFrames
        all_dfs = []
        for symbol, df in data_dict.items():
            all_dfs.append(df)
        
        combined_df = pd.concat(all_dfs, ignore_index=True)
        
        # Sort by date and symbol
        combined_df = combined_df.sort_values(['Date', 'Symbol']).reset_index(drop=True)
        
        print(f"📊 Combined data shape: {combined_df.shape}")
        print(f"📅 Date range: {combined_df['Date'].min()} to {combined_df['Date'].max()}")
        print(f"🏢 Symbols: {combined_df['Symbol'].nunique()}")
        
        # Data quality summary
        missing_summary = combined_df.isnull().sum()
        if missing_summary.sum() > 0:
            print(f"\n📋 Missing Data Summary:")
            for col, missing in missing_summary.items():
                if missing > 0:
                    pct = (missing / len(combined_df)) * 100
                    print(f"   {col}: {missing} ({pct:.2f}%)")
        else:
            print("✅ No missing data detected")
        
        return combined_df
    
    def add_basic_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add basic features to the dataset.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with added features
        """
        print_section_header("Adding Basic Features")
        
        df = df.copy()
        
        # Sort to ensure proper calculation
        df = df.sort_values(['Symbol', 'Date']).reset_index(drop=True)
        
        # Group by symbol for calculations
        df['Returns'] = df.groupby('Symbol')['Close'].pct_change()
        df['Log_Returns'] = df.groupby('Symbol')['Close'].transform(lambda x: np.log(x / x.shift(1)))
        
        # Price features
        df['Price_Range'] = df['High'] - df['Low']
        df['Price_Range_Pct'] = df['Price_Range'] / df['Close']
        
        # Volume features
        df['Volume_MA_20'] = df.groupby('Symbol')['Volume'].transform(lambda x: x.rolling(20, min_periods=1).mean())
        df['Volume_Ratio'] = df['Volume'] / df['Volume_MA_20']
        
        # Price position within day's range
        df['Close_Position'] = (df['Close'] - df['Low']) / (df['High'] - df['Low'])
        df['Close_Position'] = df['Close_Position'].fillna(0.5)  # Fill NaN when High = Low
        
        # Gap features
        df['Gap'] = df.groupby('Symbol')['Open'].transform(lambda x: x / x.shift(1) - 1)
        df['Gap_Size'] = abs(df['Gap'])
        
        # Market cap proxy (Close * Volume)
        df['Dollar_Volume'] = df['Close'] * df['Volume']
        
        print(f"✅ Added {8} basic features")
        
        return df
    
    def add_sentiment_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add simple sentiment features (simulated for now).
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with sentiment features
        """
        print_section_header("Adding Sentiment Features")
        
        df = df.copy()
        
        # For now, create simulated sentiment features
        # In a real implementation, these would come from news APIs, social media, etc.
        
        np.random.seed(42)  # For reproducibility
        n_rows = len(df)
        
        # Simulated sentiment score (-1 to 1)
        df['Sentiment_Score'] = np.random.normal(0, 0.3, n_rows)
        df['Sentiment_Score'] = np.clip(df['Sentiment_Score'], -1, 1)
        
        # Sentiment volatility (based on price volatility)
        df['Sentiment_Volatility'] = df.groupby('Symbol')['Returns'].transform(
            lambda x: x.rolling(5, min_periods=1).std()
        )
        
        # News volume proxy (higher during high volatility periods)
        df['News_Volume'] = np.random.poisson(3, n_rows)
        high_vol_mask = df['Price_Range_Pct'] > df['Price_Range_Pct'].quantile(0.8)
        df.loc[high_vol_mask, 'News_Volume'] *= 2
        
        # Market fear index (VIX proxy)
        # Higher during market stress periods
        market_stress = df.groupby('Date')['Returns'].std()
        market_fear = market_stress.rolling(5).mean()
        df['Market_Fear_Index'] = df['Date'].map(market_fear)
        df['Market_Fear_Index'] = df['Market_Fear_Index'].fillna(method='bfill')
        
        print(f"✅ Added 4 sentiment features")
        print("ℹ️  Note: Sentiment features are simulated for demonstration")
        
        return df
    
    def save_raw_data(self, df: pd.DataFrame, filename: str = None) -> str:
        """
        Save raw data to CSV file.
        
        Args:
            df: DataFrame to save
            filename: Optional filename
            
        Returns:
            Path to saved file
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"raw_stock_data_{timestamp}.csv"
        
        data_path = self.config.get_data_paths()['raw_data']
        filepath = data_path / filename
        
        # Save with proper formatting
        df.to_csv(filepath, index=False, float_format='%.6f')
        
        print(f"💾 Saved raw data: {filepath}")
        print(f"📊 Shape: {df.shape}")
        
        return str(filepath)

def run_data_collection_pipeline():
    """Main function to run the complete data collection pipeline."""
    
    print("🚀 STARTING STOCK MARKET DATA COLLECTION PIPELINE")
    print("=" * 80)
    
    with Timer("Complete Data Collection Pipeline"):
        # Initialize
        config = get_config()
        collector = StockDataCollector(config)
        
        # Get configuration
        symbols = config.get_all_symbols()
        start_date, end_date = config.get_date_range()
        
        print(f"📊 Collecting data for {len(symbols)} symbols")
        print(f"📅 Date range: {start_date} to {end_date}")
        
        # Step 1: Fetch OHLCV data
        with Timer("Fetching OHLCV Data"):
            data_dict = collector.fetch_ohlcv_data(symbols, start_date, end_date)
        
        if not data_dict:
            print("❌ No data collected. Exiting...")
            return None
        
        # Step 2: Combine all data
        with Timer("Combining Data"):
            combined_df = collector.combine_all_data(data_dict)
        
        # Step 3: Add basic features
        with Timer("Adding Basic Features"):
            combined_df = collector.add_basic_features(combined_df)
        
        # Step 4: Add sentiment features
        with Timer("Adding Sentiment Features"):
            combined_df = collector.add_sentiment_features(combined_df)
        
        # Step 5: Save data
        with Timer("Saving Data"):
            filepath = collector.save_raw_data(combined_df, "raw_stock_data.csv")
        
        # Final summary
        print("\n" + "=" * 80)
        print("📈 DATA COLLECTION PIPELINE COMPLETED SUCCESSFULLY!")
        print("=" * 80)
        
        print(f"📊 Final dataset shape: {combined_df.shape}")
        print(f"🏢 Symbols collected: {combined_df['Symbol'].nunique()}")
        print(f"📅 Date range: {combined_df['Date'].min()} to {combined_df['Date'].max()}")
        print(f"💾 Saved to: {filepath}")
        
        # Feature summary
        feature_cols = [col for col in combined_df.columns 
                       if col not in ['Date', 'Symbol', 'Sector', 'Open', 'High', 'Low', 'Close', 'Volume']]
        print(f"🎯 Features created: {len(feature_cols)}")
        
        return combined_df

if __name__ == "__main__":
    # Run the pipeline
    df = run_data_collection_pipeline()
    
    if df is not None:
        print("\n🎉 Data collection completed successfully!")
        print("✅ Ready for feature engineering step!")
    else:
        print("\n❌ Data collection failed!")