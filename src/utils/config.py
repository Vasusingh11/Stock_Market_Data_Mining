"""
Configuration File for Stock Market Analytics Project
Team: Puru Saluja, Vasu Singh

This file contains all configuration parameters for the project.
Modify these values to customize the analysis.
"""

import os
from datetime import datetime
from pathlib import Path

# ============================================================================
# PROJECT PATHS
# ============================================================================

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Data directories
DATA_ROOT = os.path.join(PROJECT_ROOT, 'data')
DATA_RAW = os.path.join(DATA_ROOT, 'raw')
DATA_PROCESSED = os.path.join(DATA_ROOT, 'processed')
DATA_EXTERNAL = os.path.join(DATA_ROOT, 'external')

# Output directories
OUTPUTS_ROOT = os.path.join(PROJECT_ROOT, 'outputs')
FIGURES_ROOT = os.path.join(OUTPUTS_ROOT, 'figures')
RESULTS_ROOT = os.path.join(OUTPUTS_ROOT, 'results')
REPORTS_ROOT = os.path.join(OUTPUTS_ROOT, 'reports')

# Figure subdirectories
FIGURES_CORRELATION = os.path.join(FIGURES_ROOT, 'correlation')
FIGURES_CLUSTERING = os.path.join(FIGURES_ROOT, 'clustering')
FIGURES_MODELS = os.path.join(FIGURES_ROOT, 'models')
FIGURES_STRATEGIES = os.path.join(FIGURES_ROOT, 'strategies')

# Results subdirectories
RESULTS_CSV = os.path.join(RESULTS_ROOT, 'csv')
RESULTS_JSON = os.path.join(RESULTS_ROOT, 'json')

# Create directories if they don't exist
for directory in [DATA_RAW, DATA_PROCESSED, DATA_EXTERNAL,
                 FIGURES_CORRELATION, FIGURES_CLUSTERING, FIGURES_MODELS, FIGURES_STRATEGIES,
                 RESULTS_CSV, RESULTS_JSON, REPORTS_ROOT]:
    os.makedirs(directory, exist_ok=True)

# ============================================================================
# DATA COLLECTION PARAMETERS
# ============================================================================

# Date range for data collection
START_DATE = "2020-01-01"
END_DATE = datetime.now().strftime('%Y-%m-%d')

# Stock universe - organized by sector
STOCK_UNIVERSE = {
    'etfs': [
        'SPY',   # S&P 500
        'QQQ',   # NASDAQ Tech
        'XLE',   # Energy Sector ETF
        'XLF',   # Financial Sector ETF
        'IWM',   # Small Cap
    ],
    
    'energy': [
        'XOM',   # Exxon Mobil
        'CVX',   # Chevron
        'COP',   # ConocoPhillips
        'EOG',   # EOG Resources
        'SLB',   # Schlumberger
        'PSX',   # Phillips 66
        'VLO',   # Valero
        'MPC',   # Marathon Petroleum
        'OKE',   # ONEOK
        'KMI',   # Kinder Morgan
    ],
    
    'technology': [
        'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA',
        'NVDA', 'META', 'NFLX', 'CRM', 'ADBE'
    ],
    
    'financials': [
        'JPM', 'BAC', 'WFC', 'GS', 'MS',
        'C', 'USB', 'PNC', 'TFC', 'BK'
    ],
    
    'healthcare': [
        'JNJ', 'PFE', 'UNH', 'ABBV', 'MRK',
        'TMO', 'DHR', 'LLY', 'AMGN', 'GILD'
    ],
    
    'consumer': [
        'PG', 'KO', 'PEP', 'WMT', 'COST',
        'CL', 'KHC', 'GIS', 'MDLZ', 'KR'
    ],
    
    'industrials': [
        'BA', 'CAT', 'GE', 'MMM', 'HON',
        'UPS', 'RTX', 'LMT', 'DE', 'EMR'
    ]
}

# Data quality parameters
MIN_DATA_POINTS = 100  # Minimum trading days required
MAX_MISSING_PCT = 0.20  # Maximum 20% missing values allowed
MIN_QUALITY_SCORE = 70  # Minimum quality score (0-100)

# ============================================================================
# FEATURE ENGINEERING PARAMETERS
# ============================================================================

# Lagged features
LAG_PERIODS = [1, 2, 3, 5, 10]

# Moving average windows
MA_WINDOWS = [5, 10, 20, 50]

# Volatility calculation windows
VOLATILITY_WINDOWS = [5, 10, 20]

# Volume feature windows
VOLUME_WINDOWS = [5, 10, 20]

# Technical indicators
RSI_PERIOD = 14
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9
BB_PERIOD = 20
BB_STD = 2
ATR_PERIOD = 14

# ============================================================================
# CORRELATION ANALYSIS PARAMETERS
# ============================================================================

# Correlation thresholds
CORRELATION_THRESHOLD = 0.7  # High correlation pairs
BASKET_THRESHOLD = 0.6       # Basket relationship threshold

# Association analysis
MIN_BASKET_SIZE = 3  # Minimum stocks in a basket

# ============================================================================
# OUTLIER DETECTION PARAMETERS
# ============================================================================

# Statistical outlier detection
ZSCORE_THRESHOLD = 3.0  # Z-score threshold for outliers

# Isolation Forest
ISOLATION_CONTAMINATION = 0.05  # Expected proportion of outliers

# Volume spike detection
VOLUME_SPIKE_THRESHOLD = 5.0  # X times average volume

# Price gap detection
PRICE_GAP_THRESHOLD = 0.05  # 5% gap threshold

# ============================================================================
# CLUSTERING PARAMETERS
# ============================================================================

# Behavioral clustering
N_CLUSTERS_BEHAVIORAL = 4  # Number of behavioral clusters
N_CLUSTERS_BETA = 3        # Number of beta groups (Low, Medium, High)

# Clustering algorithms
RANDOM_STATE = 42
KMEANS_INIT = 10  # Number of initializations
KMEANS_MAX_ITER = 300

# PCA for visualization
PCA_COMPONENTS = 2

# ============================================================================
# PREDICTIVE MODELING PARAMETERS
# ============================================================================

# Train/test split
TEST_SIZE = 0.2

# Cross-validation
N_CV_SPLITS = 5  # Time series cross-validation splits

# Random Forest
N_ESTIMATORS_RF = 100
MAX_DEPTH_RF = 10
MIN_SAMPLES_SPLIT_RF = 5
MIN_SAMPLES_LEAF_RF = 2

# Gradient Boosting
N_ESTIMATORS_GB = 100
LEARNING_RATE_GB = 0.1
MAX_DEPTH_GB = 5

# Ridge Regression
RIDGE_ALPHA = 1.0

# Model evaluation
CLASSIFICATION_METRICS = ['accuracy', 'precision', 'recall', 'f1', 'roc_auc']
REGRESSION_METRICS = ['mse', 'rmse', 'mae', 'r2']

# ============================================================================
# TRADING STRATEGY PARAMETERS
# ============================================================================

# Pairs trading
PAIRS_LOOKBACK = 20
PAIRS_ENTRY_ZSCORE = 2.0
PAIRS_EXIT_ZSCORE = 0.5

# Momentum strategy
MOMENTUM_LOOKBACK = 20
MOMENTUM_TOP_N = 10

# Mean reversion
MEAN_REVERSION_LOOKBACK = 20
MEAN_REVERSION_THRESHOLD = 0.75  # Bollinger Band position

# Backtesting
INITIAL_CAPITAL = 100000
TRANSACTION_COST = 0.001  # 0.1% per trade

# ============================================================================
# VISUALIZATION PARAMETERS
# ============================================================================

# Figure settings
FIGURE_DPI = 300
FIGURE_FORMAT = 'png'
FIGURE_SIZE_SMALL = (10, 6)
FIGURE_SIZE_MEDIUM = (12, 8)
FIGURE_SIZE_LARGE = (14, 10)
FIGURE_SIZE_WIDE = (16, 6)

# Color schemes
COLOR_PALETTE = 'Set2'
CORRELATION_CMAP = 'RdBu_r'
HEATMAP_CMAP = 'YlOrRd'

# Plot styles
PLOT_STYLE = 'seaborn-v0_8-darkgrid'
FONT_SIZE_TITLE = 14
FONT_SIZE_LABEL = 12
FONT_SIZE_TICK = 10

# ============================================================================
# REPORTING PARAMETERS
# ============================================================================

# Report generation
GENERATE_HTML_REPORT = True
GENERATE_PDF_REPORT = False
GENERATE_JSON_METADATA = True

# Report sections
INCLUDE_EXECUTIVE_SUMMARY = True
INCLUDE_METHODOLOGY = True
INCLUDE_RESULTS = True
INCLUDE_VISUALIZATIONS = True

# ============================================================================
# LOGGING PARAMETERS
# ============================================================================

# Logging configuration
LOG_LEVEL = 'INFO'  # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_FILE = os.path.join(PROJECT_ROOT, 'project.log')

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_all_tickers():
    """Get flattened list of all unique tickers."""
    all_tickers = []
    for sector, tickers in STOCK_UNIVERSE.items():
        all_tickers.extend(tickers)
    return list(set(all_tickers))

def get_sector_mapping():
    """Get mapping of ticker to sector."""
    sector_map = {}
    for sector, tickers in STOCK_UNIVERSE.items():
        for ticker in tickers:
            sector_map[ticker] = sector
    return sector_map

def print_config_summary():
    """Print configuration summary."""
    print("="*70)
    print(" CONFIGURATION SUMMARY")
    print("="*70)
    print(f"Date Range: {START_DATE} to {END_DATE}")
    print(f"Total Stocks: {len(get_all_tickers())}")
    print(f"Sectors: {len(STOCK_UNIVERSE)}")
    print(f"Feature Lags: {LAG_PERIODS}")
    print(f"MA Windows: {MA_WINDOWS}")
    print(f"CV Splits: {N_CV_SPLITS}")
    print(f"Behavioral Clusters: {N_CLUSTERS_BEHAVIORAL}")
    print("="*70)

# ============================================================================
# VALIDATE CONFIGURATION
# ============================================================================

def validate_config():
    """Validate configuration parameters."""
    errors = []
    
    # Validate dates
    try:
        datetime.strptime(START_DATE, '%Y-%m-%d')
    except ValueError:
        errors.append(f"Invalid START_DATE format: {START_DATE}")
    
    # Validate numeric parameters
    if N_CV_SPLITS < 2:
        errors.append("N_CV_SPLITS must be at least 2")
    
    if TEST_SIZE <= 0 or TEST_SIZE >= 1:
        errors.append("TEST_SIZE must be between 0 and 1")
    
    if len(get_all_tickers()) == 0:
        errors.append("No tickers defined in STOCK_UNIVERSE")
    
    if errors:
        print("❌ Configuration Errors Found:")
        for error in errors:
            print(f"  - {error}")
        return False
    else:
        print("✅ Configuration validated successfully")
        return True

# ============================================================================
# EXPORT CONFIGURATION
# ============================================================================

# ============================================================================
# CONFIG CLASS WRAPPER
# ============================================================================

class Config:
    """Configuration wrapper class."""
    
    def __init__(self):
        pass
        
    def get_all_symbols(self):
        return get_all_tickers()
    
    def get_date_range(self):
        return START_DATE, END_DATE
    
    def ensure_directories_exist(self):
        for directory in [DATA_RAW, DATA_PROCESSED, DATA_EXTERNAL,
                         FIGURES_CORRELATION, FIGURES_CLUSTERING, FIGURES_MODELS, FIGURES_STRATEGIES,
                         RESULTS_CSV, RESULTS_JSON, REPORTS_ROOT]:
            os.makedirs(directory, exist_ok=True)
            
    def get_sector_for_symbol(self, symbol):
        mapping = get_sector_mapping()
        return mapping.get(symbol, 'Unknown')
    
    def get(self, key, default=None):
        """Get configuration value by key."""
        # Data configuration
        if key == 'data.min_data_points':
            return MIN_DATA_POINTS
        if key == 'data.min_quality_score':
            return MIN_QUALITY_SCORE
        
        # Analysis configuration
        if key == 'analysis.outlier_contamination':
            return ISOLATION_CONTAMINATION
        if key == 'analysis.n_clusters':
            return N_CLUSTERS_BEHAVIORAL
        if key == 'analysis.correlation_threshold':
            return CORRELATION_THRESHOLD
        if key == 'analysis.basket_threshold':
            return BASKET_THRESHOLD
        
        # Model configuration
        if key == 'models.classification.cv_splits':
            return N_CV_SPLITS
        if key == 'models.classification.random_state':
            return RANDOM_STATE
        if key == 'models.classification.algorithms':
            return ['random_forest', 'gradient_boosting', 'logistic_regression']
        
        if key == 'models.regression.cv_splits':
            return N_CV_SPLITS
        if key == 'models.regression.random_state':
            return RANDOM_STATE
        if key == 'models.regression.algorithms':
            return ['random_forest', 'ridge', 'gradient_boosting']
        
        return default
        
    def get_data_paths(self):
        """Get data paths as Path objects."""
        return {
            'raw_data': Path(DATA_RAW),
            'processed_data': Path(DATA_PROCESSED),
            'external_data': Path(DATA_EXTERNAL)
        }
    
    def get_stock_universe(self):
        """Get stock universe with sector information."""
        return STOCK_UNIVERSE

def get_config():
    """Get configuration instance."""
    return Config()

if __name__ == "__main__":
    print("\n" + "="*70)
    print(" Stock Market Analytics - Configuration")
    print(" Team: Puru Saluja, Vasu Singh")
    print("="*70 + "\n")
    
    validate_config()
    print()
    print_config_summary()