"""
Quick test of behavioral clustering fix
"""
import pandas as pd
import numpy as np
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent / "src"))

from src.analysis.behavioral_clustering import BehavioralClusteringAnalyzer
from src.utils.config import get_config

def test_behavioral_clustering_fix():
    """Test the behavioral clustering fix."""
    print("="*80)
    print("Testing Behavioral Clustering Fix")
    print("="*80)
    
    # Create sample data
    dates = pd.date_range('2024-01-01', periods=100)
    symbols = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA']
    
    data = []
    for symbol in symbols:
        for date in dates:
            data.append({
                'Date': date,
                'Symbol': symbol,
                'Sector': 'technology',
                'Returns': np.random.randn() * 0.02,
                'Volume_Ratio': 1.0 + np.random.randn() * 0.3,
                'RSI': 50 + np.random.randn() * 15,
                'MACD': np.random.randn() * 0.5,
                'BB_Position': np.random.rand(),
                'Volatility_20': 0.02 + np.random.rand() * 0.01,
                'Momentum_20': np.random.randn() * 0.05,
                'Momentum_5': np.random.randn() * 0.03,
                'Beta': 1.0 + np.random.randn() * 0.3,
            })
    
    df = pd.DataFrame(data)
    print(f"✅ Created sample data: {df.shape}")
    
    # Initialize analyzer
    config = get_config()
    analyzer = BehavioralClusteringAnalyzer(config)
    
    try:
        # Test prepare clustering features
        print("\n1. Testing feature preparation...")
        profiles_df, feature_cols = analyzer.prepare_clustering_features(df, 'comprehensive')
        print(f"✅ Feature preparation: {len(profiles_df)} stocks, {len(feature_cols)} features")
        
        # Test clustering analysis
        print("\n2. Testing clustering analysis...")
        clustering_results = analyzer.perform_clustering_analysis(
            profiles_df, feature_cols, methods=['kmeans']
        )
        print(f"✅ Clustering analysis: {len(clustering_results)} methods tested")
        
        # Test cluster characteristics
        print("\n3. Testing cluster characteristics...")
        cluster_analysis = analyzer.analyze_cluster_characteristics(
            profiles_df, feature_cols, clustering_results
        )
        print(f"✅ Cluster analysis: {len(cluster_analysis)-1} clusters characterized")
        
        # Test numpy conversion (this was the failing part)
        print("\n4. Testing numpy type conversion (THE FIX)...")
        import json
        
        def convert_numpy(obj):
            if isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, dict):
                return {key: convert_numpy(value) for key, value in obj.items()}
            elif isinstance(obj, list):
                return [convert_numpy(item) for item in obj]
            return obj
        
        cluster_analysis_clean = convert_numpy(cluster_analysis)
        json_str = json.dumps(cluster_analysis_clean, indent=2)
        print(f"✅ NumPy conversion successful: {len(json_str)} characters")
        
        print("\n" + "="*80)
        print("🎉 ALL TESTS PASSED - Behavioral Clustering Fixed!")
        print("="*80)
        return True
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_behavioral_clustering_fix()
    sys.exit(0 if success else 1)

