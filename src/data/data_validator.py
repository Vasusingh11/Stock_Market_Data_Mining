"""
Data Validation Module for Stock Market Analytics
Team: Puru Saluja, Vasu Singh

Validates data quality, integrity, and consistency across the pipeline.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import warnings

warnings.filterwarnings('ignore')


class StockDataValidator:
    """Comprehensive data validation for stock market data."""
    
    def __init__(self, config=None):
        """
        Initialize data validator.
        
        Args:
            config: Configuration object
        """
        self.config = config
        self.validation_results = {}
        
    def validate_ohlcv_integrity(self, df: pd.DataFrame) -> Dict:
        """
        Validate OHLCV data integrity and relationships.
        
        Args:
            df: DataFrame with OHLCV data
            
        Returns:
            Dictionary with validation results
        """
        results = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'corrections_made': 0
        }
        
        required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
        
        # Check required columns exist
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            results['valid'] = False
            results['errors'].append(f"Missing required columns: {missing_cols}")
            return results
        
        # Check for negative or zero prices
        price_cols = ['Open', 'High', 'Low', 'Close']
        for col in price_cols:
            negative_count = (df[col] <= 0).sum()
            if negative_count > 0:
                results['errors'].append(f"{col}: {negative_count} negative/zero values")
                results['valid'] = False
        
        # Check OHLC relationships
        # High should be the maximum, Low should be the minimum
        violations = []
        
        # High >= all other prices
        high_violations = (
            (df['High'] < df['Open']) |
            (df['High'] < df['Low']) |
            (df['High'] < df['Close'])
        ).sum()
        
        if high_violations > 0:
            violation_pct = (high_violations / len(df)) * 100
            violations.append(f"High not maximum: {high_violations} rows ({violation_pct:.2f}%)")
        
        # Low <= all other prices
        low_violations = (
            (df['Low'] > df['Open']) |
            (df['Low'] > df['High']) |
            (df['Low'] > df['Close'])
        ).sum()
        
        if low_violations > 0:
            violation_pct = (low_violations / len(df)) * 100
            violations.append(f"Low not minimum: {low_violations} rows ({violation_pct:.2f}%)")
        
        if violations:
            if (high_violations + low_violations) / len(df) > 0.01:  # More than 1%
                results['valid'] = False
                results['errors'].extend(violations)
            else:
                results['warnings'].extend(violations)
        
        # Check for missing values
        missing_data = df[required_cols].isnull().sum()
        if missing_data.sum() > 0:
            for col, missing in missing_data.items():
                if missing > 0:
                    missing_pct = (missing / len(df)) * 100
                    if missing_pct > 5.0:  # More than 5% missing
                        results['valid'] = False
                        results['errors'].append(f"{col}: {missing} missing values ({missing_pct:.2f}%)")
                    else:
                        results['warnings'].append(f"{col}: {missing} missing values ({missing_pct:.2f}%)")
        
        # Check for duplicate timestamps (if Date column exists)
        if 'Date' in df.columns and 'Symbol' in df.columns:
            duplicates = df.duplicated(subset=['Date', 'Symbol']).sum()
            if duplicates > 0:
                results['warnings'].append(f"Found {duplicates} duplicate Date-Symbol pairs")
        
        return results
    
    def auto_correct_ohlc_violations(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, int]:
        """
        Automatically correct OHLC relationship violations.
        
        Args:
            df: DataFrame with OHLCV data
            
        Returns:
            Tuple of (corrected_df, num_corrections)
        """
        df = df.copy()
        corrections = 0
        
        price_cols = ['Open', 'High', 'Low', 'Close']
        
        for idx in df.index:
            if all(col in df.columns for col in price_cols):
                prices = [df.at[idx, col] for col in price_cols]
                
                # Ensure High is the maximum
                max_price = max(prices)
                if df.at[idx, 'High'] < max_price:
                    df.at[idx, 'High'] = max_price
                    corrections += 1
                
                # Ensure Low is the minimum
                min_price = min(prices)
                if df.at[idx, 'Low'] > min_price:
                    df.at[idx, 'Low'] = min_price
                    corrections += 1
        
        return df, corrections
    
    def validate_date_continuity(self, df: pd.DataFrame, symbol_col: str = 'Symbol') -> Dict:
        """
        Validate date continuity for each symbol.
        
        Args:
            df: DataFrame with Date and Symbol columns
            symbol_col: Name of symbol column
            
        Returns:
            Dictionary with validation results
        """
        results = {
            'valid': True,
            'gaps_found': [],
            'warnings': []
        }
        
        if 'Date' not in df.columns or symbol_col not in df.columns:
            results['valid'] = False
            results['errors'] = ['Missing Date or Symbol column']
            return results
        
        df_sorted = df.sort_values(['Symbol', 'Date'])
        
        for symbol in df_sorted[symbol_col].unique():
            symbol_data = df_sorted[df_sorted[symbol_col] == symbol]
            # Handle timezone-aware datetimes
            dates = pd.to_datetime(symbol_data['Date'], utc=True)
            
            # Check for large gaps (more than 7 days)
            date_diffs = dates.diff()
            large_gaps = date_diffs[date_diffs > pd.Timedelta(days=7)]
            
            if len(large_gaps) > 0:
                results['warnings'].append(f"{symbol}: {len(large_gaps)} large gaps in data")
                results['gaps_found'].append({
                    'symbol': symbol,
                    'num_gaps': len(large_gaps),
                    'max_gap': str(large_gaps.max())
                })
        
        return results
    
    def validate_feature_distributions(self, df: pd.DataFrame, 
                                      numeric_cols: List[str] = None) -> Dict:
        """
        Validate feature distributions for outliers and anomalies.
        
        Args:
            df: DataFrame with features
            numeric_cols: List of numeric columns to validate
            
        Returns:
            Dictionary with validation results
        """
        results = {
            'valid': True,
            'extreme_outliers': {},
            'warnings': []
        }
        
        if numeric_cols is None:
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        for col in numeric_cols:
            if col not in df.columns:
                continue
            
            data = df[col].dropna()
            if len(data) == 0:
                continue
            
            # Check for extreme outliers (beyond 5 standard deviations)
            mean_val = data.mean()
            std_val = data.std()
            
            if std_val > 0:
                z_scores = np.abs((data - mean_val) / std_val)
                extreme_outliers = (z_scores > 5).sum()
                
                if extreme_outliers > 0:
                    outlier_pct = (extreme_outliers / len(data)) * 100
                    if outlier_pct > 1.0:  # More than 1%
                        results['warnings'].append(
                            f"{col}: {extreme_outliers} extreme outliers ({outlier_pct:.2f}%)"
                        )
                        results['extreme_outliers'][col] = extreme_outliers
            
            # Check for infinite values
            inf_count = np.isinf(data).sum()
            if inf_count > 0:
                results['valid'] = False
                results['warnings'].append(f"{col}: {inf_count} infinite values")
        
        return results
    
    def validate_target_distribution(self, df: pd.DataFrame, 
                                    target_col: str) -> Dict:
        """
        Validate target variable distribution for classification.
        
        Args:
            df: DataFrame with target variable
            target_col: Name of target column
            
        Returns:
            Dictionary with validation results
        """
        results = {
            'valid': True,
            'class_distribution': {},
            'warnings': []
        }
        
        if target_col not in df.columns:
            results['valid'] = False
            results['errors'] = [f"Target column '{target_col}' not found"]
            return results
        
        # Get class distribution
        class_counts = df[target_col].value_counts()
        total = len(df[target_col].dropna())
        
        for class_val, count in class_counts.items():
            results['class_distribution'][str(class_val)] = {
                'count': int(count),
                'percentage': float(count / total * 100)
            }
        
        # Check for severe class imbalance (less than 20% minority class)
        if len(class_counts) > 1:
            min_class_pct = class_counts.min() / total * 100
            if min_class_pct < 20:
                results['warnings'].append(
                    f"Severe class imbalance: minority class is {min_class_pct:.1f}%"
                )
        
        # Check for missing values in target
        missing_target = df[target_col].isnull().sum()
        if missing_target > 0:
            missing_pct = (missing_target / len(df)) * 100
            results['warnings'].append(
                f"Missing values in target: {missing_target} ({missing_pct:.2f}%)"
            )
        
        return results
    
    def comprehensive_validation(self, df: pd.DataFrame, 
                                validation_type: str = 'basic') -> Dict:
        """
        Run comprehensive validation on dataset.
        
        Args:
            df: DataFrame to validate
            validation_type: Type of validation ('basic', 'features', 'modeling')
            
        Returns:
            Dictionary with all validation results
        """
        results = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'validation_type': validation_type,
            'data_shape': df.shape,
            'overall_valid': True,
            'validations': {}
        }
        
        # OHLCV integrity check
        if all(col in df.columns for col in ['Open', 'High', 'Low', 'Close']):
            ohlcv_results = self.validate_ohlcv_integrity(df)
            results['validations']['ohlcv_integrity'] = ohlcv_results
            if not ohlcv_results['valid']:
                results['overall_valid'] = False
        
        # Date continuity check
        if 'Date' in df.columns and 'Symbol' in df.columns:
            date_results = self.validate_date_continuity(df)
            results['validations']['date_continuity'] = date_results
        
        # Feature distribution check
        if validation_type in ['features', 'modeling']:
            feature_results = self.validate_feature_distributions(df)
            results['validations']['feature_distributions'] = feature_results
        
        # Target validation for modeling
        if validation_type == 'modeling':
            target_cols = [col for col in df.columns if 'target' in col.lower() or 'direction' in col.lower()]
            if target_cols:
                target_results = self.validate_target_distribution(df, target_cols[0])
                results['validations']['target_distribution'] = target_results
        
        return results
    
    def generate_validation_report(self, validation_results: Dict) -> str:
        """
        Generate a human-readable validation report.
        
        Args:
            validation_results: Results from comprehensive_validation
            
        Returns:
            Formatted report string
        """
        report = []
        report.append("=" * 80)
        report.append("DATA VALIDATION REPORT")
        report.append("=" * 80)
        report.append(f"Timestamp: {validation_results['timestamp']}")
        report.append(f"Data Shape: {validation_results['data_shape']}")
        report.append(f"Overall Valid: {'✅ YES' if validation_results['overall_valid'] else '❌ NO'}")
        report.append("")
        
        for validation_name, validation_result in validation_results['validations'].items():
            report.append(f"\n{validation_name.upper().replace('_', ' ')}")
            report.append("-" * 80)
            
            if 'valid' in validation_result:
                status = "✅ PASS" if validation_result['valid'] else "❌ FAIL"
                report.append(f"Status: {status}")
            
            if 'errors' in validation_result and validation_result['errors']:
                report.append("\nErrors:")
                for error in validation_result['errors']:
                    report.append(f"  ❌ {error}")
            
            if 'warnings' in validation_result and validation_result['warnings']:
                report.append("\nWarnings:")
                for warning in validation_result['warnings']:
                    report.append(f"  ⚠️  {warning}")
            
            if 'corrections_made' in validation_result and validation_result['corrections_made'] > 0:
                report.append(f"\nCorrections Made: {validation_result['corrections_made']}")
        
        report.append("\n" + "=" * 80)
        return "\n".join(report)


def validate_stock_data(df: pd.DataFrame, validation_type: str = 'basic') -> Dict:
    """
    Convenience function to validate stock data.
    
    Args:
        df: DataFrame to validate
        validation_type: Type of validation ('basic', 'features', 'modeling')
        
    Returns:
        Dictionary with validation results
    """
    validator = StockDataValidator()
    return validator.comprehensive_validation(df, validation_type)


if __name__ == "__main__":
    # Example usage
    print("Data Validator Module")
    print("This module provides comprehensive data validation for stock market data.")

