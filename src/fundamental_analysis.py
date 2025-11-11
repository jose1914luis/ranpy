"""
Fundamental analysis module for stock data
"""
import numpy as np
from typing import Dict, Optional


class FundamentalAnalyzer:
    """Performs fundamental analysis on stock data"""

    def __init__(self):
        # Benchmark values for tech sector
        # Note: yfinance returns debt_to_equity as percentage (100 = 1:1 ratio)
        self.benchmarks = {
            'pe_ratio': {'good': 25, 'average': 40, 'poor': 60},
            'peg_ratio': {'good': 1.5, 'average': 2.0, 'poor': 3.0},
            'profit_margin': {'good': 0.20, 'average': 0.10, 'poor': 0.05},
            'roe': {'good': 0.15, 'average': 0.10, 'poor': 0.05},
            'debt_to_equity': {'good': 50, 'average': 100, 'poor': 200},  # As percentage
            'current_ratio': {'good': 2.0, 'average': 1.5, 'poor': 1.0},
        }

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
        """Calculate scores for individual metrics"""
        scores = {}

        # P/E Ratio score (lower is better, but not too low)
        pe = metrics.get('pe_ratio')
        if pe is not None and pe > 0:
            if pe < self.benchmarks['pe_ratio']['good']:
                scores['pe'] = 80 + min(20, (self.benchmarks['pe_ratio']['good'] - pe) / 5)
            elif pe < self.benchmarks['pe_ratio']['average']:
                scores['pe'] = 60 + 20 * (self.benchmarks['pe_ratio']['average'] - pe) / (self.benchmarks['pe_ratio']['average'] - self.benchmarks['pe_ratio']['good'])
            elif pe < self.benchmarks['pe_ratio']['poor']:
                scores['pe'] = 40 + 20 * (self.benchmarks['pe_ratio']['poor'] - pe) / (self.benchmarks['pe_ratio']['poor'] - self.benchmarks['pe_ratio']['average'])
            else:
                scores['pe'] = max(0, 40 - (pe - self.benchmarks['pe_ratio']['poor']) / 10)
        else:
            scores['pe'] = 50  # Neutral if not available

        # PEG Ratio score (lower is better)
        peg = metrics.get('peg_ratio')
        if peg is not None and peg > 0:
            if peg < self.benchmarks['peg_ratio']['good']:
                scores['peg'] = 90 + min(10, (self.benchmarks['peg_ratio']['good'] - peg) * 10)
            elif peg < self.benchmarks['peg_ratio']['average']:
                scores['peg'] = 70 + 20 * (self.benchmarks['peg_ratio']['average'] - peg) / (self.benchmarks['peg_ratio']['average'] - self.benchmarks['peg_ratio']['good'])
            elif peg < self.benchmarks['peg_ratio']['poor']:
                scores['peg'] = 50 + 20 * (self.benchmarks['peg_ratio']['poor'] - peg) / (self.benchmarks['peg_ratio']['poor'] - self.benchmarks['peg_ratio']['average'])
            else:
                scores['peg'] = max(0, 50 - (peg - self.benchmarks['peg_ratio']['poor']) * 10)
        else:
            scores['peg'] = 50

        # Profit Margin score (higher is better)
        pm = metrics.get('profit_margin')
        if pm is not None:
            if pm > self.benchmarks['profit_margin']['good']:
                scores['profit_margin'] = 90 + min(10, (pm - self.benchmarks['profit_margin']['good']) * 50)
            elif pm > self.benchmarks['profit_margin']['average']:
                scores['profit_margin'] = 70 + 20 * (pm - self.benchmarks['profit_margin']['average']) / (self.benchmarks['profit_margin']['good'] - self.benchmarks['profit_margin']['average'])
            elif pm > self.benchmarks['profit_margin']['poor']:
                scores['profit_margin'] = 50 + 20 * (pm - self.benchmarks['profit_margin']['poor']) / (self.benchmarks['profit_margin']['average'] - self.benchmarks['profit_margin']['poor'])
            elif pm > 0:
                scores['profit_margin'] = 30 + 20 * pm / self.benchmarks['profit_margin']['poor']
            else:
                scores['profit_margin'] = 0
        else:
            scores['profit_margin'] = 50

        # ROE score (higher is better)
        roe = metrics.get('roe')
        if roe is not None:
            if roe > self.benchmarks['roe']['good']:
                scores['roe'] = 90 + min(10, (roe - self.benchmarks['roe']['good']) * 50)
            elif roe > self.benchmarks['roe']['average']:
                scores['roe'] = 70 + 20 * (roe - self.benchmarks['roe']['average']) / (self.benchmarks['roe']['good'] - self.benchmarks['roe']['average'])
            elif roe > self.benchmarks['roe']['poor']:
                scores['roe'] = 50 + 20 * (roe - self.benchmarks['roe']['poor']) / (self.benchmarks['roe']['average'] - self.benchmarks['roe']['poor'])
            elif roe > 0:
                scores['roe'] = 30 + 20 * roe / self.benchmarks['roe']['poor']
            else:
                scores['roe'] = 0
        else:
            scores['roe'] = 50

        # Revenue Growth score (higher is better)
        rev_growth = metrics.get('revenue_growth')
        if rev_growth is not None:
            if rev_growth > 0.3:  # 30%+ growth
                scores['revenue_growth'] = 100
            elif rev_growth > 0.15:  # 15-30% growth
                scores['revenue_growth'] = 80 + 20 * (rev_growth - 0.15) / 0.15
            elif rev_growth > 0.05:  # 5-15% growth
                scores['revenue_growth'] = 60 + 20 * (rev_growth - 0.05) / 0.10
            elif rev_growth > 0:  # 0-5% growth
                scores['revenue_growth'] = 40 + 20 * rev_growth / 0.05
            else:  # Negative growth
                scores['revenue_growth'] = max(0, 40 + rev_growth * 100)
        else:
            scores['revenue_growth'] = 50

        # Debt to Equity score (lower is better)
        dte = metrics.get('debt_to_equity')
        if dte is not None:
            if dte < self.benchmarks['debt_to_equity']['good']:
                scores['debt_to_equity'] = 90 + min(10, (self.benchmarks['debt_to_equity']['good'] - dte) * 10)
            elif dte < self.benchmarks['debt_to_equity']['average']:
                scores['debt_to_equity'] = 70 + 20 * (self.benchmarks['debt_to_equity']['average'] - dte) / (self.benchmarks['debt_to_equity']['average'] - self.benchmarks['debt_to_equity']['good'])
            elif dte < self.benchmarks['debt_to_equity']['poor']:
                scores['debt_to_equity'] = 50 + 20 * (self.benchmarks['debt_to_equity']['poor'] - dte) / (self.benchmarks['debt_to_equity']['poor'] - self.benchmarks['debt_to_equity']['average'])
            else:
                scores['debt_to_equity'] = max(0, 50 - (dte - self.benchmarks['debt_to_equity']['poor']) * 10)
        else:
            scores['debt_to_equity'] = 50

        # Current Ratio score (higher is better, but not too high)
        cr = metrics.get('current_ratio')
        if cr is not None:
            if cr >= self.benchmarks['current_ratio']['good']:
                scores['current_ratio'] = 90 + min(10, (cr - self.benchmarks['current_ratio']['good']) * 5)
            elif cr >= self.benchmarks['current_ratio']['average']:
                scores['current_ratio'] = 70 + 20 * (cr - self.benchmarks['current_ratio']['average']) / (self.benchmarks['current_ratio']['good'] - self.benchmarks['current_ratio']['average'])
            elif cr >= self.benchmarks['current_ratio']['poor']:
                scores['current_ratio'] = 50 + 20 * (cr - self.benchmarks['current_ratio']['poor']) / (self.benchmarks['current_ratio']['average'] - self.benchmarks['current_ratio']['poor'])
            else:
                scores['current_ratio'] = max(0, 50 * cr / self.benchmarks['current_ratio']['poor'])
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
