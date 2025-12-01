"""
Correlation Analysis Module for Stock Market Analytics
Lead: Vasu Singh

Comprehensive correlation and association analysis to detect co-movements
between sectors, ETFs, and individual stocks.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from pathlib import Path
import sys
import warnings
from scipy import stats
from scipy.cluster.hierarchy import dendrogram, linkage, fcluster
from sklearn.cluster import AgglomerativeClustering
import itertools

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))
from utils.config import get_config
from utils.helpers import Timer, print_section_header, calculate_correlation_with_pvalue

warnings.filterwarnings('ignore')

class CorrelationAnalyzer:
    """Comprehensive correlation analysis for stock market data."""
    
    def __init__(self, config=None):
        """
        Initialize correlation analyzer.
        
        Args:
            config: Configuration object
        """
        self.config = config or get_config()
        self.correlation_threshold = self.config.get('analysis.correlation_threshold', 0.7)
        self.basket_threshold = self.config.get('analysis.basket_threshold', 0.6)
        
    def calculate_correlation_matrix(self, df: pd.DataFrame, method: str = 'pearson',
                                   window: int = None) -> pd.DataFrame:
        """
        Calculate correlation matrix for all stocks.
        
        Args:
            df: Input DataFrame with stock data
            method: Correlation method ('pearson', 'spearman', 'kendall')
            window: Rolling window size (None for full period)
            
        Returns:
            Correlation matrix DataFrame
        """
        print_section_header(f"Calculating Correlation Matrix - Method: {method}")
        
        # Pivot data to have symbols as columns
        if window is None:
            # Full period correlation
            pivot_df = df.pivot_table(index='Date', columns='Symbol', values='Returns', aggfunc='first')
            corr_matrix = pivot_df.corr(method=method)
            print(f"📊 Full period correlation matrix: {corr_matrix.shape}")
        else:
            # Rolling correlation (return average)
            pivot_df = df.pivot_table(index='Date', columns='Symbol', values='Returns', aggfunc='first')
            rolling_corr = pivot_df.rolling(window=window).corr(method=method)
            
            # Average rolling correlations
            corr_matrix = rolling_corr.groupby(level=1).mean()
            print(f"📊 Rolling correlation matrix ({window} days): {corr_matrix.shape}")
        
        # Remove self-correlations (diagonal)
        np.fill_diagonal(corr_matrix.values, np.nan)
        
        return corr_matrix
    
    def find_high_correlation_pairs(self, corr_matrix: pd.DataFrame, 
                                   threshold: float = None) -> pd.DataFrame:
        """
        Find pairs of stocks with high correlation.
        
        Args:
            corr_matrix: Correlation matrix
            threshold: Correlation threshold (uses config default if None)
            
        Returns:
            DataFrame with high correlation pairs
        """
        threshold = threshold or self.correlation_threshold
        print_section_header(f"Finding High Correlation Pairs (threshold: {threshold})")
        
        high_corr_pairs = []
        
        # Get upper triangle of correlation matrix
        mask = np.triu(np.ones(corr_matrix.shape, dtype=bool), k=1)
        
        for i in range(len(corr_matrix)):
            for j in range(i+1, len(corr_matrix)):
                symbol1 = corr_matrix.index[i]
                symbol2 = corr_matrix.columns[j]
                correlation = corr_matrix.iloc[i, j]
                
                if not pd.isna(correlation) and abs(correlation) >= threshold:
                    # Get sector information
                    sector1 = self.config.get_sector_for_symbol(symbol1)
                    sector2 = self.config.get_sector_for_symbol(symbol2)
                    
                    high_corr_pairs.append({
                        'Symbol1': symbol1,
                        'Symbol2': symbol2,
                        'Correlation': correlation,
                        'Abs_Correlation': abs(correlation),
                        'Sector1': sector1,
                        'Sector2': sector2,
                        'Same_Sector': sector1 == sector2,
                        'Pair_Type': 'Positive' if correlation > 0 else 'Negative'
                    })
        
        pairs_df = pd.DataFrame(high_corr_pairs)
        
        if not pairs_df.empty:
            # Sort by absolute correlation (descending)
            pairs_df = pairs_df.sort_values('Abs_Correlation', ascending=False)
            
            print(f"📈 Found {len(pairs_df)} high correlation pairs")
            print(f"   Positive correlations: {len(pairs_df[pairs_df['Pair_Type'] == 'Positive'])}")
            print(f"   Negative correlations: {len(pairs_df[pairs_df['Pair_Type'] == 'Negative'])}")
            print(f"   Same sector pairs: {len(pairs_df[pairs_df['Same_Sector'] == True])}")
            print(f"   Cross sector pairs: {len(pairs_df[pairs_df['Same_Sector'] == False])}")
            
            # Show top correlations
            print(f"\n🔝 Top 5 correlations:")
            for _, row in pairs_df.head().iterrows():
                print(f"   {row['Symbol1']} - {row['Symbol2']}: {row['Correlation']:.3f}")
        else:
            print("❌ No high correlation pairs found")
        
        return pairs_df
    
    def analyze_sector_correlations(self, df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
        """
        Analyze correlations within and between sectors.
        
        Args:
            df: Input DataFrame
            
        Returns:
            Dictionary with sector correlation analysis
        """
        print_section_header("Sector Correlation Analysis")
        
        # Calculate sector average returns
        sector_returns = df.groupby(['Date', 'Sector'])['Returns'].mean().reset_index()
        sector_pivot = sector_returns.pivot(index='Date', columns='Sector', values='Returns')
        
        # Sector correlation matrix
        sector_corr_matrix = sector_pivot.corr()
        
        # Within-sector correlations
        within_sector_stats = {}
        universe = self.config.get_stock_universe()
        
        for sector, symbols in universe.items():
            sector_data = df[df['Symbol'].isin(symbols)]
            if len(sector_data['Symbol'].unique()) > 1:
                sector_pivot_data = sector_data.pivot_table(
                    index='Date', columns='Symbol', values='Returns'
                )
                sector_corr = sector_pivot_data.corr()
                
                # Remove diagonal and get upper triangle
                mask = np.triu(np.ones(sector_corr.shape, dtype=bool), k=1)
                sector_corr_values = sector_corr.where(mask).stack().dropna()
                
                within_sector_stats[sector] = {
                    'mean_correlation': sector_corr_values.mean(),
                    'median_correlation': sector_corr_values.median(),
                    'std_correlation': sector_corr_values.std(),
                    'min_correlation': sector_corr_values.min(),
                    'max_correlation': sector_corr_values.max(),
                    'num_pairs': len(sector_corr_values)
                }
        
        # Cross-sector analysis
        cross_sector_pairs = []
        sectors = list(universe.keys())
        
        for i, sector1 in enumerate(sectors):
            for sector2 in sectors[i+1:]:
                if sector1 in sector_corr_matrix.index and sector2 in sector_corr_matrix.columns:
                    correlation = sector_corr_matrix.loc[sector1, sector2]
                    cross_sector_pairs.append({
                        'Sector1': sector1,
                        'Sector2': sector2,
                        'Correlation': correlation,
                        'Abs_Correlation': abs(correlation)
                    })
        
        cross_sector_df = pd.DataFrame(cross_sector_pairs)
        cross_sector_df = cross_sector_df.sort_values('Abs_Correlation', ascending=False)
        
        # Print summary
        print(f"📊 Sector Analysis Summary:")
        print(f"   Sectors analyzed: {len(within_sector_stats)}")
        print(f"   Cross-sector pairs: {len(cross_sector_df)}")
        
        print(f"\n🏢 Within-Sector Correlations:")
        for sector, stats in within_sector_stats.items():
            print(f"   {sector}: {stats['mean_correlation']:.3f} ± {stats['std_correlation']:.3f} "
                  f"({stats['num_pairs']} pairs)")
        
        print(f"\n🔄 Top Cross-Sector Correlations:")
        for _, row in cross_sector_df.head().iterrows():
            print(f"   {row['Sector1']} - {row['Sector2']}: {row['Correlation']:.3f}")
        
        return {
            'sector_correlation_matrix': sector_corr_matrix,
            'within_sector_stats': within_sector_stats,
            'cross_sector_pairs': cross_sector_df
        }
    
    def detect_market_regimes(self, df: pd.DataFrame, window: int = 60) -> pd.DataFrame:
        """
        Detect market regimes based on correlation patterns.
        
        Args:
            df: Input DataFrame
            window: Rolling window for regime detection
            
        Returns:
            DataFrame with regime information
        """
        print_section_header("Market Regime Detection")
        
        # Calculate rolling correlations with market (SPY)
        spy_data = df[df['Symbol'] == 'SPY'][['Date', 'Returns']].copy()
        if spy_data.empty:
            print("❌ SPY data not found for market regime detection")
            return pd.DataFrame()
        
        spy_data.columns = ['Date', 'Market_Returns']
        
        # Merge with all stock data
        regime_df = df.merge(spy_data, on='Date', how='left')
        
        # Calculate rolling correlation with market
        # Use a proper function to calculate rolling correlation per symbol
        def calc_rolling_corr(group):
            if 'Returns' in group.columns and 'Market_Returns' in group.columns:
                return group['Returns'].rolling(window=window, min_periods=20).corr(group['Market_Returns'])
            else:
                return pd.Series([np.nan] * len(group), index=group.index)
        
        regime_df['Market_Correlation'] = regime_df.groupby('Symbol', group_keys=False).apply(calc_rolling_corr)
        
        # Calculate average market correlation across all stocks
        avg_market_corr = regime_df.groupby('Date')['Market_Correlation'].mean()
        
        # Define regimes based on correlation levels
        regime_thresholds = {
            'High_Correlation': 0.7,   # Crisis/Risk-off periods
            'Medium_Correlation': 0.4,  # Normal markets
            'Low_Correlation': 0.1     # Risk-on/Divergent periods
        }
        
        def classify_regime(corr):
            if pd.isna(corr):
                return 'Unknown'
            elif corr >= regime_thresholds['High_Correlation']:
                return 'Crisis'
            elif corr >= regime_thresholds['Medium_Correlation']:
                return 'Normal'
            elif corr >= regime_thresholds['Low_Correlation']:
                return 'Risk_On'
            else:
                return 'Divergent'
        
        regime_df['Market_Regime'] = avg_market_corr.map(classify_regime)
        regime_df['Date_Market_Regime'] = regime_df['Date'].map(avg_market_corr.to_dict())
        
        # Calculate regime statistics
        regime_stats = {}
        for regime in ['Crisis', 'Normal', 'Risk_On', 'Divergent']:
            regime_data = regime_df[regime_df['Market_Regime'] == regime]
            if not regime_data.empty:
                regime_stats[regime] = {
                    'days': len(regime_data['Date'].unique()),
                    'avg_correlation': regime_data['Market_Correlation'].mean(),
                    'avg_volatility': regime_data.groupby('Date')['Returns'].std().mean(),
                    'percentage': len(regime_data['Date'].unique()) / len(regime_df['Date'].unique()) * 100
                }
        
        print(f"📊 Market Regime Statistics ({window}-day window):")
        for regime, stats in regime_stats.items():
            print(f"   {regime}: {stats['days']} days ({stats['percentage']:.1f}%) - "
                  f"Avg Corr: {stats['avg_correlation']:.3f}")
        
        return regime_df[['Date', 'Symbol', 'Market_Correlation', 'Market_Regime']].drop_duplicates()
    
    def find_basket_relationships(self, corr_matrix: pd.DataFrame, 
                                 min_basket_size: int = 3) -> List[Dict]:
        """
        Find basket-like relationships using hierarchical clustering.
        
        Args:
            corr_matrix: Correlation matrix
            min_basket_size: Minimum number of stocks in a basket
            
        Returns:
            List of basket dictionaries
        """
        print_section_header("Finding Basket Relationships")
        
        # Convert correlation to distance matrix
        distance_matrix = 1 - abs(corr_matrix.fillna(0))
        
        # Perform hierarchical clustering
        linkage_matrix = linkage(distance_matrix, method='ward')
        
        # Find optimal number of clusters using different thresholds
        baskets = []
        threshold = 1 - self.basket_threshold  # Convert correlation to distance threshold
        
        cluster_labels = fcluster(linkage_matrix, threshold, criterion='distance')
        
        # Group stocks by cluster
        clusters = {}
        for i, label in enumerate(cluster_labels):
            symbol = corr_matrix.index[i]
            if label not in clusters:
                clusters[label] = []
            clusters[label].append(symbol)
        
        # Filter clusters by minimum size and create baskets
        basket_id = 1
        for cluster_id, symbols in clusters.items():
            if len(symbols) >= min_basket_size:
                # Calculate intra-basket statistics
                basket_symbols = symbols
                basket_corr_matrix = corr_matrix.loc[basket_symbols, basket_symbols]
                
                # Get upper triangle correlations
                mask = np.triu(np.ones(basket_corr_matrix.shape, dtype=bool), k=1)
                basket_correlations = basket_corr_matrix.where(mask).stack().dropna()
                
                # Get sector composition
                sectors = [self.config.get_sector_for_symbol(symbol) for symbol in basket_symbols]
                sector_counts = pd.Series(sectors).value_counts()
                dominant_sector = sector_counts.index[0] if len(sector_counts) > 0 else 'Mixed'
                
                basket = {
                    'basket_id': basket_id,
                    'symbols': basket_symbols,
                    'size': len(basket_symbols),
                    'avg_correlation': basket_correlations.mean(),
                    'min_correlation': basket_correlations.min(),
                    'max_correlation': basket_correlations.max(),
                    'std_correlation': basket_correlations.std(),
                    'dominant_sector': dominant_sector,
                    'sector_purity': sector_counts.iloc[0] / len(basket_symbols) if len(sector_counts) > 0 else 0,
                    'sectors': dict(sector_counts),
                    'correlation_threshold_used': self.basket_threshold
                }
                
                baskets.append(basket)
                basket_id += 1
        
        # Sort baskets by average correlation (descending)
        baskets = sorted(baskets, key=lambda x: x['avg_correlation'], reverse=True)
        
        print(f"📊 Found {len(baskets)} baskets with {min_basket_size}+ stocks")
        
        if baskets:
            print(f"\n🧺 Top Baskets:")
            for i, basket in enumerate(baskets[:5]):  # Show top 5
                print(f"   Basket {basket['basket_id']}: {basket['size']} stocks, "
                      f"Avg Corr: {basket['avg_correlation']:.3f}, "
                      f"Sector: {basket['dominant_sector']}")
                print(f"      Symbols: {', '.join(basket['symbols'][:8])}"
                      f"{'...' if len(basket['symbols']) > 8 else ''}")
        
        return baskets
    
    def analyze_correlation_stability(self, df: pd.DataFrame, 
                                    periods: List[int] = None) -> pd.DataFrame:
        """
        Analyze stability of correlations over time.
        
        Args:
            df: Input DataFrame
            periods: List of window sizes to analyze
            
        Returns:
            DataFrame with correlation stability metrics
        """
        if periods is None:
            periods = [30, 60, 120, 252]  # Monthly, Quarterly, Semi-annual, Annual
        
        print_section_header("Correlation Stability Analysis")
        
        # Get significant pairs for analysis
        full_corr_matrix = self.calculate_correlation_matrix(df)
        high_corr_pairs = self.find_high_correlation_pairs(full_corr_matrix, threshold=0.5)
        
        if high_corr_pairs.empty:
            print("❌ No significant pairs found for stability analysis")
            return pd.DataFrame()
        
        stability_results = []
        
        # Analyze top pairs
        top_pairs = high_corr_pairs.head(20)  # Top 20 pairs
        
        for _, pair in top_pairs.iterrows():
            symbol1, symbol2 = pair['Symbol1'], pair['Symbol2']
            
            # Get returns for both symbols
            data1 = df[df['Symbol'] == symbol1].set_index('Date')['Returns']
            data2 = df[df['Symbol'] == symbol2].set_index('Date')['Returns']
            
            # Align data
            aligned_data = pd.concat([data1, data2], axis=1, join='inner')
            aligned_data.columns = [symbol1, symbol2]
            
            # Calculate rolling correlations for different windows
            rolling_corrs = {}
            for period in periods:
                rolling_corrs[f'corr_{period}d'] = aligned_data[symbol1].rolling(
                    window=period, min_periods=max(20, period//4)
                ).corr(aligned_data[symbol2])
            
            rolling_corr_df = pd.DataFrame(rolling_corrs)
            
            # Calculate stability metrics
            stability_metrics = {
                'Symbol1': symbol1,
                'Symbol2': symbol2,
                'Full_Period_Correlation': pair['Correlation'],
                'Sector1': pair['Sector1'],
                'Sector2': pair['Sector2'],
                'Same_Sector': pair['Same_Sector']
            }
            
            for period in periods:
                corr_col = f'corr_{period}d'
                if corr_col in rolling_corr_df.columns:
                    rolling_vals = rolling_corr_df[corr_col].dropna()
                    if len(rolling_vals) > 0:
                        stability_metrics.update({
                            f'Mean_Corr_{period}d': rolling_vals.mean(),
                            f'Std_Corr_{period}d': rolling_vals.std(),
                            f'Min_Corr_{period}d': rolling_vals.min(),
                            f'Max_Corr_{period}d': rolling_vals.max(),
                            f'Stability_{period}d': 1 - (rolling_vals.std() / (abs(rolling_vals.mean()) + 0.001))
                        })
            
            stability_results.append(stability_metrics)
        
        stability_df = pd.DataFrame(stability_results)
        
        if not stability_df.empty:
            # Overall stability ranking
            stability_cols = [col for col in stability_df.columns if 'Stability_' in col]
            if stability_cols:
                stability_df['Average_Stability'] = stability_df[stability_cols].mean(axis=1)
                stability_df = stability_df.sort_values('Average_Stability', ascending=False)
            
            print(f"📊 Analyzed {len(stability_df)} correlation pairs")
            print(f"📈 Most stable pairs (top 3):")
            for i, (_, row) in enumerate(stability_df.head(3).iterrows()):
                print(f"   {i+1}. {row['Symbol1']} - {row['Symbol2']}: "
                      f"Stability = {row.get('Average_Stability', 'N/A'):.3f}")
        
        return stability_df
    
    def calculate_correlation_significance(self, df: pd.DataFrame, 
                                         pairs_df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate statistical significance of correlations.
        
        Args:
            df: Input DataFrame
            pairs_df: DataFrame with correlation pairs
            
        Returns:
            DataFrame with significance testing results
        """
        print_section_header("Correlation Significance Testing")
        
        significance_results = []
        
        for _, pair in pairs_df.iterrows():
            symbol1, symbol2 = pair['Symbol1'], pair['Symbol2']
            
            # Get returns data
            data1 = df[df['Symbol'] == symbol1]['Returns'].dropna()
            data2 = df[df['Symbol'] == symbol2]['Returns'].dropna()
            
            # Align the data
            aligned_df = df[df['Symbol'].isin([symbol1, symbol2])]
            pivot_df = aligned_df.pivot_table(index='Date', columns='Symbol', values='Returns')
            
            if symbol1 in pivot_df.columns and symbol2 in pivot_df.columns:
                clean_data = pivot_df[[symbol1, symbol2]].dropna()
                
                if len(clean_data) >= 30:  # Minimum sample size
                    # Calculate correlation and p-value
                    correlation, p_value = calculate_correlation_with_pvalue(
                        clean_data[symbol1], clean_data[symbol2]
                    )
                    
                    # Calculate confidence intervals (approximate)
                    n = len(clean_data)
                    z_score = np.arctanh(correlation)  # Fisher transformation
                    se = 1 / np.sqrt(n - 3)
                    
                    z_critical = 1.96  # 95% confidence
                    z_lower = z_score - z_critical * se
                    z_upper = z_score + z_critical * se
                    
                    conf_lower = np.tanh(z_lower)
                    conf_upper = np.tanh(z_upper)
                    
                    significance_results.append({
                        'Symbol1': symbol1,
                        'Symbol2': symbol2,
                        'Correlation': correlation,
                        'P_Value': p_value,
                        'Significant_05': p_value < 0.05,
                        'Significant_01': p_value < 0.01,
                        'Sample_Size': n,
                        'CI_Lower_95': conf_lower,
                        'CI_Upper_95': conf_upper,
                        'CI_Width': conf_upper - conf_lower
                    })
        
        significance_df = pd.DataFrame(significance_results)
        
        if not significance_df.empty:
            significant_05 = significance_df['Significant_05'].sum()
            significant_01 = significance_df['Significant_01'].sum()
            
            print(f"📊 Significance Testing Results:")
            print(f"   Total pairs tested: {len(significance_df)}")
            print(f"   Significant at 5% level: {significant_05} ({significant_05/len(significance_df)*100:.1f}%)")
            print(f"   Significant at 1% level: {significant_01} ({significant_01/len(significance_df)*100:.1f}%)")
            print(f"   Average p-value: {significance_df['P_Value'].mean():.4f}")
        
        return significance_df
    
    def generate_correlation_summary(self, correlation_results: Dict) -> Dict:
        """
        Generate comprehensive correlation analysis summary.
        
        Args:
            correlation_results: Dictionary with all correlation analysis results
            
        Returns:
            Summary dictionary
        """
        print_section_header("Correlation Analysis Summary")
        
        summary = {
            'analysis_date': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S'),
            'parameters': {
                'correlation_threshold': self.correlation_threshold,
                'basket_threshold': self.basket_threshold
            }
        }
        
        # High correlation pairs summary
        if 'high_correlation_pairs' in correlation_results:
            pairs_df = correlation_results['high_correlation_pairs']
            if not pairs_df.empty:
                summary['high_correlation_pairs'] = {
                    'total_pairs': len(pairs_df),
                    'positive_pairs': len(pairs_df[pairs_df['Pair_Type'] == 'Positive']),
                    'negative_pairs': len(pairs_df[pairs_df['Pair_Type'] == 'Negative']),
                    'same_sector_pairs': len(pairs_df[pairs_df['Same_Sector'] == True]),
                    'cross_sector_pairs': len(pairs_df[pairs_df['Same_Sector'] == False]),
                    'avg_correlation': pairs_df['Abs_Correlation'].mean(),
                    'max_correlation': pairs_df['Abs_Correlation'].max()
                }
        
        # Basket analysis summary
        if 'baskets' in correlation_results:
            baskets = correlation_results['baskets']
            if baskets:
                summary['baskets'] = {
                    'total_baskets': len(baskets),
                    'avg_basket_size': np.mean([b['size'] for b in baskets]),
                    'largest_basket': max([b['size'] for b in baskets]),
                    'avg_basket_correlation': np.mean([b['avg_correlation'] for b in baskets]),
                    'dominant_sectors': [b['dominant_sector'] for b in baskets[:5]]
                }
        
        # Sector analysis summary
        if 'sector_analysis' in correlation_results:
            sector_data = correlation_results['sector_analysis']
            if 'within_sector_stats' in sector_data:
                within_stats = sector_data['within_sector_stats']
                summary['sector_analysis'] = {
                    'sectors_analyzed': len(within_stats),
                    'avg_within_sector_correlation': np.mean([
                        stats['mean_correlation'] for stats in within_stats.values()
                    ]),
                    'most_correlated_sector': max(
                        within_stats.items(), 
                        key=lambda x: x[1]['mean_correlation']
                    )[0] if within_stats else None
                }
        
        # Statistical significance summary
        if 'significance_results' in correlation_results:
            sig_df = correlation_results['significance_results']
            if not sig_df.empty:
                summary['significance_testing'] = {
                    'pairs_tested': len(sig_df),
                    'significant_at_05': sig_df['Significant_05'].sum(),
                    'significant_at_01': sig_df['Significant_01'].sum(),
                    'avg_p_value': sig_df['P_Value'].mean()
                }
        
        print("📊 Analysis Summary Generated:")
        for key, value in summary.items():
            if key != 'analysis_date' and isinstance(value, dict):
                print(f"   {key.replace('_', ' ').title()}: {len(value)} metrics")
        
        return summary

def run_correlation_analysis_pipeline(input_filepath: str, output_dir: str = None):
    """
    Run the complete correlation analysis pipeline.
    
    Args:
        input_filepath: Path to processed features CSV
        output_dir: Directory to save results
    """
    print("🔗 STARTING CORRELATION ANALYSIS PIPELINE")
    print("=" * 80)
    
    with Timer("Complete Correlation Analysis Pipeline"):
        # Initialize analyzer
        analyzer = CorrelationAnalyzer()
        
        # Load data
        print("📂 Loading feature data...")
        df = pd.read_csv(input_filepath, parse_dates=['Date'])
        print(f"✅ Loaded data: {df.shape}")
        
        # Set up output directory
        if output_dir is None:
            output_dir = Path(input_filepath).parent.parent / "results" / "correlation"
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        correlation_results = {}
        
        # Step 1: Calculate correlation matrix
        with Timer("Correlation Matrix Calculation"):
            corr_matrix = analyzer.calculate_correlation_matrix(df, method='pearson')
            correlation_results['correlation_matrix'] = corr_matrix
        
        # Step 2: Find high correlation pairs
        with Timer("Finding High Correlation Pairs"):
            high_corr_pairs = analyzer.find_high_correlation_pairs(corr_matrix)
            correlation_results['high_correlation_pairs'] = high_corr_pairs
        
        # Step 3: Sector correlation analysis
        with Timer("Sector Correlation Analysis"):
            sector_analysis = analyzer.analyze_sector_correlations(df)
            correlation_results['sector_analysis'] = sector_analysis
        
        # Step 4: Find basket relationships
        with Timer("Finding Basket Relationships"):
            baskets = analyzer.find_basket_relationships(corr_matrix)
            correlation_results['baskets'] = baskets
        
        # Step 5: Market regime detection
        with Timer("Market Regime Detection"):
            regime_analysis = analyzer.detect_market_regimes(df)
            correlation_results['regime_analysis'] = regime_analysis
        
        # Step 6: Correlation stability analysis
        with Timer("Correlation Stability Analysis"):
            if not high_corr_pairs.empty:
                stability_analysis = analyzer.analyze_correlation_stability(df)
                correlation_results['stability_analysis'] = stability_analysis
        
        # Step 7: Statistical significance testing
        with Timer("Statistical Significance Testing"):
            if not high_corr_pairs.empty:
                significance_results = analyzer.calculate_correlation_significance(df, high_corr_pairs)
                correlation_results['significance_results'] = significance_results
        
        # Step 8: Generate comprehensive summary
        with Timer("Generating Summary"):
            summary = analyzer.generate_correlation_summary(correlation_results)
            correlation_results['summary'] = summary
        
        # Step 9: Save all results
        with Timer("Saving Results"):
            # Save correlation matrix
            corr_matrix.to_csv(output_path / "correlation_matrix.csv", float_format='%.4f')
            
            # Save high correlation pairs
            if not high_corr_pairs.empty:
                high_corr_pairs.to_csv(output_path / "high_correlation_pairs.csv", index=False)
            
            # Save sector analysis
            sector_analysis['cross_sector_pairs'].to_csv(
                output_path / "cross_sector_correlations.csv", index=False
            )
            
            # Save baskets
            if baskets:
                baskets_df = pd.DataFrame([
                    {
                        'basket_id': b['basket_id'],
                        'symbols': ','.join(b['symbols']),
                        'size': b['size'],
                        'avg_correlation': b['avg_correlation'],
                        'dominant_sector': b['dominant_sector'],
                        'sector_purity': b['sector_purity']
                    }
                    for b in baskets
                ])
                baskets_df.to_csv(output_path / "basket_relationships.csv", index=False)
            
            # Save regime analysis
            if not regime_analysis.empty:
                regime_analysis.to_csv(output_path / "market_regimes.csv", index=False)
            
            # Save significance results
            if 'significance_results' in correlation_results and not correlation_results['significance_results'].empty:
                correlation_results['significance_results'].to_csv(
                    output_path / "correlation_significance.csv", index=False
                )
            
            # Save summary
            import json
            with open(output_path / "correlation_summary.json", 'w') as f:
                json.dump(summary, f, indent=2, default=str)
            
            print(f"💾 All results saved to: {output_path}")
        
        # Final summary
        print("\n" + "=" * 80)
        print("🔗 CORRELATION ANALYSIS PIPELINE COMPLETED!")
        print("=" * 80)
        print(f"📊 High correlation pairs found: {len(high_corr_pairs) if not high_corr_pairs.empty else 0}")
        print(f"🧺 Basket relationships found: {len(baskets) if baskets else 0}")
        print(f"💾 Results saved to: {output_path}")
        
        return correlation_results

if __name__ == "__main__":
    # Example usage
    input_file = "/home/claude/data/processed/raw_stock_data_features.csv"
    
    try:
        results = run_correlation_analysis_pipeline(input_file)
        print("\n🎉 Correlation analysis completed successfully!")
    except FileNotFoundError:
        print(f"❌ Input file not found: {input_file}")
        print("🔧 Please run the feature engineering pipeline first!")