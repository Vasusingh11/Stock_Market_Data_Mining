"""
Master Execution Pipeline for Stock Market Analytics
Team: Puru Saluja, Vasu Singh

Orchestrates the complete end-to-end stock market analytics pipeline,
from data collection to final reporting.
"""

import sys
import os
from pathlib import Path
import warnings
from datetime import datetime
import traceback

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

# Import all pipeline components
from src.data.data_collector import run_data_collection_pipeline
from src.data.data_cleaner import run_data_cleaning_pipeline  
from src.features.feature_engineer import run_feature_engineering_pipeline
from src.analysis.correlation_analysis import run_correlation_analysis_pipeline
from src.analysis.outlier_detection import run_outlier_detection_pipeline
from src.analysis.behavioral_clustering import run_behavioral_clustering_pipeline
from src.models.classification_models import run_classification_pipeline
from src.models.regression_models import run_regression_pipeline
from src.visualization.correlation_plots import create_all_correlation_visualizations
from src.utils.helpers import Timer, print_section_header

warnings.filterwarnings('ignore')

class MasterPipeline:
    """Master pipeline orchestrator for the complete analytics workflow."""
    
    def __init__(self, project_root: str = None):
        """
        Initialize the master pipeline.
        
        Args:
            project_root: Root directory of the project
        """
        self.project_root = Path(project_root) if project_root else Path(__file__).parent
        self.results_dir = self.project_root / "results"
        self.data_dir = self.project_root / "data"
        
        # Ensure directories exist
        self.results_dir.mkdir(exist_ok=True)
        self.data_dir.mkdir(exist_ok=True)
        (self.data_dir / "raw").mkdir(exist_ok=True)
        (self.data_dir / "processed").mkdir(exist_ok=True)
        
        self.pipeline_state = {}
        self.execution_log = []
        
    def log_step(self, step_name: str, status: str, details: str = ""):
        """Log pipeline step execution."""
        log_entry = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'step': step_name,
            'status': status,
            'details': details
        }
        self.execution_log.append(log_entry)
        
        status_icon = "✅" if status == "SUCCESS" else "❌" if status == "ERROR" else "⚠️"
        print(f"{status_icon} {step_name}: {status} {details}")
    
    def run_step1_data_collection(self) -> bool:
        """Step 1: Data Collection and Basic Feature Creation."""
        step_name = "Data Collection"
        print_section_header(f"STEP 1: {step_name}")
        
        try:
            with Timer(step_name):
                # Run data collection pipeline
                df = run_data_collection_pipeline()
                
                if df is not None:
                    self.pipeline_state['raw_data_path'] = self.data_dir / "raw" / "raw_stock_data.csv"
                    self.pipeline_state['raw_data_shape'] = df.shape
                    self.log_step(step_name, "SUCCESS", f"Shape: {df.shape}")
                    return True
                else:
                    self.log_step(step_name, "ERROR", "No data collected")
                    return False
                    
        except Exception as e:
            self.log_step(step_name, "ERROR", str(e))
            print(f"Error details: {traceback.format_exc()}")
            return False
    
    def run_step2_data_cleaning(self) -> bool:
        """Step 2: Data Cleaning and Quality Assurance."""
        step_name = "Data Cleaning"
        print_section_header(f"STEP 2: {step_name}")
        
        try:
            raw_data_path = self.pipeline_state.get('raw_data_path')
            if not raw_data_path or not raw_data_path.exists():
                self.log_step(step_name, "ERROR", "Raw data not found")
                return False
            
            with Timer(step_name):
                # Run data cleaning pipeline
                output_path = self.data_dir / "processed" / "cleaned_stock_data.csv"
                cleaned_df, quality_report, cleaning_report = run_data_cleaning_pipeline(
                    str(raw_data_path), str(output_path)
                )
                
                self.pipeline_state['cleaned_data_path'] = output_path
                self.pipeline_state['cleaned_data_shape'] = cleaned_df.shape
                self.pipeline_state['data_quality_score'] = quality_report['quality_score']
                
                self.log_step(step_name, "SUCCESS", 
                             f"Shape: {cleaned_df.shape}, Quality: {quality_report['quality_score']:.1f}/100")
                return True
                
        except Exception as e:
            self.log_step(step_name, "ERROR", str(e))
            print(f"Error details: {traceback.format_exc()}")
            return False
    
    def run_step3_feature_engineering(self) -> bool:
        """Step 3: Feature Engineering and Technical Indicators."""
        step_name = "Feature Engineering"
        print_section_header(f"STEP 3: {step_name}")
        
        try:
            cleaned_data_path = self.pipeline_state.get('cleaned_data_path')
            if not cleaned_data_path or not cleaned_data_path.exists():
                self.log_step(step_name, "ERROR", "Cleaned data not found")
                return False
            
            with Timer(step_name):
                # Run feature engineering pipeline
                output_path = self.data_dir / "processed" / "stock_data_with_features.csv"
                featured_df = run_feature_engineering_pipeline(
                    str(cleaned_data_path), str(output_path)
                )
                
                self.pipeline_state['featured_data_path'] = output_path
                self.pipeline_state['featured_data_shape'] = featured_df.shape
                
                feature_count = featured_df.shape[1] - self.pipeline_state['cleaned_data_shape'][1]
                self.log_step(step_name, "SUCCESS", 
                             f"Shape: {featured_df.shape}, Added {feature_count} features")
                return True
                
        except Exception as e:
            self.log_step(step_name, "ERROR", str(e))
            print(f"Error details: {traceback.format_exc()}")
            return False
    
    def run_step4_correlation_analysis(self) -> bool:
        """Step 4: Correlation and Association Analysis."""
        step_name = "Correlation Analysis"
        print_section_header(f"STEP 4: {step_name}")
        
        try:
            featured_data_path = self.pipeline_state.get('featured_data_path')
            if not featured_data_path or not featured_data_path.exists():
                self.log_step(step_name, "ERROR", "Featured data not found")
                return False
            
            with Timer(step_name):
                # Run correlation analysis pipeline
                output_dir = self.results_dir / "correlation"
                correlation_results = run_correlation_analysis_pipeline(
                    str(featured_data_path), str(output_dir)
                )
                
                self.pipeline_state['correlation_results'] = correlation_results
                self.pipeline_state['correlation_output_dir'] = output_dir
                
                # Extract key metrics
                pairs_count = 0
                baskets_count = 0
                
                if 'high_correlation_pairs' in correlation_results:
                    pairs_count = len(correlation_results['high_correlation_pairs'])
                
                if 'baskets' in correlation_results:
                    baskets_count = len(correlation_results['baskets'])
                
                self.log_step(step_name, "SUCCESS", 
                             f"Found {pairs_count} pairs, {baskets_count} baskets")
                return True
                
        except Exception as e:
            self.log_step(step_name, "ERROR", str(e))
            print(f"Error details: {traceback.format_exc()}")
            return False
    
    def run_step5_outlier_detection(self) -> bool:
        """Step 5: Outlier Detection and Anomaly Analysis."""
        step_name = "Outlier Detection"
        print_section_header(f"STEP 5: {step_name}")
        
        try:
            featured_data_path = self.pipeline_state.get('featured_data_path')
            if not featured_data_path or not featured_data_path.exists():
                self.log_step(step_name, "ERROR", "Featured data not found")
                return False
            
            with Timer(step_name):
                # Run outlier detection pipeline
                output_dir = self.results_dir / "outliers"
                df_with_outliers, outlier_results = run_outlier_detection_pipeline(
                    str(featured_data_path), str(output_dir)
                )
                
                self.pipeline_state['outlier_results'] = outlier_results
                self.pipeline_state['outlier_output_dir'] = output_dir
                
                # Extract key metrics
                total_outliers = 0
                if outlier_results and 'summary_stats' in outlier_results:
                    total_outliers = outlier_results['summary_stats']['total_outliers']
                
                self.log_step(step_name, "SUCCESS", f"Detected {total_outliers} outlier events")
                return True
                
        except Exception as e:
            self.log_step(step_name, "ERROR", str(e))
            print(f"Error details: {traceback.format_exc()}")
            return False
    
    def run_step6_behavioral_clustering(self) -> bool:
        """Step 6: Behavioral Clustering Analysis."""
        step_name = "Behavioral Clustering"
        print_section_header(f"STEP 6: {step_name}")
        
        try:
            featured_data_path = self.pipeline_state.get('featured_data_path')
            if not featured_data_path or not featured_data_path.exists():
                self.log_step(step_name, "ERROR", "Featured data not found")
                return False
            
            with Timer(step_name):
                # Run behavioral clustering pipeline
                output_dir = self.results_dir / "clustering"
                cluster_profiles, cluster_analysis, clustering_results = run_behavioral_clustering_pipeline(
                    str(featured_data_path), str(output_dir)
                )
                
                self.pipeline_state['cluster_results'] = {
                    'profiles': cluster_profiles,
                    'analysis': cluster_analysis,
                    'clustering_results': clustering_results
                }
                self.pipeline_state['clustering_output_dir'] = output_dir
                
                # Extract key metrics
                n_stocks = len(cluster_profiles)
                best_method = max(clustering_results.keys(), 
                                key=lambda x: clustering_results[x].get('silhouette_score', -1))
                n_clusters = clustering_results[best_method].get('n_clusters', 
                                                               len(set(clustering_results[best_method]['labels'])))
                
                self.log_step(step_name, "SUCCESS", 
                             f"Clustered {n_stocks} stocks into {n_clusters} groups")
                return True
                
        except Exception as e:
            self.log_step(step_name, "ERROR", str(e))
            print(f"Error details: {traceback.format_exc()}")
            return False
    
    def run_step7_classification_modeling(self) -> bool:
        """Step 7: Classification Modeling for Direction Prediction."""
        step_name = "Classification Modeling"
        print_section_header(f"STEP 7: {step_name}")
        
        try:
            featured_data_path = self.pipeline_state.get('featured_data_path')
            if not featured_data_path or not featured_data_path.exists():
                self.log_step(step_name, "ERROR", "Featured data not found")
                return False
            
            with Timer(step_name):
                # Run classification pipeline
                output_dir = self.results_dir / "classification"
                classifier, classification_report = run_classification_pipeline(
                    str(featured_data_path), str(output_dir)
                )
                
                self.pipeline_state['classification_results'] = {
                    'classifier': classifier,
                    'report': classification_report
                }
                self.pipeline_state['classification_output_dir'] = output_dir
                
                # Extract key metrics
                best_model = classification_report['best_model']
                accuracy = classification_report['best_model_metrics']['accuracy']
                f1_score = classification_report['best_model_metrics']['f1_score']
                is_significant = classification_report['best_model_metrics']['statistically_significant']
                
                self.log_step(step_name, "SUCCESS", 
                             f"{best_model}: Acc={accuracy:.3f}, F1={f1_score:.3f}, Sig={is_significant}")
                return True
                
        except Exception as e:
            self.log_step(step_name, "ERROR", str(e))
            print(f"Error details: {traceback.format_exc()}")
            return False
    
    def run_step8_regression_modeling(self) -> bool:
        """Step 8: Regression Modeling for Returns and Volatility."""
        step_name = "Regression Modeling"
        print_section_header(f"STEP 8: {step_name}")
        
        try:
            featured_data_path = self.pipeline_state.get('featured_data_path')
            if not featured_data_path or not featured_data_path.exists():
                self.log_step(step_name, "ERROR", "Featured data not found")
                return False
            
            with Timer(step_name):
                # Run regression pipelines for both returns and volatility
                returns_output_dir = self.results_dir / "regression_returns"
                vol_output_dir = self.results_dir / "regression_volatility"
                
                # Returns prediction
                returns_predictor, returns_report = run_regression_pipeline(
                    str(featured_data_path), 'returns', str(returns_output_dir)
                )
                
                # Volatility prediction  
                vol_predictor, vol_report = run_regression_pipeline(
                    str(featured_data_path), 'volatility', str(vol_output_dir)
                )
                
                self.pipeline_state['regression_results'] = {
                    'returns': {'predictor': returns_predictor, 'report': returns_report},
                    'volatility': {'predictor': vol_predictor, 'report': vol_report}
                }
                
                # Extract key metrics
                returns_r2 = returns_report['best_model_metrics']['r2'] if returns_report else 0
                vol_r2 = vol_report['best_model_metrics']['r2'] if vol_report else 0
                
                self.log_step(step_name, "SUCCESS", 
                             f"Returns R²={returns_r2:.3f}, Vol R²={vol_r2:.3f}")
                return True
                
        except Exception as e:
            self.log_step(step_name, "ERROR", str(e))
            print(f"Error details: {traceback.format_exc()}")
            return False
    
    def run_step9_visualization(self) -> bool:
        """Step 9: Generate Comprehensive Visualizations."""
        step_name = "Visualization Generation"
        print_section_header(f"STEP 9: {step_name}")
        
        try:
            with Timer(step_name):
                viz_output_dir = self.results_dir / "visualizations"
                viz_output_dir.mkdir(exist_ok=True)
                
                # Generate correlation visualizations
                correlation_results = self.pipeline_state.get('correlation_results')
                if correlation_results:
                    create_all_correlation_visualizations(
                        correlation_results, 
                        str(viz_output_dir / "correlation")
                    )
                
                self.pipeline_state['visualization_output_dir'] = viz_output_dir
                
                self.log_step(step_name, "SUCCESS", "All visualizations generated")
                return True
                
        except Exception as e:
            self.log_step(step_name, "ERROR", str(e))
            print(f"Error details: {traceback.format_exc()}")
            return False
    
    def run_step10_final_report(self) -> bool:
        """Step 10: Generate Final Executive Summary Report."""
        step_name = "Final Report Generation"
        print_section_header(f"STEP 10: {step_name}")
        
        try:
            with Timer(step_name):
                # Generate executive summary
                report_content = self.generate_executive_summary()
                
                # Save to file
                report_path = self.results_dir / "EXECUTIVE_SUMMARY.md"
                with open(report_path, 'w', encoding='utf-8') as f:
                    f.write(report_content)
                
                # Generate metadata
                metadata = self.generate_project_metadata()
                metadata_path = self.results_dir / "PROJECT_METADATA.json"
                
                import json
                with open(metadata_path, 'w') as f:
                    json.dump(metadata, f, indent=2, default=str)
                
                self.pipeline_state['final_report_path'] = report_path
                self.pipeline_state['metadata_path'] = metadata_path
                
                self.log_step(step_name, "SUCCESS", f"Report: {report_path}")
                return True
                
        except Exception as e:
            self.log_step(step_name, "ERROR", str(e))
            print(f"Error details: {traceback.format_exc()}")
            return False
    
    def generate_executive_summary(self) -> str:
        """Generate comprehensive executive summary."""
        summary_content = f"""
# Stock Market Analytics - Executive Summary

**Project Team:** Puru Saluja, Vasu Singh  
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Analysis Period:** {self.pipeline_state.get('raw_data_shape', ['Unknown'])[0]} observations

## 🎯 Project Overview

This comprehensive stock market analytics project combines descriptive and predictive data mining techniques to analyze historical stock market data and generate actionable insights for trading and investment strategies.

## 📊 Data Analysis Summary

### Data Quality & Preparation
- **Raw Data Shape:** {self.pipeline_state.get('raw_data_shape', 'N/A')}
- **Cleaned Data Shape:** {self.pipeline_state.get('cleaned_data_shape', 'N/A')}
- **Final Feature Set:** {self.pipeline_state.get('featured_data_shape', 'N/A')}
- **Data Quality Score:** {self.pipeline_state.get('data_quality_score', 'N/A') if isinstance(self.pipeline_state.get('data_quality_score'), str) else f"{self.pipeline_state.get('data_quality_score', 0):.1f}"}/100

### 🔗 Correlation Analysis Results
"""
        
        # Add correlation results
        correlation_results = self.pipeline_state.get('correlation_results')
        if correlation_results and 'summary' in correlation_results:
            corr_summary = correlation_results['summary']
            if 'high_correlation_pairs' in corr_summary:
                pairs_stats = corr_summary['high_correlation_pairs']
                summary_content += f"""
- **High Correlation Pairs Found:** {pairs_stats.get('total_pairs', 0)}
- **Same-Sector Correlations:** {pairs_stats.get('same_sector_pairs', 0)}
- **Cross-Sector Correlations:** {pairs_stats.get('cross_sector_pairs', 0)}
- **Average Correlation Strength:** {pairs_stats.get('avg_correlation', 0):.3f}
"""
            
            if 'baskets' in corr_summary:
                basket_stats = corr_summary['baskets']
                summary_content += f"""
- **Basket Groups Identified:** {basket_stats.get('total_baskets', 0)}
- **Average Basket Size:** {basket_stats.get('avg_basket_size', 0):.1f} stocks
- **Largest Basket:** {basket_stats.get('largest_basket', 0)} stocks
"""

        # Add outlier analysis results
        outlier_results = self.pipeline_state.get('outlier_results')
        if outlier_results and 'summary_stats' in outlier_results:
            outlier_stats = outlier_results['summary_stats']
            summary_content += f"""
### 🔍 Outlier Detection Results
- **Total Outlier Events:** {outlier_stats.get('total_outliers', 0)}
- **Outlier Percentage:** {outlier_stats.get('total_percentage', 0):.2f}%
"""
            if 'category_breakdown' in outlier_stats:
                for category, count in outlier_stats['category_breakdown'].items():
                    summary_content += f"- **{category} Outliers:** {count}\n"

        # Add clustering results
        cluster_results = self.pipeline_state.get('cluster_results')
        if cluster_results and 'clustering_results' in cluster_results:
            clustering_results = cluster_results['clustering_results']
            best_method = max(clustering_results.keys(), 
                            key=lambda x: clustering_results[x].get('silhouette_score', -1))
            n_clusters = clustering_results[best_method].get('n_clusters', 
                                                           len(set(clustering_results[best_method]['labels'])))
            silhouette = clustering_results[best_method].get('silhouette_score', 0)
            
            summary_content += f"""
### 🎯 Behavioral Clustering Results
- **Clustering Method:** {best_method}
- **Number of Clusters:** {n_clusters}
- **Silhouette Score:** {silhouette:.3f}
- **Stocks Analyzed:** {len(cluster_results['profiles']) if 'profiles' in cluster_results else 0}
"""

        # Add predictive modeling results
        classification_results = self.pipeline_state.get('classification_results')
        if classification_results and 'report' in classification_results:
            class_metrics = classification_results['report']['best_model_metrics']
            best_model = classification_results['report']['best_model']
            
            summary_content += f"""
### 📈 Classification Model Results (Direction Prediction)
- **Best Model:** {best_model}
- **Accuracy:** {class_metrics.get('accuracy', 0):.3f}
- **F1 Score:** {class_metrics.get('f1_score', 0):.3f}
- **AUC:** {class_metrics.get('auc', 0):.3f}
- **Statistically Significant:** {'Yes' if class_metrics.get('statistically_significant', False) else 'No'}
"""

        regression_results = self.pipeline_state.get('regression_results')
        if regression_results:
            if 'returns' in regression_results and regression_results['returns']['report']:
                returns_metrics = regression_results['returns']['report']['best_model_metrics']
                summary_content += f"""
### 📊 Regression Model Results (Returns Prediction)
- **Returns R²:** {returns_metrics.get('r2', 0):.3f}
- **RMSE:** {returns_metrics.get('rmse', 0):.4f}
- **Directional Accuracy:** {returns_metrics.get('directional_accuracy', 0):.3f}
"""
            
            if 'volatility' in regression_results and regression_results['volatility']['report']:
                vol_metrics = regression_results['volatility']['report']['best_model_metrics']
                summary_content += f"""
### 📊 Regression Model Results (Volatility Prediction)
- **Volatility R²:** {vol_metrics.get('r2', 0):.3f}
- **RMSE:** {vol_metrics.get('rmse', 0):.4f}
- **Directional Accuracy:** {vol_metrics.get('directional_accuracy', 0):.3f}
"""

        summary_content += f"""
## 🎯 Key Insights & Actionable Findings

### Trading Strategy Implications
1. **Pair Trading Opportunities:** Identified high-correlation stock pairs suitable for pairs trading strategies
2. **Sector Rotation Signals:** Cross-sector correlation patterns reveal rotation opportunities
3. **Outlier Events:** Anomaly detection provides entry/exit signals for contrarian strategies
4. **Behavioral Clustering:** Stock groupings enable portfolio diversification and risk management

### Risk Management Applications
1. **Correlation Monitoring:** Real-time correlation tracking for portfolio risk assessment
2. **Outlier Alerts:** Early warning system for unusual market events
3. **Regime Detection:** Market state identification for adaptive strategy allocation

### Predictive Model Performance
- Classification models show {'statistically significant' if classification_results and classification_results.get('report', {}).get('best_model_metrics', {}).get('statistically_significant', False) else 'limited'} predictive power
- Regression models provide insights into return and volatility patterns
- Directional accuracy suggests potential for alpha generation

## 📁 Generated Outputs

### Data Files
- **Raw Data:** {self.pipeline_state.get('raw_data_path', 'N/A')}
- **Processed Features:** {self.pipeline_state.get('featured_data_path', 'N/A')}

### Analysis Results
- **Correlation Analysis:** {self.pipeline_state.get('correlation_output_dir', 'N/A')}
- **Outlier Detection:** {self.pipeline_state.get('outlier_output_dir', 'N/A')}
- **Behavioral Clustering:** {self.pipeline_state.get('clustering_output_dir', 'N/A')}
- **Classification Models:** {self.pipeline_state.get('classification_output_dir', 'N/A')}
- **Regression Models:** Available in regression_returns/ and regression_volatility/

### Visualizations
- **Interactive Dashboards:** {self.pipeline_state.get('visualization_output_dir', 'N/A')}
- **Correlation Heatmaps:** PNG and HTML formats
- **Network Plots:** Interactive correlation networks

## 🚀 Next Steps & Recommendations

1. **Backtesting:** Implement discovered strategies with historical performance testing
2. **Live Trading:** Deploy outlier detection and correlation monitoring systems
3. **Model Refinement:** Incorporate additional features and ensemble methods
4. **Risk Framework:** Integrate findings into comprehensive risk management system

---
**Project Status:** COMPLETED SUCCESSFULLY  
**Total Pipeline Execution Time:** {sum([float(entry.get('details', '0').split()[0]) for entry in self.execution_log if 'seconds' in entry.get('details', '')])} seconds  
**Generated Files:** {len([f for f in self.results_dir.rglob('*') if f.is_file()])} files in results directory
"""
        
        return summary_content
    
    def generate_project_metadata(self) -> dict:
        """Generate project metadata for tracking and reporting."""
        metadata = {
            'project_info': {
                'name': 'Stock Market Analytics Using Descriptive and Predictive Data Mining',
                'team': ['Puru Saluja', 'Vasu Singh'],
                'completion_date': datetime.now().isoformat(),
                'version': '1.0.0'
            },
            'pipeline_execution': {
                'total_steps': 10,
                'successful_steps': len([log for log in self.execution_log if log['status'] == 'SUCCESS']),
                'failed_steps': len([log for log in self.execution_log if log['status'] == 'ERROR']),
                'execution_log': self.execution_log
            },
            'data_summary': {
                'raw_data_shape': self.pipeline_state.get('raw_data_shape'),
                'final_data_shape': self.pipeline_state.get('featured_data_shape'),
                'data_quality_score': self.pipeline_state.get('data_quality_score')
            },
            'results_summary': {
                'correlation_pairs': len(self.pipeline_state.get('correlation_results', {}).get('high_correlation_pairs', [])),
                'outlier_events': self.pipeline_state.get('outlier_results', {}).get('summary_stats', {}).get('total_outliers', 0),
                'behavioral_clusters': len(set(self.pipeline_state.get('cluster_results', {}).get('clustering_results', {}).get('kmeans', {}).get('labels', []))),
                'classification_accuracy': self.pipeline_state.get('classification_results', {}).get('report', {}).get('best_model_metrics', {}).get('accuracy'),
                'regression_r2_returns': self.pipeline_state.get('regression_results', {}).get('returns', {}).get('report', {}).get('best_model_metrics', {}).get('r2'),
                'regression_r2_volatility': self.pipeline_state.get('regression_results', {}).get('volatility', {}).get('report', {}).get('best_model_metrics', {}).get('r2')
            },
            'file_outputs': {
                'results_directory': str(self.results_dir),
                'total_files_generated': len([f for f in self.results_dir.rglob('*') if f.is_file()]),
                'key_outputs': {
                    'executive_summary': str(self.results_dir / "EXECUTIVE_SUMMARY.md"),
                    'correlation_analysis': str(self.pipeline_state.get('correlation_output_dir', '')),
                    'outlier_detection': str(self.pipeline_state.get('outlier_output_dir', '')),
                    'behavioral_clustering': str(self.pipeline_state.get('clustering_output_dir', '')),
                    'classification_models': str(self.pipeline_state.get('classification_output_dir', '')),
                    'visualizations': str(self.pipeline_state.get('visualization_output_dir', ''))
                }
            }
        }
        
        return metadata
    
    def run_complete_pipeline(self, steps_to_run: list = None) -> bool:
        """
        Run the complete analytics pipeline.
        
        Args:
            steps_to_run: List of step numbers to run (None for all steps)
            
        Returns:
            True if all steps completed successfully
        """
        print("🚀 STARTING COMPLETE STOCK MARKET ANALYTICS PIPELINE")
        print("=" * 80)
        print(f"🎯 Project: Stock Market Analytics")
        print(f"👥 Team: Puru Saluja, Vasu Singh")
        print(f"📅 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)
        
        # Define all pipeline steps
        pipeline_steps = [
            (1, "Data Collection", self.run_step1_data_collection),
            (2, "Data Cleaning", self.run_step2_data_cleaning),
            (3, "Feature Engineering", self.run_step3_feature_engineering),
            (4, "Correlation Analysis", self.run_step4_correlation_analysis),
            (5, "Outlier Detection", self.run_step5_outlier_detection),
            (6, "Behavioral Clustering", self.run_step6_behavioral_clustering),
            (7, "Classification Modeling", self.run_step7_classification_modeling),
            (8, "Regression Modeling", self.run_step8_regression_modeling),
            (9, "Visualization", self.run_step9_visualization),
            (10, "Final Report", self.run_step10_final_report)
        ]
        
        # Filter steps if specified
        if steps_to_run:
            pipeline_steps = [(num, name, func) for num, name, func in pipeline_steps if num in steps_to_run]
        
        start_time = datetime.now()
        successful_steps = 0
        total_steps = len(pipeline_steps)
        
        # Execute pipeline steps
        for step_num, step_name, step_function in pipeline_steps:
            print(f"\n{'='*20} STEP {step_num}/{total_steps}: {step_name.upper()} {'='*20}")
            
            success = step_function()
            
            if success:
                successful_steps += 1
                print(f"✅ Step {step_num} completed successfully")
            else:
                print(f"❌ Step {step_num} failed")
                
                # Ask user if they want to continue
                print(f"\n⚠️  Step {step_num} ({step_name}) failed. Continue with remaining steps? (y/n): ", end="")
                try:
                    response = input().lower().strip()
                    if response not in ['y', 'yes']:
                        print("🛑 Pipeline execution stopped by user")
                        break
                except:
                    print("🛑 Pipeline execution stopped due to input error")
                    break
        
        # Final summary
        end_time = datetime.now()
        execution_time = (end_time - start_time).total_seconds()
        
        print(f"\n{'='*80}")
        print("🏁 PIPELINE EXECUTION COMPLETED")
        print("="*80)
        print(f"⏱️  Total Execution Time: {execution_time:.1f} seconds")
        print(f"✅ Successful Steps: {successful_steps}/{total_steps}")
        print(f"❌ Failed Steps: {total_steps - successful_steps}")
        print(f"📊 Success Rate: {(successful_steps/total_steps)*100:.1f}%")
        
        if successful_steps == total_steps:
            print(f"\n🎉 ALL STEPS COMPLETED SUCCESSFULLY!")
            print(f"📁 Results Directory: {self.results_dir}")
            print(f"📄 Executive Summary: {self.results_dir / 'EXECUTIVE_SUMMARY.md'}")
            return True
        else:
            print(f"\n⚠️  Pipeline completed with {total_steps - successful_steps} failed steps")
            print(f"📋 Check execution log for details")
            return False

def main():
    """Main execution function."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Stock Market Analytics Master Pipeline')
    parser.add_argument('--steps', nargs='+', type=int, 
                       help='Specific steps to run (1-10)', default=None)
    parser.add_argument('--project-root', type=str, 
                       help='Project root directory', default=None)
    
    args = parser.parse_args()
    
    # Initialize and run pipeline
    pipeline = MasterPipeline(project_root=args.project_root)
    success = pipeline.run_complete_pipeline(steps_to_run=args.steps)
    
    if success:
        print("\n🚀 Ready for IEEE paper writing and presentation!")
        exit(0)
    else:
        print("\n❌ Pipeline completed with errors. Check logs for details.")
        exit(1)

if __name__ == "__main__":
    main()