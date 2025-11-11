#!/usr/bin/env python3
"""
Main script for stock analysis
"""
import argparse
import sys
from datetime import datetime
from src import get_tech_stocks, StockDataDownloader, StockScorer


def main():
    parser = argparse.ArgumentParser(
        description='Analyze tech stocks using technical and fundamental analysis'
    )
    parser.add_argument(
        '--stocks',
        nargs='+',
        type=str,
        help='Specific stock ticker(s) to analyze (e.g., AAPL AMZN GOOGL). If not specified, analyzes all 100 tech stocks'
    )
    parser.add_argument(
        '--refresh',
        action='store_true',
        help='Force refresh data from yfinance (ignore cache)'
    )
    parser.add_argument(
        '--top',
        type=int,
        default=10,
        help='Number of top stocks to display (default: 10)'
    )
    parser.add_argument(
        '--period',
        type=str,
        default='1y',
        choices=['1mo', '3mo', '6mo', '1y', '2y', '5y'],
        help='Historical data period (default: 1y)'
    )
    parser.add_argument(
        '--technical-weight',
        type=float,
        default=0.4,
        help='Weight for technical analysis (0-1, default: 0.4)'
    )
    parser.add_argument(
        '--fundamental-weight',
        type=float,
        default=0.6,
        help='Weight for fundamental analysis (0-1, default: 0.6)'
    )
    parser.add_argument(
        '--save-csv',
        action='store_true',
        help='Save full results to CSV file'
    )
    parser.add_argument(
        '--cache-days',
        type=int,
        default=1,
        help='Number of days before cache expires (default: 1)'
    )

    args = parser.parse_args()

    # Validate weights
    if abs(args.technical_weight + args.fundamental_weight - 1.0) > 0.01:
        print("Error: technical_weight + fundamental_weight must equal 1.0")
        sys.exit(1)

    print("=" * 100)
    print("TECH STOCK ANALYSIS TOOL")
    print("=" * 100)
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Period: {args.period}")
    print(f"Technical Weight: {args.technical_weight:.1%}")
    print(f"Fundamental Weight: {args.fundamental_weight:.1%}")
    print("=" * 100)
    print()

    # Get list of stocks to analyze
    if args.stocks:
        # Convert to uppercase and remove duplicates
        stocks = [ticker.upper() for ticker in args.stocks]
        stocks = list(set(stocks))  # Remove duplicates
        print(f"Analyzing specific stocks: {', '.join(stocks)}")
        print(f"Total: {len(stocks)} stock(s)")
    else:
        stocks = get_tech_stocks()
        print(f"Analyzing all tech stocks")
        print(f"Total: {len(stocks)} stocks")
    print()

    # Download data
    downloader = StockDataDownloader(cache_days=args.cache_days)

    # Show cache info
    if not args.refresh:
        cache_info = downloader.get_cache_info()
        if cache_info['cached']:
            print(f"Cache info:")
            print(f"  Last download: {cache_info['download_date'].strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"  Cache age: {cache_info['age_days']} days")
            print(f"  Stocks in cache: {cache_info['num_stocks']}")
            print(f"  Cache valid: {cache_info['is_valid']}")
            print()

    price_data, fundamental_data = downloader.download_stock_data(
        stocks,
        period=args.period,
        force_refresh=args.refresh
    )

    print()
    print("=" * 100)
    print("ANALYZING STOCKS...")
    print("=" * 100)
    print()

    # Analyze and score stocks
    scorer = StockScorer(
        technical_weight=args.technical_weight,
        fundamental_weight=args.fundamental_weight
    )

    results_df = scorer.analyze_stocks(price_data, fundamental_data)

    if results_df.empty:
        print("Error: No stocks were successfully analyzed")
        sys.exit(1)

    print()
    print("=" * 100)
    print("ANALYSIS COMPLETE")
    print("=" * 100)
    print()

    # Display results
    formatted_results = scorer.format_results(results_df, top_n=args.top)
    print(formatted_results)

    # Save to CSV if requested
    if args.save_csv:
        filename = f"stock_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        scorer.save_results(results_df, filename)
        print(f"\nFull results saved to {filename}")

    print()
    print("Analysis complete!")


if __name__ == "__main__":
    main()
