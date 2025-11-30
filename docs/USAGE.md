# Usage Guide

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
