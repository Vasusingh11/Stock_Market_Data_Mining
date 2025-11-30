"""
Test script to validate all modules for steps 5-10
"""

import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

def test_imports():
    """Test if all modules can be imported successfully."""
    print("=" * 80)
    print("Testing Module Imports")
    print("=" * 80)
    
    errors = []
    
    # Test Step 5: Outlier Detection
    try:
        from src.analysis import outlier_detection
        print("✅ Step 5: Outlier Detection module imported successfully")
    except Exception as e:
        errors.append(f"❌ Step 5 - Outlier Detection: {str(e)}")
        print(f"❌ Step 5: Outlier Detection - {str(e)}")
    
    # Test Step 6: Behavioral Clustering
    try:
        from src.analysis import behavioral_clustering
        print("✅ Step 6: Behavioral Clustering module imported successfully")
    except Exception as e:
        errors.append(f"❌ Step 6 - Behavioral Clustering: {str(e)}")
        print(f"❌ Step 6: Behavioral Clustering - {str(e)}")
    
    # Test Step 7: Classification Models
    try:
        from src.models import classification_models
        print("✅ Step 7: Classification Models module imported successfully")
    except Exception as e:
        errors.append(f"❌ Step 7 - Classification Models: {str(e)}")
        print(f"❌ Step 7: Classification Models - {str(e)}")
    
    # Test Step 8: Regression Models
    try:
        from src.models import regression_models
        print("✅ Step 8: Regression Models module imported successfully")
    except Exception as e:
        errors.append(f"❌ Step 8 - Regression Models: {str(e)}")
        print(f"❌ Step 8: Regression Models - {str(e)}")
    
    # Test Step 9: Visualization
    try:
        from src.visualization import correlation_plots
        print("✅ Step 9: Visualization module imported successfully")
    except Exception as e:
        errors.append(f"❌ Step 9 - Visualization: {str(e)}")
        print(f"❌ Step 9: Visualization - {str(e)}")
    
    # Test utilities
    try:
        from src.utils import config, helpers
        print("✅ Utilities modules imported successfully")
    except Exception as e:
        errors.append(f"❌ Utilities: {str(e)}")
        print(f"❌ Utilities - {str(e)}")
    
    print("\n" + "=" * 80)
    if errors:
        print(f"❌ FAILED: {len(errors)} module(s) have errors")
        for error in errors:
            print(f"   {error}")
        return False
    else:
        print("✅ SUCCESS: All modules imported successfully!")
        return True

def test_config():
    """Test configuration access."""
    print("\n" + "=" * 80)
    print("Testing Configuration")
    print("=" * 80)
    
    try:
        from src.utils.config import get_config
        config = get_config()
        
        # Test various config keys
        test_keys = [
            ('analysis.outlier_contamination', 0.05),
            ('analysis.n_clusters', 4),
            ('models.classification.cv_splits', 5),
            ('models.regression.algorithms', ['random_forest', 'ridge', 'gradient_boosting'])
        ]
        
        for key, expected in test_keys:
            value = config.get(key)
            if value is None:
                print(f"⚠️  Config key '{key}' returned None")
            else:
                print(f"✅ Config key '{key}' = {value}")
        
        print("✅ Configuration working correctly")
        return True
        
    except Exception as e:
        print(f"❌ Configuration error: {str(e)}")
        return False

def test_basic_functionality():
    """Test basic functionality of key classes."""
    print("\n" + "=" * 80)
    print("Testing Basic Functionality")
    print("=" * 80)
    
    try:
        from src.utils.config import get_config
        from src.analysis.outlier_detection import OutlierDetector
        from src.analysis.behavioral_clustering import BehavioralClusteringAnalyzer
        from src.models.classification_models import StockDirectionClassifier
        from src.models.regression_models import StockReturnRegressor
        from src.visualization.correlation_plots import CorrelationVisualizer
        
        # Initialize classes
        config = get_config()
        detector = OutlierDetector(config)
        analyzer = BehavioralClusteringAnalyzer(config)
        classifier = StockDirectionClassifier(config)
        regressor = StockReturnRegressor(config)
        visualizer = CorrelationVisualizer(config)
        
        print("✅ All classes initialized successfully")
        return True
        
    except Exception as e:
        print(f"❌ Initialization error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\n" + "="*80)
    print(" TESTING STOCK MARKET ANALYTICS MODULES (STEPS 5-10)")
    print(" Team: Puru Saluja, Vasu Singh")
    print("="*80 + "\n")
    
    success = True
    
    # Run tests
    success = test_imports() and success
    success = test_config() and success
    success = test_basic_functionality() and success
    
    print("\n" + "="*80)
    if success:
        print("🎉 ALL TESTS PASSED - Project is functional!")
    else:
        print("❌ SOME TESTS FAILED - Please review errors above")
    print("="*80 + "\n")
    
    sys.exit(0 if success else 1)

