"""
Regression Models Module for Stock Market Analytics
Team: Puru Saluja, Vasu Singh

Implements regression models to predict next-day stock returns and volatility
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
from sklearn.model_selection import TimeSeriesSplit, cross_val_score
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge, ElasticNet, LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import SelectKBest, f_regression, RFE
from scipy import stats
import joblib

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))
from utils.config import get_config
from utils.helpers import Timer, print_section_header

warnings.filterwarnings('ignore')

class StockReturnRegressor:
    """Comprehensive regression system for stock return/volatility prediction."""
    
    def __init__(self, config=None):
        """
        Initialize the regressor.
        
        Args:
            config: Configuration object
        """
        self.config = config or get_config()
        self.models = {}
        self.scalers = {}
        self.feature_selectors = {}
        self.results = {}
        self.cv_splits = self.config.get('models.regression.cv_splits', 5)
        self.random_state = self.config.get('models.regression.random_state', 42)
        
    def prepare_regression_data(self, df: pd.DataFrame, target_type: str = 'returns') -> Tuple[pd.DataFrame, List[str], str]:
        """
        Prepare data for regression tasks.
        
        Args:
            df: Input DataFrame with features and targets
            target_type: 'returns' or 'volatility'
            
        Returns:
            Tuple of (prepared_data, feature_columns, target_column)
        """
        print_section_header(f"Preparing Regression Data ({target_type})")
        
        df = df.sort_values(['Symbol', 'Date'])
        
        target_col = None
        if target_type == 'returns':
            # Predict next day return
            df['Target'] = df.groupby('Symbol')['Returns'].shift(-1)
            target_col = 'Target'
        elif target_type == 'volatility':
            # Predict next 5-day volatility
            df['Target'] = df.groupby('Symbol')['Returns'].transform(
                lambda x: x.rolling(5).std().shift(-5)
            )
            target_col = 'Target'
        else:
            raise ValueError(f"Unknown target type: {target_type}")
        
        # Select features
        exclude_cols = [
            'Date', 'Symbol', 'Sector', 'Open', 'High', 'Low', 'Close', 'Volume',
            target_col, 'Next_Day_Return', 'Next_Day_Direction'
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
        missing_threshold = 0.3
        valid_features = []
        for col in feature_cols:
            if df[col].isnull().sum() / len(df) < missing_threshold:
                valid_features.append(col)
        
        feature_cols = valid_features
        
        # Remove rows with missing target
        clean_df = df.dropna(subset=[target_col])
        
        # Remove rows with too many missing features
        feature_missing = clean_df[feature_cols].isnull().sum(axis=1)
        max_missing = len(feature_cols) * 0.2
        clean_df = clean_df[feature_missing <= max_missing]
        
        # Fill remaining missing values
        clean_df[feature_cols] = clean_df[feature_cols].fillna(clean_df[feature_cols].median())
        
        print(f"📊 Data preparation summary:")
        print(f"   Samples: {len(df)} → {len(clean_df)}")
        print(f"   Features: {len(df.columns)} → {len(feature_cols)}")
        print(f"   Target: {target_col} ({target_type})")
        
        return clean_df, feature_cols, target_col

    def create_time_series_splits(self, df: pd.DataFrame, test_size: float = 0.2) -> List[Tuple[np.ndarray, np.ndarray]]:
        """Create time series cross-validation splits."""
        print_section_header("Creating Time Series Splits")
        
        df_sorted = df.sort_values('Date').reset_index(drop=True)
        total_days = len(df_sorted['Date'].unique())
        test_days = int(total_days * test_size)
        train_days = total_days - test_days
        
        splits = []
        min_train_days = int(total_days * 0.5)
        unique_dates = sorted(df_sorted['Date'].unique())
        
        for i in range(self.cv_splits):
            train_end_idx = min_train_days + i * (train_days - min_train_days) // (self.cv_splits - 1)
            train_end_date = unique_dates[train_end_idx]
            
            train_mask = df_sorted['Date'] <= train_end_date
            test_mask = (df_sorted['Date'] > train_end_date) & (df_sorted['Date'] <= unique_dates[min(train_end_idx + test_days, len(unique_dates) - 1)])
            
            train_indices = df_sorted[train_mask].index.values
            test_indices = df_sorted[test_mask].index.values
            
            if len(train_indices) > 0 and len(test_indices) > 0:
                splits.append((train_indices, test_indices))
                print(f"   Split {i+1}: Train {len(train_indices)}, Test {len(test_indices)}")
                
        return splits

    def train_regression_models(self, X_train: pd.DataFrame, y_train: pd.Series, selected_features: List[str]) -> Dict:
        """Train regression models."""
        print_section_header("Training Regression Models")
        
        X_train_selected = X_train[selected_features]
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train_selected)
        self.scalers['regression'] = scaler
        
        models_config = self.config.get('models.regression.algorithms', ['random_forest', 'ridge'])
        trained_models = {}
        
        for model_name in models_config:
            print(f"🤖 Training {model_name}...")
            try:
                if model_name == 'random_forest':
                    model = RandomForestRegressor(n_estimators=100, max_depth=10, random_state=self.random_state, n_jobs=-1)
                elif model_name == 'gradient_boosting':
                    model = GradientBoostingRegressor(n_estimators=100, max_depth=5, random_state=self.random_state)
                elif model_name == 'ridge':
                    model = Ridge(alpha=1.0)
                elif model_name == 'elastic_net':
                    model = ElasticNet(alpha=1.0, l1_ratio=0.5)
                else:
                    continue
                
                model.fit(X_train_scaled, y_train)
                trained_models[model_name] = model
                
                train_pred = model.predict(X_train_scaled)
                r2 = r2_score(y_train, train_pred)
                print(f"   ✅ {model_name}: Training R2 = {r2:.3f}")
                
            except Exception as e:
                print(f"   ❌ {model_name} failed: {str(e)}")
                
        self.models = trained_models
        return trained_models

    def evaluate_models(self, df: pd.DataFrame, feature_cols: List[str], target_col: str, time_series_splits: List[Tuple]) -> Dict:
        """Evaluate models using time series CV."""
        print_section_header("Model Evaluation")
        
        evaluation_results = {}
        
        for model_name, model in self.models.items():
            print(f"📊 Evaluating {model_name}...")
            fold_results = []
            all_predictions = []
            all_true = []
            
            for fold, (train_idx, test_idx) in enumerate(time_series_splits):
                X_train_fold = df.iloc[train_idx][feature_cols].fillna(0)
                y_train_fold = df.iloc[train_idx][target_col]
                X_test_fold = df.iloc[test_idx][feature_cols].fillna(0)
                y_test_fold = df.iloc[test_idx][target_col]
                
                scaler = StandardScaler()
                X_train_scaled = scaler.fit_transform(X_train_fold)
                X_test_scaled = scaler.transform(X_test_fold)
                
                model.fit(X_train_scaled, y_train_fold)
                y_pred = model.predict(X_test_scaled)
                
                mse = mean_squared_error(y_test_fold, y_pred)
                rmse = np.sqrt(mse)
                mae = mean_absolute_error(y_test_fold, y_pred)
                r2 = r2_score(y_test_fold, y_pred)
                
                # Directional accuracy
                direction_match = np.sign(y_pred) == np.sign(y_test_fold)
                directional_accuracy = direction_match.mean()
                
                fold_results.append({
                    'fold': fold,
                    'mse': mse, 'rmse': rmse, 'mae': mae, 'r2': r2,
                    'directional_accuracy': directional_accuracy
                })
                
                all_predictions.extend(y_pred)
                all_true.extend(y_test_fold)
                
            cv_results = pd.DataFrame(fold_results)
            
            evaluation_results[model_name] = {
                'cv_results': cv_results,
                'mean_r2': cv_results['r2'].mean(),
                'mean_rmse': cv_results['rmse'].mean(),
                'mean_directional_accuracy': cv_results['directional_accuracy'].mean(),
                'best_model_metrics': {
                    'r2': cv_results['r2'].mean(),
                    'rmse': cv_results['rmse'].mean(),
                    'directional_accuracy': cv_results['directional_accuracy'].mean()
                }
            }
            
            print(f"   📊 {model_name}: R2={cv_results['r2'].mean():.3f}, RMSE={cv_results['rmse'].mean():.4f}")
            
        self.results = evaluation_results
        return evaluation_results

def run_regression_pipeline(input_filepath: str, target_type: str = 'returns', output_dir: str = None):
    """Run the regression pipeline."""
    print(f"🎯 STARTING REGRESSION PIPELINE ({target_type.upper()})")
    print("=" * 80)
    
    regressor = StockReturnRegressor()
    
    print("📂 Loading feature data...")
    df = pd.read_csv(input_filepath, parse_dates=['Date'])
    
    if output_dir is None:
        output_dir = Path(input_filepath).parent.parent / "results" / f"regression_{target_type}"
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    clean_df, feature_cols, target_col = regressor.prepare_regression_data(df, target_type)
    ts_splits = regressor.create_time_series_splits(clean_df)
    
    train_idx, _ = ts_splits[0]
    X_train = clean_df.iloc[train_idx][feature_cols]
    y_train = clean_df.iloc[train_idx][target_col]
    
    trained_models = regressor.train_regression_models(X_train, y_train, feature_cols)
    evaluation_results = regressor.evaluate_models(clean_df, feature_cols, target_col, ts_splits)
    
    # Find best model
    best_model_name = max(evaluation_results.keys(), key=lambda x: evaluation_results[x]['mean_r2'])
    best_report = {
        'best_model': best_model_name,
        'best_model_metrics': evaluation_results[best_model_name]['best_model_metrics']
    }
    
    print("\n" + "=" * 80)
    print("🎯 REGRESSION PIPELINE COMPLETED!")
    print(f"📊 Best Model: {best_model_name}")
    print(f"📈 R2: {best_report['best_model_metrics']['r2']:.3f}")
    
    return regressor, best_report

if __name__ == "__main__":
    pass
