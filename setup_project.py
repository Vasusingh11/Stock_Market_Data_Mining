"""
PROJECT DIRECTORY STRUCTURE SETUP SCRIPT

This script creates the complete directory structure for the
Stock Market Analytics project.

Team: Puru Saluja, Vasu Singh (Rupesh's tasks redistributed)
Date: December 2024
"""

import os
import json
from pathlib import Path

def create_directory_structure():
    """Create complete project directory structure."""
    
    print("="*70)
    print(" CREATING PROJECT DIRECTORY STRUCTURE")
    print("="*70)
    print()
    
    # Main project structure
    directories = [
        # Root directories
        "config",
        "data/raw",
        "data/processed",
        "data/external",
        "src",
        "src/data",
        "src/features",
        "src/models",
        "src/visualization",
        "src/analysis",
        "src/utils",
        "notebooks",
        "results/figures",
        "results/tables",
        "results/models",
        "results/reports",
        "tests",
        "docs",
        "presentation",
        "paper"
    ]
    
    # Create all directories
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✓ Created: {directory}/")
    
    print()
    print("="*70)
    print(" DIRECTORY STRUCTURE CREATED SUCCESSFULLY")
    print("="*70)
    print()
    
    # Create __init__.py files for Python packages
    init_files = [
        "src/__init__.py",
        "src/data/__init__.py",
        "src/features/__init__.py",
        "src/models/__init__.py",
        "src/visualization/__init__.py",
        "src/analysis/__init__.py",
        "src/utils/__init__.py",
        "tests/__init__.py"
    ]
    
    for init_file in init_files:
        Path(init_file).touch()
        print(f"✓ Created: {init_file}")
    
    print()
    
    return directories


def create_config_files():
    """Create configuration files."""
    
    print("="*70)
    print(" CREATING CONFIGURATION FILES")
    print("="*70)
    print()
    
    # 1. Main configuration file
    config = {
        "project": {
            "name": "Stock Market Analytics",
            "team": ["Puru Saluja", "Vasu Singh"],
            "version": "1.0.0",
            "description": "Descriptive and Predictive Data Mining for Stock Markets"
        },
        "data": {
            "start_date": "2020-01-01",
            "end_date": None,
            "update_frequency": "daily",
            "min_data_points": 100,
            "min_quality_score": 70
        },
        "features": {
            "lag_periods": [1, 2, 3, 5, 10],
            "ma_windows": [5, 10, 20, 50],
            "technical_indicators": ["rsi", "macd", "bollinger_bands", "atr"],
            "volume_windows": [5, 10, 20],
            "volatility_windows": [5, 10, 20]
        },
        "models": {
            "classification": {
                "algorithms": ["random_forest", "gradient_boosting", "logistic_regression"],
                "cv_splits": 5,
                "random_state": 42
            },
            "regression": {
                "algorithms": ["random_forest", "ridge", "gradient_boosting"],
                "cv_splits": 5,
                "random_state": 42
            }
        },
        "analysis": {
            "correlation_threshold": 0.7,
            "basket_threshold": 0.6,
            "outlier_contamination": 0.05,
            "n_clusters": 4
        },
        "output": {
            "figure_format": "png",
            "figure_dpi": 300,
            "table_format": "csv"
        }
    }
    
    with open("config/config.json", "w") as f:
        json.dump(config, f, indent=2)
    print("✓ Created: config/config.json")
    
    # 2. Stock universe configuration
    stock_universe = {
        "etfs": ["SPY", "QQQ", "IWM", "XLE", "XLF", "VTI"],
        "technology": ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META", "NFLX", "CRM", "ADBE"],
        "financials": ["JPM", "BAC", "WFC", "GS", "MS", "C", "USB", "PNC", "TFC", "BK"],
        "energy": ["XOM", "CVX", "COP", "EOG", "SLB", "PSX", "VLO", "MPC", "OKE", "KMI"],
        "healthcare": ["JNJ", "PFE", "UNH", "ABBV", "MRK", "TMO", "DHR", "LLY", "AMGN", "GILD"],
        "consumer": ["PG", "KO", "PEP", "WMT", "COST", "CL", "KHC", "GIS", "MDLZ", "KR"],
        "industrials": ["BA", "CAT", "GE", "MMM", "HON", "UPS", "RTX", "LMT", "DE", "EMR"]
    }
    
    with open("config/stock_universe.json", "w") as f:
        json.dump(stock_universe, f, indent=2)
    print("✓ Created: config/stock_universe.json")
    
    print()


def create_requirements_file():
    """Create requirements.txt file."""
    
    print("="*70)
    print(" CREATING REQUIREMENTS FILE")
    print("="*70)
    print()
    
    requirements = """# Stock Market Analytics - Requirements
# Install: pip install -r requirements.txt

# Core Data Processing
pandas>=1.5.0
numpy>=1.23.0
scipy>=1.9.0

# Data Collection
yfinance>=0.2.0
requests>=2.28.0

# Machine Learning
scikit-learn>=1.2.0

# Visualization
matplotlib>=3.6.0
seaborn>=0.12.0
plotly>=5.11.0

# Statistical Analysis
statsmodels>=0.13.0

# Utilities
tqdm>=4.64.0
python-dateutil>=2.8.0

# Testing (optional)
pytest>=7.2.0
pytest-cov>=4.0.0

# Notebook support (optional)
jupyter>=1.0.0
ipykernel>=6.19.0

# Documentation (optional)
sphinx>=5.3.0
"""
    
    with open("requirements.txt", "w") as f:
        f.write(requirements)
    print("✓ Created: requirements.txt")
    print()


def create_readme():
    """Create README.md file."""
    
    print("="*70)
    print(" CREATING README FILE")
    print("="*70)
    print()
    
    readme_content = """# Stock Market Analytics Using Descriptive and Predictive Data Mining

**Team Members:** Puru Saluja, Vasu Singh  
**Course:** Data Mining  
**Institution:** [Your University]

## Project Overview

This project implements a comprehensive data mining framework combining descriptive pattern discovery with predictive modeling for stock market analysis.

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the complete pipeline
python run_pipeline.py

# 3. View results
# Check results/ directory for all outputs
```

## Project Structure

```
stock-market-analytics/
├── config/              # Configuration files
├── data/               # Data storage
│   ├── raw/           # Raw downloaded data
│   ├── processed/     # Processed data
│   └── external/      # External data sources
├── src/               # Source code
│   ├── data/         # Data collection & processing
│   ├── features/     # Feature engineering
│   ├── models/       # Predictive models
│   ├── analysis/     # Descriptive analysis
│   ├── visualization/ # Plotting functions
│   └── utils/        # Utility functions
├── notebooks/         # Jupyter notebooks
├── results/          # All outputs
│   ├── figures/     # Visualizations
│   ├── tables/      # Result tables
│   ├── models/      # Trained models
│   └── reports/     # Generated reports
├── tests/            # Unit tests
├── docs/             # Documentation
├── presentation/     # Presentation materials
├── paper/           # IEEE format paper
└── run_pipeline.py  # Main execution script
```

## Team Responsibilities

### Puru Saluja
- Data collection and cleaning
- Feature engineering
- Predictive modeling (classification & regression)
- Model evaluation

### Vasu Singh
- Data quality assurance
- Correlation and association analysis
- Behavioral clustering
- Outlier detection
- Visualization

## Documentation

- [Installation Guide](docs/INSTALLATION.md)
- [Usage Guide](docs/USAGE.md)
- [API Documentation](docs/API.md)
- [Results Interpretation](docs/RESULTS.md)

## License

Educational Project - Data Mining Course
"""
    
    with open("README.md", "w") as f:
        f.write(readme_content)
    print("✓ Created: README.md")
    print()


def create_gitignore():
    """Create .gitignore file."""
    
    gitignore_content = """# Python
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

# Data
data/raw/*.csv
data/processed/*.csv
*.pkl
*.pickle

# Results (keep structure, ignore files)
results/figures/*.png
results/figures/*.jpg
results/tables/*.csv
results/models/*.pkl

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

# Temporary files
*.tmp
*.temp
"""
    
    with open(".gitignore", "w") as f:
        f.write(gitignore_content)
    print("✓ Created: .gitignore")
    print()


def create_directory_map():
    """Create a visual directory map."""
    
    print("="*70)
    print(" PROJECT DIRECTORY MAP")
    print("="*70)
    print("""
stock-market-analytics/
│
├── 📁 config/                          # Configuration files
│   ├── config.json                    # Main configuration
│   └── stock_universe.json            # Stock lists by sector
│
├── 📁 data/                            # Data storage
│   ├── 📁 raw/                        # Raw OHLCV data
│   ├── 📁 processed/                  # Engineered features
│   └── 📁 external/                   # News, sentiment data
│
├── 📁 src/                             # Source code
│   ├── 📁 data/                       # Data collection (Puru & Vasu)
│   │   ├── download_data.py          # Fetch OHLCV data
│   │   ├── data_validator.py         # Quality checks
│   │   └── data_cleaner.py           # Clean missing values
│   │
│   ├── 📁 features/                   # Feature engineering (Puru)
│   │   ├── technical_indicators.py   # RSI, MACD, Bollinger
│   │   ├── lagged_features.py        # Create lags
│   │   └── feature_engineering.py    # Master feature builder
│   │
│   ├── 📁 models/                     # Predictive models (Puru)
│   │   ├── classification.py         # Direction prediction
│   │   ├── regression.py             # Return/volatility prediction
│   │   └── model_evaluation.py       # Performance metrics
│   │
│   ├── 📁 analysis/                   # Descriptive analysis (Vasu)
│   │   ├── correlation_analysis.py   # Co-movement detection
│   │   ├── clustering.py             # Behavioral clustering
│   │   └── outlier_detection.py      # Anomaly detection
│   │
│   ├── 📁 visualization/              # Plotting (Vasu)
│   │   ├── plot_correlations.py      # Heatmaps
│   │   ├── plot_clusters.py          # Cluster visualizations
│   │   └── plot_models.py            # Model performance
│   │
│   └── 📁 utils/                      # Utilities (Both)
│       ├── config_loader.py          # Load configurations
│       ├── logger.py                 # Logging setup
│       └── helpers.py                # Helper functions
│
├── 📁 notebooks/                       # Jupyter notebooks
│   ├── 01_data_exploration.ipynb     # EDA
│   ├── 02_feature_analysis.ipynb     # Feature importance
│   └── 03_model_experiments.ipynb    # Model testing
│
├── 📁 results/                         # All outputs
│   ├── 📁 figures/                    # Visualizations
│   ├── 📁 tables/                     # CSV results
│   ├── 📁 models/                     # Saved models
│   └── 📁 reports/                    # Generated reports
│
├── 📁 tests/                           # Unit tests
│   ├── test_data.py                  # Test data functions
│   ├── test_features.py              # Test features
│   └── test_models.py                # Test models
│
├── 📁 docs/                            # Documentation
│   ├── INSTALLATION.md               # Setup guide
│   ├── USAGE.md                      # How to run
│   └── API.md                        # Code documentation
│
├── 📁 presentation/                    # Presentation materials
│   └── slides.pptx                   # PowerPoint slides
│
├── 📁 paper/                           # IEEE paper
│   ├── paper.tex                     # LaTeX source
│   └── references.bib                # Bibliography
│
├── run_pipeline.py                     # Main execution script
├── requirements.txt                    # Python dependencies
├── README.md                          # Project overview
└── .gitignore                         # Git ignore rules

""")
    print("="*70)


def print_next_steps():
    """Print next steps for the user."""
    
    print("\n" + "="*70)
    print(" SETUP COMPLETE - NEXT STEPS")
    print("="*70)
    print("""
✅ Directory structure created successfully!

📋 NEXT STEPS:

1. Install Dependencies:
   pip install -r requirements.txt

2. Review Configuration:
   - Check config/config.json
   - Modify config/stock_universe.json if needed

3. Place Code Files:
   I'll provide the complete code files in the next message.
   Each file will go in its designated location.

4. Run the Pipeline:
   python run_pipeline.py

5. Check Results:
   - Results will be in results/ directory
   - Figures in results/figures/
   - Tables in results/tables/

📊 FOR 100/100 GRADE:

The project structure includes:
✓ Modular, professional code organization
✓ Configuration management
✓ Comprehensive testing capability
✓ Documentation structure
✓ Version control ready
✓ Reproducible research framework
✓ Clear separation of concerns

This structure follows industry best practices and will
impress your instructors!

""")
    print("="*70)
    print()


def main():
    """Main function to create entire project structure."""
    
    print("\n")
    print("*"*70)
    print("*" + " "*68 + "*")
    print("*  STOCK MARKET ANALYTICS PROJECT - DIRECTORY STRUCTURE SETUP  *")
    print("*" + " "*68 + "*")
    print("*"*70)
    print("\n")
    
    # Create directory structure
    create_directory_structure()
    
    # Create configuration files
    create_config_files()
    
    # Create requirements file
    create_requirements_file()
    
    # Create README
    create_readme()
    
    # Create .gitignore
    create_gitignore()
    
    # Show directory map
    create_directory_map()
    
    # Print next steps
    print_next_steps()
    
    print("="*70)
    print(" ALL SETUP FILES CREATED SUCCESSFULLY!")
    print("="*70)
    print("\n✨ Your project structure is ready!")
    print("🚀 Ready to add the code files!\n")


if __name__ == "__main__":
    main()