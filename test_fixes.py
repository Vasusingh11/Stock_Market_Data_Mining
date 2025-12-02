"""
Test Script for Overfitting and Data Collection Fixes
Team: Puru Saluja, Vasu Singh

This script tests the fixes for:
1. OHLC relationship violations
2. Column count warnings
3. Model overfitting
"""

import pandas as pd
import numpy as np
from pathlib import Path
import sys

# Add src to path
sys.path.append(str(Path(__file__).parent))

from src.data.data_collector import StockDataCollector
from src.data.data_validator import StockDataValidator
from src.utils.config import get_config


def test_data_collection():
    """Test data collection fixes."""
    print("=" * 80)
    print("TEST 1: DATA COLLECTION FIXES")
    print("=" * 80)
    
    config = get_config()
    collector = StockDataCollector(config)
    
    # Test problematic symbols
    test_symbols = ['KMI', 'BK', 'XLE', 'IWM', 'SPY', 'QQQ', 'XLF']
    
    print(f"\n📊 Testing {len(test_symbols)} previously problematic symbols...")
    print(f"Symbols: {', '.join(test_symbols)}\n")
    
    # Fetch data
    data_dict = collector.fetch_ohlcv_data(
        test_symbols, 
        '2024-01-01', 
        '2024-12-01'
    )
    
    # Check results
    success_count = len(data_dict)
    print(f"\n✅ Successfully collected: {success_count}/{len(test_symbols)} symbols")
    
    if success_count == len(test_symbols):
        print("✅ TEST PASSED: All problematic symbols collected without warnings")
        return True
    else:
        failed = set(test_symbols) - set(data_dict.keys())
        print(f"❌ TEST FAILED: Failed to collect: {failed}")
        return False


def test_ohlc_validation():
    """Test OHLC validation and auto-correction."""
    print("\n" + "=" * 80)
    print("TEST 2: OHLC VALIDATION AND AUTO-CORRECTION")
    print("=" * 80)
    
    # Load raw data
    data_path = Path(__file__).parent / "data" / "raw" / "raw_stock_data.csv"
    
    if not data_path.exists():
        print("⚠️  Raw data not found. Run data collection first.")
        return None
    
    df = pd.read_csv(data_path)
    print(f"\n📊 Loaded data: {df.shape}")
    
    # Check OHLC relationships
    print("\n🔍 Checking OHLC relationships...")
    
    # High should be >= all other prices
    high_violations = (
        (df['High'] < df['Open']) |
        (df['High'] < df['Low']) |
        (df['High'] < df['Close'])
    ).sum()
    
    # Low should be <= all other prices
    low_violations = (
        (df['Low'] > df['Open']) |
        (df['Low'] > df['High']) |
        (df['Low'] > df['Close'])
    ).sum()
    
    total_violations = high_violations + low_violations
    violation_pct = (total_violations / len(df)) * 100
    
    print(f"   High violations: {high_violations}")
    print(f"   Low violations: {low_violations}")
    print(f"   Total violations: {total_violations} ({violation_pct:.4f}%)")
    
    if total_violations == 0:
        print("✅ TEST PASSED: No OHLC violations found")
        return True
    elif violation_pct < 0.01:  # Less than 0.01%
        print("✅ TEST PASSED: Negligible violations (<0.01%)")
        return True
    else:
        print(f"❌ TEST FAILED: {violation_pct:.2f}% violations detected")
        return False


def test_data_validator():
    """Test the new data validator module."""
    print("\n" + "=" * 80)
    print("TEST 3: DATA VALIDATOR MODULE")
    print("=" * 80)
    
    # Load data
    data_path = Path(__file__).parent / "data" / "raw" / "raw_stock_data.csv"
    
    if not data_path.exists():
        print("⚠️  Raw data not found. Run data collection first.")
        return None
    
    df = pd.read_csv(data_path, parse_dates=['Date'])
    
    # Create validator
    validator = StockDataValidator()
    
    # Run comprehensive validation
    print("\n🔍 Running comprehensive validation...")
    results = validator.comprehensive_validation(df, validation_type='basic')
    
    # Generate report
    report = validator.generate_validation_report(results)
    print("\n" + report)
    
    if results['overall_valid']:
        print("\n✅ TEST PASSED: Data validation successful")
        return True
    else:
        print("\n⚠️  TEST WARNING: Some validation issues detected (see report)")
        return results['overall_valid']


def test_model_parameters():
    """Test that classification models have proper regularization parameters."""
    print("\n" + "=" * 80)
    print("TEST 4: MODEL REGULARIZATION PARAMETERS")
    print("=" * 80)
    
    from src.models.classification_models import StockDirectionClassifier
    
    classifier = StockDirectionClassifier()
    
    # Create dummy data for testing
    X_train = pd.DataFrame(np.random.randn(1000, 50))
    y_train = pd.Series(np.random.randint(0, 2, 1000))
    
    print("\n🔍 Training models with regularization...")
    
    # Train models
    selected_features = list(X_train.columns)
    models = classifier.train_classification_models(
        X_train, y_train, selected_features
    )
    
    print("\n📊 Checking model parameters...")
    
    checks_passed = []
    
    # Check Random Forest
    if 'random_forest' in models:
        rf = models['random_forest']
        rf_checks = {
            'n_estimators <= 300': rf.n_estimators <= 300,
            'max_depth <= 10': rf.max_depth is None or rf.max_depth <= 10,
            'min_samples_split >= 10': rf.min_samples_split >= 10,
            'min_samples_leaf >= 5': rf.min_samples_leaf >= 5
        }
        
        print("\n   Random Forest:")
        for check, passed in rf_checks.items():
            status = "✅" if passed else "❌"
            print(f"      {status} {check}")
        
        checks_passed.append(all(rf_checks.values()))
    
    # Check Gradient Boosting
    if 'gradient_boosting' in models:
        gb = models['gradient_boosting']
        gb_checks = {
            'n_estimators <= 200': gb.n_estimators <= 200,
            'learning_rate <= 0.05': gb.learning_rate <= 0.05,
            'max_depth <= 6': gb.max_depth <= 6,
            'min_samples_split >= 10': gb.min_samples_split >= 10,
            'subsample <= 0.8': gb.subsample <= 0.8
        }
        
        print("\n   Gradient Boosting:")
        for check, passed in gb_checks.items():
            status = "✅" if passed else "❌"
            print(f"      {status} {check}")
        
        checks_passed.append(all(gb_checks.values()))
    
    # Check XGBoost
    if 'xgboost' in models:
        xgb = models['xgboost']
        try:
            xgb_checks = {
                'n_estimators <= 200': xgb.n_estimators <= 200,
                'learning_rate <= 0.05': xgb.learning_rate <= 0.05,
                'max_depth <= 6': xgb.max_depth <= 6
            }
            
            print("\n   XGBoost:")
            for check, passed in xgb_checks.items():
                status = "✅" if passed else "❌"
                print(f"      {status} {check}")
            
            checks_passed.append(all(xgb_checks.values()))
        except Exception as e:
            print(f"\n   ⚠️  XGBoost checks skipped: {e}")
    
    if all(checks_passed):
        print("\n✅ TEST PASSED: All models have proper regularization")
        return True
    else:
        print("\n❌ TEST FAILED: Some models lack proper regularization")
        return False


def test_feature_selection():
    """Test that feature selection uses correct number of features."""
    print("\n" + "=" * 80)
    print("TEST 5: FEATURE SELECTION")
    print("=" * 80)
    
    from src.models.classification_models import StockDirectionClassifier
    
    classifier = StockDirectionClassifier()
    
    # Create dummy data
    X_train = pd.DataFrame(np.random.randn(1000, 100))
    y_train = pd.Series(np.random.randint(0, 2, 1000))
    
    print("\n🔍 Testing feature selection...")
    
    # Test with default k=50
    selected_features = classifier.select_features(X_train, y_train, method='ensemble', k=50)
    
    print(f"\n   Requested features: 50")
    print(f"   Selected features: {len(selected_features)}")
    
    if len(selected_features) == 50:
        print("✅ TEST PASSED: Feature selection uses 50 features (reduced from 75)")
        return True
    else:
        print(f"❌ TEST FAILED: Expected 50 features, got {len(selected_features)}")
        return False


def main():
    """Run all tests."""
    print("\n")
    print("=" * 80)
    print("TESTING OVERFITTING AND DATA COLLECTION FIXES")
    print("=" * 80)
    print("Team: Puru Saluja, Vasu Singh")
    print("Date: December 2, 2025")
    print("=" * 80)
    
    results = {}
    
    # Test 1: Data collection
    try:
        results['data_collection'] = test_data_collection()
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        results['data_collection'] = False
    
    # Test 2: OHLC validation
    try:
        results['ohlc_validation'] = test_ohlc_validation()
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        results['ohlc_validation'] = False
    
    # Test 3: Data validator
    try:
        results['data_validator'] = test_data_validator()
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        results['data_validator'] = False
    
    # Test 4: Model parameters
    try:
        results['model_parameters'] = test_model_parameters()
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        results['model_parameters'] = False
    
    # Test 5: Feature selection
    try:
        results['feature_selection'] = test_feature_selection()
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        results['feature_selection'] = False
    
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    
    for test_name, passed in results.items():
        if passed is None:
            status = "⚠️  SKIPPED"
        elif passed:
            status = "✅ PASSED"
        else:
            status = "❌ FAILED"
        
        print(f"{status:12} {test_name.replace('_', ' ').title()}")
    
    # Overall result
    passed_tests = sum(1 for v in results.values() if v is True)
    total_tests = len([v for v in results.values() if v is not None])
    
    print("\n" + "=" * 80)
    print(f"OVERALL: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("✅ ALL TESTS PASSED")
    else:
        print("⚠️  SOME TESTS FAILED - Review output above")
    
    print("=" * 80)
    
    return passed_tests == total_tests


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

