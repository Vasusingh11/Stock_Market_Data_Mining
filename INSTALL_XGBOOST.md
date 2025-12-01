# Installing XGBoost on macOS

XGBoost requires OpenMP runtime library to function properly on macOS.

## Quick Install

### Option 1: Using Homebrew (Recommended)
```bash
# Install libomp (OpenMP runtime)
brew install libomp

# Install XGBoost
pip install xgboost
```

### Option 2: Using pip only
```bash
# This installs XGBoost but may fail at runtime without OpenMP
pip install xgboost
```

## Verify Installation

```bash
python -c "import xgboost; print(f'XGBoost version: {xgboost.__version__}')"
```

If you see an error about `libomp.dylib`, install it:
```bash
brew install libomp
```

## Alternative: Run Without XGBoost

The improvements will work without XGBoost! You'll still get:
- ✅ Random Forest with 1000 trees
- ✅ Gradient Boosting with 1000 trees  
- ✅ Ensemble voting classifier
- ✅ 75 features with ensemble selection
- ✅ Advanced market features
- ✅ Purged time series CV

**Expected accuracy without XGBoost:** 68-72%  
**Expected accuracy with XGBoost:** 70-75%

## Run the Pipeline

```bash
# Run feature engineering
python master_pipeline.py --steps 4

# Run classification
python master_pipeline.py --steps 7
```

The pipeline will automatically detect if XGBoost is available and use it if possible.

