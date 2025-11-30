#!/usr/bin/env python3
"""
STOCK MARKET ANALYTICS PROJECT - COMPLETE STRUCTURE SETUP SCRIPT

This script creates the complete directory structure for the Stock Market Analytics project
with built-in safeguards to prevent duplicate folders and handle existing files.

Team: Puru Saluja, Vasu Singh, Rupesh Sasmal
Course: Data Mining
Date: December 2024

Features:
- Prevents duplicate directory creation
- Handles existing files gracefully
- Creates .gitkeep files for empty directories
- Validates directory structure after creation
- Provides detailed logging of all operations
- Creates placeholder files with proper content
"""

import os
import sys
import json
import shutil
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Set, Tuple
import warnings

class ProjectStructureCreator:
    """
    Creates and manages the Stock Market Analytics project structure.
    """
    
    def __init__(self, base_path: str = "."):
        """
        Initialize the project structure creator.
        
        Args:
            base_path: Base directory for the project (default: current directory)
        """
        self.base_path = Path(base_path).resolve()
        self.created_dirs: Set[str] = set()
        self.created_files: Set[str] = set()
        self.skipped_dirs: Set[str] = set()
        self.skipped_files: Set[str] = set()
        self.errors: List[str] = []
        
        # Project metadata
        self.project_info = {
            "name": "Stock Market Analytics",
            "team": ["Puru Saluja", "Vasu Singh", "Rupesh Sasmal"],
            "version": "1.0.0",
            "description": "Descriptive and Predictive Data Mining for Stock Markets",
            "created": datetime.now().isoformat()
        }
    
    def create_directory_safely(self, dir_path: str) -> bool:
        """
        Create directory safely with duplicate checking.
        
        Args:
            dir_path: Directory path to create
            
        Returns:
            True if created, False if already exists
        """
        full_path = self.base_path / dir_path
        
        # Check if already created in this session
        if str(full_path) in self.created_dirs:
            self.skipped_dirs.add(str(full_path))
            return False
        
        try:
            if full_path.exists():
                if full_path.is_dir():
                    print(f"⚠️  Directory already exists: {dir_path}")
                    self.skipped_dirs.add(str(full_path))
                    return False
                else:
                    self.errors.append(f"Path exists but is not a directory: {dir_path}")
                    return False
            
            # Create directory
            full_path.mkdir(parents=True, exist_ok=True)
            self.created_dirs.add(str(full_path))
            print(f"✅ Created directory: {dir_path}")
            return True
            
        except Exception as e:
            self.errors.append(f"Failed to create directory {dir_path}: {str(e)}")
            print(f"❌ Failed to create directory: {dir_path} - {str(e)}")
            return False
    
    def create_file_safely(self, file_path: str, content: str = "", 
                          overwrite: bool = False) -> bool:
        """
        Create file safely with duplicate checking.
        
        Args:
            file_path: File path to create
            content: File content
            overwrite: Whether to overwrite existing files
            
        Returns:
            True if created, False if already exists or error
        """
        full_path = self.base_path / file_path
        
        # Check if already created in this session
        if str(full_path) in self.created_files:
            self.skipped_files.add(str(full_path))
            return False
        
        try:
            if full_path.exists() and not overwrite:
                print(f"⚠️  File already exists: {file_path}")
                self.skipped_files.add(str(full_path))
                return False
            
            # Ensure parent directory exists
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Create file
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            self.created_files.add(str(full_path))
            action = "Overwritten" if full_path.existed() and overwrite else "Created"
            print(f"✅ {action} file: {file_path}")
            return True
            
        except Exception as e:
            self.errors.append(f"Failed to create file {file_path}: {str(e)}")
            print(f"❌ Failed to create file: {file_path} - {str(e)}")
            return False
    
    def create_directories(self) -> None:
        """Create all project directories."""
        
        print("\n" + "="*70)
        print(" CREATING PROJECT DIRECTORY STRUCTURE")
        print("="*70)
        
        # Define all directories
        directories = [
            # Root level
            "config",
            "data",
            "data/raw",
            "data/processed", 
            "data/external",
            "src",
            "src/data",
            "src/features",
            "src/models",
            "src/analysis",
            "src/visualization",
            "src/utils",
            "notebooks",
            "results",
            "results/figures",
            "results/figures/correlations",
            "results/figures/clusters",
            "results/figures/models",
            "results/figures/timeseries",
            "results/tables",
            "results/tables/correlations",
            "results/tables/clusters",
            "results/tables/models",
            "results/models",
            "results/models/classification",
            "results/models/regression",
            "results/reports",
            "tests",
            "docs",
            "presentation",
            "presentation/figures",
            "paper",
            "paper/figures"
        ]
        
        # Create directories
        for directory in directories:
            self.create_directory_safely(directory)
        
        # Create .gitkeep files for empty directories that should be tracked
        gitkeep_dirs = [
            "data/raw",
            "data/processed",
            "data/external",
            "results/figures",
            "results/figures/correlations",
            "results/figures/clusters", 
            "results/figures/models",
            "results/figures/timeseries",
            "results/tables",
            "results/tables/correlations",
            "results/tables/clusters",
            "results/tables/models",
            "results/models",
            "results/models/classification",
            "results/models/regression",
            "results/reports",
            "presentation/figures",
            "paper/figures"
        ]
        
        for directory in gitkeep_dirs:
            gitkeep_path = f"{directory}/.gitkeep"
            self.create_file_safely(
                gitkeep_path, 
                "# This file keeps this directory tracked in git\n"
            )
    
    def create_python_packages(self) -> None:
        """Create __init__.py files for Python packages."""
        
        print("\n" + "="*70)
        print(" CREATING PYTHON PACKAGE FILES")
        print("="*70)
        
        # Package directories
        packages = [
            "src",
            "src/data", 
            "src/features",
            "src/models",
            "src/analysis",
            "src/visualization",
            "src/utils",
            "tests"
        ]
        
        for package in packages:
            init_path = f"{package}/__init__.py"
            init_content = f'''"""
{package.replace('/', '.').replace('src.', '').title().replace('.', ' ')} Module

Stock Market Analytics Project
Team: Puru Saluja, Vasu Singh, Rupesh Sasmal

This module contains {package.split('/')[-1]} related functions and classes.
"""

__version__ = "1.0.0"
__author__ = "Puru Saluja, Vasu Singh, Rupesh Sasmal"
'''
            self.create_file_safely(init_path, init_content)
    
    def create_config_files(self) -> None:
        """Create configuration files."""
        
        print("\n" + "="*70)
        print(" CREATING CONFIGURATION FILES")
        print("="*70)
        
        # Main configuration
        config = {
            "project": {
                "name": "Stock Market Analytics",
                "team": ["Puru Saluja", "Vasu Singh", "Rupesh Sasmal"],
                "version": "1.0.0",
                "description": "Descriptive and Predictive Data Mining for Stock Markets"
            },
            "data": {
                "start_date": "2020-01-01",
                "end_date": None,
                "update_frequency": "daily",
                "min_data_points": 100,
                "min_quality_score": 70,
                "data_sources": {
                    "primary": "yfinance",
                    "sentiment": "news_api",
                    "alternative": "alpha_vantage"
                }
            },
            "features": {
                "lag_periods": [1, 2, 3, 5, 10],
                "ma_windows": [5, 10, 20, 50, 100],
                "technical_indicators": ["rsi", "macd", "bollinger_bands", "atr", "stochastic"],
                "volume_windows": [5, 10, 20],
                "volatility_windows": [5, 10, 20, 50]
            },
            "models": {
                "classification": {
                    "algorithms": ["random_forest", "gradient_boosting", "logistic_regression", "svm"],
                    "cv_splits": 5,
                    "random_state": 42,
                    "test_size": 0.2
                },
                "regression": {
                    "algorithms": ["random_forest", "ridge", "gradient_boosting", "elastic_net"],
                    "cv_splits": 5,
                    "random_state": 42,
                    "test_size": 0.2
                }
            },
            "analysis": {
                "correlation_threshold": 0.7,
                "basket_threshold": 0.6,
                "outlier_contamination": 0.05,
                "n_clusters": [3, 4, 5, 6],
                "clustering_methods": ["kmeans", "hierarchical", "dbscan"]
            },
            "visualization": {
                "figure_format": "png",
                "figure_dpi": 300,
                "figure_size": [12, 8],
                "color_palette": "viridis"
            },
            "output": {
                "table_format": "csv",
                "save_models": True,
                "generate_reports": True
            }
        }
        
        self.create_file_safely(
            "config/config.json", 
            json.dumps(config, indent=2, default=str)
        )
        
        # Stock universe configuration
        stock_universe = {
            "etfs": ["SPY", "QQQ", "IWM", "XLE", "XLF", "VTI", "EFA", "EEM"],
            "technology": ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META", "NFLX", "CRM", "ADBE"],
            "financials": ["JPM", "BAC", "WFC", "GS", "MS", "C", "USB", "PNC", "TFC", "BK"],
            "energy": ["XOM", "CVX", "COP", "EOG", "SLB", "PSX", "VLO", "MPC", "OKE", "KMI"],
            "healthcare": ["JNJ", "PFE", "UNH", "ABBV", "MRK", "TMO", "DHR", "LLY", "AMGN", "GILD"],
            "consumer": ["PG", "KO", "PEP", "WMT", "COST", "CL", "KHC", "GIS", "MDLZ", "KR"],
            "industrials": ["BA", "CAT", "GE", "MMM", "HON", "UPS", "RTX", "LMT", "DE", "EMR"],
            "utilities": ["NEE", "DUK", "SO", "D", "AEP", "EXC", "XEL", "SRE", "PEG", "PCG"],
            "materials": ["LIN", "APD", "SHW", "FCX", "NUE", "DOW", "DD", "PPG", "ECL", "ALB"]
        }
        
        self.create_file_safely(
            "config/stock_universe.json",
            json.dumps(stock_universe, indent=2)
        )
    
    def create_requirements_file(self) -> None:
        """Create requirements.txt file."""
        
        print("\n" + "="*70)
        print(" CREATING REQUIREMENTS FILE")
        print("="*70)
        
        requirements = """# Stock Market Analytics - Requirements
# Install: pip install -r requirements.txt

# Core Data Processing
pandas>=2.0.0
numpy>=1.24.0
scipy>=1.10.0

# Data Collection
yfinance>=0.2.28
requests>=2.31.0
beautifulsoup4>=4.12.0

# Machine Learning
scikit-learn>=1.3.0
xgboost>=1.7.0

# Visualization
matplotlib>=3.7.0
seaborn>=0.12.0
plotly>=5.17.0

# Statistical Analysis
statsmodels>=0.14.0

# Time Series
arch>=5.6.0

# Utilities
tqdm>=4.66.0
python-dateutil>=2.8.0
joblib>=1.3.0

# Data Quality
pandas-profiling>=3.6.0

# Testing (optional)
pytest>=7.4.0
pytest-cov>=4.1.0

# Notebook support (optional)
jupyter>=1.0.0
ipykernel>=6.25.0
ipywidgets>=8.0.0

# Documentation (optional)
sphinx>=7.1.0
sphinx-rtd-theme>=1.3.0

# Development tools (optional)
black>=23.7.0
flake8>=6.0.0
mypy>=1.5.0
"""
        
        self.create_file_safely("requirements.txt", requirements)
    
    def create_main_files(self) -> None:
        """Create main project files."""
        
        print("\n" + "="*70)
        print(" CREATING MAIN PROJECT FILES")
        print("="*70)
        
        # README.md
        readme = """# Stock Market Analytics Using Descriptive and Predictive Data Mining

**Team Members:** Puru Saluja, Vasu Singh, Rupesh Sasmal  
**Course:** Data Mining  
**Institution:** [Your University]  
**Date:** December 2024

## Project Overview

This project implements a comprehensive data mining framework combining descriptive pattern discovery with predictive modeling for stock market analysis. We analyze historical OHLCV data along with sentiment information to understand market patterns and predict future movements.

## Quick Start

```bash
# 1. Clone/download the project
git clone <repository-url>
cd stock-market-analytics

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the complete pipeline
python run_pipeline.py

# 4. View results
# Check results/ directory for all outputs
```

## Project Objectives

### Descriptive Analysis (Vasu Singh, Rupesh Sasmal)
- **Correlation Analysis**: Identify co-movements between sectors and ETFs
- **Association Analysis**: Discover basket-like relationships (e.g., energy stocks and oil)
- **Behavioral Clustering**: Group stocks by behavior patterns (momentum vs mean-reversion)
- **Outlier Detection**: Identify abnormal price/volume spikes linked to market events

### Predictive Modeling (Puru Saluja, Rupesh Sasmal)
- **Classification Models**: Predict daily price direction (up/down)
- **Regression Models**: Estimate next-day returns and 5-day volatility
- **Feature Engineering**: Technical indicators, lagged returns, moving averages
- **Model Evaluation**: Time-series cross-validation for reliable results

## Team Responsibilities

### Puru Saluja
- Data collection and cleaning (OHLCV data)
- Feature engineering (technical indicators, lags)
- Predictive modeling (classification & regression)
- Model evaluation and validation

### Vasu Singh  
- Data quality assurance and validation
- Correlation and association analysis
- Outlier detection and anomaly analysis
- Visualization and reporting

### Rupesh Sasmal
- Behavioral clustering analysis
- Advanced statistical analysis
- Research methodology documentation
- IEEE paper writing and presentation

## Project Structure

```
stock-market-analytics/
├── config/              # Configuration files
├── data/               # Data storage (raw, processed, external)
├── src/               # Source code
│   ├── data/         # Data collection & processing
│   ├── features/     # Feature engineering
│   ├── models/       # Predictive models
│   ├── analysis/     # Descriptive analysis
│   ├── visualization/ # Plotting functions
│   └── utils/        # Utility functions
├── notebooks/         # Jupyter notebooks for analysis
├── results/          # All outputs (figures, tables, models, reports)
├── tests/            # Unit tests
├── docs/             # Documentation
├── presentation/     # Presentation materials
├── paper/           # IEEE format paper
└── run_pipeline.py  # Main execution script
```

## Key Features

- **Professional Code Structure**: Modular, maintainable, and well-documented
- **Comprehensive Analysis**: Both descriptive and predictive techniques
- **Robust Evaluation**: Time-series aware cross-validation
- **Rich Visualizations**: Interactive plots and comprehensive reports
- **Reproducible Research**: Configurable parameters and version control ready

## Getting Started

1. **Data Collection**: Run data collection to download OHLCV data for configured stock universe
2. **Feature Engineering**: Generate technical indicators and lagged features
3. **Descriptive Analysis**: Explore correlations, clusters, and outliers
4. **Predictive Modeling**: Train and evaluate classification/regression models
5. **Results Analysis**: Review generated reports and visualizations

## Documentation

- [Installation Guide](docs/INSTALLATION.md)
- [Usage Guide](docs/USAGE.md)
- [API Documentation](docs/API.md)
- [Results Interpretation](docs/RESULTS.md)
- [Methodology](docs/METHODOLOGY.md)

## Results

All results are automatically generated in the `results/` directory:
- **Figures**: Correlation heatmaps, cluster plots, model performance
- **Tables**: Statistical summaries, model metrics, correlation matrices
- **Models**: Trained scikit-learn models for reuse
- **Reports**: HTML reports with comprehensive analysis

## License

Educational Project - Data Mining Course

---

*This project demonstrates advanced data mining techniques applied to financial markets, combining academic rigor with practical implementation.*
"""
        
        self.create_file_safely("README.md", readme)
        
        # .gitignore
        gitignore = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
*.egg-info/
dist/
build/

# Jupyter
.ipynb_checkpoints/
*.ipynb

# Data files (keep structure, ignore large files)
data/raw/*.csv
data/processed/*.csv
data/external/*.csv
*.pkl
*.pickle

# Results (keep structure, ignore generated files)
results/figures/*.png
results/figures/*.jpg
results/figures/correlations/*.png
results/figures/clusters/*.png
results/figures/models/*.png
results/figures/timeseries/*.png
results/tables/*.csv
results/tables/correlations/*.csv
results/tables/clusters/*.csv
results/tables/models/*.csv
results/models/*.pkl
results/models/classification/*.pkl
results/models/regression/*.pkl
results/reports/*.html

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Logs
*.log
logs/

# Temporary files
*.tmp
*.temp

# API keys and secrets
.env
secrets.json
api_keys.json

# Model artifacts
model_artifacts/
checkpoints/

# Large data files
*.h5
*.hdf5

# Documentation builds
docs/_build/
docs/source/_autosummary/

# Coverage reports
htmlcov/
.coverage
coverage.xml
*.cover

# pytest
.pytest_cache/

# mypy
.mypy_cache/
"""
        
        self.create_file_safely(".gitignore", gitignore)
        
        # Main pipeline script placeholder
        pipeline_script = """#!/usr/bin/env python3
\"\"\"
MAIN PIPELINE SCRIPT

Stock Market Analytics Project
Team: Puru Saluja, Vasu Singh, Rupesh Sasmal

This script runs the complete data mining pipeline.
\"\"\"

import sys
import os
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

def main():
    \"\"\"Run the complete pipeline.\"\"\"
    print("="*70)
    print(" STOCK MARKET ANALYTICS PIPELINE")
    print("="*70)
    print()
    
    # TODO: Implement pipeline steps
    print("🚧 Pipeline implementation coming soon...")
    print()
    print("Pipeline steps will include:")
    print("1. Data collection and validation")
    print("2. Feature engineering")
    print("3. Descriptive analysis")
    print("4. Predictive modeling")
    print("5. Results generation")
    print()
    print("="*70)

if __name__ == "__main__":
    main()
"""
        
        self.create_file_safely("run_pipeline.py", pipeline_script)
    
    def create_placeholder_source_files(self) -> None:
        """Create placeholder source files with proper structure."""
        
        print("\n" + "="*70)
        print(" CREATING PLACEHOLDER SOURCE FILES")
        print("="*70)
        
        # Data collection placeholder
        data_collector = '''"""
Data Collection Module

Team: Puru Saluja, Vasu Singh
Responsibility: Data collection and cleaning (OHLCV data)

This module handles downloading and initial processing of stock market data.
"""

import pandas as pd
import yfinance as yf
from typing import List, Dict, Optional
from datetime import datetime, timedelta


class DataCollector:
    """Collect stock market data from various sources."""
    
    def __init__(self, config: Dict):
        """Initialize data collector with configuration."""
        self.config = config
        
    def download_ohlcv_data(self, symbols: List[str], 
                           start_date: str, end_date: str = None) -> pd.DataFrame:
        """
        Download OHLCV data for given symbols.
        
        Args:
            symbols: List of stock symbols
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD), defaults to today
            
        Returns:
            DataFrame with OHLCV data
        """
        # TODO: Implement data collection
        print(f"🚧 Downloading data for {len(symbols)} symbols...")
        return pd.DataFrame()
        
    def validate_data_quality(self, df: pd.DataFrame) -> Dict:
        """
        Validate data quality and return quality metrics.
        
        Args:
            df: Input DataFrame
            
        Returns:
            Dictionary with quality metrics
        """
        # TODO: Implement data validation
        return {}


# TODO: Implement additional functions
'''
        
        self.create_file_safely("src/data/data_collector.py", data_collector)
        
        # Feature engineering placeholder
        feature_engineering = '''"""
Feature Engineering Module

Team: Puru Saluja
Responsibility: Feature engineering (technical indicators, lags)

This module creates features for machine learning models.
"""

import pandas as pd
import numpy as np
from typing import Dict, List


class FeatureEngineer:
    """Create features for stock market prediction."""
    
    def __init__(self, config: Dict):
        """Initialize feature engineer with configuration."""
        self.config = config
        
    def create_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create technical indicators (RSI, MACD, Bollinger Bands, etc.).
        
        Args:
            df: Input DataFrame with OHLCV data
            
        Returns:
            DataFrame with technical indicators
        """
        # TODO: Implement technical indicators
        print("🚧 Creating technical indicators...")
        return df
        
    def create_lagged_features(self, df: pd.DataFrame, 
                              lag_periods: List[int]) -> pd.DataFrame:
        """
        Create lagged features.
        
        Args:
            df: Input DataFrame
            lag_periods: List of lag periods
            
        Returns:
            DataFrame with lagged features
        """
        # TODO: Implement lagged features
        return df


# TODO: Implement additional feature functions
'''
        
        self.create_file_safely("src/features/feature_engineering.py", feature_engineering)
        
        # Analysis placeholder
        correlation_analysis = '''"""
Correlation Analysis Module

Team: Vasu Singh
Responsibility: Correlation and association analysis

This module analyzes co-movements between stocks and sectors.
"""

import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from typing import Dict, List, Tuple


class CorrelationAnalyzer:
    """Analyze correlations and co-movements in stock data."""
    
    def __init__(self, config: Dict):
        """Initialize correlation analyzer."""
        self.config = config
        
    def calculate_correlation_matrix(self, returns: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate correlation matrix of stock returns.
        
        Args:
            returns: DataFrame with stock returns
            
        Returns:
            Correlation matrix
        """
        # TODO: Implement correlation calculation
        print("🚧 Calculating correlation matrix...")
        return pd.DataFrame()
        
    def find_highly_correlated_pairs(self, corr_matrix: pd.DataFrame, 
                                   threshold: float = 0.7) -> List[Tuple]:
        """
        Find pairs of stocks with high correlation.
        
        Args:
            corr_matrix: Correlation matrix
            threshold: Correlation threshold
            
        Returns:
            List of highly correlated pairs
        """
        # TODO: Implement correlation pair finding
        return []


# TODO: Implement additional analysis functions
'''
        
        self.create_file_safely("src/analysis/correlation_analysis.py", correlation_analysis)
        
        # Add more placeholder files as needed...
        
    def create_documentation_files(self) -> None:
        """Create documentation files."""
        
        print("\n" + "="*70)
        print(" CREATING DOCUMENTATION FILES")
        print("="*70)
        
        # Installation guide
        installation_md = """# Installation Guide

## Prerequisites

- Python 3.8 or higher
- pip package manager
- Git (for version control)

## Installation Steps

### 1. Clone the Repository
```bash
git clone <repository-url>
cd stock-market-analytics
```

### 2. Create Virtual Environment (Recommended)
```bash
# Using venv
python -m venv venv

# Activate on Windows
venv\\Scripts\\activate

# Activate on macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Verify Installation
```bash
python -c "import pandas, numpy, sklearn, yfinance; print('All packages installed successfully!')"
```

## Configuration

1. Review `config/config.json` for project settings
2. Modify `config/stock_universe.json` to customize stock universe
3. Set up any required API keys (if using external data sources)

## Troubleshooting

### Common Issues

1. **Module Import Errors**: Ensure you're in the project root directory
2. **Permission Errors**: Check file/directory permissions
3. **Network Issues**: Verify internet connection for data downloads

### Getting Help

- Check documentation in `docs/` directory
- Review code comments and docstrings
- Contact team members for project-specific questions
"""
        
        self.create_file_safely("docs/INSTALLATION.md", installation_md)
        
        # Usage guide
        usage_md = """# Usage Guide

## Quick Start

```bash
# Run complete pipeline
python run_pipeline.py

# Run specific modules
python -m src.data.data_collector
python -m src.features.feature_engineering
python -m src.analysis.correlation_analysis
```

## Project Workflow

### 1. Data Collection
```python
from src.data.data_collector import DataCollector
from src.utils.config_loader import load_config

config = load_config()
collector = DataCollector(config)
data = collector.download_ohlcv_data(['AAPL', 'MSFT'], '2020-01-01')
```

### 2. Feature Engineering
```python
from src.features.feature_engineering import FeatureEngineer

engineer = FeatureEngineer(config)
features = engineer.create_technical_indicators(data)
```

### 3. Analysis
```python
from src.analysis.correlation_analysis import CorrelationAnalyzer

analyzer = CorrelationAnalyzer(config)
correlations = analyzer.calculate_correlation_matrix(features)
```

## Configuration

All configuration is managed through JSON files in the `config/` directory:

- `config.json`: Main project configuration
- `stock_universe.json`: Stock symbols by sector

## Results

Results are automatically saved to the `results/` directory:

- **Figures**: Visualizations and plots
- **Tables**: Statistical results and metrics  
- **Models**: Trained machine learning models
- **Reports**: Comprehensive HTML reports

## Notebooks

Jupyter notebooks in the `notebooks/` directory provide interactive analysis:

1. `01_data_exploration.ipynb`: Data exploration and quality assessment
2. `02_feature_analysis.ipynb`: Feature importance and selection
3. `03_correlation_analysis.ipynb`: Correlation and co-movement analysis
4. `04_clustering_analysis.ipynb`: Behavioral clustering
5. `05_model_experiments.ipynb`: Model training and evaluation
6. `06_results_summary.ipynb`: Final results and conclusions
"""
        
        self.create_file_safely("docs/USAGE.md", usage_md)
    
    def create_makefile(self) -> None:
        """Create Makefile for automation."""
        
        makefile_content = """# Stock Market Analytics - Makefile
# Team: Puru Saluja, Vasu Singh, Rupesh Sasmal

.PHONY: help install test clean data features analysis models pipeline reports

help:
	@echo "Stock Market Analytics - Available Commands:"
	@echo ""
	@echo "  install     Install dependencies"
	@echo "  test        Run unit tests" 
	@echo "  clean       Clean temporary files"
	@echo "  data        Run data collection"
	@echo "  features    Run feature engineering"
	@echo "  analysis    Run descriptive analysis"
	@echo "  models      Run predictive modeling"
	@echo "  pipeline    Run complete pipeline"
	@echo "  reports     Generate reports"
	@echo ""

install:
	pip install -r requirements.txt
	
test:
	python -m pytest tests/ -v --cov=src

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type f -name "*.tmp" -delete
	find . -type f -name "*.temp" -delete

data:
	python -m src.data.data_collector

features:  
	python -m src.features.feature_engineering

analysis:
	python -m src.analysis.correlation_analysis
	python -m src.analysis.clustering
	python -m src.analysis.outlier_detection

models:
	python -m src.models.classification
	python -m src.models.regression

pipeline:
	python run_pipeline.py

reports:
	python -m src.visualization.generate_reports

# Development commands
format:
	black src/ tests/
	
lint:
	flake8 src/ tests/

type-check:
	mypy src/

dev: format lint type-check test
"""
        
        self.create_file_safely("Makefile", makefile_content)
    
    def validate_structure(self) -> bool:
        """Validate the created project structure."""
        
        print("\n" + "="*70)
        print(" VALIDATING PROJECT STRUCTURE")
        print("="*70)
        
        required_dirs = [
            "config", "data", "src", "results", "tests", 
            "docs", "notebooks", "presentation", "paper"
        ]
        
        required_files = [
            "config/config.json", "config/stock_universe.json",
            "requirements.txt", "README.md", ".gitignore"
        ]
        
        missing_dirs = []
        missing_files = []
        
        # Check directories
        for directory in required_dirs:
            if not (self.base_path / directory).exists():
                missing_dirs.append(directory)
        
        # Check files  
        for file_path in required_files:
            if not (self.base_path / file_path).exists():
                missing_files.append(file_path)
        
        if missing_dirs:
            print(f"❌ Missing directories: {missing_dirs}")
            
        if missing_files:
            print(f"❌ Missing files: {missing_files}")
            
        if not missing_dirs and not missing_files:
            print("✅ All required directories and files present")
            return True
        else:
            return False
    
    def print_summary(self) -> None:
        """Print creation summary."""
        
        print("\n" + "="*70)
        print(" PROJECT STRUCTURE CREATION SUMMARY")
        print("="*70)
        
        print(f"\n📊 STATISTICS:")
        print(f"  • Directories created: {len(self.created_dirs)}")
        print(f"  • Files created: {len(self.created_files)}")
        print(f"  • Directories skipped: {len(self.skipped_dirs)}")
        print(f"  • Files skipped: {len(self.skipped_files)}")
        print(f"  • Errors: {len(self.errors)}")
        
        if self.errors:
            print(f"\n❌ ERRORS:")
            for error in self.errors:
                print(f"  • {error}")
        
        print(f"\n✅ SUCCESS!")
        print(f"Project structure created at: {self.base_path}")
        
        print(f"\n📋 NEXT STEPS:")
        print(f"  1. cd {self.base_path}")
        print(f"  2. pip install -r requirements.txt")
        print(f"  3. Review config/config.json")
        print(f"  4. Start implementing modules")
        print(f"  5. Run: python run_pipeline.py")
        
        print("\n" + "="*70)


def main():
    """Main function to create project structure."""
    
    print("\n🚀 STOCK MARKET ANALYTICS PROJECT STRUCTURE CREATOR")
    print("Team: Puru Saluja, Vasu Singh, Rupesh Sasmal")
    print("="*70)
    
    # Get base path from user or use current directory
    if len(sys.argv) > 1:
        base_path = sys.argv[1]
    else:
        base_path = input("Enter project directory (press Enter for current directory): ").strip()
        if not base_path:
            base_path = "."
    
    # Create project structure
    creator = ProjectStructureCreator(base_path)
    
    try:
        # Create all components
        creator.create_directories()
        creator.create_python_packages() 
        creator.create_config_files()
        creator.create_requirements_file()
        creator.create_main_files()
        creator.create_placeholder_source_files()
        creator.create_documentation_files()
        creator.create_makefile()
        
        # Validate and summarize
        creator.validate_structure()
        creator.print_summary()
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Setup failed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()