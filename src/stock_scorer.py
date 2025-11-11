"""
Stock scoring and ranking system
"""
import pandas as pd
from typing import Dict, List, Tuple
from .technical_analysis import TechnicalAnalyzer
from .fundamental_analysis import FundamentalAnalyzer
from .price_targets import PriceTargetAnalyzer


class StockScorer:
    """Combines technical and fundamental analysis to score stocks"""

    def __init__(self, technical_weight: float = 0.4, fundamental_weight: float = 0.6):
        """
        Initialize scorer

        Args:
            technical_weight: Weight for technical analysis (0-1)
            fundamental_weight: Weight for fundamental analysis (0-1)
        """
        self.technical_weight = technical_weight
        self.fundamental_weight = fundamental_weight
        self.technical_analyzer = TechnicalAnalyzer()
        self.fundamental_analyzer = FundamentalAnalyzer()
        self.target_analyzer = PriceTargetAnalyzer()

    def analyze_stocks(self, price_data: Dict, fundamental_data: Dict) -> pd.DataFrame:
        """
        Analyze all stocks and generate scores

        Args:
            price_data: Dictionary of stock price DataFrames
            fundamental_data: Dictionary of stock fundamental data

        Returns:
            DataFrame with analysis results sorted by overall score
        """
        results = []

        for ticker in price_data.keys():
            print(f"Analyzing {ticker}...", end=' ')

            # Get price and fundamental data
            prices = price_data.get(ticker)
            info = fundamental_data.get(ticker)

            if prices is None or prices.empty:
                print("SKIP (no price data)")
                continue

            # Technical analysis
            technical_result = self.technical_analyzer.calculate_indicators(prices)
            if technical_result is None:
                print("SKIP (technical analysis failed)")
                continue

            # Fundamental analysis
            fundamental_result = self.fundamental_analyzer.analyze_fundamentals(info)
            if fundamental_result is None:
                print("SKIP (fundamental analysis failed)")
                continue

            # Price target analysis
            current_price = technical_result['price']
            target_result = self.target_analyzer.analyze_targets(prices, info, current_price)

            # Calculate overall score
            technical_score = technical_result['technical_score']
            fundamental_score = fundamental_result['fundamental_score']

            overall_score = (
                technical_score * self.technical_weight +
                fundamental_score * self.fundamental_weight
            )

            # Combine results
            result = {
                'ticker': ticker,
                'overall_score': overall_score,
                'technical_score': technical_score,
                'fundamental_score': fundamental_score,

                # Price info
                'current_price': current_price,
                'momentum_5d': technical_result['momentum_5d'],
                'momentum_20d': technical_result['momentum_20d'],

                # Technical indicators
                'rsi': technical_result['rsi'],
                'macd_signal': technical_result['signals'].get('macd'),
                'ma_signal': technical_result['signals'].get('ma_cross'),
                'trend_strength': technical_result['trend_strength'],

                # Fundamental metrics
                'pe_ratio': fundamental_result['metrics'].get('pe_ratio'),
                'peg_ratio': fundamental_result['metrics'].get('peg_ratio'),
                'profit_margin': fundamental_result['metrics'].get('profit_margin'),
                'revenue_growth': fundamental_result['metrics'].get('revenue_growth'),
                'roe': fundamental_result['metrics'].get('roe'),
                'debt_to_equity': fundamental_result['metrics'].get('debt_to_equity'),

                # Recommendations
                'fundamental_recommendation': fundamental_result['recommendation'],
                'market_cap': fundamental_result['metrics'].get('market_cap'),

                # Price targets
                'price_target': None,
                'upside_potential': None,
                'analyst_target': None,
                'risk_reward_ratio': None,
                'nearest_resistance': None,
                'nearest_support': None,
                'target_data': target_result,  # Store full target data for detailed display
            }

            # Extract key target metrics if available
            if target_result:
                rec = target_result.get('recommended', {})
                result['price_target'] = rec.get('price_target')
                result['upside_potential'] = rec.get('upside_potential')
                result['risk_reward_ratio'] = rec.get('risk_reward_ratio')

                analyst = target_result.get('analyst', {})
                result['analyst_target'] = analyst.get('mean')

                sr = target_result.get('support_resistance', {})
                result['nearest_resistance'] = sr.get('nearest_resistance')
                result['nearest_support'] = sr.get('nearest_support')

            results.append(result)
            print("OK")

        # Convert to DataFrame and sort by overall score
        df = pd.DataFrame(results)
        if not df.empty:
            df = df.sort_values('overall_score', ascending=False).reset_index(drop=True)

        return df

    def get_top_stocks(self, df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
        """
        Get top N recommended stocks

        Args:
            df: DataFrame with analyzed stocks
            n: Number of top stocks to return

        Returns:
            DataFrame with top N stocks
        """
        return df.head(n)

    def format_results(self, df: pd.DataFrame, top_n: int = 10) -> str:
        """
        Format analysis results as a readable string

        Args:
            df: DataFrame with analyzed stocks
            top_n: Number of top stocks to display

        Returns:
            Formatted string with results
        """
        if df.empty:
            return "No stocks analyzed successfully."

        output = []
        output.append("=" * 100)
        output.append(f"TOP {top_n} RECOMMENDED TECH STOCKS")
        output.append("=" * 100)
        output.append("")

        top_stocks = self.get_top_stocks(df, top_n)

        for idx, row in top_stocks.iterrows():
            rank = idx + 1
            output.append(f"#{rank}. {row['ticker']}")
            output.append("-" * 100)
            output.append(f"  Overall Score:      {row['overall_score']:.2f}/100")
            output.append(f"  Technical Score:    {row['technical_score']:.2f}/100")
            output.append(f"  Fundamental Score:  {row['fundamental_score']:.2f}/100")
            output.append("")
            output.append(f"  Current Price:      ${row['current_price']:.2f}")
            output.append(f"  5-Day Momentum:     {row['momentum_5d']:.2f}%")
            output.append(f"  20-Day Momentum:    {row['momentum_20d']:.2f}%")
            output.append("")

            # Price Targets
            output.append("  Price Targets & Potential:")
            if pd.notna(row['price_target']):
                output.append(f"    Target Price:        ${row['price_target']:.2f}")
                output.append(f"    Upside Potential:    {row['upside_potential']:.2f}%")
            if pd.notna(row['analyst_target']):
                output.append(f"    Analyst Target:      ${row['analyst_target']:.2f}")
            if pd.notna(row['risk_reward_ratio']):
                output.append(f"    Risk/Reward Ratio:   {row['risk_reward_ratio']:.2f}")
            if pd.notna(row['nearest_resistance']):
                output.append(f"    Nearest Resistance:  ${row['nearest_resistance']:.2f}")
            if pd.notna(row['nearest_support']):
                output.append(f"    Nearest Support:     ${row['nearest_support']:.2f}")

            # Display no targets message if none available
            if (pd.isna(row['price_target']) and pd.isna(row['analyst_target']) and
                pd.isna(row['nearest_resistance']) and pd.isna(row['nearest_support'])):
                output.append(f"    No target data available")
            output.append("")

            # Technical indicators
            output.append("  Technical Indicators:")
            output.append(f"    RSI:              {row['rsi']:.2f}")
            output.append(f"    MACD Signal:      {row['macd_signal']}")
            output.append(f"    MA Signal:        {row['ma_signal']}")
            output.append(f"    Trend Strength:   {row['trend_strength']:.2f}/100")
            output.append("")

            # Fundamental metrics
            output.append("  Fundamental Metrics:")
            if pd.notna(row['pe_ratio']):
                output.append(f"    P/E Ratio:        {row['pe_ratio']:.2f}")
            if pd.notna(row['peg_ratio']):
                output.append(f"    PEG Ratio:        {row['peg_ratio']:.2f}")
            if pd.notna(row['profit_margin']):
                output.append(f"    Profit Margin:    {row['profit_margin']*100:.2f}%")
            if pd.notna(row['revenue_growth']):
                output.append(f"    Revenue Growth:   {row['revenue_growth']*100:.2f}%")
            if pd.notna(row['roe']):
                output.append(f"    ROE:              {row['roe']*100:.2f}%")
            if pd.notna(row['debt_to_equity']):
                output.append(f"    Debt/Equity:      {row['debt_to_equity']:.2f}")

            output.append("")
            output.append(f"  Recommendation:     {row['fundamental_recommendation'].upper()}")
            output.append("")
            output.append("")

        # Summary statistics
        output.append("=" * 100)
        output.append("SUMMARY STATISTICS")
        output.append("=" * 100)
        output.append(f"Total stocks analyzed: {len(df)}")
        output.append(f"Average overall score: {df['overall_score'].mean():.2f}")
        output.append(f"Average technical score: {df['technical_score'].mean():.2f}")
        output.append(f"Average fundamental score: {df['fundamental_score'].mean():.2f}")
        output.append("")

        return "\n".join(output)

    def save_results(self, df: pd.DataFrame, filename: str = "analysis_results.csv"):
        """
        Save analysis results to CSV file

        Args:
            df: DataFrame with analyzed stocks
            filename: Output filename
        """
        df.to_csv(filename, index=False)
        print(f"Results saved to {filename}")
