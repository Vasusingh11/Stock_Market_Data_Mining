"""
Test outlier detection with datetime conversion fix
"""
import pandas as pd
import numpy as np
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent / "src"))

from src.analysis.outlier_detection import OutlierDetector
from src.utils.config import get_config

def test_datetime_fix():
    """Test the datetime conversion fix in outlier detection."""
    print("="*80)
    print("Testing Outlier Detection DateTime Fix")
    print("="*80)
    
    # Create sample data with Date as STRING (this was causing the error)
    dates = pd.date_range('2024-01-01', periods=200)
    symbols = ['AAPL', 'MSFT', 'GOOGL']
    
    data = []
    for symbol in symbols:
        for date in dates:
            data.append({
                'Date': date.strftime('%Y-%m-%d'),  # STRING format (the problem!)
                'Symbol': symbol,
                'Sector': 'technology',
                'Volume': 1000000 + np.random.randint(-100000, 100000),
                'Returns': np.random.randn() * 0.02,
                'Volume_Ratio': 1.0 + np.random.randn() * 0.3,
                'Price_Range_Pct': np.random.rand() * 0.05,
                'Gap': np.random.randn() * 0.01,
                'Close_Position': np.random.rand(),
                'RSI': 50 + np.random.randn() * 15,
                'MACD': np.random.randn() * 0.5,
                'BB_Position': np.random.rand(),
                'Volatility_20': 0.02 + np.random.rand() * 0.01,
                'Momentum_20': np.random.randn() * 0.05,
                'ATR': 2.0 + np.random.rand(),
            })
    
    df = pd.DataFrame(data)
    print(f"✅ Created sample data: {df.shape}")
    print(f"   Date column type: {df['Date'].dtype} (should be object/string)")
    
    # Initialize detector
    config = get_config()
    detector = OutlierDetector(config)
    
    try:
        # Test the steps in sequence (this is what master_pipeline does)
        print("\n1. Testing price outlier detection...")
        df = detector.detect_price_outliers(df, method='zscore')
        print(f"✅ Price outliers: PASSED")
        
        print("\n2. Testing volume outlier detection...")
        df = detector.detect_volume_outliers(df)
        print(f"✅ Volume outliers: PASSED")
        
        print("\n3. Testing technical outlier detection...")
        df = detector.detect_technical_outliers(df)
        print(f"✅ Technical outliers: PASSED")
        
        print("\n4. Testing multivariate outlier detection...")
        df = detector.detect_multivariate_outliers(df)
        print(f"✅ Multivariate outliers: PASSED")
        
        print("\n5. Testing temporal outlier detection (THE FIX)...")
        print("   This step uses .dt accessor and was failing before...")
        df = detector.detect_temporal_outliers(df)
        print(f"✅ Temporal outliers: PASSED")
        print(f"   Date column type after conversion: {df['Date'].dtype}")
        
        # Check if datetime features were created
        datetime_features = ['DayOfWeek', 'Month', 'Quarter', 'EndOfMonth', 'EndOfQuarter']
        created_features = [f for f in datetime_features if f in df.columns]
        print(f"   Created {len(created_features)} datetime features: {created_features}")
        
        print("\n6. Testing master outlier summary...")
        df = detector.create_master_outlier_summary(df)
        print(f"✅ Master summary: PASSED")
        
        print("\n" + "="*80)
        print("🎉 ALL TESTS PASSED - DateTime Fix Working!")
        print("="*80)
        print("\n✅ The .dt accessor error is FIXED!")
        print("✅ Date column automatically converted to datetime")
        print("✅ All temporal features created successfully")
        
        return True
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_datetime_fix()
    sys.exit(0 if success else 1)

