"""
Helper Functions for Stock Market Analytics Project
Team: Puru Saluja, Vasu Singh

Common utility functions used across the project.
"""

import pandas as pd
import numpy as np
import os
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
import warnings

# ============================================================================
# FILE I/O HELPERS
# ============================================================================

def save_dataframe(df: pd.DataFrame, filename: str, output_dir: str = None) -> str:
    """
    Save DataFrame to CSV file.
    
    Args:
        df: DataFrame to save
        filename: Output filename (with or without .csv extension)
        output_dir: Output directory (optional)
        
    Returns:
        Full path to saved file
    """
    if not filename.endswith('.csv'):
        filename += '.csv'
    
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        filepath = os.path.join(output_dir, filename)
    else:
        filepath = filename
    
    df.to_csv(filepath, index=False)
    print(f"✓ Saved: {filepath}")
    return filepath

def load_dataframe(filename: str, parse_dates: List[str] = None) -> pd.DataFrame:
    """
    Load DataFrame from CSV file.
    
    Args:
        filename: Input filename
        parse_dates: List of columns to parse as dates
        
    Returns:
        Loaded DataFrame
    """
    if not os.path.exists(filename):
        raise FileNotFoundError(f"File not found: {filename}")
    
    df = pd.read_csv(filename, parse_dates=parse_dates)
    print(f"✓ Loaded: {filename} ({len(df)} rows)")
    return df

def save_json(data: Dict, filename: str, output_dir: str = None) -> str:
    """
    Save dictionary to JSON file.
    
    Args:
        data: Dictionary to save
        filename: Output filename (with or without .json extension)
        output_dir: Output directory (optional)
        
    Returns:
        Full path to saved file
    """
    if not filename.endswith('.json'):
        filename += '.json'
    
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        filepath = os.path.join(output_dir, filename)
    else:
        filepath = filename
    
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2, default=str)
    
    print(f"✓ Saved: {filepath}")
    return filepath

def load_json(filename: str) -> Dict:
    """
    Load dictionary from JSON file.
    
    Args:
        filename: Input filename
        
    Returns:
        Loaded dictionary
    """
    if not os.path.exists(filename):
        raise FileNotFoundError(f"File not found: {filename}")
    
    with open(filename, 'r') as f:
        data = json.load(f)
    
    print(f"✓ Loaded: {filename}")
    return data

# ============================================================================
# DATA VALIDATION HELPERS
# ============================================================================

def validate_dataframe(df: pd.DataFrame, required_columns: List[str] = None) -> bool:
    """
    Validate DataFrame structure and content.
    
    Args:
        df: DataFrame to validate
        required_columns: List of required column names
        
    Returns:
        True if valid, raises ValueError otherwise
    """
    if df is None or len(df) == 0:
        raise ValueError("DataFrame is empty")
    
    if required_columns:
        missing_cols = set(required_columns) - set(df.columns)
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")
    
    return True

def check_missing_values(df: pd.DataFrame, threshold: float = 0.2) -> Dict[str, float]:
    """
    Check for missing values in DataFrame.
    
    Args:
        df: DataFrame to check
        threshold: Warning threshold for missing percentage
        
    Returns:
        Dictionary of column: missing_percentage
    """
    missing_pct = (df.isnull().sum() / len(df)) * 100
    problematic = missing_pct[missing_pct > threshold * 100]
    
    if len(problematic) > 0:
        print(f"⚠ Warning: {len(problematic)} columns exceed {threshold*100}% missing values")
        for col, pct in problematic.items():
            print(f"  - {col}: {pct:.1f}%")
    
    return missing_pct.to_dict()

def detect_outliers_zscore(series: pd.Series, threshold: float = 3.0) -> pd.Series:
    """
    Detect outliers using z-score method.
    
    Args:
        series: Pandas Series to analyze
        threshold: Z-score threshold
        
    Returns:
        Boolean Series indicating outliers
    """
    z_scores = np.abs((series - series.mean()) / series.std())
    return z_scores > threshold

# ============================================================================
# TIME SERIES HELPERS
# ============================================================================

def create_time_series_splits(df: pd.DataFrame, n_splits: int = 5) -> List[tuple]:
    """
    Create time series cross-validation splits.
    
    Args:
        df: DataFrame with date index
        n_splits: Number of splits
        
    Returns:
        List of (train_indices, test_indices) tuples
    """
    from sklearn.model_selection import TimeSeriesSplit
    
    tscv = TimeSeriesSplit(n_splits=n_splits)
    splits = list(tscv.split(df))
    
    print(f"✓ Created {n_splits} time series splits")
    return splits

def calculate_rolling_metric(df: pd.DataFrame, column: str, window: int, 
                            metric: str = 'mean') -> pd.Series:
    """
    Calculate rolling metric for a column.
    
    Args:
        df: Input DataFrame
        column: Column name
        window: Rolling window size
        metric: Metric to calculate ('mean', 'std', 'min', 'max')
        
    Returns:
        Series with rolling metric
    """
    if metric == 'mean':
        return df[column].rolling(window=window).mean()
    elif metric == 'std':
        return df[column].rolling(window=window).std()
    elif metric == 'min':
        return df[column].rolling(window=window).min()
    elif metric == 'max':
        return df[column].rolling(window=window).max()
    else:
        raise ValueError(f"Unknown metric: {metric}")

# ============================================================================
# STATISTICAL HELPERS
# ============================================================================

def calculate_correlation_with_pvalue(x: pd.Series, y: pd.Series) -> tuple:
    """
    Calculate correlation coefficient and p-value.
    
    Args:
        x: First series
        y: Second series
        
    Returns:
        Tuple of (correlation, p_value)
    """
    from scipy.stats import pearsonr
    
    # Remove NaN values
    mask = ~(x.isna() | y.isna())
    x_clean = x[mask]
    y_clean = y[mask]
    
    if len(x_clean) < 3:
        return np.nan, np.nan
    
    corr, pval = pearsonr(x_clean, y_clean)
    return corr, pval

def calculate_sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.0) -> float:
    """
    Calculate Sharpe ratio.
    
    Args:
        returns: Series of returns
        risk_free_rate: Risk-free rate (annualized)
        
    Returns:
        Sharpe ratio
    """
    excess_returns = returns - risk_free_rate / 252  # Daily risk-free rate
    if returns.std() == 0:
        return 0.0
    return np.sqrt(252) * excess_returns.mean() / returns.std()

def calculate_max_drawdown(returns: pd.Series) -> float:
    """
    Calculate maximum drawdown.
    
    Args:
        returns: Series of returns
        
    Returns:
        Maximum drawdown (negative value)
    """
    cumulative = (1 + returns).cumprod()
    running_max = cumulative.expanding().max()
    drawdown = (cumulative / running_max) - 1
    return drawdown.min()

# ============================================================================
# FORMATTING HELPERS
# ============================================================================

def format_percentage(value: float, decimals: int = 2) -> str:
    """Format value as percentage string."""
    return f"{value * 100:.{decimals}f}%"

def format_currency(value: float, decimals: int = 2) -> str:
    """Format value as currency string."""
    return f"${value:,.{decimals}f}"

def format_large_number(value: float) -> str:
    """Format large numbers with K, M, B suffixes."""
    if abs(value) >= 1e9:
        return f"{value/1e9:.2f}B"
    elif abs(value) >= 1e6:
        return f"{value/1e6:.2f}M"
    elif abs(value) >= 1e3:
        return f"{value/1e3:.2f}K"
    else:
        return f"{value:.2f}"

def print_section_header(title: str, width: int = 70, char: str = "="):
    """Print formatted section header."""
    print("\n" + char * width)
    print(f" {title}")
    print(char * width + "\n")

def print_subsection_header(title: str, width: int = 70, char: str = "-"):
    """Print formatted subsection header."""
    print("\n" + char * width)
    print(f" {title}")
    print(char * width)

# ============================================================================
# PROGRESS TRACKING
# ============================================================================

def print_progress(current: int, total: int, prefix: str = "Progress"):
    """
    Print progress bar.
    
    Args:
        current: Current iteration
        total: Total iterations
        prefix: Prefix message
    """
    pct = (current / total) * 100
    bar_length = 40
    filled = int(bar_length * current / total)
    bar = '█' * filled + '-' * (bar_length - filled)
    print(f'\r{prefix}: |{bar}| {pct:.1f}% ({current}/{total})', end='')
    if current == total:
        print()  # New line when complete

# ============================================================================
# ERROR HANDLING
# ============================================================================

def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """
    Safely divide two numbers, returning default if denominator is zero.
    
    Args:
        numerator: Numerator
        denominator: Denominator
        default: Default value if division by zero
        
    Returns:
        Division result or default
    """
    if denominator == 0 or np.isnan(denominator):
        return default
    return numerator / denominator

def suppress_warnings():
    """Suppress common warnings."""
    warnings.filterwarnings('ignore', category=FutureWarning)
    warnings.filterwarnings('ignore', category=UserWarning)
    warnings.filterwarnings('ignore', category=RuntimeWarning)

# ============================================================================
# TIMER UTILITY
# ============================================================================

class Timer:
    """Context manager for timing code blocks."""
    
    def __init__(self, name: str = "Operation"):
        self.name = name
        self.start_time = None
    
    def __enter__(self):
        self.start_time = datetime.now()
        print(f"⏱️  {self.name} started...")
        return self
    
    def __exit__(self, *args):
        elapsed = (datetime.now() - self.start_time).total_seconds()
        print(f"✓ {self.name} completed in {elapsed:.2f} seconds")

# ============================================================================
# MAIN (FOR TESTING)
# ============================================================================

if __name__ == "__main__":
    print("="*70)
    print(" Testing Helper Functions")
    print("="*70)
    
    # Test timer
    with Timer("Test operation"):
        import time
        time.sleep(1)
    
    # Test formatting
    print(f"\nFormatting tests:")
    print(f"  Percentage: {format_percentage(0.1234)}")
    print(f"  Currency: {format_currency(1234567.89)}")
    print(f"  Large number: {format_large_number(1234567890)}")
    
    print("\n✅ All helper functions loaded successfully")