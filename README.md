# Tech Stock Analysis Tool

A comprehensive Python tool for analyzing 100 popular tech stocks using both technical and fundamental analysis to identify the most profitable and recommendable investment opportunities.

## Features

- **Automated Data Collection**: Downloads stock data from Yahoo Finance using yfinance
- **Data Caching**: Stores downloaded data locally to avoid unnecessary API calls
- **Technical Analysis**:
  - RSI (Relative Strength Index)
  - MACD (Moving Average Convergence Divergence)
  - Moving Averages (SMA, EMA)
  - Bollinger Bands
  - Stochastic Oscillator
  - Average True Range (Volatility)
  - On-Balance Volume
- **Fundamental Analysis**:
  - P/E Ratio (Price-to-Earnings)
  - PEG Ratio
  - Profit Margins
  - Return on Equity (ROE)
  - Revenue Growth
  - Debt-to-Equity Ratio
  - Current Ratio
- **Price Target Analysis**:
  - Fibonacci Retracement & Extension Levels
  - Support & Resistance Levels
  - Moving Average Targets
  - Bollinger Band Targets
  - Pivot Points
  - ATR-Based Targets
  - Analyst Price Targets
  - Upside Potential Calculation
  - Risk/Reward Ratio
- **Smart Scoring System**: Combines technical and fundamental scores with customizable weights
- **Top Stock Recommendations**: Displays the top 10 (or custom number) recommended stocks
- **Detailed Reports**: Shows comprehensive analysis including price targets for each stock

## Installation

1. Clone or download this project

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Run the analysis with default settings (analyzes all 100 tech stocks, uses cached data if available):
```bash
python main.py
```

### Analyze Specific Stocks

Analyze one or more specific stocks instead of all 100:
```bash
# Single stock
python main.py --stocks AAPL

# Multiple stocks
python main.py --stocks AAPL AMZN GOOGL MSFT

# Works with other options
python main.py --stocks NVDA AMD INTC --refresh --period 6mo
```

This is much faster when you only want to check a few stocks!

### Force Refresh Data

Download fresh data from Yahoo Finance:
```bash
python main.py --refresh
```

### Custom Number of Top Stocks

Show top 20 stocks instead of default 10:
```bash
python main.py --top 20
```

### Different Time Period

Analyze stocks with different historical periods:
```bash
python main.py --period 6mo   # 6 months
python main.py --period 2y    # 2 years
```

Available periods: `1mo`, `3mo`, `6mo`, `1y`, `2y`, `5y`

### Custom Weights

Adjust the balance between technical and fundamental analysis:
```bash
# More weight on technical analysis
python main.py --technical-weight 0.6 --fundamental-weight 0.4

# Equal weights
python main.py --technical-weight 0.5 --fundamental-weight 0.5
```

### Save Results to CSV

Save full analysis results to a timestamped CSV file:
```bash
python main.py --save-csv
```

### Cache Settings

Set how many days before cache expires:
```bash
python main.py --cache-days 7  # Cache valid for 7 days
```

### Complete Examples

Analyze all 100 tech stocks with custom settings:
```bash
python main.py --refresh --top 15 --period 1y --technical-weight 0.4 --fundamental-weight 0.6 --save-csv
```

Quick analysis of specific stocks:
```bash
python main.py --stocks AAPL MSFT GOOGL AMZN --period 6mo --save-csv
```

## Project Structure

```
ranpy/
├── main.py                         # Main entry point
├── requirements.txt                # Python dependencies
├── config.json                     # Configuration file with benchmarks
├── README.md                       # This file
├── data/                          # Cached data directory
│   ├── prices/                    # Price data (parquet files)
│   ├── fundamental_data.pkl       # Fundamental data cache
│   └── metadata.pkl               # Cache metadata
└── src/                           # Source code
    ├── __init__.py
    ├── stocks.py                  # List of 100 tech stocks
    ├── data_downloader.py         # Data download and caching (optimized)
    ├── technical_analysis.py      # Technical indicators
    ├── fundamental_analysis.py    # Fundamental metrics (refactored)
    ├── price_targets.py           # Price target analysis
    └── stock_scorer.py            # Scoring and ranking system
```

## How It Works

1. **Data Collection**: The tool downloads historical price data and fundamental information for 100 popular tech stocks using yfinance

2. **Technical Analysis**: Calculates various technical indicators and generates buy/sell signals based on:
   - Momentum indicators (RSI, Stochastic)
   - Trend indicators (Moving Averages, MACD)
   - Volatility indicators (Bollinger Bands, ATR)
   - Volume indicators (OBV)

3. **Fundamental Analysis**: Evaluates financial health and growth potential using:
   - Valuation metrics (P/E, PEG ratios)
   - Profitability metrics (margins, ROE)
   - Growth metrics (revenue growth, earnings growth)
   - Financial health (debt ratios, liquidity ratios)

4. **Price Target Analysis**: Calculates potential price targets using multiple methods:
   - **Fibonacci Analysis**: Retracement and extension levels for support/resistance
   - **Support & Resistance**: Identifies key price levels from historical data
   - **Moving Average Targets**: Uses MA levels as potential targets
   - **Bollinger Bands**: Upper and lower bands as targets
   - **Pivot Points**: Daily pivot points for short-term targets
   - **ATR-Based Targets**: Volatility-based conservative and aggressive targets
   - **Analyst Targets**: Incorporates professional analyst price targets
   - **Upside Potential**: Calculates expected return percentage
   - **Risk/Reward Ratio**: Evaluates potential gain vs downside risk

5. **Scoring**: Combines technical and fundamental scores with customizable weights to generate an overall score (0-100)

6. **Ranking**: Ranks all stocks by overall score and displays the top recommendations with price targets

## Understanding the Scores

- **Overall Score (0-100)**: Combined score based on technical and fundamental analysis
  - 75-100: Strong buy
  - 60-75: Buy
  - 45-60: Hold
  - 30-45: Sell
  - 0-30: Strong sell

- **Technical Score (0-100)**: Based on price momentum, trends, and technical indicators
  - Higher scores indicate bullish technical signals

- **Fundamental Score (0-100)**: Based on financial metrics and company fundamentals
  - Higher scores indicate strong financial health and growth potential

## Stock List

The tool analyzes 100 popular tech stocks across different categories:
- Mega-cap tech (AAPL, MSFT, GOOGL, AMZN, etc.)
- Semiconductors (NVDA, AMD, INTC, etc.)
- Cloud/Enterprise Software (CRM, ORCL, ADBE, etc.)
- E-commerce/Digital Payments (SHOP, PYPL, SQ, etc.)
- Social Media (META, SNAP, PINS, etc.)
- Cybersecurity (PANW, CRWD, ZS, etc.)
- And many more...

You can modify the stock list in `src/stocks.py`

## Performance & Optimizations

The codebase has been optimized for speed and maintainability:

### Batch Data Download
- Price data is downloaded in a single batch operation using `yf.download()` instead of individual API calls
- This significantly reduces download time for multiple stocks (from ~10 minutes to ~2-3 minutes for 100 stocks)
- Fundamental data is still downloaded individually as required by the API

### Improved Caching with Parquet
- Price data is now cached using Parquet format (faster and more robust than pickle)
- Each stock's price data is stored as a separate `.parquet` file in `data/prices/`
- Parquet provides better compression, faster read/write, and cross-platform compatibility
- Fundamental data remains in pickle format for compatibility

### Simplified Metric Scoring
- Metric scoring now uses `numpy.interp()` for linear interpolation
- Cleaner, more maintainable code (reduced from 100+ lines to ~70 lines)
- Easy to adjust scoring curves by modifying breakpoint arrays
- More consistent scoring behavior across metrics

### Externalized Configuration
- Benchmarks are now stored in `config.json` for easy customization
- No need to modify code to adjust scoring thresholds
- Simply edit `config.json` to change what constitutes "good", "average", or "poor" metrics

## Configuration

You can customize the fundamental analysis benchmarks by editing `config.json`:

```json
{
  "benchmarks": {
    "pe_ratio": {
      "good": 25,
      "average": 40,
      "poor": 60
    },
    "profit_margin": {
      "good": 0.20,
      "average": 0.10,
      "poor": 0.05
    }
    // ... more benchmarks
  }
}
```

## Requirements

- Python 3.7+
- yfinance >= 0.2.32
- pandas >= 2.1.0
- numpy >= 1.24.0
- ta >= 0.11.0
- pyarrow >= 14.0.0 (for Parquet support)

## Notes

- First run will take several minutes to download all stock data
- Subsequent runs will use cached data (much faster)
- Use `--refresh` to update data
- Some stocks may be skipped if data is unavailable
- Network connection required for downloading data
- Results are for informational purposes only - not financial advice

## License

This project is for educational purposes. Always do your own research before making investment decisions.

## Disclaimer

This tool is for educational and informational purposes only. It does not constitute financial advice. Always conduct your own research and consult with a qualified financial advisor before making investment decisions.
