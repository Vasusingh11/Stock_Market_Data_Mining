"""
Quick test of classification and regression model fixes
"""
import pandas as pd
import numpy as np
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent / "src"))

from src.models.classification_models import StockDirectionClassifier
from src.models.regression_models import StockReturnRegressor
from src.utils.config import get_config

def test_classification_fix():
    """Test the classification model fix."""
    print("="*80)
    print("Testing Classification Model Fix")
    print("="*80)
    
    # Create sample data with numeric AND non-numeric columns
    dates = pd.date_range('2024-01-01', periods=200)
    symbols = ['AAPL', 'MSFT', 'GOOGL']
    
    data = []
    for symbol in symbols:
        for date in dates:
            data.append({
                'Date': date,
                'Symbol': symbol,
                'Sector': 'technology',
                'Open': 100 + np.random.randn(),
                'High': 105 + np.random.randn(),
                'Low': 95 + np.random.randn(),
                'Close': 100 + np.random.randn(),
                'Volume': 1000000 + np.random.randint(-100000, 100000),
                'Returns': np.random.randn() * 0.02,
                'Volume_Ratio': 1.0 + np.random.randn() * 0.3,
                'RSI': 50 + np.random.randn() * 15,
                'MACD': np.random.randn() * 0.5,
                'BB_Position': np.random.rand(),
                'Volatility_20': 0.02 + np.random.rand() * 0.01,
                'Momentum_20': np.random.randn() * 0.05,
                'Beta': 1.0 + np.random.randn() * 0.3,
                # Add problematic non-numeric columns
                'Volatility_Regime': np.random.choice(['Low', 'Medium', 'High']),
                'Market_State': np.random.choice(['Bull', 'Bear', 'Neutral']),
                'Trend_Direction': np.random.choice(['Up', 'Down', 'Sideways']),
            })
    
    df = pd.DataFrame(data)
    print(f"✅ Created sample data: {df.shape}")
    print(f"   Numeric columns: {len(df.select_dtypes(include=[np.number]).columns)}")
    print(f"   Non-numeric columns: {len(df.select_dtypes(exclude=[np.number]).columns)}")
    
    # Initialize classifier
    config = get_config()
    classifier = StockDirectionClassifier(config)
    
    try:
        # Test data preparation - this was failing before
        print("\n1. Testing classification data preparation...")
        clean_df, feature_cols, target_col = classifier.prepare_classification_data(df)
        print(f"✅ Data preparation: {len(clean_df)} samples, {len(feature_cols)} features")
        print(f"   Features are all numeric: {all(clean_df[feature_cols].dtypes.apply(lambda x: np.issubdtype(x, np.number)))}")
        
        # Test feature selection
        print("\n2. Testing feature selection...")
        X_train = clean_df.iloc[:400][feature_cols]
        y_train = clean_df.iloc[:400][target_col]
        selected_features = classifier.select_features(X_train, y_train, method='rf_importance', k=10)
        print(f"✅ Feature selection: {len(selected_features)} features selected")
        
        # Test model training
        print("\n3. Testing model training...")
        trained_models = classifier.train_classification_models(X_train, y_train, selected_features)
        print(f"✅ Model training: {len(trained_models)} models trained")
        
        print("\n" + "="*80)
        print("🎉 CLASSIFICATION MODEL FIX PASSED!")
        print("="*80)
        return True
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_regression_fix():
    """Test the regression model fix."""
    print("\n" + "="*80)
    print("Testing Regression Model Fix")
    print("="*80)
    
    # Create sample data with numeric AND non-numeric columns
    dates = pd.date_range('2024-01-01', periods=200)
    symbols = ['AAPL', 'MSFT', 'GOOGL']
    
    data = []
    for symbol in symbols:
        for date in dates:
            data.append({
                'Date': date,
                'Symbol': symbol,
                'Sector': 'technology',
                'Open': 100 + np.random.randn(),
                'High': 105 + np.random.randn(),
                'Low': 95 + np.random.randn(),
                'Close': 100 + np.random.randn(),
                'Volume': 1000000 + np.random.randint(-100000, 100000),
                'Returns': np.random.randn() * 0.02,
                'Volume_Ratio': 1.0 + np.random.randn() * 0.3,
                'RSI': 50 + np.random.randn() * 15,
                'MACD': np.random.randn() * 0.5,
                'BB_Position': np.random.rand(),
                'Volatility_20': 0.02 + np.random.rand() * 0.01,
                'Momentum_20': np.random.randn() * 0.05,
                'Beta': 1.0 + np.random.randn() * 0.3,
                # Add problematic non-numeric columns
                'Volatility_Regime': np.random.choice(['Low', 'Medium', 'High']),
                'Market_State': np.random.choice(['Bull', 'Bear', 'Neutral']),
            })
    
    df = pd.DataFrame(data)
    print(f"✅ Created sample data: {df.shape}")
    
    # Initialize regressor
    config = get_config()
    regressor = StockReturnRegressor(config)
    
    try:
        # Test data preparation - this was failing before
        print("\n1. Testing regression data preparation...")
        clean_df, feature_cols, target_col = regressor.prepare_regression_data(df, 'returns')
        print(f"✅ Data preparation: {len(clean_df)} samples, {len(feature_cols)} features")
        print(f"   Features are all numeric: {all(clean_df[feature_cols].dtypes.apply(lambda x: np.issubdtype(x, np.number)))}")
        
        # Test model training
        print("\n2. Testing model training...")
        X_train = clean_df.iloc[:400][feature_cols]
        y_train = clean_df.iloc[:400][target_col]
        trained_models = regressor.train_regression_models(X_train, y_train, feature_cols[:10])
        print(f"✅ Model training: {len(trained_models)} models trained")
        
        print("\n" + "="*80)
        print("🎉 REGRESSION MODEL FIX PASSED!")
        print("="*80)
        return True
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success_classification = test_classification_fix()
    success_regression = test_regression_fix()
    
    print("\n" + "="*80)
    if success_classification and success_regression:
        print("🎉 ALL TESTS PASSED - Models Fixed!")
    else:
        print("❌ SOME TESTS FAILED")
    print("="*80)
    
    sys.exit(0 if (success_classification and success_regression) else 1)

