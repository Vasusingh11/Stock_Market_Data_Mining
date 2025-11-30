"""
Correlation Visualization Module for Stock Market Analytics
Lead: Vasu Singh

Creates comprehensive visualizations for correlation analysis,
sector relationships, and market regime detection.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import warnings
from pathlib import Path
from typing import Dict, List, Tuple, Optional

warnings.filterwarnings('ignore')

# Set style
plt.style.use('default')
sns.set_palette("husl")

class CorrelationVisualizer:
    """Comprehensive visualization tools for correlation analysis."""
    
    def __init__(self, config=None):
        """Initialize the correlation visualizer."""
        self.config = config
        self.fig_size = (12, 10)
        self.dpi = 300
        
    def plot_correlation_heatmap(self, corr_matrix: pd.DataFrame, 
                                title: str = "Stock Correlation Matrix",
                                save_path: str = None) -> plt.Figure:
        """
        Create an enhanced correlation heatmap.
        
        Args:
            corr_matrix: Correlation matrix
            title: Plot title
            save_path: Path to save figure
            
        Returns:
            Figure object
        """
        # Create figure
        fig, ax = plt.subplots(figsize=self.fig_size, dpi=self.dpi)
        
        # Create mask for upper triangle
        mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
        
        # Generate heatmap
        heatmap = sns.heatmap(
            corr_matrix, 
            mask=mask,
            annot=False,  # Too many values to annotate
            cmap='RdBu_r',
            vmin=-1, vmax=1,
            center=0,
            square=True,
            linewidths=0.1,
            cbar_kws={"shrink": 0.8, "label": "Correlation Coefficient"},
            ax=ax
        )
        
        # Customize
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('Stocks', fontsize=12)
        ax.set_ylabel('Stocks', fontsize=12)
        
        # Rotate labels for better readability
        ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right', fontsize=8)
        ax.set_yticklabels(ax.get_yticklabels(), rotation=0, fontsize=8)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
            print(f"💾 Saved correlation heatmap: {save_path}")
        
        return fig
    
    def plot_sector_correlation_heatmap(self, sector_corr_matrix: pd.DataFrame,
                                      title: str = "Sector Correlation Matrix",
                                      save_path: str = None) -> plt.Figure:
        """
        Create sector-level correlation heatmap.
        
        Args:
            sector_corr_matrix: Sector correlation matrix
            title: Plot title
            save_path: Path to save figure
            
        Returns:
            Figure object
        """
        fig, ax = plt.subplots(figsize=(10, 8), dpi=self.dpi)
        
        # Create heatmap with annotations
        heatmap = sns.heatmap(
            sector_corr_matrix,
            annot=True,
            fmt='.3f',
            cmap='RdBu_r',
            vmin=-1, vmax=1,
            center=0,
            square=True,
            linewidths=0.5,
            cbar_kws={"shrink": 0.8, "label": "Correlation Coefficient"},
            ax=ax
        )
        
        # Customize
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('Sectors', fontsize=12)
        ax.set_ylabel('Sectors', fontsize=12)
        
        # Rotate labels
        ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')
        ax.set_yticklabels(ax.get_yticklabels(), rotation=0)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
            print(f"💾 Saved sector correlation heatmap: {save_path}")
        
        return fig
    
    def plot_high_correlation_pairs(self, pairs_df: pd.DataFrame,
                                  title: str = "High Correlation Pairs",
                                  save_path: str = None) -> plt.Figure:
        """
        Visualize high correlation pairs.
        
        Args:
            pairs_df: DataFrame with correlation pairs
            title: Plot title
            save_path: Path to save figure
            
        Returns:
            Figure object
        """
        if pairs_df.empty:
            print("❌ No correlation pairs to plot")
            return None
        
        # Take top 20 pairs
        top_pairs = pairs_df.head(20).copy()
        top_pairs['Pair'] = top_pairs['Symbol1'] + ' - ' + top_pairs['Symbol2']
        
        # Create figure
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8), dpi=self.dpi)
        
        # Plot 1: Bar chart of correlations
        colors = ['darkred' if corr < 0 else 'darkgreen' for corr in top_pairs['Correlation']]
        
        bars = ax1.barh(range(len(top_pairs)), top_pairs['Correlation'], color=colors, alpha=0.7)
        ax1.set_yticks(range(len(top_pairs)))
        ax1.set_yticklabels(top_pairs['Pair'], fontsize=9)
        ax1.set_xlabel('Correlation Coefficient', fontsize=12)
        ax1.set_title('Top 20 Stock Correlation Pairs', fontsize=14, fontweight='bold')
        ax1.axvline(x=0, color='black', linestyle='-', alpha=0.3)
        ax1.grid(axis='x', alpha=0.3)
        
        # Add correlation values on bars
        for i, (bar, corr) in enumerate(zip(bars, top_pairs['Correlation'])):
            ax1.text(corr + 0.01 if corr > 0 else corr - 0.01, i, f'{corr:.3f}', 
                    va='center', fontsize=8, fontweight='bold')
        
        # Plot 2: Same vs Cross-sector breakdown
        sector_breakdown = top_pairs['Same_Sector'].value_counts()
        labels = ['Cross-Sector', 'Same Sector'] if False in sector_breakdown.index else ['Same Sector']
        sizes = [sector_breakdown[False], sector_breakdown[True]] if False in sector_breakdown.index else [sector_breakdown[True]]
        colors_pie = ['lightcoral', 'lightblue'] if len(sizes) == 2 else ['lightblue']
        
        wedges, texts, autotexts = ax2.pie(sizes, labels=labels, colors=colors_pie, autopct='%1.1f%%',
                                          startangle=90, textprops={'fontsize': 12})
        ax2.set_title('Sector Breakdown of High Correlations', fontsize=14, fontweight='bold')
        
        plt.suptitle(title, fontsize=16, fontweight='bold', y=0.98)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
            print(f"💾 Saved correlation pairs plot: {save_path}")
        
        return fig
    
    def plot_correlation_network(self, pairs_df: pd.DataFrame, threshold: float = 0.8,
                                title: str = "Stock Correlation Network",
                                save_path: str = None):
        """
        Create an interactive network plot of stock correlations.
        
        Args:
            pairs_df: DataFrame with correlation pairs
            threshold: Correlation threshold for connections
            title: Plot title
            save_path: Path to save figure
            
        Returns:
            Plotly figure
        """
        if pairs_df.empty:
            print("❌ No correlation pairs to plot")
            return None
        
        # Filter by threshold
        strong_pairs = pairs_df[pairs_df['Abs_Correlation'] >= threshold].copy()
        
        if strong_pairs.empty:
            print(f"❌ No pairs above threshold {threshold}")
            return None
        
        # Create network data
        symbols = list(set(strong_pairs['Symbol1'].tolist() + strong_pairs['Symbol2'].tolist()))
        
        # Create adjacency matrix
        symbol_to_idx = {symbol: idx for idx, symbol in enumerate(symbols)}
        adj_matrix = np.zeros((len(symbols), len(symbols)))
        
        for _, row in strong_pairs.iterrows():
            idx1 = symbol_to_idx[row['Symbol1']]
            idx2 = symbol_to_idx[row['Symbol2']]
            adj_matrix[idx1][idx2] = row['Correlation']
            adj_matrix[idx2][idx1] = row['Correlation']
        
        # Simple circular layout
        angles = np.linspace(0, 2*np.pi, len(symbols), endpoint=False)
        x_pos = np.cos(angles)
        y_pos = np.sin(angles)
        
        # Create traces
        edge_trace = []
        
        # Add edges
        for i, (_, row) in enumerate(strong_pairs.iterrows()):
            x1, y1 = x_pos[symbol_to_idx[row['Symbol1']]], y_pos[symbol_to_idx[row['Symbol1']]]
            x2, y2 = x_pos[symbol_to_idx[row['Symbol2']]], y_pos[symbol_to_idx[row['Symbol2']]]
            
            color = 'red' if row['Correlation'] < 0 else 'blue'
            width = abs(row['Correlation']) * 5  # Scale line width
            
            edge_trace.append(
                go.Scatter(
                    x=[x1, x2, None], y=[y1, y2, None],
                    mode='lines',
                    line=dict(width=width, color=color),
                    opacity=0.6,
                    showlegend=False,
                    hoverinfo='none'
                )
            )
        
        # Add nodes
        node_trace = go.Scatter(
            x=x_pos, y=y_pos,
            mode='markers+text',
            marker=dict(size=15, color='lightblue', line=dict(width=2, color='darkblue')),
            text=symbols,
            textposition='middle center',
            textfont=dict(size=10, color='black'),
            hoverinfo='text',
            hovertext=symbols,
            showlegend=False
        )
        
        # Create figure
        fig = go.Figure(data=edge_trace + [node_trace])
        
        fig.update_layout(
            title=dict(text=title, x=0.5, font=dict(size=16)),
            showlegend=False,
            hovermode='closest',
            margin=dict(b=20,l=5,r=5,t=40),
            annotations=[
                dict(text=f"Threshold: {threshold} | Connections: {len(strong_pairs)}",
                     showarrow=False, xref="paper", yref="paper",
                     x=0.005, y=-0.002, xanchor='left', yanchor='bottom',
                     font=dict(color='gray', size=12))
            ],
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            plot_bgcolor='white'
        )
        
        if save_path:
            fig.write_html(save_path)
            print(f"💾 Saved network plot: {save_path}")
        
        return fig
    
    def plot_correlation_evolution(self, df: pd.DataFrame, symbol_pairs: List[Tuple[str, str]],
                                 window: int = 60, title: str = "Correlation Evolution",
                                 save_path: str = None) -> plt.Figure:
        """
        Plot how correlations evolve over time.
        
        Args:
            df: DataFrame with stock data
            symbol_pairs: List of (symbol1, symbol2) tuples to plot
            window: Rolling window for correlation calculation
            title: Plot title
            save_path: Path to save figure
            
        Returns:
            Figure object
        """
        if not symbol_pairs:
            print("❌ No symbol pairs provided")
            return None
        
        fig, ax = plt.subplots(figsize=(14, 8), dpi=self.dpi)
        
        for i, (sym1, sym2) in enumerate(symbol_pairs[:10]):  # Limit to 10 pairs
            # Get data for both symbols
            data1 = df[df['Symbol'] == sym1][['Date', 'Returns']].set_index('Date')['Returns']
            data2 = df[df['Symbol'] == sym2][['Date', 'Returns']].set_index('Date')['Returns']
            
            # Align data
            aligned_data = pd.concat([data1, data2], axis=1, join='inner')
            aligned_data.columns = [sym1, sym2]
            
            if len(aligned_data) < window:
                continue
            
            # Calculate rolling correlation
            rolling_corr = aligned_data[sym1].rolling(window=window, min_periods=20).corr(aligned_data[sym2])
            
            # Plot
            color = plt.cm.tab10(i % 10)
            ax.plot(rolling_corr.index, rolling_corr.values, label=f'{sym1}-{sym2}', 
                   color=color, alpha=0.7, linewidth=2)
        
        # Customize plot
        ax.set_title(f'{title} ({window}-day rolling window)', fontsize=16, fontweight='bold')
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Correlation Coefficient', fontsize=12)
        ax.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        ax.axhline(y=0.5, color='red', linestyle='--', alpha=0.5, label='High Correlation')
        ax.axhline(y=-0.5, color='red', linestyle='--', alpha=0.5, label='High Negative Correlation')
        ax.grid(True, alpha=0.3)
        ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        
        # Format dates
        fig.autofmt_xdate()
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
            print(f"💾 Saved correlation evolution plot: {save_path}")
        
        return fig
    
    def plot_regime_analysis(self, regime_df: pd.DataFrame,
                           title: str = "Market Regime Analysis",
                           save_path: str = None) -> plt.Figure:
        """
        Plot market regime analysis results.
        
        Args:
            regime_df: DataFrame with regime information
            title: Plot title
            save_path: Path to save figure
            
        Returns:
            Figure object
        """
        if regime_df.empty:
            print("❌ No regime data to plot")
            return None
        
        # Create subplot figure
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12), dpi=self.dpi)
        
        # Plot 1: Market correlation over time
        avg_corr_by_date = regime_df.groupby('Date')['Market_Correlation'].mean()
        
        ax1.plot(avg_corr_by_date.index, avg_corr_by_date.values, linewidth=2, color='darkblue')
        ax1.set_title('Average Market Correlation Over Time', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Average Correlation with Market')
        ax1.grid(True, alpha=0.3)
        ax1.axhline(y=0.7, color='red', linestyle='--', alpha=0.7, label='Crisis Threshold')
        ax1.axhline(y=0.4, color='orange', linestyle='--', alpha=0.7, label='Normal Threshold')
        ax1.legend()
        
        # Plot 2: Regime distribution
        if 'Market_Regime' in regime_df.columns:
            regime_counts = regime_df['Market_Regime'].value_counts()
            colors = {'Crisis': 'red', 'Normal': 'blue', 'Risk_On': 'green', 'Divergent': 'orange'}
            plot_colors = [colors.get(regime, 'gray') for regime in regime_counts.index]
            
            bars = ax2.bar(regime_counts.index, regime_counts.values, color=plot_colors, alpha=0.7)
            ax2.set_title('Market Regime Distribution', fontsize=14, fontweight='bold')
            ax2.set_ylabel('Number of Observations')
            ax2.set_xlabel('Market Regime')
            
            # Add percentage labels on bars
            total = regime_counts.sum()
            for bar, count in zip(bars, regime_counts.values):
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height + total*0.01,
                        f'{count}\n({count/total*100:.1f}%)',
                        ha='center', va='bottom', fontweight='bold')
        
        # Plot 3: Correlation distribution by regime
        if 'Market_Regime' in regime_df.columns:
            regime_data = []
            regime_labels = []
            
            for regime in regime_df['Market_Regime'].unique():
                if pd.notna(regime):
                    regime_corrs = regime_df[regime_df['Market_Regime'] == regime]['Market_Correlation'].dropna()
                    if len(regime_corrs) > 0:
                        regime_data.append(regime_corrs)
                        regime_labels.append(regime)
            
            if regime_data:
                ax3.boxplot(regime_data, labels=regime_labels)
                ax3.set_title('Correlation Distribution by Regime', fontsize=14, fontweight='bold')
                ax3.set_ylabel('Market Correlation')
                ax3.set_xlabel('Market Regime')
                ax3.grid(True, alpha=0.3)
        
        # Plot 4: Rolling regime stability
        if 'Market_Regime' in regime_df.columns:
            # Calculate regime changes over time
            regime_by_date = regime_df.groupby('Date')['Market_Regime'].first()
            regime_changes = (regime_by_date != regime_by_date.shift(1)).cumsum()
            
            ax4.plot(regime_changes.index, regime_changes.values, linewidth=2, color='purple')
            ax4.set_title('Cumulative Regime Changes', fontsize=14, fontweight='bold')
            ax4.set_ylabel('Cumulative Regime Changes')
            ax4.set_xlabel('Date')
            ax4.grid(True, alpha=0.3)
        
        plt.suptitle(title, fontsize=16, fontweight='bold', y=0.98)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
            print(f"💾 Saved regime analysis plot: {save_path}")
        
        return fig
    
    def create_correlation_dashboard(self, correlation_results: Dict, save_path: str = None):
        """
        Create an interactive dashboard with all correlation visualizations.
        
        Args:
            correlation_results: Dictionary with correlation analysis results
            save_path: Path to save HTML dashboard
            
        Returns:
            Plotly figure
        """
        from plotly.subplots import make_subplots
        
        # Create subplot layout
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=(
                'Sector Correlations', 'High Correlation Pairs',
                'Market Regime Timeline', 'Correlation Statistics'
            ),
            specs=[[{"type": "heatmap"}, {"type": "bar"}],
                   [{"type": "scatter"}, {"type": "table"}]]
        )
        
        # Plot 1: Sector correlation heatmap
        if 'sector_analysis' in correlation_results:
            sector_corr = correlation_results['sector_analysis']['sector_correlation_matrix']
            
            fig.add_trace(
                go.Heatmap(
                    z=sector_corr.values,
                    x=sector_corr.columns,
                    y=sector_corr.index,
                    colorscale='RdBu_r',
                    zmid=0,
                    showscale=False
                ),
                row=1, col=1
            )
        
        # Plot 2: High correlation pairs
        if 'high_correlation_pairs' in correlation_results and not correlation_results['high_correlation_pairs'].empty:
            pairs_df = correlation_results['high_correlation_pairs'].head(10)
            pairs_df['Pair_Label'] = pairs_df['Symbol1'] + '-' + pairs_df['Symbol2']
            
            fig.add_trace(
                go.Bar(
                    x=pairs_df['Correlation'],
                    y=pairs_df['Pair_Label'],
                    orientation='h',
                    marker_color=['red' if x < 0 else 'blue' for x in pairs_df['Correlation']],
                    showlegend=False
                ),
                row=1, col=2
            )
        
        # Plot 3: Market regime timeline
        if 'regime_analysis' in correlation_results and not correlation_results['regime_analysis'].empty:
            regime_df = correlation_results['regime_analysis']
            avg_corr = regime_df.groupby('Date')['Market_Correlation'].mean().reset_index()
            
            fig.add_trace(
                go.Scatter(
                    x=avg_corr['Date'],
                    y=avg_corr['Market_Correlation'],
                    mode='lines',
                    name='Market Correlation',
                    line=dict(color='darkblue', width=2),
                    showlegend=False
                ),
                row=2, col=1
            )
        
        # Plot 4: Summary statistics table
        if 'summary' in correlation_results:
            summary = correlation_results['summary']
            
            # Prepare table data
            table_data = []
            if 'high_correlation_pairs' in summary:
                pairs_stats = summary['high_correlation_pairs']
                table_data.extend([
                    ['Total Correlation Pairs', pairs_stats.get('total_pairs', 0)],
                    ['Positive Pairs', pairs_stats.get('positive_pairs', 0)],
                    ['Negative Pairs', pairs_stats.get('negative_pairs', 0)],
                    ['Same Sector Pairs', pairs_stats.get('same_sector_pairs', 0)],
                    ['Cross Sector Pairs', pairs_stats.get('cross_sector_pairs', 0)]
                ])
            
            if table_data:
                fig.add_trace(
                    go.Table(
                        header=dict(values=['Metric', 'Value']),
                        cells=dict(values=list(zip(*table_data)))
                    ),
                    row=2, col=2
                )
        
        # Update layout
        fig.update_layout(
            height=800,
            title_text="Stock Market Correlation Analysis Dashboard",
            title_x=0.5,
            title_font=dict(size=20),
            showlegend=False
        )
        
        if save_path:
            fig.write_html(save_path)
            print(f"💾 Saved correlation dashboard: {save_path}")
        
        return fig

def create_all_correlation_visualizations(correlation_results: Dict, output_dir: str):
    """
    Create all correlation visualizations and save to output directory.
    
    Args:
        correlation_results: Dictionary with correlation analysis results
        output_dir: Directory to save visualizations
    """
    print("🎨 Creating Correlation Visualizations")
    print("=" * 50)
    
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    visualizer = CorrelationVisualizer()
    
    # 1. Main correlation heatmap
    if 'correlation_matrix' in correlation_results:
        corr_matrix = correlation_results['correlation_matrix']
        visualizer.plot_correlation_heatmap(
            corr_matrix,
            title="Stock Return Correlations",
            save_path=output_path / "correlation_heatmap.png"
        )
        plt.close()
    
    # 2. Sector correlation heatmap
    if 'sector_analysis' in correlation_results:
        sector_corr = correlation_results['sector_analysis']['sector_correlation_matrix']
        visualizer.plot_sector_correlation_heatmap(
            sector_corr,
            title="Sector Return Correlations",
            save_path=output_path / "sector_correlation_heatmap.png"
        )
        plt.close()
    
    # 3. High correlation pairs
    if 'high_correlation_pairs' in correlation_results:
        pairs_df = correlation_results['high_correlation_pairs']
        if not pairs_df.empty:
            visualizer.plot_high_correlation_pairs(
                pairs_df,
                title="Highly Correlated Stock Pairs",
                save_path=output_path / "high_correlation_pairs.png"
            )
            plt.close()
    
    # 4. Correlation network
    if 'high_correlation_pairs' in correlation_results:
        pairs_df = correlation_results['high_correlation_pairs']
        if not pairs_df.empty:
            network_fig = visualizer.plot_correlation_network(
                pairs_df,
                threshold=0.7,
                title="Stock Correlation Network",
                save_path=output_path / "correlation_network.html"
            )
    
    # 5. Market regime analysis
    if 'regime_analysis' in correlation_results:
        regime_df = correlation_results['regime_analysis']
        if not regime_df.empty:
            visualizer.plot_regime_analysis(
                regime_df,
                title="Market Regime Analysis",
                save_path=output_path / "market_regime_analysis.png"
            )
            plt.close()
    
    # 6. Interactive dashboard
    dashboard_fig = visualizer.create_correlation_dashboard(
        correlation_results,
        save_path=output_path / "correlation_dashboard.html"
    )
    
    print(f"✅ All correlation visualizations saved to: {output_path}")
    return output_path

if __name__ == "__main__":
    print("🎨 Correlation Visualization Module Ready!")
    print("Use create_all_correlation_visualizations() to generate all plots.")