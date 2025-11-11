"""
Module for downloading and caching stock data from yfinance
"""
import os
import pickle
from datetime import datetime, timedelta
import yfinance as yf
import pandas as pd
from typing import Dict, Tuple


class StockDataDownloader:
    """Handles downloading and caching stock data"""

    def __init__(self, data_dir: str = "data", cache_days: int = 1):
        """
        Initialize the downloader

        Args:
            data_dir: Directory to store cached data
            cache_days: Number of days before cache expires
        """
        self.data_dir = data_dir
        self.cache_days = cache_days
        self.prices_dir = os.path.join(data_dir, "prices")
        self.fundamental_data_file = os.path.join(data_dir, "fundamental_data.pkl")
        self.metadata_file = os.path.join(data_dir, "metadata.pkl")

        # Create data directories if they don't exist
        os.makedirs(data_dir, exist_ok=True)
        os.makedirs(self.prices_dir, exist_ok=True)

    def _is_cache_valid(self) -> bool:
        """Check if cached data exists and is not expired"""
        if not os.path.exists(self.metadata_file):
            return False

        with open(self.metadata_file, 'rb') as f:
            metadata = pickle.load(f)

        cache_date = metadata.get('download_date')
        if not cache_date:
            return False

        # Check if cache is older than cache_days
        age = datetime.now() - cache_date
        return age.days < self.cache_days

    def _save_data(self, price_data: Dict, fundamental_data: Dict):
        """Save data to cache files using parquet for price data"""
        # Save price data as individual parquet files
        for ticker, df in price_data.items():
            if df is not None and not df.empty:
                parquet_path = os.path.join(self.prices_dir, f"{ticker}.parquet")
                df.to_parquet(parquet_path)

        # Save fundamental data as pickle
        with open(self.fundamental_data_file, 'wb') as f:
            pickle.dump(fundamental_data, f)

        # Save metadata
        metadata = {
            'download_date': datetime.now(),
            'num_stocks': len(price_data)
        }
        with open(self.metadata_file, 'wb') as f:
            pickle.dump(metadata, f)

    def _load_cached_data(self) -> Tuple[Dict, Dict]:
        """Load data from cache files"""
        # Load price data from parquet files
        price_data = {}
        if os.path.exists(self.prices_dir):
            for filename in os.listdir(self.prices_dir):
                if filename.endswith('.parquet'):
                    ticker = filename.replace('.parquet', '')
                    parquet_path = os.path.join(self.prices_dir, filename)
                    try:
                        price_data[ticker] = pd.read_parquet(parquet_path)
                    except Exception as e:
                        print(f"Warning: Could not load {ticker} from cache: {e}")

        # Load fundamental data from pickle
        fundamental_data = {}
        if os.path.exists(self.fundamental_data_file):
            with open(self.fundamental_data_file, 'rb') as f:
                fundamental_data = pickle.load(f)

        return price_data, fundamental_data

    def _download_single_stock(self, ticker: str, period: str,
                              price_data: Dict, fundamental_data: Dict):
        """Download data for a single stock and add to dictionaries"""
        try:
            print(f"  Downloading {ticker}...", end=' ')
            stock = yf.Ticker(ticker)

            # Get historical price data
            hist = stock.history(period=period)
            if not hist.empty:
                price_data[ticker] = hist
                print("Price: OK", end=' ')
            else:
                print("Price: EMPTY", end=' ')

            # Get fundamental data
            info = stock.info
            if info:
                fundamental_data[ticker] = info
                print("Info: OK")
            else:
                print("Info: EMPTY")

        except Exception as e:
            print(f"ERROR: {str(e)}")

    def download_stock_data(self, tickers: list, period: str = "1y",
                           force_refresh: bool = False) -> Tuple[Dict, Dict]:
        """
        Download stock price and fundamental data

        Args:
            tickers: List of stock tickers
            period: Period for historical data (1mo, 3mo, 6mo, 1y, 2y, 5y)
            force_refresh: Force download even if cache is valid

        Returns:
            Tuple of (price_data dict, fundamental_data dict)
        """
        # Check if we can use cached data
        if not force_refresh and self._is_cache_valid():
            print("Loading data from cache...")
            try:
                cached_price, cached_fundamental = self._load_cached_data()

                # Filter cached data to only requested tickers
                missing_tickers = []
                price_data = {}
                fundamental_data = {}

                for ticker in tickers:
                    if ticker in cached_price and ticker in cached_fundamental:
                        price_data[ticker] = cached_price[ticker]
                        fundamental_data[ticker] = cached_fundamental[ticker]
                    else:
                        missing_tickers.append(ticker)

                # Download missing tickers if any
                if missing_tickers:
                    print(f"Downloading {len(missing_tickers)} missing stock(s): {', '.join(missing_tickers)}")

                    # Batch download price data for missing tickers
                    if len(missing_tickers) > 1:
                        print("  Batch downloading price data...")
                        try:
                            batch_data = yf.download(missing_tickers, period=period, group_by='ticker', progress=False)
                            for ticker in missing_tickers:
                                try:
                                    if len(missing_tickers) > 1:
                                        ticker_data = batch_data[ticker]
                                    else:
                                        ticker_data = batch_data

                                    if not ticker_data.empty:
                                        price_data[ticker] = ticker_data
                                except:
                                    pass
                        except Exception as e:
                            print(f"  Batch download failed: {e}, falling back to individual downloads")
                            for ticker in missing_tickers:
                                self._download_single_stock(ticker, period, price_data, fundamental_data)
                    else:
                        self._download_single_stock(missing_tickers[0], period, price_data, fundamental_data)

                    # Download fundamental data for missing tickers
                    print("  Downloading fundamental data...")
                    for ticker in missing_tickers:
                        if ticker not in fundamental_data:
                            try:
                                stock = yf.Ticker(ticker)
                                info = stock.info
                                if info:
                                    fundamental_data[ticker] = info
                                    print(f"    {ticker}: OK")
                            except Exception as e:
                                print(f"    {ticker}: ERROR - {str(e)}")

                    # Update cache with new data
                    cached_price.update(price_data)
                    cached_fundamental.update(fundamental_data)
                    self._save_data(cached_price, cached_fundamental)

                print(f"Loaded {len(price_data)} stock(s) from cache")
                return price_data, fundamental_data

            except Exception as e:
                print(f"Error loading cache: {e}. Downloading fresh data...")

        print(f"Downloading data for {len(tickers)} stocks...")
        price_data = {}
        fundamental_data = {}

        # Batch download all price data first (REQUIREMENT 1)
        print("Batch downloading price data...")
        try:
            batch_data = yf.download(tickers, period=period, group_by='ticker', progress=False)

            # Extract price data for each ticker
            for ticker in tickers:
                try:
                    if len(tickers) > 1:
                        # Multi-ticker download
                        ticker_data = batch_data[ticker]
                    else:
                        # Single ticker download
                        ticker_data = batch_data

                    if not ticker_data.empty:
                        price_data[ticker] = ticker_data
                        print(f"  {ticker}: Price OK")
                    else:
                        print(f"  {ticker}: Price EMPTY")
                except Exception as e:
                    print(f"  {ticker}: Price ERROR - {str(e)}")

        except Exception as e:
            print(f"Batch download failed: {e}")
            print("Falling back to individual downloads...")
            for ticker in tickers:
                try:
                    stock = yf.Ticker(ticker)
                    hist = stock.history(period=period)
                    if not hist.empty:
                        price_data[ticker] = hist
                        print(f"  {ticker}: Price OK")
                except Exception as e:
                    print(f"  {ticker}: Price ERROR - {str(e)}")

        # Download fundamental data for each ticker (REQUIREMENT 1)
        print("Downloading fundamental data...")
        for i, ticker in enumerate(tickers, 1):
            try:
                print(f"[{i}/{len(tickers)}] {ticker}...", end=' ')
                stock = yf.Ticker(ticker)
                info = stock.info
                if info:
                    fundamental_data[ticker] = info
                    print("Info: OK")
                else:
                    print("Info: EMPTY")
            except Exception as e:
                print(f"Info ERROR: {str(e)}")
                continue

        # Save to cache
        self._save_data(price_data, fundamental_data)
        print(f"\nSuccessfully downloaded {len(price_data)} stocks")
        print(f"Data cached to {self.data_dir}/")

        return price_data, fundamental_data

    def get_cache_info(self) -> Dict:
        """Get information about cached data"""
        if not os.path.exists(self.metadata_file):
            return {"cached": False}

        with open(self.metadata_file, 'rb') as f:
            metadata = pickle.load(f)

        cache_date = metadata.get('download_date')
        age_days = (datetime.now() - cache_date).days if cache_date else None

        return {
            "cached": True,
            "download_date": cache_date,
            "age_days": age_days,
            "num_stocks": metadata.get('num_stocks', 0),
            "is_valid": age_days < self.cache_days if age_days is not None else False
        }
