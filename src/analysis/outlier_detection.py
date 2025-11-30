"""
Outlier Detection Module for Stock Market Analytics
Lead: Vasu Singh

Comprehensive outlier detection to identify unusual price movements,
volume spikes, and anomalous patterns in stock market data.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Union
from pathlib import Path
import sys
import warnings
from scipy import stats
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import DBSCAN

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))
from utils.config import get_config
from utils.helpers import Timer, print_section_header, detect_outliers_zscore

warnings.filterwarnings('ignore')

class OutlierDetector:
    """Comprehensive outlier detection for stock market anomalies."""
    
    def __init__(self, config=None):
        """
        Initialize outlier detector.
        
        Args:
            config: Configuration object
        """
        self.config = config or get_config()
        self.contamination = self.config.get('analysis.outlier_contamination', 0.05)
        self.detected_outliers = {}
        
    def detect_price_outliers(self, df: pd.DataFrame, method: str = 'multiple') -> pd.DataFrame:
        """
        Detect price-based outliers using multiple methods.
        
        Args:
            df: Input DataFrame
            method: Detection method ('zscore', 'iqr', 'isolation_forest', 'multiple')
            
        Returns:
            DataFrame with outlier flags
        """
        print_section_header(f"Price Outlier Detection - Method: {method}")
        
        df_outliers = df.copy().sort_values(['Symbol', 'Date'])
        
        # Features to analyze for price outliers
        price_features = ['Returns', 'Gap', 'Price_Range_Pct', 'Close_Position']
        price_features = [col for col in price_features if col in df_outliers.columns]
        
        if method == 'zscore' or method == 'multiple':
            # Z-score method (3 standard deviations)
            for feature in price_features:
                outlier_col = f'{feature}_Outlier_ZScore'
                df_outliers[outlier_col] = df_outliers.groupby('Symbol')[feature].transform(
                    lambda x: detect_outliers_zscore(x, threshold=3.0)
                )
            
            print(f"   ✅ Z-score outliers detected for {len(price_features)} features")
        
        if method == 'iqr' or method == 'multiple':
            # Interquartile Range (IQR) method
            for feature in price_features:
                outlier_col = f'{feature}_Outlier_IQR'
                
                def iqr_outliers(series):
                    Q1 = series.quantile(0.25)
                    Q3 = series.quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    return (series < lower_bound) | (series > upper_bound)
                
                df_outliers[outlier_col] = df_outliers.groupby('Symbol')[feature].transform(iqr_outliers)
            
            print(f"   ✅ IQR outliers detected for {len(price_features)} features")
        
        if method == 'isolation_forest' or method == 'multiple':
            # Isolation Forest method
            print(f"   🌲 Running Isolation Forest...")
            
            # Prepare features for isolation forest
            feature_cols = [col for col in df_outliers.columns if col in price_features]
            
            if len(feature_cols) >= 2:
                isolation_outliers = []
                
                for symbol in df_outliers['Symbol'].unique():
                    symbol_data = df_outliers[df_outliers['Symbol'] == symbol][feature_cols].dropna()
                    
                    if len(symbol_data) >= 10:  # Minimum data points
                        # Standardize features
                        scaler = StandardScaler()
                        scaled_data = scaler.fit_transform(symbol_data)
                        
                        # Apply Isolation Forest
                        iso_forest = IsolationForest(
                            contamination=self.contamination,
                            random_state=42
                        )
                        outlier_labels = iso_forest.fit_predict(scaled_data)
                        
                        # Create results dataframe
                        symbol_outliers = pd.DataFrame({
                            'Symbol': symbol,
                            'Index': symbol_data.index,
                            'IsolationForest_Outlier': outlier_labels == -1
                        })
                        isolation_outliers.append(symbol_outliers)
                
                if isolation_outliers:
                    iso_df = pd.concat(isolation_outliers, ignore_index=True)
                    df_outliers = df_outliers.reset_index().merge(
                        iso_df[['Index', 'IsolationForest_Outlier']], 
                        left_index=True, 
                        right_on='Index', 
                        how='left'
                    ).set_index('index')
                    df_outliers['IsolationForest_Outlier'] = df_outliers['IsolationForest_Outlier'].fillna(False)
            
            print(f"   ✅ Isolation Forest outliers detected")
        
        # Create composite outlier flag
        outlier_cols = [col for col in df_outliers.columns if '_Outlier_' in col or col.endswith('_Outlier')]
        if outlier_cols:
            df_outliers['Price_Outlier_Any'] = df_outliers[outlier_cols].any(axis=1)
            df_outliers['Price_Outlier_Count'] = df_outliers[outlier_cols].sum(axis=1)
            
            total_outliers = df_outliers['Price_Outlier_Any'].sum()
            outlier_percentage = (total_outliers / len(df_outliers)) * 100
            
            print(f"📊 Price Outliers Summary:")
            print(f"   Total outliers detected: {total_outliers} ({outlier_percentage:.2f}%)")
            
            # Breakdown by method
            for col in outlier_cols:
                method_outliers = df_outliers[col].sum()
                print(f"   {col}: {method_outliers}")
        
        return df_outliers
    
    def detect_volume_outliers(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Detect volume-based outliers and unusual trading activity.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with volume outlier flags
        """
        print_section_header("Volume Outlier Detection")
        
        df_volume = df.copy()
        
        # Check if Volume column exists
        if 'Volume' not in df_volume.columns:
            print("⚠️  Warning: 'Volume' column not found, skipping volume outlier detection")
            return df_volume
        
        # Sort by Symbol and Date if they exist
        sort_cols = [col for col in ['Symbol', 'Date'] if col in df_volume.columns]
        if sort_cols:
            df_volume = df_volume.sort_values(sort_cols)
        
        # Volume ratio outliers (comparing to moving average)
        if 'Volume_Ratio' in df_volume.columns:
            df_volume['Volume_Spike'] = df_volume['Volume_Ratio'] > 10
            df_volume['Volume_Drought'] = df_volume['Volume_Ratio'] < 0.1
        else:
            # Calculate volume ratio if not available
            if 'Symbol' in df_volume.columns:
                df_volume['Volume_MA_20'] = df_volume.groupby('Symbol')['Volume'].transform(
                    lambda x: x.rolling(20, min_periods=1).mean()
                )
            else:
                df_volume['Volume_MA_20'] = df_volume['Volume'].rolling(20, min_periods=1).mean()
            df_volume['Volume_Ratio'] = df_volume['Volume'] / df_volume['Volume_MA_20']
            df_volume['Volume_Spike'] = df_volume['Volume_Ratio'] > 10
            df_volume['Volume_Drought'] = df_volume['Volume_Ratio'] < 0.1
        
        # Extreme volume changes
        if 'Symbol' in df_volume.columns:
            df_volume['Volume_Change'] = df_volume.groupby('Symbol')['Volume'].pct_change()
        else:
            df_volume['Volume_Change'] = df_volume['Volume'].pct_change()
        df_volume['Volume_Extreme_Change'] = abs(df_volume['Volume_Change']) > 5  # 500% change
        
        # Z-score based volume outliers
        if 'Symbol' in df_volume.columns:
            df_volume['Volume_ZScore_Outlier'] = df_volume.groupby('Symbol')['Volume'].transform(
                lambda x: detect_outliers_zscore(np.log1p(x), threshold=3.0)
            )
        else:
            from scipy import stats
            z_scores = np.abs(stats.zscore(np.log1p(df_volume['Volume'])))
            df_volume['Volume_ZScore_Outlier'] = z_scores > 3.0
        
        # Dollar volume outliers (price * volume)
        if 'Dollar_Volume' in df_volume.columns:
            df_volume['Dollar_Volume_Outlier'] = df_volume.groupby('Symbol')['Dollar_Volume'].transform(
                lambda x: detect_outliers_zscore(np.log1p(x), threshold=3.0)
            )
        
        # Composite volume outlier flag
        volume_outlier_cols = [
            'Volume_Spike', 'Volume_Drought', 'Volume_Extreme_Change', 
            'Volume_ZScore_Outlier'
        ]
        if 'Dollar_Volume_Outlier' in df_volume.columns:
            volume_outlier_cols.append('Dollar_Volume_Outlier')
        
        df_volume['Volume_Outlier_Any'] = df_volume[volume_outlier_cols].any(axis=1)
        df_volume['Volume_Outlier_Count'] = df_volume[volume_outlier_cols].sum(axis=1)
        
        # Summary statistics
        volume_outliers = df_volume['Volume_Outlier_Any'].sum()
        volume_percentage = (volume_outliers / len(df_volume)) * 100
        
        print(f"📊 Volume Outliers Summary:")
        print(f"   Total volume outliers: {volume_outliers} ({volume_percentage:.2f}%)")
        print(f"   Volume spikes (>10x): {df_volume['Volume_Spike'].sum()}")
        print(f"   Volume droughts (<0.1x): {df_volume['Volume_Drought'].sum()}")
        print(f"   Extreme changes (>500%): {df_volume['Volume_Extreme_Change'].sum()}")
        
        return df_volume
    
    def detect_technical_outliers(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Detect outliers in technical indicators.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with technical outlier flags
        """
        print_section_header("Technical Indicator Outlier Detection")
        
        df_tech = df.copy().sort_values(['Symbol', 'Date'])
        
        # RSI extreme values
        if 'RSI' in df_tech.columns:
            df_tech['RSI_Extreme_Overbought'] = df_tech['RSI'] > 90
            df_tech['RSI_Extreme_Oversold'] = df_tech['RSI'] < 10
            df_tech['RSI_Extreme'] = df_tech['RSI_Extreme_Overbought'] | df_tech['RSI_Extreme_Oversold']
            
            print(f"   📈 RSI extremes: {df_tech['RSI_Extreme'].sum()} events")
        
        # Bollinger Band extremes
        if 'BB_Position' in df_tech.columns:
            df_tech['BB_Extreme_High'] = df_tech['BB_Position'] > 1.1  # Above upper band
            df_tech['BB_Extreme_Low'] = df_tech['BB_Position'] < -0.1  # Below lower band
            df_tech['BB_Extreme'] = df_tech['BB_Extreme_High'] | df_tech['BB_Extreme_Low']
            
            print(f"   📏 Bollinger extremes: {df_tech['BB_Extreme'].sum()} events")
        
        # Volatility outliers
        if 'Volatility_20' in df_tech.columns:
            # Market-wide volatility percentiles
            daily_market_vol = df_tech.groupby('Date')['Volatility_20'].median()
            vol_95th = daily_market_vol.quantile(0.95)
            vol_5th = daily_market_vol.quantile(0.05)
            
            df_tech['Market_Volatility'] = df_tech['Date'].map(daily_market_vol)
            df_tech['High_Volatility_Day'] = df_tech['Market_Volatility'] > vol_95th
            df_tech['Low_Volatility_Day'] = df_tech['Market_Volatility'] < vol_5th
            
            # Individual stock volatility outliers
            df_tech['Individual_Vol_Outlier'] = df_tech.groupby('Symbol')['Volatility_20'].transform(
                lambda x: detect_outliers_zscore(x, threshold=2.5)
            )
            
            print(f"   📊 High volatility days: {df_tech['High_Volatility_Day'].sum()}")
            print(f"   📉 Low volatility days: {df_tech['Low_Volatility_Day'].sum()}")
        
        # Momentum outliers
        if 'Momentum_20' in df_tech.columns:
            df_tech['Momentum_Extreme'] = df_tech.groupby('Symbol')['Momentum_20'].transform(
                lambda x: detect_outliers_zscore(x, threshold=2.5)
            )
            
            print(f"   🚀 Momentum extremes: {df_tech['Momentum_Extreme'].sum()} events")
        
        # ATR outliers (sudden volatility changes)
        if 'ATR' in df_tech.columns:
            df_tech['ATR_Change'] = df_tech.groupby('Symbol')['ATR'].pct_change()
            df_tech['ATR_Spike'] = abs(df_tech['ATR_Change']) > 2  # 200% change in ATR
            
            print(f"   📏 ATR spikes: {df_tech['ATR_Spike'].sum()} events")
        
        # Composite technical outlier flag
        tech_outlier_cols = [col for col in df_tech.columns if any(
            flag in col for flag in ['_Extreme', '_Spike', 'Vol_Outlier']
        )]
        
        if tech_outlier_cols:
            df_tech['Technical_Outlier_Any'] = df_tech[tech_outlier_cols].any(axis=1)
            df_tech['Technical_Outlier_Count'] = df_tech[tech_outlier_cols].sum(axis=1)
            
            tech_outliers = df_tech['Technical_Outlier_Any'].sum()
            tech_percentage = (tech_outliers / len(df_tech)) * 100
            
            print(f"📊 Technical Outliers Summary:")
            print(f"   Total technical outliers: {tech_outliers} ({tech_percentage:.2f}%)")
        
        return df_tech
    
    def detect_multivariate_outliers(self, df: pd.DataFrame, 
                                   features: List[str] = None) -> pd.DataFrame:
        """
        Detect multivariate outliers using multiple algorithms.
        
        Args:
            df: Input DataFrame
            features: Features to use for multivariate analysis
            
        Returns:
            DataFrame with multivariate outlier flags
        """
        print_section_header("Multivariate Outlier Detection")
        
        df_multi = df.copy()
        
        if features is None:
            # Select key features for multivariate analysis
            potential_features = [
                'Returns', 'Volume_Ratio', 'Price_Range_Pct', 'RSI', 'MACD',
                'BB_Position', 'Volatility_20', 'Momentum_20', 'Gap'
            ]
            features = [f for f in potential_features if f in df_multi.columns]
        
        if len(features) < 3:
            print(f"❌ Insufficient features for multivariate analysis: {features}")
            return df_multi
        
        print(f"📊 Using features: {features}")
        
        multivariate_results = []
        
        for symbol in df_multi['Symbol'].unique():
            symbol_data = df_multi[df_multi['Symbol'] == symbol][features].dropna()
            
            if len(symbol_data) < 50:  # Minimum data points
                continue
            
            # Standardize features
            scaler = StandardScaler()
            scaled_data = scaler.fit_transform(symbol_data)
            
            symbol_outliers = pd.DataFrame({
                'Symbol': symbol,
                'Index': symbol_data.index
            })
            
            # Method 1: Local Outlier Factor (LOF)
            try:
                lof = LocalOutlierFactor(n_neighbors=min(20, len(symbol_data)//3))
                lof_labels = lof.fit_predict(scaled_data)
                symbol_outliers['LOF_Outlier'] = lof_labels == -1
                symbol_outliers['LOF_Score'] = -lof.negative_outlier_factor_
            except Exception as e:
                print(f"   ⚠️  LOF failed for {symbol}: {e}")
                symbol_outliers['LOF_Outlier'] = False
                symbol_outliers['LOF_Score'] = 1.0
            
            # Method 2: Isolation Forest
            try:
                iso_forest = IsolationForest(
                    contamination=self.contamination,
                    random_state=42
                )
                iso_labels = iso_forest.fit_predict(scaled_data)
                symbol_outliers['IsoForest_Outlier'] = iso_labels == -1
                symbol_outliers['IsoForest_Score'] = iso_forest.score_samples(scaled_data)
            except Exception as e:
                print(f"   ⚠️  Isolation Forest failed for {symbol}: {e}")
                symbol_outliers['IsoForest_Outlier'] = False
                symbol_outliers['IsoForest_Score'] = 0.0
            
            # Method 3: DBSCAN clustering (outliers = noise points)
            try:
                dbscan = DBSCAN(eps=0.5, min_samples=min(5, len(symbol_data)//10))
                cluster_labels = dbscan.fit_predict(scaled_data)
                symbol_outliers['DBSCAN_Outlier'] = cluster_labels == -1
            except Exception as e:
                print(f"   ⚠️  DBSCAN failed for {symbol}: {e}")
                symbol_outliers['DBSCAN_Outlier'] = False
            
            # Method 4: Mahalanobis Distance
            try:
                # Calculate covariance matrix
                cov_matrix = np.cov(scaled_data.T)
                inv_cov_matrix = np.linalg.pinv(cov_matrix)
                
                # Calculate Mahalanobis distance for each point
                mean_vec = np.mean(scaled_data, axis=0)
                mahal_distances = []
                
                for row in scaled_data:
                    diff = row - mean_vec
                    mahal_dist = np.sqrt(diff.T @ inv_cov_matrix @ diff)
                    mahal_distances.append(mahal_dist)
                
                # Use chi-square critical value for outlier detection
                from scipy.stats import chi2
                critical_value = chi2.ppf(1 - self.contamination, df=len(features))
                threshold = np.sqrt(critical_value)
                
                symbol_outliers['Mahalanobis_Distance'] = mahal_distances
                symbol_outliers['Mahalanobis_Outlier'] = np.array(mahal_distances) > threshold
                
            except Exception as e:
                print(f"   ⚠️  Mahalanobis failed for {symbol}: {e}")
                symbol_outliers['Mahalanobis_Outlier'] = False
                symbol_outliers['Mahalanobis_Distance'] = 0.0
            
            multivariate_results.append(symbol_outliers)
        
        if multivariate_results:
            # Combine all results
            multi_df = pd.concat(multivariate_results, ignore_index=True)
            
            # Merge with main dataframe - keep the original index
            df_multi = df_multi.merge(
                multi_df, left_index=True, right_on='Index', how='left'
            )
            
            # Drop duplicate Symbol column if it exists
            if 'Symbol_y' in df_multi.columns:
                df_multi = df_multi.drop(columns=['Symbol_y'])
            if 'Symbol_x' in df_multi.columns:
                df_multi = df_multi.rename(columns={'Symbol_x': 'Symbol'})
            
            # Fill missing values
            outlier_cols = ['LOF_Outlier', 'IsoForest_Outlier', 'DBSCAN_Outlier', 'Mahalanobis_Outlier']
            for col in outlier_cols:
                if col in df_multi.columns:
                    df_multi[col] = df_multi[col].fillna(False)
            
            # Create consensus outlier flag
            df_multi['Multivariate_Outlier_Count'] = df_multi[outlier_cols].sum(axis=1)
            df_multi['Multivariate_Outlier_Consensus'] = df_multi['Multivariate_Outlier_Count'] >= 2
            df_multi['Multivariate_Outlier_Any'] = df_multi[outlier_cols].any(axis=1)
            
            # Summary statistics
            total_multivar = df_multi['Multivariate_Outlier_Any'].sum()
            consensus_multivar = df_multi['Multivariate_Outlier_Consensus'].sum()
            
            print(f"📊 Multivariate Outliers Summary:")
            print(f"   Any method: {total_multivar} ({total_multivar/len(df_multi)*100:.2f}%)")
            print(f"   Consensus (2+ methods): {consensus_multivar} ({consensus_multivar/len(df_multi)*100:.2f}%)")
            
            # Method breakdown
            for method in outlier_cols:
                if method in df_multi.columns:
                    method_count = df_multi[method].sum()
                    print(f"   {method}: {method_count}")
        
        return df_multi
    
    def detect_temporal_outliers(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Detect temporal patterns and anomalies.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with temporal outlier flags
        """
        print_section_header("Temporal Outlier Detection")
        
        df_temporal = df.copy()
        
        # Ensure Symbol and Date columns exist
        if 'Symbol' not in df_temporal.columns:
            print("⚠️  Warning: 'Symbol' column not found, skipping temporal outlier detection")
            return df_temporal
        
        if 'Date' not in df_temporal.columns:
            print("⚠️  Warning: 'Date' column not found, skipping temporal outlier detection")
            return df_temporal
        
        # Sort by Symbol and Date
        df_temporal = df_temporal.sort_values(['Symbol', 'Date'])
        
        # Ensure Date column is datetime type
        if not pd.api.types.is_datetime64_any_dtype(df_temporal['Date']):
            try:
                df_temporal['Date'] = pd.to_datetime(df_temporal['Date'])
                print("✅ Converted Date column to datetime")
            except Exception as e:
                print(f"⚠️  Warning: Could not convert Date to datetime: {e}")
                return df_temporal
        
        # Add time-based features
        df_temporal['DayOfWeek'] = df_temporal['Date'].dt.dayofweek
        df_temporal['Month'] = df_temporal['Date'].dt.month
        df_temporal['Quarter'] = df_temporal['Date'].dt.quarter
        
        # Monday effect (unusual Monday returns)
        monday_returns = df_temporal[df_temporal['DayOfWeek'] == 0]['Returns']
        other_returns = df_temporal[df_temporal['DayOfWeek'] != 0]['Returns']
        
        if len(monday_returns) > 10 and len(other_returns) > 10:
            # Statistical test for Monday effect
            from scipy.stats import ttest_ind
            monday_stat, monday_pvalue = ttest_ind(monday_returns.dropna(), other_returns.dropna())
            
            print(f"📅 Monday Effect Analysis:")
            print(f"   Monday avg return: {monday_returns.mean():.4f}")
            print(f"   Other days avg return: {other_returns.mean():.4f}")
            print(f"   P-value: {monday_pvalue:.4f}")
            
            # Flag extreme Monday returns
            df_temporal['Monday_Extreme'] = (
                (df_temporal['DayOfWeek'] == 0) & 
                (abs(df_temporal['Returns']) > monday_returns.std() * 3)
            )
        
        # End of quarter/month effects
        df_temporal['EndOfMonth'] = df_temporal['Date'].dt.is_month_end
        df_temporal['EndOfQuarter'] = df_temporal['Date'].dt.is_quarter_end
        
        # Window dressing detection (unusual volume at month-end)
        if 'Volume_Ratio' in df_temporal.columns:
            month_end_data = df_temporal[df_temporal['EndOfMonth']]
            df_temporal['Month_End_Volume_Spike'] = (
                df_temporal['EndOfMonth'] & (df_temporal['Volume_Ratio'] > 3)
            )
            
            print(f"📊 Month-end volume spikes: {df_temporal['Month_End_Volume_Spike'].sum()}")
        
        # Consecutive extreme days
        df_temporal['Extreme_Return'] = abs(df_temporal['Returns']) > 0.05  # 5% threshold
        df_temporal['Consecutive_Extreme'] = df_temporal.groupby('Symbol')['Extreme_Return'].transform(
            lambda x: (x & x.shift(1)) | (x & x.shift(-1))
        )
        
        # Gap frequency analysis
        if 'Gap' in df_temporal.columns:
            df_temporal['Significant_Gap'] = abs(df_temporal['Gap']) > 0.03  # 3% gap
            
            # Identify periods with unusual gap frequency
            gap_counts = df_temporal.groupby([
                df_temporal['Date'].dt.to_period('M'), 'Symbol'
            ])['Significant_Gap'].sum().reset_index()
            gap_counts.columns = ['Month', 'Symbol', 'Gap_Count']
            
            # Flag months with excessive gaps (> 5 gaps per month)
            excessive_gaps = gap_counts[gap_counts['Gap_Count'] > 5]
            
            print(f"📊 Months with excessive gaps (>5): {len(excessive_gaps)}")
        
        # Volatility clustering detection
        if 'Volatility_20' in df_temporal.columns:
            # ARCH effect test (simplified)
            df_temporal['High_Vol_Period'] = df_temporal.groupby('Symbol')['Volatility_20'].transform(
                lambda x: x > x.quantile(0.9)
            )
            
            # Detect volatility clusters
            df_temporal['Vol_Cluster'] = df_temporal.groupby('Symbol')['High_Vol_Period'].transform(
                lambda x: x & (x.shift(1) | x.shift(-1))
            )
            
            vol_clusters = df_temporal['Vol_Cluster'].sum()
            print(f"📈 Volatility cluster days: {vol_clusters}")
        
        # Earnings season effects (quarterly patterns)
        quarterly_stats = df_temporal.groupby(['Symbol', 'Quarter']).agg({
            'Returns': ['mean', 'std'],
            'Volume_Ratio': 'mean' if 'Volume_Ratio' in df_temporal.columns else lambda x: 0
        }).round(4)
        
        # Create composite temporal outlier flag
        temporal_cols = [col for col in df_temporal.columns if any(
            flag in col for flag in ['Monday_', 'Month_End_', 'Consecutive_', 'Vol_Cluster']
        )]
        
        if temporal_cols:
            df_temporal['Temporal_Outlier_Any'] = df_temporal[temporal_cols].any(axis=1)
            df_temporal['Temporal_Outlier_Count'] = df_temporal[temporal_cols].sum(axis=1)
            
            temporal_outliers = df_temporal['Temporal_Outlier_Any'].sum()
            temporal_percentage = (temporal_outliers / len(df_temporal)) * 100
            
            print(f"📊 Temporal Outliers Summary:")
            print(f"   Total temporal outliers: {temporal_outliers} ({temporal_percentage:.2f}%)")
        
        return df_temporal
    
    def create_master_outlier_summary(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create comprehensive outlier summary combining all detection methods.
        
        Args:
            df: DataFrame with all outlier flags
            
        Returns:
            DataFrame with master outlier summary
        """
        print_section_header("Creating Master Outlier Summary")
        
        df_summary = df.copy()
        
        # Collect all outlier flags
        all_outlier_cols = [col for col in df_summary.columns if 
                           ('Outlier' in col and not col.endswith('_Count')) or
                           col.endswith('_Extreme') or col.endswith('_Spike')]
        
        if not all_outlier_cols:
            print("❌ No outlier columns found")
            return df_summary
        
        # Create category-based outlier flags
        price_outlier_cols = [col for col in all_outlier_cols if any(
            term in col for term in ['Price_', 'Returns_', 'Gap_', 'Range_']
        )]
        
        volume_outlier_cols = [col for col in all_outlier_cols if any(
            term in col for term in ['Volume_', 'Dollar_Volume']
        )]
        
        technical_outlier_cols = [col for col in all_outlier_cols if any(
            term in col for term in ['RSI_', 'BB_', 'MACD_', 'ATR_', 'Momentum_', 'Technical_']
        )]
        
        multivar_outlier_cols = [col for col in all_outlier_cols if any(
            term in col for term in ['LOF_', 'IsoForest_', 'DBSCAN_', 'Mahalanobis_', 'Multivariate_']
        )]
        
        temporal_outlier_cols = [col for col in all_outlier_cols if any(
            term in col for term in ['Monday_', 'Month_End_', 'Consecutive_', 'Vol_Cluster', 'Temporal_']
        )]
        
        # Create category summaries
        if price_outlier_cols:
            df_summary['Price_Outlier_Master'] = df_summary[price_outlier_cols].any(axis=1)
        
        if volume_outlier_cols:
            df_summary['Volume_Outlier_Master'] = df_summary[volume_outlier_cols].any(axis=1)
        
        if technical_outlier_cols:
            df_summary['Technical_Outlier_Master'] = df_summary[technical_outlier_cols].any(axis=1)
        
        if multivar_outlier_cols:
            df_summary['Multivariate_Outlier_Master'] = df_summary[multivar_outlier_cols].any(axis=1)
        
        if temporal_outlier_cols:
            df_summary['Temporal_Outlier_Master'] = df_summary[temporal_outlier_cols].any(axis=1)
        
        # Create master outlier flags
        master_cols = [col for col in df_summary.columns if col.endswith('_Outlier_Master')]
        
        if master_cols:
            df_summary['Master_Outlier_Any'] = df_summary[master_cols].any(axis=1)
            df_summary['Master_Outlier_Count'] = df_summary[master_cols].sum(axis=1)
            df_summary['Master_Outlier_Categories'] = df_summary[master_cols].sum(axis=1)
            
            # Outlier severity score (0-1)
            df_summary['Outlier_Severity'] = df_summary['Master_Outlier_Count'] / len(master_cols)
        
        # Create outlier event summary
        outlier_events = []
        
        # Check if required columns exist
        required_cols = ['Date', 'Symbol', 'Master_Outlier_Any']
        if not all(col in df_summary.columns for col in required_cols):
            print("⚠️  Warning: Missing required columns for outlier event summary")
            df_summary['Master_Outlier_Any'] = False
        
        for _, row in df_summary[df_summary.get('Master_Outlier_Any', False) == True].iterrows():
            event = {
                'Date': row['Date'],
                'Symbol': row['Symbol'],
                'Sector': row.get('Sector', 'Unknown'),
                'Returns': row.get('Returns', np.nan),
                'Volume_Ratio': row.get('Volume_Ratio', np.nan),
                'Price_Range_Pct': row.get('Price_Range_Pct', np.nan),
                'Outlier_Categories': row.get('Master_Outlier_Categories', 0),
                'Outlier_Severity': row.get('Outlier_Severity', 0),
                'Price_Outlier': row.get('Price_Outlier_Master', False),
                'Volume_Outlier': row.get('Volume_Outlier_Master', False),
                'Technical_Outlier': row.get('Technical_Outlier_Master', False),
                'Multivariate_Outlier': row.get('Multivariate_Outlier_Master', False),
                'Temporal_Outlier': row.get('Temporal_Outlier_Master', False)
            }
            outlier_events.append(event)
        
        outlier_events_df = pd.DataFrame(outlier_events)
        
        # Summary statistics
        total_outliers = df_summary.get('Master_Outlier_Any', pd.Series([])).sum()
        total_percentage = (total_outliers / len(df_summary)) * 100 if len(df_summary) > 0 else 0
        
        print(f"📊 Master Outlier Summary:")
        print(f"   Total outlier events: {total_outliers} ({total_percentage:.2f}%)")
        
        if master_cols:
            for col in master_cols:
                category_count = df_summary[col].sum()
                category_pct = (category_count / len(df_summary)) * 100
                category_name = col.replace('_Outlier_Master', '')
                print(f"   {category_name}: {category_count} ({category_pct:.2f}%)")
        
        # Save outlier events summary
        self.detected_outliers = {
            'outlier_events': outlier_events_df,
            'summary_stats': {
                'total_outliers': int(total_outliers),
                'total_percentage': float(total_percentage),
                'category_breakdown': {
                    col.replace('_Outlier_Master', ''): int(df_summary[col].sum())
                    for col in master_cols
                } if master_cols else {}
            }
        }
        
        return df_summary

def run_outlier_detection_pipeline(input_filepath: str, output_dir: str = None):
    """
    Run the complete outlier detection pipeline.
    
    Args:
        input_filepath: Path to processed features CSV
        output_dir: Directory to save results
    """
    print("🔍 STARTING OUTLIER DETECTION PIPELINE")
    print("=" * 80)
    
    with Timer("Complete Outlier Detection Pipeline"):
        # Initialize detector
        detector = OutlierDetector()
        
        # Load data
        print("📂 Loading feature data...")
        df = pd.read_csv(input_filepath, parse_dates=['Date'])
        print(f"✅ Loaded data: {df.shape}")
        
        # Set up output directory
        if output_dir is None:
            output_dir = Path(input_filepath).parent.parent / "results" / "outliers"
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Step 1: Price outlier detection
        with Timer("Price Outlier Detection"):
            df = detector.detect_price_outliers(df, method='multiple')
        
        # Step 2: Volume outlier detection
        with Timer("Volume Outlier Detection"):
            df = detector.detect_volume_outliers(df)
        
        # Step 3: Technical indicator outliers
        with Timer("Technical Outlier Detection"):
            df = detector.detect_technical_outliers(df)
        
        # Step 4: Multivariate outlier detection
        with Timer("Multivariate Outlier Detection"):
            df = detector.detect_multivariate_outliers(df)
        
        # Step 5: Temporal outlier detection
        with Timer("Temporal Outlier Detection"):
            df = detector.detect_temporal_outliers(df)
        
        # Step 6: Create master summary
        with Timer("Creating Master Outlier Summary"):
            df = detector.create_master_outlier_summary(df)
        
        # Step 7: Save results
        with Timer("Saving Results"):
            # Save main dataset with outlier flags
            df.to_csv(output_path / "data_with_outliers.csv", index=False, float_format='%.6f')
            
            # Save outlier events summary
            if detector.detected_outliers and 'outlier_events' in detector.detected_outliers:
                events_df = detector.detected_outliers['outlier_events']
                if not events_df.empty:
                    # Sort by severity and date
                    events_df = events_df.sort_values(['Outlier_Severity', 'Date'], ascending=[False, False])
                    events_df.to_csv(output_path / "detected_outliers.csv", index=False)
            
            # Save summary statistics
            if detector.detected_outliers and 'summary_stats' in detector.detected_outliers:
                import json
                with open(output_path / "outlier_summary.json", 'w') as f:
                    json.dump(detector.detected_outliers['summary_stats'], f, indent=2)
            
            # Save outlier flags summary
            outlier_cols = [col for col in df.columns if 'Outlier' in col]
            outlier_summary = df[['Date', 'Symbol', 'Sector'] + outlier_cols]
            outlier_summary.to_csv(output_path / "outlier_flags_summary.csv", index=False)
            
            print(f"💾 All results saved to: {output_path}")
        
        # Final summary
        print("\n" + "=" * 80)
        print("🔍 OUTLIER DETECTION PIPELINE COMPLETED!")
        print("=" * 80)
        
        if detector.detected_outliers and 'summary_stats' in detector.detected_outliers:
            stats = detector.detected_outliers['summary_stats']
            print(f"📊 Total outliers detected: {stats['total_outliers']} ({stats['total_percentage']:.2f}%)")
            print(f"💾 Results saved to: {output_path}")
        
        return df, detector.detected_outliers

if __name__ == "__main__":
    # Example usage
    input_file = "/home/claude/data/processed/raw_stock_data_features.csv"
    
    try:
        df_with_outliers, outlier_results = run_outlier_detection_pipeline(input_file)
        print("\n🎉 Outlier detection completed successfully!")
    except FileNotFoundError:
        print(f"❌ Input file not found: {input_file}")
        print("🔧 Please run the feature engineering pipeline first!")