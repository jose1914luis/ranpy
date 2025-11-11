"""
Fundamental analysis module for stock data
"""
import json
import os
import numpy as np
from typing import Dict, Optional


class FundamentalAnalyzer:
    """Performs fundamental analysis on stock data"""

    def __init__(self, config_path: str = "config.json"):
        """
        Initialize the analyzer

        Args:
            config_path: Path to configuration file containing benchmarks
        """
        # Load benchmarks from config.json (REQUIREMENT 3)
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        with open(config_path, 'r') as f:
            config = json.load(f)

        self.benchmarks = config.get('benchmarks', {})

    def analyze_fundamentals(self, info: Dict) -> Optional[Dict]:
        """
        Analyze fundamental data for a stock

        Args:
            info: Dictionary with stock information from yfinance

        Returns:
            Dictionary with fundamental metrics and analysis
        """
        if not info:
            return None

        try:
            # Extract key metrics
            metrics = self._extract_metrics(info)

            # Calculate scores for each metric
            scores = self._calculate_metric_scores(metrics)

            # Calculate overall fundamental score
            fundamental_score = self._calculate_fundamental_score(scores)

            # Generate recommendation based on analysis
            recommendation = self._generate_recommendation(fundamental_score, metrics)

            return {
                'metrics': metrics,
                'scores': scores,
                'fundamental_score': fundamental_score,
                'recommendation': recommendation
            }

        except Exception as e:
            print(f"Error in fundamental analysis: {e}")
            return None

    def _extract_metrics(self, info: Dict) -> Dict:
        """Extract relevant financial metrics from stock info"""
        metrics = {}

        # Valuation metrics
        metrics['pe_ratio'] = info.get('trailingPE') or info.get('forwardPE')
        metrics['peg_ratio'] = info.get('pegRatio')
        metrics['pb_ratio'] = info.get('priceToBook')
        metrics['ps_ratio'] = info.get('priceToSalesTrailing12Months')
        metrics['enterprise_value'] = info.get('enterpriseValue')
        metrics['market_cap'] = info.get('marketCap')

        # Profitability metrics
        metrics['profit_margin'] = info.get('profitMargins')
        metrics['operating_margin'] = info.get('operatingMargins')
        metrics['gross_margin'] = info.get('grossMargins')
        metrics['roe'] = info.get('returnOnEquity')
        metrics['roa'] = info.get('returnOnAssets')

        # Growth metrics
        metrics['revenue_growth'] = info.get('revenueGrowth')
        metrics['earnings_growth'] = info.get('earningsGrowth')
        metrics['earnings_quarterly_growth'] = info.get('earningsQuarterlyGrowth')

        # Financial health
        metrics['debt_to_equity'] = info.get('debtToEquity')
        metrics['current_ratio'] = info.get('currentRatio')
        metrics['quick_ratio'] = info.get('quickRatio')
        metrics['free_cash_flow'] = info.get('freeCashflow')
        metrics['operating_cash_flow'] = info.get('operatingCashflow')

        # Other important metrics
        metrics['beta'] = info.get('beta')
        metrics['52w_change'] = info.get('52WeekChange')
        metrics['analyst_recommendation'] = info.get('recommendationKey')
        metrics['target_price'] = info.get('targetMeanPrice')
        metrics['current_price'] = info.get('currentPrice') or info.get('regularMarketPrice')

        return metrics

    def _calculate_metric_scores(self, metrics: Dict) -> Dict:
        """
        Calculate scores for individual metrics using numpy.interp (REQUIREMENT 2)
        """
        scores = {}

        # P/E Ratio score (lower is better, but not too low)
        pe = metrics.get('pe_ratio')
        if pe is not None and pe > 0:
            # Define breakpoints (x-axis: metric values) and scores (y-axis: resulting scores)
            # For P/E: lower is better up to a point
            pe_points = [10, 25, 40, 60, 80]
            score_points = [100, 90, 60, 30, 0]
            scores['pe'] = np.interp(pe, pe_points, score_points, left=100, right=0)
        else:
            scores['pe'] = 50  # Neutral if not available

        # PEG Ratio score (lower is better)
        peg = metrics.get('peg_ratio')
        if peg is not None and peg > 0:
            peg_points = [0.5, 1.5, 2.0, 3.0, 4.0]
            score_points = [100, 90, 70, 50, 0]
            scores['peg'] = np.interp(peg, peg_points, score_points, left=100, right=0)
        else:
            scores['peg'] = 50

        # Profit Margin score (higher is better)
        pm = metrics.get('profit_margin')
        if pm is not None:
            # For profit margin: higher is better
            pm_points = [0.0, 0.05, 0.10, 0.20, 0.30]
            score_points = [30, 50, 70, 90, 100]
            scores['profit_margin'] = np.interp(pm, pm_points, score_points, left=0, right=100)
        else:
            scores['profit_margin'] = 50

        # ROE score (higher is better)
        roe = metrics.get('roe')
        if roe is not None:
            roe_points = [0.0, 0.05, 0.10, 0.15, 0.25]
            score_points = [30, 50, 70, 90, 100]
            scores['roe'] = np.interp(roe, roe_points, score_points, left=0, right=100)
        else:
            scores['roe'] = 50

        # Revenue Growth score (higher is better)
        rev_growth = metrics.get('revenue_growth')
        if rev_growth is not None:
            rev_points = [-0.10, 0.0, 0.05, 0.15, 0.30, 0.50]
            score_points = [0, 40, 60, 80, 100, 100]
            scores['revenue_growth'] = np.interp(rev_growth, rev_points, score_points, left=0, right=100)
        else:
            scores['revenue_growth'] = 50

        # Debt to Equity score (lower is better)
        # Note: yfinance returns this as percentage
        dte = metrics.get('debt_to_equity')
        if dte is not None:
            dte_points = [0, 50, 100, 200, 300]
            score_points = [100, 90, 70, 50, 0]
            scores['debt_to_equity'] = np.interp(dte, dte_points, score_points, left=100, right=0)
        else:
            scores['debt_to_equity'] = 50

        # Current Ratio score (higher is better, but not too high)
        cr = metrics.get('current_ratio')
        if cr is not None:
            cr_points = [0.5, 1.0, 1.5, 2.0, 3.0]
            score_points = [20, 50, 70, 90, 100]
            scores['current_ratio'] = np.interp(cr, cr_points, score_points, left=0, right=100)
        else:
            scores['current_ratio'] = 50

        return scores

    def _calculate_fundamental_score(self, scores: Dict) -> float:
        """Calculate weighted fundamental score"""
        if not scores:
            return 50

        # Weights for different metrics
        weights = {
            'pe': 0.15,
            'peg': 0.15,
            'profit_margin': 0.20,
            'roe': 0.15,
            'revenue_growth': 0.20,
            'debt_to_equity': 0.10,
            'current_ratio': 0.05
        }

        total_score = 0
        total_weight = 0

        for metric, weight in weights.items():
            if metric in scores:
                total_score += scores[metric] * weight
                total_weight += weight

        # Normalize score
        if total_weight > 0:
            return total_score / total_weight
        else:
            return 50

    def _generate_recommendation(self, score: float, metrics: Dict) -> str:
        """Generate buy/hold/sell recommendation"""
        # Check for deal-breakers
        if metrics.get('profit_margin') is not None and metrics['profit_margin'] < 0:
            return 'sell'  # Unprofitable

        # Note: yfinance returns debt_to_equity as percentage (100 = 1:1 ratio)
        # So 500 means 500% = 5:1 debt to equity ratio
        if metrics.get('debt_to_equity') is not None and metrics['debt_to_equity'] > 500:
            return 'sell'  # Too much debt (>5:1 ratio)

        # Score-based recommendation
        if score >= 75:
            return 'strong_buy'
        elif score >= 60:
            return 'buy'
        elif score >= 45:
            return 'hold'
        elif score >= 30:
            return 'sell'
        else:
            return 'strong_sell'
