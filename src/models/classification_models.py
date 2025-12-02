"""
Classification Models Module for Stock Market Analytics
Lead: Puru Saluja

Implements classification models to predict next-day stock price direction
using proper time-series validation and comprehensive evaluation.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Union
from pathlib import Path
import sys
import warnings
from datetime import datetime, timedelta

# Machine Learning imports
from sklearn.model_selection import TimeSeriesSplit, cross_val_score, RandomizedSearchCV
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, ExtraTreesClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import (
    classification_report, confusion_matrix, accuracy_score,
    precision_score, recall_score, f1_score, roc_auc_score,
    precision_recall_curve, roc_curve
)
from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import SelectKBest, f_classif, RFE
from sklearn.calibration import calibration_curve
from scipy import stats
import joblib

# XGBoost (optional)
try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except (ImportError, Exception) as e:
    XGBOOST_AVAILABLE = False
    xgb = None
    # Silently skip XGBoost errors - will print warning when trying to use it

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))
from utils.config import get_config
from utils.helpers import Timer, print_section_header

warnings.filterwarnings('ignore')

class StockDirectionClassifier:
    """Comprehensive classification system for stock direction prediction."""
    
    def __init__(self, config=None):
        """
        Initialize the classifier.
        
        Args:
            config: Configuration object
        """
        self.config = config or get_config()
        self.models = {}
        self.scalers = {}
        self.feature_selectors = {}
        self.results = {}
        self.cv_splits = self.config.get('models.classification.cv_splits', 5)
        self.random_state = self.config.get('models.classification.random_state', 42)
        
    def prepare_classification_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str], str]:
        """
        Prepare data for classification tasks.
        
        Args:
            df: Input DataFrame with features and targets
            
        Returns:
            Tuple of (prepared_data, feature_columns, target_column)
        """
        print_section_header("Preparing Classification Data")
        
        # Check for target variable
        target_col = None
        for col in ['Next_Day_Direction', 'target_direction', 'direction']:
            if col in df.columns:
                target_col = col
                break
        
        if target_col is None:
            # Create target variable if it doesn't exist
            print("📊 Creating target variable...")
            df = df.sort_values(['Symbol', 'Date'])
            df['Next_Day_Return'] = df.groupby('Symbol')['Returns'].shift(-1)
            df['Next_Day_Direction'] = (df['Next_Day_Return'] > 0).astype(int)
            target_col = 'Next_Day_Direction'
        
        # Select features for classification
        exclude_cols = [
            'Date', 'Symbol', 'Sector', 'Open', 'High', 'Low', 'Close', 'Volume',
            target_col, 'Next_Day_Return'
        ]
        
        # Also exclude any future-looking features
        future_cols = [col for col in df.columns if any(
            term in col.lower() for term in ['future_', 'next_', 'forward_', 'target_']
        )]
        exclude_cols.extend(future_cols)
        
        # Get feature columns
        feature_cols = [col for col in df.columns if col not in exclude_cols]
        
        # Filter out non-numeric columns
        numeric_cols = df[feature_cols].select_dtypes(include=[np.number]).columns.tolist()
        non_numeric_cols = set(feature_cols) - set(numeric_cols)
        if non_numeric_cols:
            print(f"   Excluding {len(non_numeric_cols)} non-numeric columns: {list(non_numeric_cols)[:5]}...")
        feature_cols = numeric_cols
        
        # Filter out features with too many missing values
        missing_threshold = 0.3  # 30% missing threshold
        valid_features = []
        
        for col in feature_cols:
            missing_pct = df[col].isnull().sum() / len(df)
            if missing_pct < missing_threshold:
                valid_features.append(col)
            else:
                print(f"   Excluding {col}: {missing_pct:.1%} missing")
        
        feature_cols = valid_features
        
        # Remove rows with missing target
        clean_df = df.dropna(subset=[target_col])
        
        # Remove rows with too many missing features
        feature_missing = clean_df[feature_cols].isnull().sum(axis=1)
        max_missing = len(feature_cols) * 0.2  # Allow 20% missing features
        clean_df = clean_df[feature_missing <= max_missing]
        
        # Fill remaining missing values
        clean_df[feature_cols] = clean_df[feature_cols].fillna(clean_df[feature_cols].median())
        
        print(f"📊 Data preparation summary:")
        print(f"   Samples: {len(df)} → {len(clean_df)}")
        print(f"   Features: {len(df.columns)} → {len(feature_cols)}")
        print(f"   Target: {target_col}")
        
        # Check class balance
        class_dist = clean_df[target_col].value_counts()
        print(f"   Class distribution:")
        for class_val, count in class_dist.items():
            pct = count / len(clean_df) * 100
            direction = "Up" if class_val == 1 else "Down"
            print(f"     {direction} ({class_val}): {count} ({pct:.1f}%)")
        
        return clean_df, feature_cols, target_col
    
    def create_time_series_splits(self, df: pd.DataFrame, 
                                test_size: float = 0.2) -> List[Tuple[np.ndarray, np.ndarray]]:
        """
        Create time series cross-validation splits.
        
        Args:
            df: DataFrame with Date column
            test_size: Fraction of data for testing
            
        Returns:
            List of (train_indices, test_indices) tuples
        """
        print_section_header("Creating Time Series Splits")
        
        # Sort by date
        df_sorted = df.sort_values('Date').reset_index(drop=True)
        
        # Calculate split points
        total_days = len(df_sorted['Date'].unique())
        test_days = int(total_days * test_size)
        train_days = total_days - test_days
        
        # Create expanding window splits
        splits = []
        min_train_days = int(total_days * 0.5)  # Minimum 50% for training
        
        unique_dates = sorted(df_sorted['Date'].unique())
        
        for i in range(self.cv_splits):
            # Calculate split date
            train_end_idx = min_train_days + i * (train_days - min_train_days) // (self.cv_splits - 1)
            train_end_date = unique_dates[train_end_idx]
            test_start_date = unique_dates[train_end_idx + 1]
            
            # Get indices for train and test sets
            train_mask = df_sorted['Date'] <= train_end_date
            test_mask = (df_sorted['Date'] > train_end_date) & (df_sorted['Date'] <= unique_dates[min(train_end_idx + test_days, len(unique_dates) - 1)])
            
            train_indices = df_sorted[train_mask].index.values
            test_indices = df_sorted[test_mask].index.values
            
            if len(train_indices) > 0 and len(test_indices) > 0:
                splits.append((train_indices, test_indices))
                
                print(f"   Split {i+1}: Train {len(train_indices)} samples "
                      f"(until {train_end_date.strftime('%Y-%m-%d')}), "
                      f"Test {len(test_indices)} samples")
        
        print(f"✅ Created {len(splits)} time series splits")
        return splits
    
    def create_advanced_time_series_splits(self, df: pd.DataFrame, n_splits: int = 5, 
                                          embargo_days: int = 5) -> List[Tuple[np.ndarray, np.ndarray]]:
        """
        Create purged time series splits to prevent data leakage.
        
        Args:
            df: DataFrame with Date column
            n_splits: Number of splits
            embargo_days: Number of days to embargo between train and test
            
        Returns:
            List of (train_indices, test_indices) tuples
        """
        print_section_header("Creating Purged Time Series Splits")
        print(f"   Embargo period: {embargo_days} days to prevent data leakage")
        
        df_sorted = df.sort_values('Date').reset_index(drop=True)
        n_samples = len(df_sorted)
        test_size = n_samples // n_splits
        
        splits = []
        for i in range(n_splits):
            test_start = i * test_size
            test_end = min((i + 1) * test_size, n_samples)
            
            # Add embargo period to prevent data leakage
            train_end = max(0, test_start - embargo_days)
            
            if train_end > 100:  # Ensure minimum training size
                train_indices = list(range(0, train_end))
                test_indices = list(range(test_start, test_end))
                splits.append((np.array(train_indices), np.array(test_indices)))
                
                print(f"   Split {i+1}: Train {len(train_indices)} samples, "
                      f"Embargo {embargo_days} samples, Test {len(test_indices)} samples")
        
        print(f"✅ Created {len(splits)} purged time series splits")
        return splits
    
    def create_ensemble_model(self, models: Dict, X_train: pd.DataFrame, y_train: pd.Series):
        """
        Create voting ensemble of best models.
        
        Args:
            models: Dictionary of trained models
            X_train: Training features
            y_train: Training target
            
        Returns:
            Trained ensemble model
        """
        print_section_header("Creating Ensemble Model")
        
        # Create ensemble
        ensemble_models = []
        for name, model in models.items():
            if name != 'logistic_regression':  # Skip poor performer
                ensemble_models.append((name, model))
        
        # Add XGBoost if not already included and available
        if XGBOOST_AVAILABLE and xgb is not None and 'xgboost' not in [name for name, _ in ensemble_models]:
            try:
                xgb_model = xgb.XGBClassifier(
                    n_estimators=1000,
                    learning_rate=0.05,
                    max_depth=8,
                    subsample=0.9,
                    colsample_bytree=0.8,
                    random_state=self.random_state,
                    eval_metric='logloss',
                    n_jobs=-1
                )
                ensemble_models.append(('xgboost', xgb_model))
            except Exception:
                pass  # Skip XGBoost if it fails
        
        # Create voting classifier
        ensemble = VotingClassifier(
            estimators=ensemble_models,
            voting='soft'  # Use probability voting
        )
        
        print(f"🤝 Training ensemble of {len(ensemble_models)} models: {[name for name, _ in ensemble_models]}")
        ensemble.fit(X_train, y_train)
        
        # Get ensemble performance
        train_pred = ensemble.predict(X_train)
        train_accuracy = accuracy_score(y_train, train_pred)
        train_f1 = f1_score(y_train, train_pred, zero_division=0)
        
        print(f"✅ Ensemble Training: Accuracy = {train_accuracy:.3f}, F1 = {train_f1:.3f}")
        
        return ensemble
    
    def optimize_hyperparameters(self, X_train: pd.DataFrame, y_train: pd.Series, cv_splits=None):
        """
        Optimize hyperparameters for best performance using RandomizedSearchCV.
        
        Args:
            X_train: Training features
            y_train: Training target
            cv_splits: Cross-validation splits
            
        Returns:
            Dictionary of optimized models
        """
        print_section_header("Hyperparameter Optimization")
        
        # Regularized parameter grids to prevent overfitting
        param_grids = {
            'gradient_boosting': {
                'n_estimators': [50, 100, 200],
                'learning_rate': [0.01, 0.02, 0.05],
                'max_depth': [3, 4, 5],
                'min_samples_split': [20, 30, 40],
                'min_samples_leaf': [10, 15, 20],
                'subsample': [0.6, 0.7, 0.8],
                'max_features': ['sqrt', 0.5, 0.6]
            },
            'random_forest': {
                'n_estimators': [100, 200, 300],
                'max_depth': [6, 8, 10],
                'min_samples_split': [20, 30, 40],
                'min_samples_leaf': [10, 15, 20],
                'max_features': ['sqrt', 0.5, 0.6],
                'max_samples': [0.7, 0.8, 0.9]
            }
        }
        
        optimized_models = {}
        
        for model_name, param_grid in param_grids.items():
            print(f"🔧 Optimizing {model_name}...")
            
            if model_name == 'gradient_boosting':
                base_model = GradientBoostingClassifier(random_state=self.random_state)
            else:
                base_model = RandomForestClassifier(random_state=self.random_state, n_jobs=-1)
            
            # Use RandomizedSearchCV for efficiency
            search = RandomizedSearchCV(
                base_model,
                param_grid,
                n_iter=20,  # Reduced iterations for faster training
                cv=cv_splits if cv_splits else 3,  # Reduced CV folds
                scoring='f1',
                random_state=self.random_state,
                n_jobs=-1,
                verbose=0
            )
            
            search.fit(X_train, y_train)
            optimized_models[model_name] = search.best_estimator_
            
            print(f"✅ Best {model_name} params: {search.best_params_}")
            print(f"📊 Best CV score: {search.best_score_:.3f}")
        
        return optimized_models
    
    def select_features(self, X_train: pd.DataFrame, y_train: pd.Series,
                       method: str = 'ensemble', k: int = 50) -> List[str]:
        """
        Advanced feature selection using multiple methods (reduced to 50 to prevent overfitting).
        
        Args:
            X_train: Training features
            y_train: Training target
            method: Feature selection method
            k: Number of features to select (default 50)
            
        Returns:
            List of selected feature names
        """
        print_section_header(f"Advanced Feature Selection - Method: {method}")
        
        k = min(k, X_train.shape[1])  # Don't select more features than available
        
        if method == 'ensemble':
            # Use multiple algorithms for feature importance
            print("   🤖 Using ensemble of Random Forest, Gradient Boosting, and Extra Trees...")
            
            # Random Forest importance (with regularization)
            rf = RandomForestClassifier(
                n_estimators=100, 
                max_depth=8, 
                min_samples_split=20,
                min_samples_leaf=10,
                random_state=self.random_state, 
                n_jobs=-1
            )
            rf.fit(X_train, y_train)
            rf_scores = rf.feature_importances_
            
            # Gradient Boosting importance (with regularization)
            gb = GradientBoostingClassifier(
                n_estimators=100, 
                max_depth=4,
                min_samples_split=20,
                learning_rate=0.05,
                random_state=self.random_state
            )
            gb.fit(X_train, y_train)
            gb_scores = gb.feature_importances_
            
            # Extra Trees importance (with regularization)
            et = ExtraTreesClassifier(
                n_estimators=100, 
                max_depth=8,
                min_samples_split=20,
                min_samples_leaf=10,
                random_state=self.random_state, 
                n_jobs=-1
            )
            et.fit(X_train, y_train)
            et_scores = et.feature_importances_
            
            # Combine scores (weighted average)
            combined_scores = (0.4 * rf_scores + 0.4 * gb_scores + 0.2 * et_scores)
            
            # Select top features
            top_indices = np.argsort(combined_scores)[-k:]
            selected_features = [X_train.columns[i] for i in top_indices]
            
            self.feature_selectors[method] = {
                'selected_features': selected_features,
                'scores': combined_scores[top_indices],
                'n_features': k
            }
            
        elif method == 'rf_importance':
            # Random Forest feature importance
            rf = RandomForestClassifier(n_estimators=100, random_state=self.random_state, n_jobs=-1)
            rf.fit(X_train, y_train)
            
            feature_importance = pd.DataFrame({
                'feature': X_train.columns,
                'importance': rf.feature_importances_
            }).sort_values('importance', ascending=False)
            
            selected_features = feature_importance.head(k)['feature'].tolist()
            
        elif method == 'univariate':
            # Univariate statistical test
            selector = SelectKBest(score_func=f_classif, k=k)
            selector.fit(X_train, y_train)
            
            selected_features = X_train.columns[selector.get_support()].tolist()
            
        elif method == 'rfe':
            # Recursive Feature Elimination
            estimator = LogisticRegression(random_state=self.random_state, max_iter=1000)
            selector = RFE(estimator, n_features_to_select=k)
            selector.fit(X_train, y_train)
            
            selected_features = X_train.columns[selector.get_support()].tolist()
            
        else:
            # Use all features (no selection)
            selected_features = X_train.columns.tolist()
        
        print(f"📊 Feature selection results:")
        print(f"   Method: {method}")
        print(f"   Features selected: {len(selected_features)}")
        print(f"   Top 10 features: {selected_features[:10]}")
        
        if method != 'ensemble':
            self.feature_selectors[method] = {
                'selected_features': selected_features,
                'k': k,
                'method': method
            }
        
        return selected_features
    
    def train_classification_models(self, X_train: pd.DataFrame, y_train: pd.Series,
                                  selected_features: List[str], optimize: bool = False, cv_splits=None) -> Dict:
        """
        Train multiple classification models with optimized hyperparameters.
        
        Args:
            X_train: Training features
            y_train: Training target
            selected_features: Selected features to use
            optimize: Whether to optimize hyperparameters
            cv_splits: Cross-validation splits for optimization
            
        Returns:
            Dictionary of trained models
        """
        print_section_header("Training Classification Models with Optimized Parameters")
        
        X_train_selected = X_train[selected_features]
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train_selected)
        X_train_scaled = pd.DataFrame(X_train_scaled, columns=selected_features, index=X_train_selected.index)
        
        self.scalers['classification'] = scaler
        
        # First get optimized hyperparameters if requested
        optimized_models = {}
        if optimize and cv_splits:
            optimized_models = self.optimize_hyperparameters(X_train_scaled, y_train, cv_splits)
        
        # Use regularized parameters to prevent overfitting
        models = {
            'random_forest': optimized_models.get('random_forest', 
                RandomForestClassifier(
                    n_estimators=200,       # Reduced from 1000 to prevent overfitting
                    max_depth=8,            # Reduced from 15 - key for reducing overfitting
                    min_samples_split=20,   # Increased from 5 - prevents splitting on small samples
                    min_samples_leaf=10,    # Increased from 2 - prevents small leaves
                    max_features='sqrt',    # Use sqrt features to reduce correlation
                    max_samples=0.8,        # Bootstrap 80% of samples
                    random_state=self.random_state,
                    n_jobs=-1,
                    class_weight='balanced'
                )
            ),
            'gradient_boosting': optimized_models.get('gradient_boosting',
                GradientBoostingClassifier(
                    n_estimators=100,       # Reduced from 1000
                    learning_rate=0.01,     # Reduced from 0.05 for better generalization
                    max_depth=4,            # Reduced from 8 - key for reducing overfitting
                    min_samples_split=20,   # Increased from 10
                    min_samples_leaf=10,    # Increased from 4
                    subsample=0.7,          # Reduced from 0.9 - more regularization
                    max_features='sqrt',
                    random_state=self.random_state,
                    validation_fraction=0.1, # Use 10% for early stopping
                    n_iter_no_change=10,    # Early stopping after 10 iterations
                    tol=1e-4
                )
            ),
            'logistic_regression': LogisticRegression(
                random_state=self.random_state,
                max_iter=1000,
                class_weight='balanced',
                C=0.1,                      # Strong regularization (smaller C = stronger regularization)
                penalty='l2',               # L2 regularization
                solver='lbfgs'
            )
        }
        
        # Add XGBoost if available (with regularization to prevent overfitting)
        if XGBOOST_AVAILABLE and xgb is not None:
            try:
                models['xgboost'] = xgb.XGBClassifier(
                    n_estimators=100,           # Reduced from 1000
                    learning_rate=0.01,         # Reduced from 0.05
                    max_depth=4,                # Reduced from 8
                    min_child_weight=10,        # Increased - prevents overfitting
                    subsample=0.7,              # Reduced from 0.9
                    colsample_bytree=0.7,       # Reduced from 0.8
                    gamma=1.0,                  # Minimum loss reduction for split
                    reg_alpha=0.1,              # L1 regularization
                    reg_lambda=1.0,             # L2 regularization
                    random_state=self.random_state,
                    n_jobs=-1,
                    eval_metric='logloss'
                    # Note: early_stopping_rounds requires eval_set during fit()
                )
                print("   ✅ XGBoost model added with regularization")
            except Exception as e:
                print(f"   ⚠️  XGBoost initialization failed: {e}")
        else:
            print("   ⚠️  XGBoost not available - install with: pip install xgboost")
            print("      On macOS: brew install libomp  # Required for XGBoost")
        
        trained_models = {}
        
        for model_name, model in models.items():
            print(f"🤖 Training {model_name}...")
            
            try:
                # Train model
                model.fit(X_train_scaled, y_train)
                trained_models[model_name] = model
                
                # Basic training metrics
                train_pred = model.predict(X_train_scaled)
                train_accuracy = accuracy_score(y_train, train_pred)
                train_f1 = f1_score(y_train, train_pred, zero_division=0)
                
                print(f"   ✅ {model_name}: Training accuracy = {train_accuracy:.3f}, F1 = {train_f1:.3f}")
                
            except Exception as e:
                print(f"   ❌ {model_name} failed: {str(e)}")
        
        self.models = trained_models
        return trained_models
    
    def evaluate_models(self, df: pd.DataFrame, feature_cols: List[str], 
                       target_col: str, time_series_splits: List[Tuple]) -> Dict:
        """
        Evaluate models using time series cross-validation.
        
        Args:
            df: Full dataset
            feature_cols: Feature columns
            target_col: Target column
            time_series_splits: Time series splits
            
        Returns:
            Dictionary with evaluation results
        """
        print_section_header("Model Evaluation with Time Series CV")
        
        evaluation_results = {}
        
        for model_name, model in self.models.items():
            print(f"📊 Evaluating {model_name}...")
            
            fold_results = []
            all_predictions = []
            all_true_labels = []
            all_probabilities = []
            
            for fold, (train_idx, test_idx) in enumerate(time_series_splits):
                # Get fold data
                X_train_fold = df.iloc[train_idx][feature_cols]
                y_train_fold = df.iloc[train_idx][target_col]
                X_test_fold = df.iloc[test_idx][feature_cols]
                y_test_fold = df.iloc[test_idx][target_col]
                
                # Handle missing values
                X_train_fold = X_train_fold.fillna(X_train_fold.median())
                X_test_fold = X_test_fold.fillna(X_train_fold.median())
                
                # Feature selection on training data (reduced to 50 to prevent overfitting)
                selected_features = self.select_features(X_train_fold, y_train_fold, method='ensemble', k=50)
                
                # Select and scale features
                X_train_selected = X_train_fold[selected_features]
                X_test_selected = X_test_fold[selected_features]
                
                # Scale features
                scaler = StandardScaler()
                X_train_scaled = scaler.fit_transform(X_train_selected)
                X_test_scaled = scaler.transform(X_test_selected)
                
                # Train model on fold
                model_fold = self._clone_model(model)
                model_fold.fit(X_train_scaled, y_train_fold)
                
                # Predictions
                y_pred = model_fold.predict(X_test_scaled)
                y_proba = model_fold.predict_proba(X_test_scaled)[:, 1] if hasattr(model_fold, 'predict_proba') else y_pred
                
                # Calculate metrics
                fold_metrics = {
                    'fold': fold,
                    'accuracy': accuracy_score(y_test_fold, y_pred),
                    'precision': precision_score(y_test_fold, y_pred, zero_division=0),
                    'recall': recall_score(y_test_fold, y_pred, zero_division=0),
                    'f1': f1_score(y_test_fold, y_pred, zero_division=0),
                    'auc': roc_auc_score(y_test_fold, y_proba) if len(set(y_test_fold)) > 1 else 0.5
                }
                
                fold_results.append(fold_metrics)
                all_predictions.extend(y_pred)
                all_true_labels.extend(y_test_fold)
                all_probabilities.extend(y_proba)
                
                print(f"   Fold {fold+1}: Accuracy={fold_metrics['accuracy']:.3f}, "
                      f"F1={fold_metrics['f1']:.3f}, AUC={fold_metrics['auc']:.3f}")
            
            # Aggregate results
            cv_results = pd.DataFrame(fold_results)
            
            # Overall metrics
            overall_accuracy = accuracy_score(all_true_labels, all_predictions)
            overall_precision = precision_score(all_true_labels, all_predictions, zero_division=0)
            overall_recall = recall_score(all_true_labels, all_predictions, zero_division=0)
            overall_f1 = f1_score(all_true_labels, all_predictions, zero_division=0)
            overall_auc = roc_auc_score(all_true_labels, all_probabilities) if len(set(all_true_labels)) > 1 else 0.5
            
            # Statistical significance test
            accuracy_pvalue = self._test_accuracy_significance(all_true_labels, all_predictions)
            
            model_evaluation = {
                'model_name': model_name,
                'cv_results': cv_results,
                'mean_accuracy': cv_results['accuracy'].mean(),
                'std_accuracy': cv_results['accuracy'].std(),
                'mean_f1': cv_results['f1'].mean(),
                'std_f1': cv_results['f1'].std(),
                'mean_auc': cv_results['auc'].mean(),
                'std_auc': cv_results['auc'].std(),
                'overall_accuracy': overall_accuracy,
                'overall_precision': overall_precision,
                'overall_recall': overall_recall,
                'overall_f1': overall_f1,
                'overall_auc': overall_auc,
                'accuracy_pvalue': accuracy_pvalue,
                'predictions': all_predictions,
                'true_labels': all_true_labels,
                'probabilities': all_probabilities,
                'confusion_matrix': confusion_matrix(all_true_labels, all_predictions).tolist()
            }
            
            evaluation_results[model_name] = model_evaluation
            
            print(f"   📊 {model_name} CV Results:")
            print(f"      Accuracy: {overall_accuracy:.3f} ± {cv_results['accuracy'].std():.3f}")
            print(f"      F1 Score: {overall_f1:.3f} ± {cv_results['f1'].std():.3f}")
            print(f"      AUC: {overall_auc:.3f} ± {cv_results['auc'].std():.3f}")
            print(f"      P-value: {accuracy_pvalue:.4f}")
        
        self.results = evaluation_results
        return evaluation_results
    
    def _clone_model(self, model):
        """Create a copy of the model with same parameters."""
        from sklearn.base import clone
        try:
            # Use sklearn's clone function which handles complex models properly
            return clone(model)
        except Exception:
            # Fallback: create new instance with same class and simple params
            model_class = type(model)
            # For simple models, get params and recreate
            if hasattr(model, 'get_params'):
                params = model.get_params(deep=False)
                try:
                    return model_class(**params)
                except (TypeError, ValueError):
                    # If that fails, just return a new instance of the same class
                    return model_class()
    
    def _test_accuracy_significance(self, y_true: List, y_pred: List) -> float:
        """
        Test if accuracy is significantly different from random (50%).
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
            
        Returns:
            P-value for significance test
        """
        n_samples = len(y_true)
        n_correct = sum([1 for true, pred in zip(y_true, y_pred) if true == pred])
        
        # Binomial test: H0: accuracy = 0.5
        # Updated for scipy >= 1.12.0 (binom_test was deprecated)
        try:
            # Try new API first (scipy >= 1.7.0)
            result = stats.binomtest(n_correct, n_samples, p=0.5, alternative='two-sided')
            p_value = result.pvalue
        except AttributeError:
            # Fall back to old API for older scipy versions
            p_value = stats.binom_test(n_correct, n_samples, p=0.5, alternative='two-sided')
        
        return p_value
    
    def analyze_feature_importance(self, model_name: str = None) -> pd.DataFrame:
        """
        Analyze feature importance from trained models.
        
        Args:
            model_name: Specific model to analyze (None for best model)
            
        Returns:
            DataFrame with feature importance
        """
        print_section_header("Feature Importance Analysis")
        
        if model_name is None:
            # Select best model based on CV performance
            best_model_name = max(self.results.keys(), 
                                key=lambda x: self.results[x]['overall_f1'])
            model_name = best_model_name
        
        if model_name not in self.models:
            print(f"❌ Model {model_name} not found")
            return pd.DataFrame()
        
        model = self.models[model_name]
        
        # Get feature importance
        if hasattr(model, 'feature_importances_'):
            # Tree-based models
            importance_scores = model.feature_importances_
            feature_names = self.feature_selectors.get('rf_importance', {}).get('selected_features', [])
            
        elif hasattr(model, 'coef_'):
            # Linear models
            importance_scores = np.abs(model.coef_[0])
            feature_names = self.feature_selectors.get('rf_importance', {}).get('selected_features', [])
            
        else:
            print(f"❌ Model {model_name} doesn't support feature importance")
            return pd.DataFrame()
        
        if len(importance_scores) != len(feature_names):
            print(f"⚠️  Mismatch in feature count: {len(importance_scores)} vs {len(feature_names)}")
            feature_names = feature_names[:len(importance_scores)]
        
        # Create feature importance dataframe
        feature_importance_df = pd.DataFrame({
            'feature': feature_names,
            'importance': importance_scores
        }).sort_values('importance', ascending=False)
        
        print(f"📊 Feature Importance for {model_name}:")
        print(f"   Top 10 features:")
        for i, (_, row) in enumerate(feature_importance_df.head(10).iterrows()):
            print(f"      {i+1}. {row['feature']}: {row['importance']:.4f}")
        
        return feature_importance_df
    
    def generate_classification_report(self) -> Dict:
        """
        Generate comprehensive classification report.
        
        Returns:
            Dictionary with comprehensive results
        """
        print_section_header("Generating Classification Report")
        
        if not self.results:
            print("❌ No evaluation results available")
            return {}
        
        # Model comparison
        model_comparison = []
        for model_name, results in self.results.items():
            model_comparison.append({
                'Model': model_name,
                'CV_Accuracy': results['mean_accuracy'],
                'CV_Accuracy_Std': results['std_accuracy'],
                'CV_F1': results['mean_f1'],
                'CV_F1_Std': results['std_f1'],
                'CV_AUC': results['mean_auc'],
                'CV_AUC_Std': results['std_auc'],
                'Overall_Accuracy': results['overall_accuracy'],
                'Overall_F1': results['overall_f1'],
                'Overall_AUC': results['overall_auc'],
                'P_Value': results['accuracy_pvalue'],
                'Significant': results['accuracy_pvalue'] < 0.05
            })
        
        comparison_df = pd.DataFrame(model_comparison).sort_values('Overall_F1', ascending=False)
        
        # Best model
        best_model = comparison_df.iloc[0]['Model']
        best_results = self.results[best_model]
        
        # Feature importance
        feature_importance = self.analyze_feature_importance(best_model)
        
        report = {
            'analysis_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'model_comparison': comparison_df,
            'best_model': best_model,
            'best_model_metrics': {
                'accuracy': best_results['overall_accuracy'],
                'precision': best_results['overall_precision'],
                'recall': best_results['overall_recall'],
                'f1_score': best_results['overall_f1'],
                'auc': best_results['overall_auc'],
                'p_value': best_results['accuracy_pvalue'],
                'statistically_significant': best_results['accuracy_pvalue'] < 0.05
            },
            'feature_importance': feature_importance,
            'confusion_matrix': best_results['confusion_matrix'],
            'cv_results': best_results['cv_results']
        }
        
        print(f"📊 Classification Report Summary:")
        print(f"   Best Model: {best_model}")
        print(f"   Accuracy: {best_results['overall_accuracy']:.3f}")
        print(f"   F1 Score: {best_results['overall_f1']:.3f}")
        print(f"   AUC: {best_results['overall_auc']:.3f}")
        print(f"   Statistical Significance: {'Yes' if best_results['accuracy_pvalue'] < 0.05 else 'No'}")
        print(f"   Top Feature: {feature_importance.iloc[0]['feature'] if not feature_importance.empty else 'N/A'}")
        
        return report
    
    def save_models(self, output_dir: str):
        """
        Save trained models and preprocessors.
        
        Args:
            output_dir: Directory to save models
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Save models
        for model_name, model in self.models.items():
            model_path = output_path / f"{model_name}_classifier.pkl"
            joblib.dump(model, model_path)
            print(f"💾 Saved {model_name} to {model_path}")
        
        # Save preprocessors
        if self.scalers:
            scaler_path = output_path / "classification_scaler.pkl"
            joblib.dump(self.scalers, scaler_path)
        
        if self.feature_selectors:
            selector_path = output_path / "feature_selectors.pkl"
            joblib.dump(self.feature_selectors, selector_path)

def run_classification_pipeline(input_filepath: str, output_dir: str = None):
    """
    Run the complete classification pipeline.
    
    Args:
        input_filepath: Path to processed features CSV
        output_dir: Directory to save results
    """
    print("🎯 STARTING CLASSIFICATION PIPELINE")
    print("=" * 80)
    
    with Timer("Complete Classification Pipeline"):
        # Initialize classifier
        classifier = StockDirectionClassifier()
        
        # Load data
        print("📂 Loading feature data...")
        df = pd.read_csv(input_filepath, parse_dates=['Date'])
        print(f"✅ Loaded data: {df.shape}")
        
        # Set up output directory
        if output_dir is None:
            output_dir = Path(input_filepath).parent.parent / "results" / "classification"
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Step 1: Prepare data
        with Timer("Data Preparation"):
            clean_df, feature_cols, target_col = classifier.prepare_classification_data(df)
        
        # Step 2: Create time series splits
        with Timer("Creating Time Series Splits"):
            ts_splits = classifier.create_time_series_splits(clean_df)
        
        # Step 3: Feature selection and model training
        with Timer("Model Training"):
            # Use first split for initial training
            train_idx, test_idx = ts_splits[0]
            X_train = clean_df.iloc[train_idx][feature_cols]
            y_train = clean_df.iloc[train_idx][target_col]
            
            # Feature selection (using ensemble method with 50 features to reduce overfitting)
            selected_features = classifier.select_features(X_train, y_train, method='ensemble', k=50)
            
            # Train models (with hyperparameter optimization)
            trained_models = classifier.train_classification_models(
                X_train, y_train, selected_features, 
                optimize=False,  # Set to True for hyperparameter optimization (slower)
                cv_splits=5
            )
            
            # Create ensemble model (using scaled features)
            scaler = classifier.scalers.get('classification')
            if scaler is not None:
                X_train_selected = X_train[selected_features]
                from sklearn.preprocessing import StandardScaler
                X_train_scaled = pd.DataFrame(
                    scaler.transform(X_train_selected),
                    columns=selected_features,
                    index=X_train_selected.index
                )
                ensemble_model = classifier.create_ensemble_model(trained_models, X_train_scaled, y_train)
            else:
                ensemble_model = classifier.create_ensemble_model(trained_models, X_train[selected_features], y_train)
            
            trained_models['ensemble'] = ensemble_model
            classifier.models['ensemble'] = ensemble_model
        
        # Step 4: Evaluate models (including ensemble)
        with Timer("Model Evaluation"):
            evaluation_results = classifier.evaluate_models(clean_df, selected_features, target_col, ts_splits)
            
            # Manually add ensemble to models for evaluation if not already there
            if 'ensemble' not in classifier.models and 'ensemble' in trained_models:
                classifier.models['ensemble'] = trained_models['ensemble']
        
        # Step 5: Generate report
        with Timer("Generating Report"):
            classification_report = classifier.generate_classification_report()
        
        # Step 6: Save results
        with Timer("Saving Results"):
            # Save models
            classifier.save_models(output_path / "models")
            
            # Save evaluation results
            comparison_df = classification_report['model_comparison']
            comparison_df.to_csv(output_path / "model_comparison.csv", index=False)
            
            # Save feature importance
            feature_importance = classification_report['feature_importance']
            feature_importance.to_csv(output_path / "feature_importance.csv", index=False)
            
            # Save detailed results
            import json
            
            # Prepare results for JSON (convert numpy types)
            json_results = {}
            for model_name, results in evaluation_results.items():
                json_results[model_name] = {
                    'mean_accuracy': float(results['mean_accuracy']),
                    'std_accuracy': float(results['std_accuracy']),
                    'overall_accuracy': float(results['overall_accuracy']),
                    'overall_f1': float(results['overall_f1']),
                    'overall_auc': float(results['overall_auc']),
                    'p_value': float(results['accuracy_pvalue']),
                    'confusion_matrix': results['confusion_matrix']
                }
            
            with open(output_path / "classification_results.json", 'w') as f:
                json.dump(json_results, f, indent=2)
            
            # Save predictions for analysis
            best_model = classification_report['best_model']
            best_results = evaluation_results[best_model]
            
            predictions_df = pd.DataFrame({
                'true_label': best_results['true_labels'],
                'predicted_label': best_results['predictions'],
                'probability': best_results['probabilities']
            })
            predictions_df.to_csv(output_path / "predictions.csv", index=False)
            
            print(f"💾 All results saved to: {output_path}")
        
        # Final summary
        print("\n" + "=" * 80)
        print("🎯 CLASSIFICATION PIPELINE COMPLETED!")
        print("=" * 80)
        
        best_model = classification_report['best_model']
        best_metrics = classification_report['best_model_metrics']
        
        print(f"📊 Best Model: {best_model}")
        print(f"🎯 Accuracy: {best_metrics['accuracy']:.3f}")
        print(f"📈 F1 Score: {best_metrics['f1_score']:.3f}")
        print(f"📊 AUC: {best_metrics['auc']:.3f}")
        print(f"🔬 Statistically Significant: {'Yes' if best_metrics['statistically_significant'] else 'No'}")
        print(f"💾 Results saved to: {output_path}")
        
        return classifier, classification_report

if __name__ == "__main__":
    # Example usage
    input_file = "/home/claude/data/processed/raw_stock_data_features.csv"
    
    try:
        classifier, report = run_classification_pipeline(input_file)
        print("\n🎉 Classification pipeline completed successfully!")
    except FileNotFoundError:
        print(f"❌ Input file not found: {input_file}")
        print("🔧 Please run the feature engineering pipeline first!")