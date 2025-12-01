"""
Feature Engineering Module for Stock Market Analytics
Lead: Puru Saluja

Comprehensive feature engineering including technical indicators,
lagged variables, and market features.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from pathlib import Path
import sys
import warnings
from scipy import stats

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))
from utils.config import get_config
from utils.helpers import Timer, print_section_header, calculate_rolling_metric

warnings.filterwarnings('ignore')

class FeatureEngineer:
    """Comprehensive feature engineering for stock market data."""
    
    def __init__(self, config=None):
        """
        Initialize feature engineer.
        
        Args:
            config: Configuration object
        """
        self.config = config or get_config()
        self.feature_count = 0
        self.created_features = []
        
    def create_lagged_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create lagged price and volume features.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with lagged features
        """
        print_section_header("Creating Lagged Features")
        
        df_features = df.copy().sort_values(['Symbol', 'Date'])
        lag_periods = self.config.get('features.lag_periods', [1, 2, 3, 5, 10])
        
        print(f"📊 Creating lags for periods: {lag_periods}")
        
        # Lagged returns
        for lag in lag_periods:
            df_features[f'Returns_Lag_{lag}'] = df_features.groupby('Symbol')['Returns'].shift(lag)
            df_features[f'LogReturns_Lag_{lag}'] = df_features.groupby('Symbol')['Log_Returns'].shift(lag)
            self.created_features.extend([f'Returns_Lag_{lag}', f'LogReturns_Lag_{lag}'])
        
        # Lagged prices (normalized by current close)
        for lag in lag_periods:
            df_features[f'Price_Lag_{lag}'] = (
                df_features.groupby('Symbol')['Close'].shift(lag) / df_features['Close']
            )
            self.created_features.append(f'Price_Lag_{lag}')
        
        # Lagged volume (normalized by current volume)
        for lag in lag_periods:
            df_features[f'Volume_Lag_{lag}'] = (
                df_features.groupby('Symbol')['Volume'].shift(lag) / df_features['Volume']
            )
            self.created_features.append(f'Volume_Lag_{lag}')
        
        features_created = len(lag_periods) * 4  # 4 types of lags
        print(f"✅ Created {features_created} lagged features")
        self.feature_count += features_created
        
        return df_features
    
    def create_moving_averages(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create moving average features.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with moving average features
        """
        print_section_header("Creating Moving Average Features")
        
        df_features = df.copy().sort_values(['Symbol', 'Date'])
        ma_windows = self.config.get('features.ma_windows', [5, 10, 20, 50])
        
        print(f"📊 Creating moving averages for windows: {ma_windows}")
        
        for window in ma_windows:
            # Simple moving averages
            df_features[f'SMA_{window}'] = df_features.groupby('Symbol')['Close'].transform(
                lambda x: x.rolling(window, min_periods=1).mean()
            )
            
            # Price relative to SMA
            df_features[f'Price_SMA_{window}_Ratio'] = (
                df_features['Close'] / df_features[f'SMA_{window}']
            )
            
            # Volume moving averages
            df_features[f'Volume_MA_{window}'] = df_features.groupby('Symbol')['Volume'].transform(
                lambda x: x.rolling(window, min_periods=1).mean()
            )
            
            # Volume relative to MA
            df_features[f'Volume_MA_{window}_Ratio'] = (
                df_features['Volume'] / df_features[f'Volume_MA_{window}']
            )
            
            self.created_features.extend([
                f'SMA_{window}', f'Price_SMA_{window}_Ratio',
                f'Volume_MA_{window}', f'Volume_MA_{window}_Ratio'
            ])
        
        # Exponential moving averages (faster response)
        for window in [12, 26]:  # Standard EMA periods
            df_features[f'EMA_{window}'] = df_features.groupby('Symbol')['Close'].transform(
                lambda x: x.ewm(span=window).mean()
            )
            df_features[f'Price_EMA_{window}_Ratio'] = (
                df_features['Close'] / df_features[f'EMA_{window}']
            )
            self.created_features.extend([f'EMA_{window}', f'Price_EMA_{window}_Ratio'])
        
        features_created = len(ma_windows) * 4 + 2 * 2  # MA features + EMA features
        print(f"✅ Created {features_created} moving average features")
        self.feature_count += features_created
        
        return df_features
    
    def create_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create technical indicators (RSI, MACD, Bollinger Bands, ATR).
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with technical indicators
        """
        print_section_header("Creating Technical Indicators")
        
        df_features = df.copy().sort_values(['Symbol', 'Date'])
        
        # RSI (Relative Strength Index)
        df_features = self._calculate_rsi(df_features, periods=14)
        
        # MACD (Moving Average Convergence Divergence)
        df_features = self._calculate_macd(df_features)
        
        # Bollinger Bands
        df_features = self._calculate_bollinger_bands(df_features, window=20, num_std=2)
        
        # ATR (Average True Range)
        df_features = self._calculate_atr(df_features, periods=14)
        
        # Stochastic Oscillator
        df_features = self._calculate_stochastic(df_features, k_period=14, d_period=3)
        
        # Williams %R
        df_features = self._calculate_williams_r(df_features, periods=14)
        
        # Price channels
        df_features = self._calculate_price_channels(df_features, window=20)
        
        print(f"✅ Created technical indicators")
        
        return df_features
    
    def _calculate_rsi(self, df: pd.DataFrame, periods: int = 14) -> pd.DataFrame:
        """Calculate Relative Strength Index."""
        print("   📈 Calculating RSI...")
        
        def rsi_for_symbol(prices):
            delta = prices.diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=periods).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=periods).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            return rsi
        
        df['RSI'] = df.groupby('Symbol')['Close'].transform(rsi_for_symbol)
        
        # RSI-based features
        df['RSI_Overbought'] = (df['RSI'] > 70).astype(int)
        df['RSI_Oversold'] = (df['RSI'] < 30).astype(int)
        df['RSI_Normalized'] = (df['RSI'] - 50) / 50  # Normalize to [-1, 1]
        
        self.created_features.extend(['RSI', 'RSI_Overbought', 'RSI_Oversold', 'RSI_Normalized'])
        self.feature_count += 4
        
        return df
    
    def _calculate_macd(self, df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
        """Calculate MACD (Moving Average Convergence Divergence)."""
        print("   📊 Calculating MACD...")
        
        def macd_for_symbol(prices):
            ema_fast = prices.ewm(span=fast).mean()
            ema_slow = prices.ewm(span=slow).mean()
            macd_line = ema_fast - ema_slow
            signal_line = macd_line.ewm(span=signal).mean()
            histogram = macd_line - signal_line
            return macd_line, signal_line, histogram
        
        macd_data = df.groupby('Symbol')['Close'].apply(macd_for_symbol)
        
        df['MACD'] = df.groupby('Symbol')['Close'].transform(
            lambda x: x.ewm(span=fast).mean() - x.ewm(span=slow).mean()
        )
        df['MACD_Signal'] = df.groupby('Symbol')['MACD'].transform(
            lambda x: x.ewm(span=signal).mean()
        )
        df['MACD_Histogram'] = df['MACD'] - df['MACD_Signal']
        
        # MACD-based signals
        df['MACD_Bullish'] = (df['MACD'] > df['MACD_Signal']).astype(int)
        df['MACD_Crossover'] = (
            (df['MACD'] > df['MACD_Signal']) & 
            (df.groupby('Symbol')['MACD'].shift(1) <= df.groupby('Symbol')['MACD_Signal'].shift(1))
        ).astype(int)
        
        self.created_features.extend(['MACD', 'MACD_Signal', 'MACD_Histogram', 'MACD_Bullish', 'MACD_Crossover'])
        self.feature_count += 5
        
        return df
    
    def _calculate_bollinger_bands(self, df: pd.DataFrame, window: int = 20, num_std: int = 2) -> pd.DataFrame:
        """Calculate Bollinger Bands."""
        print("   📏 Calculating Bollinger Bands...")
        
        # Calculate bands
        df['BB_SMA'] = df.groupby('Symbol')['Close'].transform(
            lambda x: x.rolling(window, min_periods=1).mean()
        )
        df['BB_STD'] = df.groupby('Symbol')['Close'].transform(
            lambda x: x.rolling(window, min_periods=1).std()
        )
        df['BB_Upper'] = df['BB_SMA'] + (df['BB_STD'] * num_std)
        df['BB_Lower'] = df['BB_SMA'] - (df['BB_STD'] * num_std)
        
        # Position relative to bands
        df['BB_Position'] = (df['Close'] - df['BB_Lower']) / (df['BB_Upper'] - df['BB_Lower'])
        df['BB_Width'] = (df['BB_Upper'] - df['BB_Lower']) / df['BB_SMA']
        
        # Band signals
        df['BB_Squeeze'] = (df['BB_Width'] < df.groupby('Symbol')['BB_Width'].transform(
            lambda x: x.rolling(20, min_periods=1).quantile(0.1)
        )).astype(int)
        
        self.created_features.extend(['BB_Upper', 'BB_Lower', 'BB_Position', 'BB_Width', 'BB_Squeeze'])
        self.feature_count += 5
        
        return df
    
    def _calculate_atr(self, df: pd.DataFrame, periods: int = 14) -> pd.DataFrame:
        """Calculate Average True Range."""
        print("   📏 Calculating ATR...")
        
        # True Range calculation
        df['TR1'] = df['High'] - df['Low']
        df['TR2'] = abs(df['High'] - df.groupby('Symbol')['Close'].shift(1))
        df['TR3'] = abs(df['Low'] - df.groupby('Symbol')['Close'].shift(1))
        
        df['True_Range'] = df[['TR1', 'TR2', 'TR3']].max(axis=1)
        df['ATR'] = df.groupby('Symbol')['True_Range'].transform(
            lambda x: x.rolling(periods, min_periods=1).mean()
        )
        
        # ATR-based features
        df['ATR_Percent'] = df['ATR'] / df['Close']
        df['Price_ATR_Ratio'] = df['Price_Range'] / df['ATR']
        
        # Drop intermediate columns
        df.drop(['TR1', 'TR2', 'TR3'], axis=1, inplace=True)
        
        self.created_features.extend(['True_Range', 'ATR', 'ATR_Percent', 'Price_ATR_Ratio'])
        self.feature_count += 4
        
        return df
    
    def _calculate_stochastic(self, df: pd.DataFrame, k_period: int = 14, d_period: int = 3) -> pd.DataFrame:
        """Calculate Stochastic Oscillator."""
        print("   🎯 Calculating Stochastic Oscillator...")
        
        # %K calculation
        df['Lowest_Low'] = df.groupby('Symbol')['Low'].transform(
            lambda x: x.rolling(k_period, min_periods=1).min()
        )
        df['Highest_High'] = df.groupby('Symbol')['High'].transform(
            lambda x: x.rolling(k_period, min_periods=1).max()
        )
        
        df['Stoch_K'] = 100 * (
            (df['Close'] - df['Lowest_Low']) / (df['Highest_High'] - df['Lowest_Low'])
        )
        df['Stoch_D'] = df.groupby('Symbol')['Stoch_K'].transform(
            lambda x: x.rolling(d_period, min_periods=1).mean()
        )
        
        # Clean up
        df.drop(['Lowest_Low', 'Highest_High'], axis=1, inplace=True)
        
        self.created_features.extend(['Stoch_K', 'Stoch_D'])
        self.feature_count += 2
        
        return df
    
    def _calculate_williams_r(self, df: pd.DataFrame, periods: int = 14) -> pd.DataFrame:
        """Calculate Williams %R."""
        print("   📉 Calculating Williams %R...")
        
        df['Williams_R'] = -100 * (
            (df.groupby('Symbol')['High'].transform(lambda x: x.rolling(periods, min_periods=1).max()) - df['Close']) /
            (df.groupby('Symbol')['High'].transform(lambda x: x.rolling(periods, min_periods=1).max()) - 
             df.groupby('Symbol')['Low'].transform(lambda x: x.rolling(periods, min_periods=1).min()))
        )
        
        self.created_features.append('Williams_R')
        self.feature_count += 1
        
        return df
    
    def _calculate_price_channels(self, df: pd.DataFrame, window: int = 20) -> pd.DataFrame:
        """Calculate Price Channels (Donchian Channels)."""
        print("   🏔️  Calculating Price Channels...")
        
        df['Channel_High'] = df.groupby('Symbol')['High'].transform(
            lambda x: x.rolling(window, min_periods=1).max()
        )
        df['Channel_Low'] = df.groupby('Symbol')['Low'].transform(
            lambda x: x.rolling(window, min_periods=1).min()
        )
        df['Channel_Position'] = (
            (df['Close'] - df['Channel_Low']) / (df['Channel_High'] - df['Channel_Low'])
        )
        
        self.created_features.extend(['Channel_High', 'Channel_Low', 'Channel_Position'])
        self.feature_count += 3
        
        return df
    
    def create_volatility_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create volatility-based features.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with volatility features
        """
        print_section_header("Creating Volatility Features")
        
        df_features = df.copy().sort_values(['Symbol', 'Date'])
        vol_windows = self.config.get('features.volatility_windows', [5, 10, 20])
        
        for window in vol_windows:
            # Price volatility (standard deviation of returns)
            df_features[f'Volatility_{window}'] = df_features.groupby('Symbol')['Returns'].transform(
                lambda x: x.rolling(window, min_periods=1).std()
            )
            
            # Realized volatility (intraday)
            df_features[f'Realized_Vol_{window}'] = df_features.groupby('Symbol')['Price_Range_Pct'].transform(
                lambda x: x.rolling(window, min_periods=1).mean()
            )
            
            # Volatility of volatility
            df_features[f'Vol_of_Vol_{window}'] = df_features.groupby('Symbol')[f'Volatility_{window}'].transform(
                lambda x: x.rolling(window, min_periods=1).std()
            )
            
            self.created_features.extend([
                f'Volatility_{window}', f'Realized_Vol_{window}', f'Vol_of_Vol_{window}'
            ])
        
        # GARCH-like features
        df_features['Returns_Squared'] = df_features['Returns'] ** 2
        df_features['Volatility_Regime'] = pd.qcut(
            df_features.groupby('Symbol')['Volatility_20'].transform('rank'),
            q=3, labels=['Low', 'Medium', 'High']
        )
        
        # Volatility ratios
        df_features['Vol_Ratio_5_20'] = df_features['Volatility_5'] / df_features['Volatility_20']
        df_features['Vol_Ratio_10_20'] = df_features['Volatility_10'] / df_features['Volatility_20']
        
        features_created = len(vol_windows) * 3 + 4  # Vol features + additional features
        print(f"✅ Created {features_created} volatility features")
        self.feature_count += features_created
        
        return df_features
    
    def create_advanced_market_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create sophisticated market-based features for improved predictions.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with advanced market features
        """
        print_section_header("Creating Advanced Market Features")
        
        df_features = df.copy().sort_values(['Symbol', 'Date'])
        
        # Check if we have Sentiment_Score
        has_sentiment = 'Sentiment_Score' in df_features.columns
        
        if has_sentiment:
            # Multi-timeframe sentiment
            print("   📊 Creating multi-timeframe sentiment features...")
            for window in [3, 7, 14]:
                df_features[f'Sentiment_MA_{window}'] = df_features.groupby('Symbol')['Sentiment_Score'].transform(
                    lambda x: x.rolling(window, min_periods=1).mean()
                )
                df_features[f'Sentiment_Std_{window}'] = df_features.groupby('Symbol')['Sentiment_Score'].transform(
                    lambda x: x.rolling(window, min_periods=1).std()
                )
                self.created_features.extend([f'Sentiment_MA_{window}', f'Sentiment_Std_{window}'])
            
            # Sentiment momentum and divergence
            df_features['Sentiment_Momentum'] = df_features.groupby('Symbol')['Sentiment_Score'].diff(3)
            # Only create divergence if MA_14 exists (it should from the loop above)
            if 'Sentiment_MA_14' in df_features.columns:
                df_features['Sentiment_Divergence'] = df_features['Sentiment_Score'] - df_features['Sentiment_MA_14']
                self.created_features.append('Sentiment_Divergence')
            df_features['Sentiment_Acceleration'] = df_features.groupby('Symbol')['Sentiment_Momentum'].diff()
            
            self.created_features.extend(['Sentiment_Momentum', 'Sentiment_Acceleration'])
            self.feature_count += 9
        
        # Ensure Date is datetime
        if 'Date' not in df_features.columns:
            print("   ⚠️  Date column not found, skipping cross-sectional features")
            return df_features
            
        # Convert Date to datetime, handling timezone-aware dates
        df_features['Date'] = pd.to_datetime(df_features['Date'], utc=True).dt.tz_localize(None)
        
        # Market breadth indicators
        print("   📈 Creating market breadth indicators...")
        daily_stats = df_features.groupby('Date').agg({
            'Returns': ['mean', 'std', lambda x: (x > 0).sum() / len(x)],
            'Volume_Ratio': 'mean'
        })
        
        daily_stats.columns = ['Market_Return', 'Market_Volatility', 'Market_Breadth', 'Market_Volume']
        daily_stats = daily_stats.reset_index()
        
        # Add market sentiment if available
        if has_sentiment:
            market_sentiment = df_features.groupby('Date')['Sentiment_Score'].mean().reset_index()
            market_sentiment.columns = ['Date', 'Market_Sentiment']
            daily_stats = daily_stats.merge(market_sentiment, on='Date', how='left')
        
        # Merge back
        df_features = df_features.merge(daily_stats, on='Date', how='left')
        
        # Relative performance
        df_features['Relative_Return'] = df_features['Returns'] - df_features['Market_Return']
        df_features['Relative_Volume'] = df_features['Volume_Ratio'] - df_features['Market_Volume']
        
        feature_list = ['Market_Return', 'Market_Volatility', 'Market_Breadth', 'Market_Volume', 
                       'Relative_Return', 'Relative_Volume']
        
        if has_sentiment:
            df_features['Relative_Sentiment'] = df_features['Sentiment_Score'] - df_features['Market_Sentiment']
            feature_list.append('Relative_Sentiment')
        
        self.created_features.extend(feature_list)
        self.feature_count += len(feature_list)
        
        # Sector-specific features
        if 'Sector' in df_features.columns:
            print("   🏢 Creating sector-specific features...")
            sector_stats = df_features.groupby(['Date', 'Sector']).agg({
                'Returns': 'mean',
                'Volume_Ratio': 'mean'
            }).reset_index()
            
            sector_stats.columns = ['Date', 'Sector', 'Sector_Return', 'Sector_Volume']
            
            if has_sentiment:
                sector_sentiment = df_features.groupby(['Date', 'Sector'])['Sentiment_Score'].mean().reset_index()
                sector_sentiment.columns = ['Date', 'Sector', 'Sector_Sentiment']
                sector_stats = sector_stats.merge(sector_sentiment, on=['Date', 'Sector'], how='left')
            
            df_features = df_features.merge(sector_stats, on=['Date', 'Sector'], how='left')
            
            # Stock vs sector performance
            df_features['Stock_vs_Sector_Return'] = df_features['Returns'] - df_features['Sector_Return']
            df_features['Stock_vs_Sector_Volume'] = df_features['Volume_Ratio'] - df_features['Sector_Volume']
            
            sector_feature_list = ['Sector_Return', 'Sector_Volume', 'Stock_vs_Sector_Return', 'Stock_vs_Sector_Volume']
            self.created_features.extend(sector_feature_list)
            self.feature_count += len(sector_feature_list)
        
        # Technical pattern features
        print("   📉 Creating technical pattern features...")
        for window in [5, 10, 20]:
            rolling_high = df_features.groupby('Symbol')['High'].transform(
                lambda x: x.rolling(window, min_periods=1).max()
            )
            rolling_low = df_features.groupby('Symbol')['Low'].transform(
                lambda x: x.rolling(window, min_periods=1).min()
            )
            df_features[f'High_High_{window}'] = (rolling_high == df_features['High']).astype(int)
            df_features[f'Low_Low_{window}'] = (rolling_low == df_features['Low']).astype(int)
            self.created_features.extend([f'High_High_{window}', f'Low_Low_{window}'])
        
        # Support/Resistance levels
        for window in [10, 20, 50]:
            df_features[f'Support_{window}'] = df_features.groupby('Symbol')['Low'].transform(
                lambda x: x.rolling(window, min_periods=1).min()
            )
            df_features[f'Resistance_{window}'] = df_features.groupby('Symbol')['High'].transform(
                lambda x: x.rolling(window, min_periods=1).max()
            )
            df_features[f'Distance_Support_{window}'] = (df_features['Close'] - df_features[f'Support_{window}']) / df_features['Close']
            df_features[f'Distance_Resistance_{window}'] = (df_features[f'Resistance_{window}'] - df_features['Close']) / df_features['Close']
            self.created_features.extend([
                f'Support_{window}', f'Resistance_{window}', 
                f'Distance_Support_{window}', f'Distance_Resistance_{window}'
            ])
        
        self.feature_count += 18  # 6 pattern + 12 support/resistance
        
        new_features = len([c for c in df_features.columns if c in self.created_features[-50:]])
        print(f"✅ Created {new_features} advanced market features")
        
        return df_features
    
    def create_market_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create market-wide features and sector features.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with market features
        """
        print_section_header("Creating Market Features")
        
        df_features = df.copy().sort_values(['Date', 'Symbol'])
        
        # Market-wide features (using SPY as market proxy)
        spy_data = df_features[df_features['Symbol'] == 'SPY'][['Date', 'Returns', 'Close', 'Volatility_20']].copy()
        if not spy_data.empty:
            spy_data.columns = ['Date', 'Market_Returns', 'Market_Price', 'Market_Volatility']
            df_features = df_features.merge(spy_data, on='Date', how='left')
            
            # Beta calculation (rolling 60-day)
            df_features['Beta'] = df_features.groupby('Symbol').apply(
                lambda x: x['Returns'].rolling(60, min_periods=20).cov(x['Market_Returns']) / 
                          x['Market_Returns'].rolling(60, min_periods=20).var()
            ).values
            
            # Relative performance vs market
            df_features['Relative_Returns'] = df_features['Returns'] - df_features['Market_Returns']
            df_features['Relative_Performance'] = (
                df_features['Close'] / df_features.groupby('Symbol')['Close'].transform('first')
            ) - (
                df_features['Market_Price'] / df_features['Market_Price'].iloc[0]
            )
            
            self.created_features.extend(['Beta', 'Relative_Returns', 'Relative_Performance'])
            self.feature_count += 3
        
        # Sector features
        sector_returns = df_features.groupby(['Date', 'Sector'])['Returns'].mean().reset_index()
        sector_returns.columns = ['Date', 'Sector', 'Sector_Returns']
        df_features = df_features.merge(sector_returns, on=['Date', 'Sector'], how='left')
        
        df_features['Relative_Sector_Returns'] = df_features['Returns'] - df_features['Sector_Returns']
        
        # Sector correlation (rolling)
        df_features['Sector_Correlation'] = df_features.groupby(['Symbol', 'Sector']).apply(
            lambda x: x['Returns'].rolling(30, min_periods=10).corr(x['Sector_Returns'])
        ).values
        
        self.created_features.extend(['Sector_Returns', 'Relative_Sector_Returns', 'Sector_Correlation'])
        self.feature_count += 3
        
        # Market sentiment proxies
        # VIX proxy: average volatility across all stocks
        market_fear = df_features.groupby('Date')['Volatility_20'].mean()
        df_features['Market_Fear'] = df_features['Date'].map(market_fear)
        
        # Advance/Decline ratio proxy
        daily_advances = df_features[df_features['Returns'] > 0].groupby('Date').size()
        daily_total = df_features.groupby('Date').size()
        advance_decline_ratio = daily_advances / daily_total
        df_features['Advance_Decline_Ratio'] = df_features['Date'].map(advance_decline_ratio)
        
        self.created_features.extend(['Market_Fear', 'Advance_Decline_Ratio'])
        self.feature_count += 2
        
        features_created = 8 if 'SPY' in df_features['Symbol'].values else 5
        print(f"✅ Created {features_created} market features")
        
        return df_features
    
    def create_momentum_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create momentum and mean-reversion features.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with momentum features
        """
        print_section_header("Creating Momentum Features")
        
        df_features = df.copy().sort_values(['Symbol', 'Date'])
        
        # Price momentum (various periods)
        momentum_periods = [5, 10, 20, 50]
        for period in momentum_periods:
            df_features[f'Momentum_{period}'] = (
                df_features['Close'] / df_features.groupby('Symbol')['Close'].shift(period) - 1
            )
            self.created_features.append(f'Momentum_{period}')
        
        # Rate of change
        df_features['ROC_10'] = df_features.groupby('Symbol')['Close'].pct_change(periods=10)
        df_features['ROC_20'] = df_features.groupby('Symbol')['Close'].pct_change(periods=20)
        
        # Acceleration (second derivative)
        df_features['Price_Acceleration'] = df_features.groupby('Symbol')['Returns'].diff()
        
        # Momentum oscillators
        df_features['Price_Oscillator'] = (
            df_features['SMA_5'] - df_features['SMA_20']
        ) / df_features['SMA_20']
        
        # Trend strength
        df_features['Trend_Strength'] = abs(df_features['Momentum_20'])
        df_features['Trend_Direction'] = np.sign(df_features['Momentum_20'])
        
        # Mean reversion indicators
        df_features['Mean_Reversion_5'] = (
            df_features['Close'] - df_features['SMA_20']
        ) / df_features['BB_STD']
        
        # Momentum persistence
        df_features['Momentum_Persistence'] = (
            (df_features['Returns'] > 0) & 
            (df_features.groupby('Symbol')['Returns'].shift(1) > 0)
        ).astype(int)
        
        features_created = len(momentum_periods) + 7
        self.created_features.extend([
            'ROC_10', 'ROC_20', 'Price_Acceleration', 'Price_Oscillator',
            'Trend_Strength', 'Trend_Direction', 'Mean_Reversion_5', 'Momentum_Persistence'
        ])
        
        print(f"✅ Created {features_created} momentum features")
        self.feature_count += features_created
        
        return df_features
    
    def create_interaction_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create interaction features between different indicators.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with interaction features
        """
        print_section_header("Creating Interaction Features")
        
        df_features = df.copy()
        
        # Price-Volume interactions
        df_features['Price_Volume_Trend'] = df_features['Momentum_5'] * df_features['Volume_Ratio']
        df_features['Volatility_Volume'] = df_features['Volatility_5'] * df_features['Volume_Ratio']
        
        # Technical indicator combinations
        if 'RSI' in df_features.columns and 'MACD' in df_features.columns:
            df_features['RSI_MACD_Signal'] = (
                (df_features['RSI'] > 70) & (df_features['MACD'] > 0)
            ).astype(int)
            df_features['RSI_MACD_Combined'] = (
                (df_features['RSI'] - 50) / 50 + df_features['MACD'] / df_features['MACD'].std()
            )
        
        # Momentum-Volatility regime
        df_features['Mom_Vol_Regime'] = pd.cut(
            df_features['Momentum_20'], bins=3, labels=['Bear', 'Neutral', 'Bull']
        ).astype(str) + '_' + pd.cut(
            df_features['Volatility_20'], bins=3, labels=['Low', 'Med', 'High']
        ).astype(str)
        
        # Price position and momentum
        if 'BB_Position' in df_features.columns:
            df_features['BB_Momentum'] = df_features['BB_Position'] * df_features['Momentum_5']
        
        features_created = 6
        self.created_features.extend([
            'Price_Volume_Trend', 'Volatility_Volume', 'RSI_MACD_Signal',
            'RSI_MACD_Combined', 'Mom_Vol_Regime', 'BB_Momentum'
        ])
        
        print(f"✅ Created {features_created} interaction features")
        self.feature_count += features_created
        
        return df_features
    
    def create_target_variables(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create target variables for prediction tasks.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with target variables
        """
        print_section_header("Creating Target Variables")
        
        df_targets = df.copy().sort_values(['Symbol', 'Date'])
        
        # Classification targets
        # Next day direction
        df_targets['Next_Day_Return'] = df_targets.groupby('Symbol')['Returns'].shift(-1)
        df_targets['Next_Day_Direction'] = (df_targets['Next_Day_Return'] > 0).astype(int)
        df_targets['Next_Day_Direction_Multiclass'] = pd.cut(
            df_targets['Next_Day_Return'], 
            bins=[-np.inf, -0.02, 0.02, np.inf], 
            labels=['Down', 'Flat', 'Up']
        )
        
        # Regression targets
        # Future returns
        for horizon in [1, 5, 10]:
            df_targets[f'Future_Return_{horizon}d'] = df_targets.groupby('Symbol')['Returns'].shift(-horizon)
        
        # Future volatility
        for horizon in [5, 10, 20]:
            df_targets[f'Future_Volatility_{horizon}d'] = df_targets.groupby('Symbol')['Returns'].transform(
                lambda x: x.shift(-horizon).rolling(horizon, min_periods=1).std().shift(horizon)
            )
        
        # Risk-adjusted returns (Sharpe-like)
        df_targets['Future_Sharpe_5d'] = (
            df_targets['Future_Return_5d'] / df_targets['Future_Volatility_5d']
        )
        
        # Extreme movement targets
        df_targets['Large_Move_Next_Day'] = (abs(df_targets['Next_Day_Return']) > 0.05).astype(int)
        df_targets['Significant_Gap'] = (abs(df_targets.groupby('Symbol')['Gap'].shift(-1)) > 0.02).astype(int)
        
        target_features = [
            'Next_Day_Return', 'Next_Day_Direction', 'Next_Day_Direction_Multiclass',
            'Future_Return_1d', 'Future_Return_5d', 'Future_Return_10d',
            'Future_Volatility_5d', 'Future_Volatility_10d', 'Future_Volatility_20d',
            'Future_Sharpe_5d', 'Large_Move_Next_Day', 'Significant_Gap'
        ]
        
        print(f"✅ Created {len(target_features)} target variables")
        
        return df_targets
    
    def finalize_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Final feature processing and cleanup.
        
        Args:
            df: DataFrame with all features
            
        Returns:
            Final processed DataFrame
        """
        print_section_header("Finalizing Features")
        
        df_final = df.copy()
        
        # Handle infinite values
        numeric_cols = df_final.select_dtypes(include=[np.number]).columns
        df_final[numeric_cols] = df_final[numeric_cols].replace([np.inf, -np.inf], np.nan)
        
        # Feature scaling indicators (for reference)
        high_variance_features = []
        for col in numeric_cols:
            if df_final[col].std() > 100:  # High variance features
                high_variance_features.append(col)
        
        if high_variance_features:
            print(f"⚠️  High variance features detected: {len(high_variance_features)}")
            print("   Consider scaling for some algorithms")
        
        # Feature statistics
        feature_stats = {
            'total_features': len(self.created_features),
            'numeric_features': len(numeric_cols),
            'categorical_features': len(df_final.select_dtypes(include=['object', 'category']).columns),
            'missing_percentage': (df_final.isnull().sum().sum() / (df_final.shape[0] * df_final.shape[1])) * 100
        }
        
        print(f"📊 Feature Engineering Summary:")
        print(f"   Total features created: {feature_stats['total_features']}")
        print(f"   Numeric features: {feature_stats['numeric_features']}")
        print(f"   Categorical features: {feature_stats['categorical_features']}")
        print(f"   Missing data: {feature_stats['missing_percentage']:.2f}%")
        
        return df_final
    
    def save_feature_metadata(self, output_dir: str) -> str:
        """
        Save metadata about created features.
        
        Args:
            output_dir: Directory to save metadata
            
        Returns:
            Path to saved metadata file
        """
        metadata = {
            'total_features_created': self.feature_count,
            'feature_names': self.created_features,
            'feature_categories': {
                'lagged_features': [f for f in self.created_features if 'Lag_' in f],
                'technical_indicators': [f for f in self.created_features if any(
                    indicator in f for indicator in ['RSI', 'MACD', 'BB_', 'ATR', 'Stoch']
                )],
                'moving_averages': [f for f in self.created_features if any(
                    ma in f for ma in ['SMA_', 'EMA_', 'MA_']
                )],
                'volatility_features': [f for f in self.created_features if 'Volatility' in f or 'Vol_' in f],
                'momentum_features': [f for f in self.created_features if 'Momentum' in f or 'ROC_' in f],
                'market_features': [f for f in self.created_features if any(
                    market in f for market in ['Market_', 'Beta', 'Sector_', 'Relative_']
                )],
                'interaction_features': [f for f in self.created_features if any(
                    interaction in f for interaction in ['_Trend', '_Signal', '_Combined', '_Regime']
                )]
            },
            'config_used': {
                'lag_periods': self.config.get('features.lag_periods'),
                'ma_windows': self.config.get('features.ma_windows'),
                'volatility_windows': self.config.get('features.volatility_windows')
            }
        }
        
        metadata_path = Path(output_dir) / "feature_metadata.json"
        
        import json
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"💾 Saved feature metadata: {metadata_path}")
        return str(metadata_path)

def run_feature_engineering_pipeline(input_filepath: str, output_filepath: str = None):
    """
    Run the complete feature engineering pipeline.
    
    Args:
        input_filepath: Path to cleaned data CSV
        output_filepath: Path to save engineered features
    """
    print("⚙️ STARTING FEATURE ENGINEERING PIPELINE")
    print("=" * 80)
    
    with Timer("Complete Feature Engineering Pipeline"):
        # Initialize feature engineer
        engineer = FeatureEngineer()
        
        # Load cleaned data
        print("📂 Loading cleaned data...")
        df = pd.read_csv(input_filepath, parse_dates=['Date'])
        print(f"✅ Loaded data: {df.shape}")
        
        # Step 1: Create lagged features
        with Timer("Creating Lagged Features"):
            df = engineer.create_lagged_features(df)
        
        # Step 2: Create moving averages
        with Timer("Creating Moving Averages"):
            df = engineer.create_moving_averages(df)
        
        # Step 3: Create technical indicators
        with Timer("Creating Technical Indicators"):
            df = engineer.create_technical_indicators(df)
        
        # Step 4: Create volatility features
        with Timer("Creating Volatility Features"):
            df = engineer.create_volatility_features(df)
        
        # Step 5: Create market features
        with Timer("Creating Market Features"):
            df = engineer.create_market_features(df)
        
        # Step 5b: Create advanced market features
        with Timer("Creating Advanced Market Features"):
            df = engineer.create_advanced_market_features(df)
        
        # Step 6: Create momentum features
        with Timer("Creating Momentum Features"):
            df = engineer.create_momentum_features(df)
        
        # Step 7: Create interaction features
        with Timer("Creating Interaction Features"):
            df = engineer.create_interaction_features(df)
        
        # Step 8: Create target variables
        with Timer("Creating Target Variables"):
            df = engineer.create_target_variables(df)
        
        # Step 9: Finalize features
        with Timer("Finalizing Features"):
            df = engineer.finalize_features(df)
        
        # Step 10: Save results
        if output_filepath is None:
            output_filepath = input_filepath.replace('.csv', '_features.csv')
        
        df.to_csv(output_filepath, index=False, float_format='%.6f')
        print(f"💾 Saved engineered features: {output_filepath}")
        
        # Save metadata
        output_dir = Path(output_filepath).parent
        engineer.save_feature_metadata(output_dir)
        
        # Final summary
        print("\n" + "=" * 80)
        print("⚙️ FEATURE ENGINEERING PIPELINE COMPLETED!")
        print("=" * 80)
        print(f"📊 Final dataset shape: {df.shape}")
        print(f"🎯 Features created: {engineer.feature_count}")
        print(f"💾 Saved to: {output_filepath}")
        
        return df

if __name__ == "__main__":
    # Example usage
    input_file = "/home/claude/data/processed/raw_stock_data_cleaned.csv"
    
    try:
        featured_df = run_feature_engineering_pipeline(input_file)
        print("\n🎉 Feature engineering completed successfully!")
    except FileNotFoundError:
        print(f"❌ Input file not found: {input_file}")
        print("🔧 Please run the data collection and cleaning pipelines first!")