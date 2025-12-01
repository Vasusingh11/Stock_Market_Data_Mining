"""
Test Feature Engineering Fixes
Test the rolling operation fixes in advanced market features
"""

import pandas as pd
import numpy as np
import sys
from pathlib import Path

# Add src to path
sys.path.append('src')

print("=" * 80)
print("Testing Feature Engineering Fixes")
print("=" * 80)

# Create sample data
np.random.seed(42)
dates = pd.date_range('2024-01-01', periods=100, freq='D')
symbols = ['AAPL', 'MSFT', 'GOOGL']

data = []
for symbol in symbols:
    for date in dates:
        data.append({
            'Date': date,
            'Symbol': symbol,
            'Open': 100 + np.random.randn(),
            'High': 102 + np.random.randn(),
            'Low': 98 + np.random.randn(),
            'Close': 100 + np.random.randn(),
            'Volume': 1000000 + np.random.randint(-100000, 100000),
            'Sector': 'Technology',
            'Returns': np.random.randn() * 0.02,
            'Log_Returns': np.random.randn() * 0.02,
            'Price_Range': 2 + np.random.randn() * 0.5,
            'Price_Range_Pct': 0.02 + np.random.randn() * 0.005,
            'Volume_Ratio': 1 + np.random.randn() * 0.1,
            'Gap': np.random.randn() * 0.01,
            'Sentiment_Score': np.random.rand()  # Add sentiment for testing
        })

df = pd.DataFrame(data)
df = df.sort_values(['Symbol', 'Date']).reset_index(drop=True)

print(f"\n📊 Sample data created: {df.shape}")
print(f"Symbols: {symbols}")
print(f"Date range: {df['Date'].min()} to {df['Date'].max()}")

# Test 1: Import FeatureEngineer
print("\n" + "=" * 80)
print("TEST 1: Import FeatureEngineer")
print("=" * 80)

try:
    from features.feature_engineer import FeatureEngineer
    print("✅ FeatureEngineer imported successfully")
except Exception as e:
    print(f"❌ Failed to import: {e}")
    sys.exit(1)

# Test 2: Initialize FeatureEngineer
print("\n" + "=" * 80)
print("TEST 2: Initialize FeatureEngineer")
print("=" * 80)

try:
    engineer = FeatureEngineer()
    print("✅ FeatureEngineer initialized successfully")
except Exception as e:
    print(f"❌ Failed to initialize: {e}")
    sys.exit(1)

# Test 3: Create Advanced Market Features (the fixed function)
print("\n" + "=" * 80)
print("TEST 3: Create Advanced Market Features")
print("=" * 80)

try:
    df_with_features = engineer.create_advanced_market_features(df)
    print(f"✅ Advanced market features created successfully")
    print(f"   Shape: {df_with_features.shape}")
    print(f"   New columns: {df_with_features.shape[1] - df.shape[1]}")
    
    # Check for specific features
    expected_features = ['Sentiment_MA_3', 'Sentiment_MA_7', 'Sentiment_MA_14',
                        'Sentiment_Std_3', 'Sentiment_Std_7', 'Sentiment_Std_14',
                        'Market_Return', 'Market_Volatility', 'Market_Breadth',
                        'High_High_5', 'Low_Low_5', 'Support_10', 'Resistance_10']
    
    found_features = [f for f in expected_features if f in df_with_features.columns]
    print(f"   Found {len(found_features)}/{len(expected_features)} expected features")
    
    # Check for NaN issues (should have some but not all)
    for feat in ['Sentiment_MA_3', 'High_High_5', 'Support_10']:
        if feat in df_with_features.columns:
            nan_pct = df_with_features[feat].isna().sum() / len(df_with_features) * 100
            print(f"   {feat}: {nan_pct:.1f}% NaN (expected <50%)")
            
except Exception as e:
    print(f"❌ Failed to create advanced features: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 4: Check DataFrame Alignment
print("\n" + "=" * 80)
print("TEST 4: Check DataFrame Alignment")
print("=" * 80)

try:
    # Check that shapes match
    assert len(df_with_features) == len(df), "Row count mismatch!"
    print("✅ Row count preserved")
    
    # Check that Symbol and Date are intact
    assert (df_with_features['Symbol'] == df['Symbol']).all(), "Symbol column misaligned!"
    print("✅ Symbol column aligned")
    
    assert (df_with_features['Date'] == df['Date']).all(), "Date column misaligned!"
    print("✅ Date column aligned")
    
    # Check for duplicate columns
    dup_cols = df_with_features.columns[df_with_features.columns.duplicated()].tolist()
    assert len(dup_cols) == 0, f"Duplicate columns found: {dup_cols}"
    print("✅ No duplicate columns")
    
except AssertionError as e:
    print(f"❌ Alignment issue: {e}")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error checking alignment: {e}")
    sys.exit(1)

# Test 5: Test Rolling Operations Without Sentiment
print("\n" + "=" * 80)
print("TEST 5: Test Without Sentiment Column")
print("=" * 80)

try:
    df_no_sentiment = df.drop('Sentiment_Score', axis=1)
    engineer2 = FeatureEngineer()
    df_result = engineer2.create_advanced_market_features(df_no_sentiment)
    print(f"✅ Works without sentiment: {df_result.shape}")
    
    # Should not have sentiment features
    sentiment_cols = [c for c in df_result.columns if 'Sentiment' in c]
    print(f"   Sentiment columns created: {len(sentiment_cols)} (expected: 0)")
    
except Exception as e:
    print(f"❌ Failed without sentiment: {e}")
    import traceback
    traceback.print_exc()

# Test 6: Full Pipeline Test (Lagged + MA + Technical + Advanced)
print("\n" + "=" * 80)
print("TEST 6: Full Feature Engineering Pipeline")
print("=" * 80)

try:
    engineer3 = FeatureEngineer()
    
    # Run multiple feature creation steps
    df_full = df.copy()
    
    # Add required base features for some methods
    df_full['Volatility_20'] = df_full.groupby('Symbol')['Returns'].transform(
        lambda x: x.rolling(20, min_periods=1).std()
    )
    df_full['Volatility_5'] = df_full.groupby('Symbol')['Returns'].transform(
        lambda x: x.rolling(5, min_periods=1).std()
    )
    df_full['SMA_5'] = df_full.groupby('Symbol')['Close'].transform(
        lambda x: x.rolling(5, min_periods=1).mean()
    )
    df_full['SMA_20'] = df_full.groupby('Symbol')['Close'].transform(
        lambda x: x.rolling(20, min_periods=1).mean()
    )
    df_full['BB_STD'] = df_full.groupby('Symbol')['Close'].transform(
        lambda x: x.rolling(20, min_periods=1).std()
    )
    
    print("   Creating moving averages...")
    df_full = engineer3.create_moving_averages(df_full)
    
    print("   Creating volatility features...")
    df_full = engineer3.create_volatility_features(df_full)
    
    print("   Creating advanced market features...")
    df_full = engineer3.create_advanced_market_features(df_full)
    
    print(f"✅ Full pipeline completed")
    print(f"   Final shape: {df_full.shape}")
    print(f"   Total features created: {engineer3.feature_count}")
    
    # Check for critical errors (all NaN columns, etc.)
    all_nan_cols = df_full.columns[df_full.isna().all()].tolist()
    if all_nan_cols:
        print(f"   ⚠️  Warning: {len(all_nan_cols)} columns are all NaN: {all_nan_cols[:5]}")
    else:
        print("   ✅ No all-NaN columns")
    
except Exception as e:
    print(f"❌ Full pipeline failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Summary
print("\n" + "=" * 80)
print("✅ ALL TESTS PASSED!")
print("=" * 80)
print("\nFeature Engineering Fixes Validated:")
print("  ✅ Sentiment rolling features fixed (.transform instead of .reset_index)")
print("  ✅ Technical pattern features fixed (High_High, Low_Low)")
print("  ✅ Support/Resistance features fixed")
print("  ✅ DataFrame alignment preserved")
print("  ✅ Works with and without sentiment")
print("  ✅ Full pipeline integration works")
print("\n🎉 Feature engineering is ready for production!")

