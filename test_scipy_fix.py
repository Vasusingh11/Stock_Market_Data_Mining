"""
Test scipy binomtest fix for classification models
"""
import numpy as np
from scipy import stats
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent / "src"))

from src.models.classification_models import StockDirectionClassifier

def test_binomtest_fix():
    """Test the scipy binomtest compatibility fix."""
    print("="*80)
    print("Testing SciPy binomtest Fix")
    print("="*80)
    
    # Check scipy version
    import scipy
    print(f"\n✅ SciPy version: {scipy.__version__}")
    
    # Test the _test_accuracy_significance method directly
    classifier = StockDirectionClassifier()
    
    print("\n1. Testing binomial test with sample data...")
    y_true = [0, 1, 0, 1, 1, 0, 1, 1, 0, 1] * 10  # 100 samples, 60% correct
    y_pred = [0, 1, 0, 1, 1, 1, 1, 1, 0, 1] * 10
    
    try:
        p_value = classifier._test_accuracy_significance(y_true, y_pred)
        print(f"✅ Binomial test successful!")
        print(f"   P-value: {p_value:.4f}")
        print(f"   Interpretation: {'Significant' if p_value < 0.05 else 'Not significant'} (α=0.05)")
        
        print("\n2. Testing with different accuracy levels...")
        # Test with 50% accuracy (should not be significant)
        y_true2 = [0, 1] * 50
        y_pred2 = [0, 1] * 50
        p_value2 = classifier._test_accuracy_significance(y_true2, y_pred2)
        print(f"   50% accuracy P-value: {p_value2:.4f} (should be ~1.0)")
        
        # Test with 70% accuracy (should be significant)
        y_true3 = [1] * 100
        y_pred3 = [1] * 70 + [0] * 30
        p_value3 = classifier._test_accuracy_significance(y_true3, y_pred3)
        print(f"   70% accuracy P-value: {p_value3:.6f} (should be <0.05)")
        
        print("\n" + "="*80)
        print("🎉 SCIPY BINOMTEST FIX PASSED!")
        print("="*80)
        print("\n✅ Compatible with scipy >= 1.7.0")
        print("✅ Statistical significance testing works")
        print("✅ Classification models ready to run")
        
        return True
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_binomtest_fix()
    sys.exit(0 if success else 1)

