"""
Data Cleaning and Validation Module
Team: Puru Saluja, Vasu Singh

Handles data quality checks, cleaning, and validation.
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
from utils.helpers import Timer, print_section_header, detect_outliers_zscore

warnings.filterwarnings('ignore')

class DataCleaner:
    """Handles data cleaning and validation for stock market data."""
    
    def __init__(self, config=None):
        """
        Initialize data cleaner.
        
        Args:
            config: Configuration object
        """
        self.config = config or get_config()
        self.quality_threshold = self.config.get('data.min_quality_score', 70)
        
    def validate_data_quality(self, df: pd.DataFrame) -> Dict[str, any]:
        """
        Comprehensive data quality assessment.
        
        Args:
            df: DataFrame to validate
            
        Returns:
            Dictionary with quality metrics
        """
        print_section_header("Data Quality Assessment")
        
        quality_report = {
            'total_records': len(df),
            'symbols': df['Symbol'].nunique(),
            'date_range': (df['Date'].min(), df['Date'].max()),
            'missing_data': {},
            'outliers': {},
            'data_types': {},
            'quality_score': 0
        }
        
        # Check missing data
        missing_counts = df.isnull().sum()
        missing_percentages = (missing_counts / len(df)) * 100
        
        print("📊 Missing Data Analysis:")
        for col, pct in missing_percentages.items():
            if pct > 0:
                print(f"   {col}: {missing_counts[col]} ({pct:.2f}%)")
                quality_report['missing_data'][col] = {
                    'count': int(missing_counts[col]),
                    'percentage': float(pct)
                }
        
        if missing_percentages.sum() == 0:
            print("   ✅ No missing data detected")
        
        # Check data types
        print("\n📋 Data Types:")
        for col, dtype in df.dtypes.items():
            print(f"   {col}: {dtype}")
            quality_report['data_types'][col] = str(dtype)
        
        # Check for duplicates
        duplicates = df.duplicated(subset=['Date', 'Symbol']).sum()
        print(f"\n🔍 Duplicate records: {duplicates}")
        
        # Check OHLCV data integrity
        ohlc_issues = self._check_ohlcv_integrity(df)
        quality_report['ohlcv_issues'] = ohlc_issues
        
        # Check for outliers
        outlier_analysis = self._analyze_outliers(df)
        quality_report['outliers'] = outlier_analysis
        
        # Calculate overall quality score
        quality_score = self._calculate_quality_score(df, quality_report)
        quality_report['quality_score'] = quality_score
        
        print(f"\n🎯 Overall Quality Score: {quality_score:.1f}/100")
        
        if quality_score >= self.quality_threshold:
            print("✅ Data quality meets requirements")
        else:
            print(f"⚠️  Data quality below threshold ({self.quality_threshold})")
        
        return quality_report
    
    def _check_ohlcv_integrity(self, df: pd.DataFrame) -> Dict[str, int]:
        """Check OHLCV data relationships."""
        print("\n🔍 OHLCV Integrity Check:")
        
        issues = {
            'high_low_violations': 0,
            'negative_prices': 0,
            'zero_volume_days': 0,
            'extreme_price_changes': 0
        }
        
        # Check High >= Low
        high_low_violations = (df['High'] < df['Low']).sum()
        issues['high_low_violations'] = high_low_violations
        if high_low_violations > 0:
            print(f"   ❌ High < Low violations: {high_low_violations}")
        
        # Check for negative prices
        negative_prices = (df[['Open', 'High', 'Low', 'Close']] <= 0).any(axis=1).sum()
        issues['negative_prices'] = negative_prices
        if negative_prices > 0:
            print(f"   ❌ Negative/zero prices: {negative_prices}")
        
        # Check for zero volume
        zero_volume = (df['Volume'] == 0).sum()
        issues['zero_volume_days'] = zero_volume
        if zero_volume > 0:
            print(f"   ⚠️  Zero volume days: {zero_volume}")
        
        # Check for extreme price changes (>50% in one day)
        df_sorted = df.sort_values(['Symbol', 'Date'])
        price_changes = df_sorted.groupby('Symbol')['Close'].pct_change()
        extreme_changes = (abs(price_changes) > 0.5).sum()
        issues['extreme_price_changes'] = extreme_changes
        if extreme_changes > 0:
            print(f"   ⚠️  Extreme price changes (>50%): {extreme_changes}")
        
        if sum(issues.values()) == 0:
            print("   ✅ All OHLCV integrity checks passed")
        
        return issues
    
    def _analyze_outliers(self, df: pd.DataFrame) -> Dict[str, any]:
        """Analyze outliers in key columns."""
        print("\n🔍 Outlier Analysis:")
        
        outlier_summary = {}
        numeric_cols = ['Open', 'High', 'Low', 'Close', 'Volume', 'Returns']
        
        for col in numeric_cols:
            if col in df.columns and df[col].notna().sum() > 0:
                # Use z-score method
                outliers = detect_outliers_zscore(df[col].dropna(), threshold=3.0)
                outlier_count = outliers.sum()
                outlier_pct = (outlier_count / len(df[col].dropna())) * 100
                
                outlier_summary[col] = {
                    'count': int(outlier_count),
                    'percentage': float(outlier_pct)
                }
                
                if outlier_pct > 1:  # More than 1% outliers
                    print(f"   ⚠️  {col}: {outlier_count} outliers ({outlier_pct:.2f}%)")
                else:
                    print(f"   ✅ {col}: {outlier_count} outliers ({outlier_pct:.2f}%)")
        
        return outlier_summary
    
    def _calculate_quality_score(self, df: pd.DataFrame, quality_report: Dict) -> float:
        """Calculate overall data quality score (0-100)."""
        score = 100.0
        
        # Deduct for missing data
        total_missing_pct = sum([info['percentage'] for info in quality_report['missing_data'].values()])
        score -= min(total_missing_pct * 2, 30)  # Max 30 point deduction
        
        # Deduct for OHLCV integrity issues
        total_issues = sum(quality_report['ohlcv_issues'].values())
        issue_pct = (total_issues / len(df)) * 100
        score -= min(issue_pct * 5, 25)  # Max 25 point deduction
        
        # Deduct for excessive outliers
        total_outlier_pct = sum([info['percentage'] for info in quality_report['outliers'].values()])
        avg_outlier_pct = total_outlier_pct / len(quality_report['outliers'])
        if avg_outlier_pct > 2:  # More than 2% outliers on average
            score -= min((avg_outlier_pct - 2) * 3, 20)  # Max 20 point deduction
        
        return max(score, 0)
    
    def clean_missing_data(self, df: pd.DataFrame, method: str = 'smart') -> pd.DataFrame:
        """
        Clean missing data using various methods.
        
        Args:
            df: DataFrame to clean
            method: Cleaning method ('drop', 'forward_fill', 'interpolate', 'smart')
            
        Returns:
            Cleaned DataFrame
        """
        print_section_header(f"Cleaning Missing Data - Method: {method}")
        
        df_clean = df.copy()
        initial_count = len(df_clean)
        
        if method == 'drop':
            df_clean = df_clean.dropna()
            print(f"📉 Dropped {initial_count - len(df_clean)} rows with missing data")
            
        elif method == 'forward_fill':
            df_clean = df_clean.sort_values(['Symbol', 'Date'])
            df_clean = df_clean.groupby('Symbol').fillna(method='ffill')
            print(f"🔄 Applied forward fill within each symbol")
            
        elif method == 'interpolate':
            df_clean = df_clean.sort_values(['Symbol', 'Date'])
            numeric_cols = df_clean.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                df_clean[col] = df_clean.groupby('Symbol')[col].transform(
                    lambda x: x.interpolate(method='linear')
                )
            print(f"📈 Applied linear interpolation to {len(numeric_cols)} numeric columns")
            
        elif method == 'smart':
            df_clean = self._smart_missing_data_handling(df_clean)
            
        remaining_missing = df_clean.isnull().sum().sum()
        print(f"📊 Remaining missing values: {remaining_missing}")
        
        return df_clean
    
    def _smart_missing_data_handling(self, df: pd.DataFrame) -> pd.DataFrame:
        """Smart missing data handling with different strategies per column type."""
        print("🧠 Applying smart missing data strategies:")
        
        df_clean = df.copy().sort_values(['Symbol', 'Date'])
        
        # For price data (OHLC): Use forward fill first, then interpolation
        price_cols = ['Open', 'High', 'Low', 'Close']
        for col in price_cols:
            if col in df_clean.columns:
                # Forward fill within each symbol
                df_clean[col] = df_clean.groupby('Symbol')[col].fillna(method='ffill')
                # Interpolate remaining
                df_clean[col] = df_clean.groupby('Symbol')[col].transform(
                    lambda x: x.interpolate(method='linear')
                )
        print(f"   ✅ Price columns: forward fill + interpolation")
        
        # For volume: Use rolling median
        if 'Volume' in df_clean.columns:
            df_clean['Volume'] = df_clean.groupby('Symbol')['Volume'].transform(
                lambda x: x.fillna(x.rolling(10, min_periods=1).median())
            )
        print(f"   ✅ Volume: rolling median fill")
        
        # For derived features: Recalculate from clean base data
        if 'Returns' in df_clean.columns:
            df_clean['Returns'] = df_clean.groupby('Symbol')['Close'].pct_change()
        
        if 'Log_Returns' in df_clean.columns:
            df_clean['Log_Returns'] = df_clean.groupby('Symbol')['Close'].transform(
                lambda x: np.log(x / x.shift(1))
            )
        print(f"   ✅ Derived features: recalculated")
        
        # For sentiment features: Use forward fill
        sentiment_cols = [col for col in df_clean.columns if 'sentiment' in col.lower()]
        for col in sentiment_cols:
            df_clean[col] = df_clean[col].fillna(method='ffill')
        
        return df_clean
    
    def handle_outliers(self, df: pd.DataFrame, method: str = 'winsorize',
                       columns: List[str] = None) -> pd.DataFrame:
        """
        Handle outliers in specified columns.
        
        Args:
            df: DataFrame to process
            method: Method to handle outliers ('winsorize', 'clip', 'remove')
            columns: Columns to process (default: numeric columns)
            
        Returns:
            DataFrame with outliers handled
        """
        print_section_header(f"Handling Outliers - Method: {method}")
        
        df_clean = df.copy()
        
        if columns is None:
            columns = ['Returns', 'Volume', 'Price_Range_Pct', 'Volume_Ratio']
            columns = [col for col in columns if col in df_clean.columns]
        
        for col in columns:
            initial_outliers = detect_outliers_zscore(df_clean[col].dropna()).sum()
            
            if method == 'winsorize':
                # Winsorize to 1st and 99th percentiles
                q01 = df_clean[col].quantile(0.01)
                q99 = df_clean[col].quantile(0.99)
                df_clean[col] = df_clean[col].clip(lower=q01, upper=q99)
                
            elif method == 'clip':
                # Clip to 3 standard deviations
                mean_val = df_clean[col].mean()
                std_val = df_clean[col].std()
                lower_bound = mean_val - 3 * std_val
                upper_bound = mean_val + 3 * std_val
                df_clean[col] = df_clean[col].clip(lower=lower_bound, upper=upper_bound)
                
            elif method == 'remove':
                # Remove outlier rows
                outlier_mask = detect_outliers_zscore(df_clean[col], threshold=3.0)
                df_clean = df_clean[~outlier_mask]
            
            final_outliers = detect_outliers_zscore(df_clean[col].dropna()).sum()
            print(f"   {col}: {initial_outliers} → {final_outliers} outliers")
        
        return df_clean
    
    def add_data_quality_flags(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add data quality flags to identify potential issues.
        
        Args:
            df: DataFrame to add flags to
            
        Returns:
            DataFrame with quality flags
        """
        print_section_header("Adding Data Quality Flags")
        
        df_flagged = df.copy().sort_values(['Symbol', 'Date'])
        
        # Flag 1: Suspicious price movements (>30% in one day)
        if 'Returns' in df_flagged.columns:
            df_flagged['Flag_Large_Price_Move'] = abs(df_flagged['Returns']) > 0.3
            large_moves = df_flagged['Flag_Large_Price_Move'].sum()
            print(f"   🚩 Large price movements (>30%): {large_moves}")
        
        # Flag 2: Unusual volume (>10x normal)
        if 'Volume_Ratio' in df_flagged.columns:
            df_flagged['Flag_High_Volume'] = df_flagged['Volume_Ratio'] > 10
            high_vol = df_flagged['Flag_High_Volume'].sum()
            print(f"   🚩 High volume days (>10x normal): {high_vol}")
        
        # Flag 3: Price gaps (>10% gap between close and next open)
        if 'Gap' in df_flagged.columns:
            df_flagged['Flag_Price_Gap'] = abs(df_flagged['Gap']) > 0.1
            gaps = df_flagged['Flag_Price_Gap'].sum()
            print(f"   🚩 Price gaps (>10%): {gaps}")
        
        # Flag 4: Data freshness (older than expected)
        max_date = df_flagged['Date'].max()
        # Handle timezone awareness
        if pd.notna(max_date) and hasattr(max_date, 'tzinfo') and max_date.tzinfo is not None:
            max_date = max_date.tz_localize(None)
        days_old = (pd.Timestamp.now() - max_date).days
        if days_old > 7:
            print(f"   ⚠️  Data is {days_old} days old")
            df_flagged['Flag_Stale_Data'] = True
        else:
            df_flagged['Flag_Stale_Data'] = False
        
        # Summary flag: Any quality issues
        flag_cols = [col for col in df_flagged.columns if col.startswith('Flag_')]
        if len(flag_cols) > 1:  # More than just stale data flag
            df_flagged['Flag_Any_Quality_Issue'] = df_flagged[flag_cols[:-1]].any(axis=1)
            total_flagged = df_flagged['Flag_Any_Quality_Issue'].sum()
            print(f"   📊 Total records with quality flags: {total_flagged} ({total_flagged/len(df_flagged)*100:.1f}%)")
        
        return df_flagged
    
    def generate_cleaning_report(self, original_df: pd.DataFrame, 
                               cleaned_df: pd.DataFrame) -> Dict[str, any]:
        """
        Generate a comprehensive cleaning report.
        
        Args:
            original_df: Original DataFrame before cleaning
            cleaned_df: DataFrame after cleaning
            
        Returns:
            Cleaning report dictionary
        """
        report = {
            'original_shape': original_df.shape,
            'cleaned_shape': cleaned_df.shape,
            'records_removed': len(original_df) - len(cleaned_df),
            'removal_percentage': ((len(original_df) - len(cleaned_df)) / len(original_df)) * 100,
            'original_missing': original_df.isnull().sum().sum(),
            'cleaned_missing': cleaned_df.isnull().sum().sum(),
            'missing_reduction': original_df.isnull().sum().sum() - cleaned_df.isnull().sum().sum()
        }
        
        print_section_header("Data Cleaning Summary Report")
        print(f"📊 Original shape: {report['original_shape']}")
        print(f"📊 Cleaned shape: {report['cleaned_shape']}")
        print(f"📉 Records removed: {report['records_removed']} ({report['removal_percentage']:.1f}%)")
        print(f"🔧 Missing values: {report['original_missing']} → {report['cleaned_missing']}")
        print(f"✅ Missing values reduced by: {report['missing_reduction']}")
        
        return report

def run_data_cleaning_pipeline(input_filepath: str, output_filepath: str = None):
    """
    Run the complete data cleaning pipeline.
    
    Args:
        input_filepath: Path to input CSV file
        output_filepath: Path to save cleaned data
    """
    print("🧹 STARTING DATA CLEANING PIPELINE")
    print("=" * 80)
    
    with Timer("Complete Data Cleaning Pipeline"):
        # Initialize cleaner
        cleaner = DataCleaner()
        
        # Load data
        print("📂 Loading data...")
        df = pd.read_csv(input_filepath, parse_dates=['Date'])
        print(f"✅ Loaded data: {df.shape}")
        
        # Step 1: Validate data quality
        with Timer("Data Quality Assessment"):
            quality_report = cleaner.validate_data_quality(df)
        
        # Step 2: Clean missing data
        with Timer("Cleaning Missing Data"):
            df_clean = cleaner.clean_missing_data(df, method='smart')
        
        # Step 3: Handle outliers
        with Timer("Handling Outliers"):
            df_clean = cleaner.handle_outliers(df_clean, method='winsorize')
        
        # Step 4: Add quality flags
        with Timer("Adding Quality Flags"):
            df_clean = cleaner.add_data_quality_flags(df_clean)
        
        # Step 5: Generate cleaning report
        with Timer("Generating Report"):
            cleaning_report = cleaner.generate_cleaning_report(df, df_clean)
        
        # Step 6: Save cleaned data
        if output_filepath is None:
            output_filepath = input_filepath.replace('.csv', '_cleaned.csv')
        
        df_clean.to_csv(output_filepath, index=False, float_format='%.6f')
        print(f"💾 Saved cleaned data: {output_filepath}")
        
        # Final summary
        print("\n" + "=" * 80)
        print("🧹 DATA CLEANING PIPELINE COMPLETED!")
        print("=" * 80)
        print(f"✅ Quality score: {quality_report['quality_score']:.1f}/100")
        print(f"💾 Cleaned data saved to: {output_filepath}")
        
        return df_clean, quality_report, cleaning_report

if __name__ == "__main__":
    # Example usage
    input_file = "/home/claude/data/raw/raw_stock_data.csv"
    
    try:
        cleaned_df, quality_report, cleaning_report = run_data_cleaning_pipeline(input_file)
        print("\n🎉 Data cleaning completed successfully!")
    except FileNotFoundError:
        print(f"❌ Input file not found: {input_file}")
        print("🔧 Please run the data collection pipeline first!")