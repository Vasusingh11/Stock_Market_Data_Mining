"""
Behavioral Clustering Module for Stock Market Analytics
Lead: Puru Saluja (took over from Rupesh Sasmal)

Groups stocks into behavioral regimes based on momentum, mean-reversion,
volatility patterns, and beta characteristics.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Union
from pathlib import Path
import sys
import warnings
from scipy import stats
from scipy.cluster.hierarchy import dendrogram, linkage, fcluster
from sklearn.cluster import KMeans, AgglomerativeClustering, DBSCAN, SpectralClustering
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score, calinski_harabasz_score
from sklearn.manifold import TSNE

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))
from utils.config import get_config
from utils.helpers import Timer, print_section_header

warnings.filterwarnings('ignore')

class BehavioralClusteringAnalyzer:
    """Advanced behavioral clustering for stock market regime identification."""
    
    def __init__(self, config=None):
        """
        Initialize behavioral clustering analyzer.
        
        Args:
            config: Configuration object
        """
        self.config = config or get_config()
        self.n_clusters = self.config.get('analysis.n_clusters', 4)
        self.cluster_results = {}
        self.scaler = StandardScaler()
        
    def prepare_clustering_features(self, df: pd.DataFrame, 
                                  feature_set: str = 'comprehensive') -> pd.DataFrame:
        """
        Prepare features for behavioral clustering analysis.
        
        Args:
            df: Input DataFrame
            feature_set: Type of features to use ('momentum', 'volatility', 'comprehensive')
            
        Returns:
            DataFrame with clustering features per symbol
        """
        print_section_header(f"Preparing Clustering Features - Set: {feature_set}")
        
        # Aggregate features by symbol (create stock profiles)
        stock_profiles = []
        
        for symbol in df['Symbol'].unique():
            symbol_data = df[df['Symbol'] == symbol].sort_values('Date')
            
            if len(symbol_data) < 50:  # Minimum data points
                continue
            
            # Basic statistics
            profile = {
                'Symbol': symbol,
                'Sector': self.config.get_sector_for_symbol(symbol),
                'Data_Points': len(symbol_data),
                'Date_Range': (symbol_data['Date'].min(), symbol_data['Date'].max())
            }
            
            # Returns characteristics
            returns = symbol_data['Returns'].dropna()
            if len(returns) > 10:
                profile.update({
                    'Avg_Return': returns.mean(),
                    'Volatility': returns.std(),
                    'Skewness': returns.skew(),
                    'Kurtosis': returns.kurtosis(),
                    'Max_Return': returns.max(),
                    'Min_Return': returns.min(),
                    'Positive_Return_Ratio': (returns > 0).mean(),
                    'Sharpe_Ratio': returns.mean() / returns.std() if returns.std() > 0 else 0
                })
            
            # Momentum characteristics
            if 'Momentum_20' in symbol_data.columns:
                momentum = symbol_data['Momentum_20'].dropna()
                if len(momentum) > 10:
                    profile.update({
                        'Avg_Momentum': momentum.mean(),
                        'Momentum_Volatility': momentum.std(),
                        'Momentum_Persistence': self._calculate_momentum_persistence(momentum),
                        'Momentum_Reversals': self._calculate_momentum_reversals(momentum)
                    })
            
            # Mean reversion characteristics
            if 'BB_Position' in symbol_data.columns:
                bb_pos = symbol_data['BB_Position'].dropna()
                if len(bb_pos) > 10:
                    profile.update({
                        'Mean_Reversion_Tendency': self._calculate_mean_reversion_tendency(bb_pos),
                        'Overbought_Frequency': (bb_pos > 0.8).mean(),
                        'Oversold_Frequency': (bb_pos < 0.2).mean(),
                        'BB_Range_Usage': bb_pos.std()
                    })
            
            # Volatility regime characteristics
            if 'Volatility_20' in symbol_data.columns:
                vol = symbol_data['Volatility_20'].dropna()
                if len(vol) > 10:
                    profile.update({
                        'Avg_Volatility': vol.mean(),
                        'Vol_of_Vol': vol.std(),
                        'High_Vol_Frequency': (vol > vol.quantile(0.8)).mean(),
                        'Low_Vol_Frequency': (vol < vol.quantile(0.2)).mean(),
                        'Vol_Regime_Switches': self._calculate_volatility_regime_switches(vol)
                    })
            
            # Beta and market relationship
            if 'Beta' in symbol_data.columns:
                beta = symbol_data['Beta'].dropna()
                if len(beta) > 10:
                    profile.update({
                        'Avg_Beta': beta.mean(),
                        'Beta_Stability': 1 / (beta.std() + 0.001),  # Inverse of volatility
                        'High_Beta_Frequency': (beta > 1.2).mean(),
                        'Low_Beta_Frequency': (beta < 0.8).mean()
                    })
            
            # Volume characteristics
            if 'Volume_Ratio' in symbol_data.columns:
                vol_ratio = symbol_data['Volume_Ratio'].dropna()
                if len(vol_ratio) > 10:
                    profile.update({
                        'Avg_Volume_Ratio': vol_ratio.mean(),
                        'Volume_Spikes_Frequency': (vol_ratio > 3).mean(),
                        'Low_Volume_Frequency': (vol_ratio < 0.5).mean(),
                        'Volume_Volatility': vol_ratio.std()
                    })
            
            # Technical indicator behavior
            if 'RSI' in symbol_data.columns:
                rsi = symbol_data['RSI'].dropna()
                if len(rsi) > 10:
                    profile.update({
                        'Avg_RSI': rsi.mean(),
                        'RSI_Volatility': rsi.std(),
                        'Overbought_RSI_Freq': (rsi > 70).mean(),
                        'Oversold_RSI_Freq': (rsi < 30).mean()
                    })
            
            # Correlation with market
            if 'Market_Returns' in symbol_data.columns:
                market_corr = symbol_data['Returns'].corr(symbol_data['Market_Returns'])
                profile['Market_Correlation'] = market_corr if not pd.isna(market_corr) else 0
            
            # Trend following vs contrarian behavior
            if 'Momentum_5' in symbol_data.columns and 'Returns' in symbol_data.columns:
                momentum_5 = symbol_data['Momentum_5'].shift(1)  # Previous momentum
                next_returns = symbol_data['Returns']
                
                # Correlation between past momentum and future returns
                trend_following = momentum_5.corr(next_returns)
                profile['Trend_Following_Score'] = trend_following if not pd.isna(trend_following) else 0
            
            stock_profiles.append(profile)
        
        profiles_df = pd.DataFrame(stock_profiles)
        
        # Feature selection based on feature_set parameter
        if feature_set == 'momentum':
            feature_cols = [col for col in profiles_df.columns if any(
                term in col for term in ['Momentum', 'Trend', 'Persistence', 'Sharpe']
            )]
        elif feature_set == 'volatility':
            feature_cols = [col for col in profiles_df.columns if any(
                term in col for term in ['Volatility', 'Vol_', 'Beta', 'High_Vol', 'Low_Vol']
            )]
        elif feature_set == 'mean_reversion':
            feature_cols = [col for col in profiles_df.columns if any(
                term in col for term in ['Reversion', 'BB_', 'RSI', 'Overbought', 'Oversold']
            )]
        else:  # comprehensive
            # Use all numeric columns except identifiers
            feature_cols = profiles_df.select_dtypes(include=[np.number]).columns.tolist()
            exclude_cols = ['Data_Points']
            feature_cols = [col for col in feature_cols if col not in exclude_cols]
        
        print(f"📊 Prepared clustering features:")
        print(f"   Stocks: {len(profiles_df)}")
        print(f"   Features: {len(feature_cols)}")
        print(f"   Feature set: {feature_set}")
        
        return profiles_df, feature_cols
    
    def _calculate_momentum_persistence(self, momentum_series: pd.Series) -> float:
        """Calculate momentum persistence score."""
        if len(momentum_series) < 5:
            return 0.0
        
        # Count sequences where momentum maintains same sign
        sign_changes = (np.sign(momentum_series) != np.sign(momentum_series.shift(1))).sum()
        persistence = 1 - (sign_changes / len(momentum_series))
        return persistence
    
    def _calculate_momentum_reversals(self, momentum_series: pd.Series) -> float:
        """Calculate momentum reversal frequency."""
        if len(momentum_series) < 5:
            return 0.0
        
        # Identify strong momentum periods that reverse
        strong_momentum = abs(momentum_series) > momentum_series.std()
        reversals = 0
        
        for i in range(1, len(momentum_series)):
            if strong_momentum.iloc[i-1] and strong_momentum.iloc[i]:
                if np.sign(momentum_series.iloc[i-1]) != np.sign(momentum_series.iloc[i]):
                    reversals += 1
        
        return reversals / len(momentum_series)
    
    def _calculate_mean_reversion_tendency(self, bb_position: pd.Series) -> float:
        """Calculate mean reversion tendency based on Bollinger Band behavior."""
        if len(bb_position) < 10:
            return 0.0
        
        # Calculate how often extreme positions (>0.8 or <0.2) revert to center
        extreme_positions = (bb_position > 0.8) | (bb_position < 0.2)
        if extreme_positions.sum() < 5:
            return 0.0
        
        # Look at next 5 periods after extreme positions
        reversion_count = 0
        total_extremes = 0
        
        for i in range(len(bb_position) - 5):
            if extreme_positions.iloc[i]:
                next_5_avg = bb_position.iloc[i+1:i+6].mean()
                # Check if position moved toward center (0.5)
                if abs(next_5_avg - 0.5) < abs(bb_position.iloc[i] - 0.5):
                    reversion_count += 1
                total_extremes += 1
        
        return reversion_count / total_extremes if total_extremes > 0 else 0.0
    
    def _calculate_volatility_regime_switches(self, volatility: pd.Series) -> int:
        """Calculate number of volatility regime switches."""
        if len(volatility) < 20:
            return 0
        
        # Define high/low volatility regimes based on rolling quantiles
        rolling_high = volatility.rolling(20).quantile(0.75)
        rolling_low = volatility.rolling(20).quantile(0.25)
        
        regime = pd.Series(index=volatility.index, dtype=str)
        regime[volatility > rolling_high] = 'High'
        regime[volatility < rolling_low] = 'Low'
        regime = regime.fillna('Medium')
        
        # Count regime switches
        switches = (regime != regime.shift(1)).sum()
        return switches
    
    def perform_clustering_analysis(self, profiles_df: pd.DataFrame, 
                                  feature_cols: List[str],
                                  methods: List[str] = None) -> Dict:
        """
        Perform multiple clustering methods and compare results.
        
        Args:
            profiles_df: Stock profiles DataFrame
            feature_cols: Features to use for clustering
            methods: Clustering methods to try
            
        Returns:
            Dictionary with clustering results
        """
        if methods is None:
            methods = ['kmeans', 'hierarchical', 'spectral', 'dbscan']
        
        print_section_header("Performing Clustering Analysis")
        
        # Prepare data
        feature_data = profiles_df[feature_cols].fillna(0)
        scaled_data = self.scaler.fit_transform(feature_data)
        
        print(f"📊 Clustering data shape: {scaled_data.shape}")
        
        clustering_results = {}
        
        # Method 1: K-Means Clustering
        if 'kmeans' in methods:
            print(f"🎯 Running K-Means clustering...")
            
            # Find optimal number of clusters using elbow method and silhouette score
            inertias = []
            silhouette_scores = []
            k_range = range(2, min(10, len(feature_data)//5 + 2))
            
            for k in k_range:
                kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
                cluster_labels = kmeans.fit_predict(scaled_data)
                inertias.append(kmeans.inertia_)
                
                if len(set(cluster_labels)) > 1:
                    sil_score = silhouette_score(scaled_data, cluster_labels)
                    silhouette_scores.append(sil_score)
                else:
                    silhouette_scores.append(-1)
            
            # Select optimal k (highest silhouette score)
            if silhouette_scores:
                optimal_k = k_range[np.argmax(silhouette_scores)]
                best_silhouette = max(silhouette_scores)
            else:
                optimal_k = self.n_clusters
                best_silhouette = 0
            
            # Final K-means with optimal k
            kmeans_final = KMeans(n_clusters=optimal_k, random_state=42, n_init=10)
            kmeans_labels = kmeans_final.fit_predict(scaled_data)
            
            clustering_results['kmeans'] = {
                'labels': kmeans_labels,
                'n_clusters': optimal_k,
                'silhouette_score': best_silhouette,
                'centroids': kmeans_final.cluster_centers_,
                'inertia': kmeans_final.inertia_
            }
            
            print(f"   ✅ K-means: {optimal_k} clusters, silhouette: {best_silhouette:.3f}")
        
        # Method 2: Hierarchical Clustering
        if 'hierarchical' in methods:
            print(f"🌳 Running Hierarchical clustering...")
            
            # Try different linkage methods
            linkage_methods = ['ward', 'complete', 'average']
            best_hierarchical = None
            best_h_silhouette = -1
            
            for linkage_method in linkage_methods:
                try:
                    h_clustering = AgglomerativeClustering(
                        n_clusters=self.n_clusters,
                        linkage=linkage_method
                    )
                    h_labels = h_clustering.fit_predict(scaled_data)
                    
                    if len(set(h_labels)) > 1:
                        h_silhouette = silhouette_score(scaled_data, h_labels)
                        if h_silhouette > best_h_silhouette:
                            best_h_silhouette = h_silhouette
                            best_hierarchical = {
                                'labels': h_labels,
                                'linkage_method': linkage_method,
                                'silhouette_score': h_silhouette
                            }
                except Exception as e:
                    print(f"   ⚠️  Hierarchical {linkage_method} failed: {e}")
            
            if best_hierarchical:
                clustering_results['hierarchical'] = best_hierarchical
                print(f"   ✅ Hierarchical: {self.n_clusters} clusters, "
                      f"silhouette: {best_h_silhouette:.3f}, "
                      f"method: {best_hierarchical['linkage_method']}")
        
        # Method 3: Spectral Clustering
        if 'spectral' in methods and len(scaled_data) <= 1000:  # Avoid memory issues
            print(f"🌈 Running Spectral clustering...")
            
            try:
                spectral_clustering = SpectralClustering(
                    n_clusters=self.n_clusters,
                    random_state=42,
                    n_init=10
                )
                spectral_labels = spectral_clustering.fit_predict(scaled_data)
                
                if len(set(spectral_labels)) > 1:
                    spectral_silhouette = silhouette_score(scaled_data, spectral_labels)
                    
                    clustering_results['spectral'] = {
                        'labels': spectral_labels,
                        'silhouette_score': spectral_silhouette
                    }
                    
                    print(f"   ✅ Spectral: {self.n_clusters} clusters, "
                          f"silhouette: {spectral_silhouette:.3f}")
                
            except Exception as e:
                print(f"   ⚠️  Spectral clustering failed: {e}")
        
        # Method 4: DBSCAN (density-based)
        if 'dbscan' in methods:
            print(f"🔍 Running DBSCAN clustering...")
            
            # Try different eps values
            eps_values = [0.3, 0.5, 0.7, 1.0]
            best_dbscan = None
            best_d_silhouette = -1
            
            for eps in eps_values:
                try:
                    dbscan = DBSCAN(eps=eps, min_samples=max(3, len(scaled_data)//20))
                    d_labels = dbscan.fit_predict(scaled_data)
                    
                    n_clusters_found = len(set(d_labels)) - (1 if -1 in d_labels else 0)
                    n_noise = list(d_labels).count(-1)
                    
                    if n_clusters_found >= 2 and n_noise < len(d_labels) * 0.5:  # Reasonable clustering
                        d_silhouette = silhouette_score(scaled_data, d_labels)
                        if d_silhouette > best_d_silhouette:
                            best_d_silhouette = d_silhouette
                            best_dbscan = {
                                'labels': d_labels,
                                'n_clusters': n_clusters_found,
                                'n_noise': n_noise,
                                'eps': eps,
                                'silhouette_score': d_silhouette
                            }
                
                except Exception as e:
                    print(f"   ⚠️  DBSCAN eps={eps} failed: {e}")
            
            if best_dbscan:
                clustering_results['dbscan'] = best_dbscan
                print(f"   ✅ DBSCAN: {best_dbscan['n_clusters']} clusters, "
                      f"silhouette: {best_d_silhouette:.3f}, "
                      f"noise: {best_dbscan['n_noise']} points")
        
        return clustering_results
    
    def analyze_cluster_characteristics(self, profiles_df: pd.DataFrame,
                                      feature_cols: List[str],
                                      clustering_results: Dict) -> Dict:
        """
        Analyze characteristics of each cluster.
        
        Args:
            profiles_df: Stock profiles DataFrame
            feature_cols: Features used for clustering
            clustering_results: Results from clustering analysis
            
        Returns:
            Dictionary with cluster characteristics
        """
        print_section_header("Analyzing Cluster Characteristics")
        
        cluster_analysis = {}
        
        # Use the best clustering method (highest silhouette score)
        best_method = max(clustering_results.keys(), 
                         key=lambda x: clustering_results[x].get('silhouette_score', -1))
        
        best_labels = clustering_results[best_method]['labels']
        print(f"📊 Using {best_method} clustering for analysis")
        
        # Add cluster labels to profiles
        analysis_df = profiles_df.copy()
        analysis_df['Cluster'] = best_labels
        
        # Analyze each cluster
        for cluster_id in sorted(set(best_labels)):
            if cluster_id == -1:  # Skip noise points (DBSCAN)
                continue
                
            cluster_data = analysis_df[analysis_df['Cluster'] == cluster_id]
            cluster_features = cluster_data[feature_cols]
            
            cluster_stats = {
                'size': len(cluster_data),
                'symbols': cluster_data['Symbol'].tolist(),
                'sectors': cluster_data['Sector'].value_counts().to_dict(),
                'dominant_sector': cluster_data['Sector'].mode().iloc[0] if len(cluster_data) > 0 else 'Mixed'
            }
            
            # Feature statistics
            feature_stats = {}
            for feature in feature_cols:
                if feature in cluster_features.columns:
                    values = cluster_features[feature].dropna()
                    if len(values) > 0:
                        feature_stats[feature] = {
                            'mean': float(values.mean()),
                            'std': float(values.std()),
                            'min': float(values.min()),
                            'max': float(values.max())
                        }
            
            cluster_stats['feature_stats'] = feature_stats
            
            # Behavioral interpretation
            interpretation = self._interpret_cluster_behavior(feature_stats)
            cluster_stats['behavioral_interpretation'] = interpretation
            
            cluster_analysis[f'cluster_{cluster_id}'] = cluster_stats
            
            print(f"🎯 Cluster {cluster_id}: {cluster_stats['size']} stocks")
            print(f"   Dominant sector: {cluster_stats['dominant_sector']}")
            print(f"   Behavior: {interpretation['primary_characteristic']}")
        
        # Cross-cluster comparison
        cluster_comparison = self._compare_clusters(cluster_analysis)
        cluster_analysis['cluster_comparison'] = cluster_comparison
        
        return cluster_analysis
    
    def _interpret_cluster_behavior(self, feature_stats: Dict) -> Dict:
        """Interpret cluster behavior based on feature statistics."""
        interpretation = {
            'primary_characteristic': 'Unknown',
            'secondary_characteristics': [],
            'risk_profile': 'Medium',
            'trading_style': 'Neutral',
            'market_sensitivity': 'Medium'
        }
        
        # Get key metrics
        avg_volatility = feature_stats.get('Avg_Volatility', {}).get('mean', 0)
        momentum_persistence = feature_stats.get('Momentum_Persistence', {}).get('mean', 0)
        mean_reversion = feature_stats.get('Mean_Reversion_Tendency', {}).get('mean', 0)
        beta = feature_stats.get('Avg_Beta', {}).get('mean', 1)
        sharpe = feature_stats.get('Sharpe_Ratio', {}).get('mean', 0)
        
        # Primary characteristic determination
        if momentum_persistence > 0.6:
            interpretation['primary_characteristic'] = 'Momentum Following'
            interpretation['trading_style'] = 'Trend Following'
        elif mean_reversion > 0.6:
            interpretation['primary_characteristic'] = 'Mean Reverting'
            interpretation['trading_style'] = 'Contrarian'
        elif avg_volatility > 0.03:  # High volatility threshold
            interpretation['primary_characteristic'] = 'High Volatility'
            interpretation['risk_profile'] = 'High'
        elif avg_volatility < 0.015:  # Low volatility threshold
            interpretation['primary_characteristic'] = 'Low Volatility'
            interpretation['risk_profile'] = 'Low'
        
        # Secondary characteristics
        if beta > 1.2:
            interpretation['secondary_characteristics'].append('High Beta')
            interpretation['market_sensitivity'] = 'High'
        elif beta < 0.8:
            interpretation['secondary_characteristics'].append('Low Beta')
            interpretation['market_sensitivity'] = 'Low'
        
        if sharpe > 0.5:
            interpretation['secondary_characteristics'].append('High Risk-Adjusted Returns')
        elif sharpe < -0.2:
            interpretation['secondary_characteristics'].append('Poor Risk-Adjusted Returns')
        
        return interpretation
    
    def _compare_clusters(self, cluster_analysis: Dict) -> Dict:
        """Compare clusters across key dimensions."""
        comparison = {
            'size_ranking': [],
            'volatility_ranking': [],
            'momentum_ranking': [],
            'beta_ranking': [],
            'performance_ranking': []
        }
        
        cluster_metrics = []
        
        for cluster_id, cluster_data in cluster_analysis.items():
            if cluster_id == 'cluster_comparison':
                continue
                
            feature_stats = cluster_data.get('feature_stats', {})
            
            metrics = {
                'cluster_id': cluster_id,
                'size': cluster_data['size'],
                'volatility': feature_stats.get('Avg_Volatility', {}).get('mean', 0),
                'momentum': feature_stats.get('Momentum_Persistence', {}).get('mean', 0),
                'beta': feature_stats.get('Avg_Beta', {}).get('mean', 1),
                'sharpe': feature_stats.get('Sharpe_Ratio', {}).get('mean', 0)
            }
            
            cluster_metrics.append(metrics)
        
        # Create rankings
        if cluster_metrics:
            cluster_df = pd.DataFrame(cluster_metrics)
            
            comparison['size_ranking'] = cluster_df.nlargest(5, 'size')['cluster_id'].tolist()
            comparison['volatility_ranking'] = cluster_df.nlargest(5, 'volatility')['cluster_id'].tolist()
            comparison['momentum_ranking'] = cluster_df.nlargest(5, 'momentum')['cluster_id'].tolist()
            comparison['beta_ranking'] = cluster_df.nlargest(5, 'beta')['cluster_id'].tolist()
            comparison['performance_ranking'] = cluster_df.nlargest(5, 'sharpe')['cluster_id'].tolist()
        
        return comparison
    
    def create_cluster_profiles(self, profiles_df: pd.DataFrame, 
                              clustering_results: Dict,
                              cluster_analysis: Dict) -> pd.DataFrame:
        """
        Create detailed profiles for each stock with cluster assignments.
        
        Args:
            profiles_df: Stock profiles DataFrame
            clustering_results: Clustering results
            cluster_analysis: Cluster analysis results
            
        Returns:
            DataFrame with cluster profiles
        """
        print_section_header("Creating Stock Cluster Profiles")
        
        # Use best clustering method
        best_method = max(clustering_results.keys(), 
                         key=lambda x: clustering_results[x].get('silhouette_score', -1))
        
        best_labels = clustering_results[best_method]['labels']
        
        # Create comprehensive profiles
        cluster_profiles = profiles_df.copy()
        cluster_profiles['Cluster_ID'] = best_labels
        cluster_profiles['Clustering_Method'] = best_method
        
        # Add cluster characteristics
        cluster_characteristics = []
        
        for _, row in cluster_profiles.iterrows():
            cluster_id = row['Cluster_ID']
            cluster_key = f'cluster_{cluster_id}'
            
            if cluster_key in cluster_analysis:
                cluster_info = cluster_analysis[cluster_key]
                characteristics = {
                    'Cluster_Size': cluster_info['size'],
                    'Primary_Behavior': cluster_info['behavioral_interpretation']['primary_characteristic'],
                    'Risk_Profile': cluster_info['behavioral_interpretation']['risk_profile'],
                    'Trading_Style': cluster_info['behavioral_interpretation']['trading_style'],
                    'Market_Sensitivity': cluster_info['behavioral_interpretation']['market_sensitivity'],
                    'Dominant_Sector': cluster_info['dominant_sector']
                }
            else:
                # Noise points or missing data
                characteristics = {
                    'Cluster_Size': 1,
                    'Primary_Behavior': 'Outlier',
                    'Risk_Profile': 'Unknown',
                    'Trading_Style': 'Unknown',
                    'Market_Sensitivity': 'Unknown',
                    'Dominant_Sector': 'Unknown'
                }
            
            cluster_characteristics.append(characteristics)
        
        # Add characteristics to profiles
        for key in cluster_characteristics[0].keys():
            cluster_profiles[key] = [char[key] for char in cluster_characteristics]
        
        print(f"📊 Created cluster profiles:")
        print(f"   Total stocks: {len(cluster_profiles)}")
        print(f"   Clusters found: {len(set(best_labels)) - (1 if -1 in best_labels else 0)}")
        
        # Cluster distribution
        cluster_dist = cluster_profiles['Cluster_ID'].value_counts().sort_index()
        for cluster_id, count in cluster_dist.items():
            behavior = cluster_profiles[cluster_profiles['Cluster_ID'] == cluster_id]['Primary_Behavior'].iloc[0]
            print(f"   Cluster {cluster_id}: {count} stocks ({behavior})")
        
        return cluster_profiles
    
    def perform_dimensionality_reduction(self, profiles_df: pd.DataFrame,
                                       feature_cols: List[str]) -> Dict:
        """
        Perform dimensionality reduction for visualization.
        
        Args:
            profiles_df: Stock profiles DataFrame
            feature_cols: Features to use
            
        Returns:
            Dictionary with reduced dimensions
        """
        print_section_header("Dimensionality Reduction for Visualization")
        
        # Prepare data
        feature_data = profiles_df[feature_cols].fillna(0)
        scaled_data = self.scaler.fit_transform(feature_data)
        
        reduction_results = {}
        
        # PCA
        try:
            pca = PCA(n_components=min(3, len(feature_cols)))
            pca_result = pca.fit_transform(scaled_data)
            
            reduction_results['pca'] = {
                'data': pca_result,
                'explained_variance_ratio': pca.explained_variance_ratio_,
                'cumulative_variance': np.cumsum(pca.explained_variance_ratio_)
            }
            
            print(f"📊 PCA: {pca.n_components_} components, "
                  f"variance explained: {pca.explained_variance_ratio_.sum():.3f}")
        
        except Exception as e:
            print(f"⚠️  PCA failed: {e}")
        
        # t-SNE (for visualization)
        if len(scaled_data) <= 1000 and len(feature_cols) >= 3:
            try:
                tsne = TSNE(n_components=2, random_state=42, perplexity=min(30, len(scaled_data)//4))
                tsne_result = tsne.fit_transform(scaled_data)
                
                reduction_results['tsne'] = {
                    'data': tsne_result
                }
                
                print(f"📊 t-SNE: 2D visualization data created")
            
            except Exception as e:
                print(f"⚠️  t-SNE failed: {e}")
        
        return reduction_results

def run_behavioral_clustering_pipeline(input_filepath: str, output_dir: str = None):
    """
    Run the complete behavioral clustering pipeline.
    
    Args:
        input_filepath: Path to processed features CSV
        output_dir: Directory to save results
    """
    print("🎯 STARTING BEHAVIORAL CLUSTERING PIPELINE")
    print("=" * 80)
    
    with Timer("Complete Behavioral Clustering Pipeline"):
        # Initialize analyzer
        analyzer = BehavioralClusteringAnalyzer()
        
        # Load data
        print("📂 Loading feature data...")
        df = pd.read_csv(input_filepath, parse_dates=['Date'])
        print(f"✅ Loaded data: {df.shape}")
        
        # Set up output directory
        if output_dir is None:
            output_dir = Path(input_filepath).parent.parent / "results" / "clustering"
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Step 1: Prepare clustering features
        with Timer("Preparing Clustering Features"):
            profiles_df, feature_cols = analyzer.prepare_clustering_features(df, 'comprehensive')
        
        # Step 2: Perform clustering analysis
        with Timer("Clustering Analysis"):
            clustering_results = analyzer.perform_clustering_analysis(
                profiles_df, feature_cols, methods=['kmeans', 'hierarchical', 'spectral']
            )
        
        # Step 3: Analyze cluster characteristics
        with Timer("Cluster Characterization"):
            cluster_analysis = analyzer.analyze_cluster_characteristics(
                profiles_df, feature_cols, clustering_results
            )
        
        # Step 4: Create cluster profiles
        with Timer("Creating Cluster Profiles"):
            cluster_profiles = analyzer.create_cluster_profiles(
                profiles_df, clustering_results, cluster_analysis
            )
        
        # Step 5: Dimensionality reduction
        with Timer("Dimensionality Reduction"):
            reduction_results = analyzer.perform_dimensionality_reduction(
                profiles_df, feature_cols
            )
        
        # Step 6: Save results
        with Timer("Saving Results"):
            # Save cluster profiles
            cluster_profiles.to_csv(output_path / "stock_behavioral_profiles.csv", index=False)
            
            # Save cluster analysis
            import json
            
            # Convert numpy types to Python types for JSON serialization
            def convert_numpy(obj):
                if isinstance(obj, np.ndarray):
                    return obj.tolist()
                elif isinstance(obj, (np.int_, np.intc, np.intp, np.int8,
                                    np.int16, np.int32, np.int64, np.uint8,
                                    np.uint16, np.uint32, np.uint64)):
                    return int(obj)
                elif isinstance(obj, (np.float_, np.float16, np.float32, np.float64)):
                    return float(obj)
                elif isinstance(obj, dict):
                    return {key: convert_numpy(value) for key, value in obj.items()}
                elif isinstance(obj, list):
                    return [convert_numpy(item) for item in obj]
                return obj
            
            cluster_analysis_clean = convert_numpy(cluster_analysis)
            with open(output_path / "cluster_analysis.json", 'w') as f:
                json.dump(cluster_analysis_clean, f, indent=2)
            
            # Save clustering results summary
            clustering_summary = {}
            for method, results in clustering_results.items():
                clustering_summary[method] = {
                    'n_clusters': results.get('n_clusters', len(set(results['labels']))),
                    'silhouette_score': results.get('silhouette_score', 0)
                }
            
            with open(output_path / "clustering_methods_summary.json", 'w') as f:
                json.dump(clustering_summary, f, indent=2)
            
            # Save feature importance (based on cluster separation)
            feature_importance = analyzer._calculate_feature_importance(
                profiles_df[feature_cols], clustering_results
            )
            
            feature_importance_df = pd.DataFrame([
                {'Feature': feature, 'Importance': importance}
                for feature, importance in feature_importance.items()
            ]).sort_values('Importance', ascending=False)
            
            feature_importance_df.to_csv(output_path / "clustering_feature_importance.csv", index=False)
            
            print(f"💾 All results saved to: {output_path}")
        
        # Final summary
        print("\n" + "=" * 80)
        print("🎯 BEHAVIORAL CLUSTERING PIPELINE COMPLETED!")
        print("=" * 80)
        
        # Best method summary
        best_method = max(clustering_results.keys(), 
                         key=lambda x: clustering_results[x].get('silhouette_score', -1))
        best_silhouette = clustering_results[best_method]['silhouette_score']
        n_clusters = clustering_results[best_method].get('n_clusters', len(set(clustering_results[best_method]['labels'])))
        
        print(f"📊 Best clustering method: {best_method}")
        print(f"🎯 Number of clusters: {n_clusters}")
        print(f"📈 Silhouette score: {best_silhouette:.3f}")
        print(f"📊 Stocks clustered: {len(cluster_profiles)}")
        print(f"💾 Results saved to: {output_path}")
        
        return cluster_profiles, cluster_analysis, clustering_results
    
    def _calculate_feature_importance(self, feature_data: pd.DataFrame, 
                                    clustering_results: Dict) -> Dict:
        """Calculate feature importance based on cluster separation."""
        # Use the best clustering result
        best_method = max(clustering_results.keys(), 
                         key=lambda x: clustering_results[x].get('silhouette_score', -1))
        labels = clustering_results[best_method]['labels']
        
        feature_importance = {}
        
        for feature in feature_data.columns:
            values = feature_data[feature].fillna(0)
            
            # Calculate between-cluster variance vs within-cluster variance
            overall_variance = np.var(values)
            if overall_variance == 0:
                feature_importance[feature] = 0
                continue
            
            # Between-cluster variance
            cluster_means = []
            cluster_sizes = []
            
            for cluster_id in set(labels):
                if cluster_id != -1:  # Skip noise points
                    cluster_values = values[np.array(labels) == cluster_id]
                    if len(cluster_values) > 0:
                        cluster_means.append(np.mean(cluster_values))
                        cluster_sizes.append(len(cluster_values))
            
            if len(cluster_means) > 1:
                weighted_mean = np.average(cluster_means, weights=cluster_sizes)
                between_variance = np.average(
                    [(mean - weighted_mean)**2 for mean in cluster_means],
                    weights=cluster_sizes
                )
                
                # Feature importance as ratio
                feature_importance[feature] = between_variance / overall_variance
            else:
                feature_importance[feature] = 0
        
        return feature_importance

if __name__ == "__main__":
    # Example usage
    input_file = "/home/claude/data/processed/raw_stock_data_features.csv"
    
    try:
        profiles, analysis, results = run_behavioral_clustering_pipeline(input_file)
        print("\n🎉 Behavioral clustering completed successfully!")
    except FileNotFoundError:
        print(f"❌ Input file not found: {input_file}")
        print("🔧 Please run the feature engineering pipeline first!")