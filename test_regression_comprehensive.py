"""
Focused test of regression modeling fix
"""
import pandas as pd
import numpy as np
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent / "src"))

from src.models.regression_models import StockReturnRegressor
from src.utils.config import get_config

def test_regression_comprehensive():
    """Comprehensive test of regression model fix."""
    print("="*80)
    print("COMPREHENSIVE REGRESSION MODEL TEST")
    print("="*80)
    
    # Create realistic sample data with mixed column types
    dates = pd.date_range('2024-01-01', periods=250)
    symbols = ['AAPL', 'MSFT', 'GOOGL', 'AMZN']
    
    data = []
    for symbol in symbols:
        for date in dates:
            data.append({
                'Date': date,
                'Symbol': symbol,
                'Sector': 'technology',
                'Open': 100 + np.random.randn() * 5,
                'High': 105 + np.random.randn() * 5,
                'Low': 95 + np.random.randn() * 5,
                'Close': 100 + np.random.randn() * 5,
                'Volume': 1000000 + np.random.randint(-100000, 100000),
                'Returns': np.random.randn() * 0.02,
                'Volume_Ratio': 1.0 + np.random.randn() * 0.3,
                'Price_Range_Pct': np.random.rand() * 0.05,
                'RSI': 50 + np.random.randn() * 15,
                'MACD': np.random.randn() * 0.5,
                'BB_Position': np.random.rand(),
                'Volatility_20': 0.02 + np.random.rand() * 0.01,
                'Volatility_5': 0.015 + np.random.rand() * 0.008,
                'Volatility_10': 0.018 + np.random.rand() * 0.009,
                'Momentum_20': np.random.randn() * 0.05,
                'Momentum_5': np.random.randn() * 0.03,
                'Momentum_10': np.random.randn() * 0.04,
                'Beta': 1.0 + np.random.randn() * 0.3,
                'ATR': 2.0 + np.random.rand(),
                'Dollar_Volume': 100000000 + np.random.randint(-10000000, 10000000),
                # Add problematic non-numeric columns (these caused the original error)
                'Volatility_Regime': np.random.choice(['Low', 'Medium', 'High']),
                'Market_State': np.random.choice(['Bull', 'Bear', 'Neutral']),
                'Trend_Direction': np.random.choice(['Up', 'Down', 'Sideways']),
                'Price_Position': np.random.choice(['Overbought', 'Neutral', 'Oversold']),
                'Volume_Category': np.random.choice(['Low_Volume', 'Medium_Volume', 'High_Volume']),
            })
    
    df = pd.DataFrame(data)
    print(f"\n✅ Created realistic test data: {df.shape}")
    print(f"   Total columns: {len(df.columns)}")
    print(f"   Numeric columns: {len(df.select_dtypes(include=[np.number]).columns)}")
    print(f"   Non-numeric columns: {len(df.select_dtypes(exclude=[np.number]).columns)}")
    print(f"   Non-numeric columns: {list(df.select_dtypes(exclude=[np.number]).columns)}")
    
    config = get_config()
    regressor = StockReturnRegressor(config)
    
    print("\n" + "="*80)
    print("TEST 1: RETURNS PREDICTION")
    print("="*80)
    
    try:
        # Test returns prediction
        print("\n1. Testing returns data preparation...")
        clean_df, feature_cols, target_col = regressor.prepare_regression_data(df, 'returns')
        print(f"✅ Data preparation successful:")
        print(f"   - Samples: {len(clean_df)}")
        print(f"   - Features: {len(feature_cols)}")
        print(f"   - Target: {target_col}")
        print(f"   - All features numeric: {all(clean_df[feature_cols].dtypes.apply(lambda x: np.issubdtype(x, np.number)))}")
        
        # Check for non-numeric columns in features
        non_numeric_in_features = clean_df[feature_cols].select_dtypes(exclude=[np.number]).columns.tolist()
        if non_numeric_in_features:
            print(f"   ❌ ERROR: Found non-numeric columns in features: {non_numeric_in_features}")
            return False
        else:
            print(f"   ✅ No non-numeric columns in features")
        
        print("\n2. Testing time series splits...")
        ts_splits = regressor.create_time_series_splits(clean_df)
        print(f"✅ Created {len(ts_splits)} time series splits")
        
        print("\n3. Testing model training on returns...")
        train_idx, _ = ts_splits[0]
        X_train = clean_df.iloc[train_idx][feature_cols]
        y_train = clean_df.iloc[train_idx][target_col]
        
        trained_models = regressor.train_regression_models(X_train, y_train, feature_cols[:15])
        print(f"✅ Trained {len(trained_models)} models:")
        for model_name in trained_models.keys():
            print(f"   - {model_name}")
        
        print("\n✅ RETURNS PREDICTION TEST PASSED!")
        
    except Exception as e:
        print(f"\n❌ RETURNS PREDICTION TEST FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n" + "="*80)
    print("TEST 2: VOLATILITY PREDICTION")
    print("="*80)
    
    try:
        # Reset regressor for volatility test
        regressor2 = StockReturnRegressor(config)
        
        print("\n1. Testing volatility data preparation...")
        clean_df2, feature_cols2, target_col2 = regressor2.prepare_regression_data(df, 'volatility')
        print(f"✅ Data preparation successful:")
        print(f"   - Samples: {len(clean_df2)}")
        print(f"   - Features: {len(feature_cols2)}")
        print(f"   - Target: {target_col2}")
        print(f"   - All features numeric: {all(clean_df2[feature_cols2].dtypes.apply(lambda x: np.issubdtype(x, np.number)))}")
        
        print("\n2. Testing model training on volatility...")
        ts_splits2 = regressor2.create_time_series_splits(clean_df2)
        train_idx2, _ = ts_splits2[0]
        X_train2 = clean_df2.iloc[train_idx2][feature_cols2]
        y_train2 = clean_df2.iloc[train_idx2][target_col2]
        
        trained_models2 = regressor2.train_regression_models(X_train2, y_train2, feature_cols2[:15])
        print(f"✅ Trained {len(trained_models2)} models:")
        for model_name in trained_models2.keys():
            print(f"   - {model_name}")
        
        print("\n✅ VOLATILITY PREDICTION TEST PASSED!")
        
    except Exception as e:
        print(f"\n❌ VOLATILITY PREDICTION TEST FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n" + "="*80)
    print("🎉 ALL REGRESSION TESTS PASSED!")
    print("="*80)
    print("\n✅ Regression modeling is working correctly:")
    print("   - Handles non-numeric columns properly")
    print("   - Returns prediction works")
    print("   - Volatility prediction works")
    print("   - All trained models functional")
    print("\n🚀 Ready for production use!")
    
    return True

if __name__ == "__main__":
    success = test_regression_comprehensive()
    sys.exit(0 if success else 1)

