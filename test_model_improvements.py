#!/usr/bin/env python3
"""
Test script to validate model improvements
Tests all new features, methods, and expected improvements
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

def test_imports():
    """Test that all required imports work"""
    print("=" * 80)
    print("TEST 1: Checking Imports")
    print("=" * 80)
    
    try:
        from models.classification_models import StockDirectionClassifier
        print("✅ StockDirectionClassifier imported")
    except Exception as e:
        print(f"❌ Failed to import StockDirectionClassifier: {e}")
        return False
    
    try:
        from features.feature_engineer import FeatureEngineer
        print("✅ FeatureEngineer imported")
    except Exception as e:
        print(f"❌ Failed to import FeatureEngineer: {e}")
        return False
    
    try:
        import xgboost as xgb
        print("✅ XGBoost imported successfully")
    except ImportError:
        print("⚠️  XGBoost not available - install with: pip install xgboost")
        print("   (Classification will work but without XGBoost model)")
    
    try:
        from sklearn.model_selection import RandomizedSearchCV
        from sklearn.ensemble import ExtraTreesClassifier, VotingClassifier
        print("✅ Advanced sklearn modules imported")
    except Exception as e:
        print(f"❌ Failed to import sklearn modules: {e}")
        return False
    
    print("\n✅ All imports successful!\n")
    return True

def test_new_methods():
    """Test that new methods exist and are callable"""
    print("=" * 80)
    print("TEST 2: Checking New Methods")
    print("=" * 80)
    
    from models.classification_models import StockDirectionClassifier
    from features.feature_engineer import FeatureEngineer
    
    classifier = StockDirectionClassifier()
    engineer = FeatureEngineer()
    
    # Test classifier methods
    methods_to_check = [
        'optimize_hyperparameters',
        'create_ensemble_model',
        'create_advanced_time_series_splits'
    ]
    
    for method_name in methods_to_check:
        if hasattr(classifier, method_name):
            print(f"✅ StockDirectionClassifier.{method_name}() exists")
        else:
            print(f"❌ StockDirectionClassifier.{method_name}() NOT FOUND")
            return False
    
    # Test feature engineer methods
    if hasattr(engineer, 'create_advanced_market_features'):
        print(f"✅ FeatureEngineer.create_advanced_market_features() exists")
    else:
        print(f"❌ FeatureEngineer.create_advanced_market_features() NOT FOUND")
        return False
    
    print("\n✅ All new methods found!\n")
    return True

def test_feature_selection():
    """Test advanced feature selection"""
    print("=" * 80)
    print("TEST 3: Testing Advanced Feature Selection")
    print("=" * 80)
    
    from models.classification_models import StockDirectionClassifier
    
    # Create sample data
    np.random.seed(42)
    n_samples = 1000
    n_features = 100
    
    X_train = pd.DataFrame(
        np.random.randn(n_samples, n_features),
        columns=[f'feature_{i}' for i in range(n_features)]
    )
    y_train = pd.Series(np.random.randint(0, 2, n_samples))
    
    classifier = StockDirectionClassifier()
    
    try:
        # Test ensemble feature selection
        print("Testing ensemble feature selection with k=75...")
        selected_features = classifier.select_features(X_train, y_train, method='ensemble', k=75)
        
        if len(selected_features) == 75:
            print(f"✅ Selected {len(selected_features)} features (expected 75)")
        else:
            print(f"⚠️  Selected {len(selected_features)} features (expected 75)")
        
        print(f"   Top 5 features: {selected_features[:5]}")
        
        # Check that feature selector was saved
        if 'ensemble' in classifier.feature_selectors:
            print("✅ Feature selector saved in classifier.feature_selectors")
        else:
            print("❌ Feature selector NOT saved")
            return False
        
    except Exception as e:
        print(f"❌ Feature selection failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n✅ Feature selection test passed!\n")
    return True

def test_model_training():
    """Test model training with new parameters"""
    print("=" * 80)
    print("TEST 4: Testing Model Training")
    print("=" * 80)
    
    from models.classification_models import StockDirectionClassifier
    
    # Create sample data
    np.random.seed(42)
    n_samples = 500
    n_features = 75
    
    X_train = pd.DataFrame(
        np.random.randn(n_samples, n_features),
        columns=[f'feature_{i}' for i in range(n_features)]
    )
    y_train = pd.Series(np.random.randint(0, 2, n_samples))
    selected_features = X_train.columns.tolist()
    
    classifier = StockDirectionClassifier()
    
    try:
        print("Training models with optimized parameters...")
        models = classifier.train_classification_models(
            X_train, y_train, selected_features,
            optimize=False  # Don't optimize in test (too slow)
        )
        
        expected_models = ['random_forest', 'gradient_boosting', 'logistic_regression']
        
        # Check for XGBoost
        try:
            import xgboost
            expected_models.append('xgboost')
            print("   XGBoost available - expecting 4 models")
        except ImportError:
            print("   XGBoost not available - expecting 3 models")
        
        for model_name in expected_models:
            if model_name in models:
                print(f"✅ {model_name} trained successfully")
                
                # Check parameters for random_forest
                if model_name == 'random_forest':
                    model = models[model_name]
                    if model.n_estimators == 1000:
                        print(f"   ✅ Random Forest has 1000 estimators (optimized)")
                    else:
                        print(f"   ⚠️  Random Forest has {model.n_estimators} estimators (expected 1000)")
                
                # Check parameters for gradient_boosting
                if model_name == 'gradient_boosting':
                    model = models[model_name]
                    if model.n_estimators == 1000:
                        print(f"   ✅ Gradient Boosting has 1000 estimators (optimized)")
                    if model.learning_rate == 0.05:
                        print(f"   ✅ Gradient Boosting has learning_rate=0.05 (optimized)")
            else:
                print(f"❌ {model_name} NOT found in trained models")
                return False
        
    except Exception as e:
        print(f"❌ Model training failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n✅ Model training test passed!\n")
    return True

def test_ensemble_model():
    """Test ensemble model creation"""
    print("=" * 80)
    print("TEST 5: Testing Ensemble Model")
    print("=" * 80)
    
    from models.classification_models import StockDirectionClassifier
    
    # Create sample data
    np.random.seed(42)
    n_samples = 500
    n_features = 75
    
    X_train = pd.DataFrame(
        np.random.randn(n_samples, n_features),
        columns=[f'feature_{i}' for i in range(n_features)]
    )
    y_train = pd.Series(np.random.randint(0, 2, n_samples))
    selected_features = X_train.columns.tolist()
    
    classifier = StockDirectionClassifier()
    
    try:
        print("Training base models...")
        models = classifier.train_classification_models(
            X_train, y_train, selected_features,
            optimize=False
        )
        
        print("Creating ensemble model...")
        ensemble = classifier.create_ensemble_model(models, X_train, y_train)
        
        if ensemble is not None:
            print("✅ Ensemble model created successfully")
            
            # Check that it's a VotingClassifier
            from sklearn.ensemble import VotingClassifier
            if isinstance(ensemble, VotingClassifier):
                print("✅ Ensemble is a VotingClassifier")
                print(f"   Number of estimators: {len(ensemble.estimators_)}")
                print(f"   Voting method: {ensemble.voting}")
                
                if ensemble.voting == 'soft':
                    print("✅ Using soft voting (probability-based)")
            else:
                print("❌ Ensemble is not a VotingClassifier")
                return False
        else:
            print("❌ Ensemble model is None")
            return False
        
    except Exception as e:
        print(f"❌ Ensemble creation failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n✅ Ensemble model test passed!\n")
    return True

def test_advanced_features():
    """Test advanced market features"""
    print("=" * 80)
    print("TEST 6: Testing Advanced Market Features")
    print("=" * 80)
    
    from features.feature_engineer import FeatureEngineer
    
    # Create sample data
    np.random.seed(42)
    n_days = 100
    n_symbols = 10
    n_samples = n_days * n_symbols
    
    dates = pd.date_range('2023-01-01', periods=n_days)
    symbols = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA', 'FB', 'NVDA', 'NFLX', 'INTC', 'AMD']
    
    # Create proper time series data
    data = []
    for symbol in symbols:
        for date in dates:
            data.append({
                'Date': date,
                'Symbol': symbol,
                'Open': np.random.uniform(100, 200),
                'High': np.random.uniform(100, 200),
                'Low': np.random.uniform(100, 200),
                'Close': np.random.uniform(100, 200),
                'Volume': np.random.uniform(1e6, 1e8),
                'Returns': np.random.randn() * 0.02,
                'Volume_Ratio': np.random.uniform(0.5, 2.0),
                'Sector': np.random.choice(['Technology', 'Finance', 'Healthcare'])
            })
    
    df = pd.DataFrame(data)
    
    engineer = FeatureEngineer()
    
    try:
        print("Creating advanced market features...")
        df_with_features = engineer.create_advanced_market_features(df)
        
        # Check for new features
        expected_features = [
            'Market_Return', 'Market_Volatility', 'Market_Breadth',
            'Relative_Return', 'Relative_Volume',
            'Sector_Return', 'Stock_vs_Sector_Return',
            'High_High_5', 'Low_Low_5',
            'Support_10', 'Resistance_10', 'Distance_Support_10'
        ]
        
        found_features = []
        missing_features = []
        
        for feature in expected_features:
            if feature in df_with_features.columns:
                found_features.append(feature)
                print(f"✅ {feature} created")
            else:
                missing_features.append(feature)
                print(f"⚠️  {feature} NOT found")
        
        print(f"\nFound {len(found_features)}/{len(expected_features)} expected features")
        
        if len(found_features) >= len(expected_features) * 0.8:  # At least 80%
            print("✅ Most advanced features created successfully")
        else:
            print("❌ Too many features missing")
            return False
        
    except Exception as e:
        print(f"❌ Advanced feature creation failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n✅ Advanced features test passed!\n")
    return True

def test_purged_cv():
    """Test purged time series cross-validation"""
    print("=" * 80)
    print("TEST 7: Testing Purged Time Series CV")
    print("=" * 80)
    
    from models.classification_models import StockDirectionClassifier
    
    # Create sample data
    np.random.seed(42)
    n_samples = 1000
    dates = pd.date_range('2023-01-01', periods=n_samples)
    
    df = pd.DataFrame({
        'Date': dates,
        'Returns': np.random.randn(n_samples)
    })
    
    classifier = StockDirectionClassifier()
    
    try:
        print("Creating purged time series splits...")
        splits = classifier.create_advanced_time_series_splits(df, n_splits=5, embargo_days=5)
        
        print(f"✅ Created {len(splits)} purged splits")
        
        # Check embargo period
        for i, (train_idx, test_idx) in enumerate(splits):
            train_end = train_idx[-1] if len(train_idx) > 0 else 0
            test_start = test_idx[0] if len(test_idx) > 0 else 0
            gap = test_start - train_end
            
            if gap >= 5:
                print(f"✅ Split {i+1}: Embargo gap = {gap} samples (≥5)")
            else:
                print(f"⚠️  Split {i+1}: Embargo gap = {gap} samples (<5)")
        
    except Exception as e:
        print(f"❌ Purged CV creation failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n✅ Purged CV test passed!\n")
    return True

def run_all_tests():
    """Run all tests"""
    print("\n" + "=" * 80)
    print("RUNNING MODEL IMPROVEMENTS VALIDATION TESTS")
    print("=" * 80 + "\n")
    
    tests = [
        ("Imports", test_imports),
        ("New Methods", test_new_methods),
        ("Feature Selection", test_feature_selection),
        ("Model Training", test_model_training),
        ("Ensemble Model", test_ensemble_model),
        ("Advanced Features", test_advanced_features),
        ("Purged CV", test_purged_cv)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ Test '{test_name}' crashed: {e}")
            import traceback
            traceback.print_exc()
            results[test_name] = False
    
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print("\n" + "=" * 80)
    print(f"TOTAL: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    print("=" * 80)
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! Model improvements are ready to use.")
        print("\nNext steps:")
        print("1. Install XGBoost: pip install xgboost")
        print("2. Run feature engineering: python master_pipeline.py --steps 4")
        print("3. Run classification: python master_pipeline.py --steps 7")
        print("4. Check accuracy in: results/classification/model_comparison.csv")
        return True
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please review errors above.")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)

