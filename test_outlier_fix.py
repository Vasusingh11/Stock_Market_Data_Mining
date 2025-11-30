"""
Quick test of outlier detection fix
"""
import pandas as pd
import numpy as np
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent / "src"))

from src.analysis.outlier_detection import OutlierDetector
from src.utils.config import get_config

def test_outlier_detection_fix():
    """Test the outlier detection fix."""
    print("="*80)
    print("Testing Outlier Detection Fix")
    print("="*80)
    
    # Create sample data
    dates = pd.date_range('2024-01-01', periods=100)
    symbols = ['AAPL', 'MSFT', 'GOOGL']
    
    data = []
    for symbol in symbols:
        for date in dates:
            data.append({
                'Date': date,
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
    
    # Initialize detector
    config = get_config()
    detector = OutlierDetector(config)
    
    try:
        # Test price outliers
        print("\n1. Testing price outlier detection...")
        df = detector.detect_price_outliers(df, method='zscore')
        print(f"✅ Price outliers: {df.shape}")
        
        # Test volume outliers
        print("\n2. Testing volume outlier detection...")
        df = detector.detect_volume_outliers(df)
        print(f"✅ Volume outliers: {df.shape}")
        
        # Test technical outliers
        print("\n3. Testing technical outlier detection...")
        df = detector.detect_technical_outliers(df)
        print(f"✅ Technical outliers: {df.shape}")
        
        # Test multivariate outliers
        print("\n4. Testing multivariate outlier detection...")
        df = detector.detect_multivariate_outliers(df)
        print(f"✅ Multivariate outliers: {df.shape}")
        print(f"   Columns: {df.columns.tolist()[:10]}...")
        print(f"   Has Symbol column: {'Symbol' in df.columns}")
        
        # Test temporal outliers
        print("\n5. Testing temporal outlier detection...")
        df = detector.detect_temporal_outliers(df)
        print(f"✅ Temporal outliers: {df.shape}")
        
        # Test master summary
        print("\n6. Testing master outlier summary...")
        df = detector.create_master_outlier_summary(df)
        print(f"✅ Master summary: {df.shape}")
        
        print("\n" + "="*80)
        print("🎉 ALL TESTS PASSED - Outlier Detection Fixed!")
        print("="*80)
        return True
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_outlier_detection_fix()
    sys.exit(0 if success else 1)

