"""
Technical analysis module for stock data
"""
import pandas as pd
import numpy as np
from ta.trend import MACD, EMAIndicator, SMAIndicator
from ta.momentum import RSIIndicator, StochasticOscillator
from ta.volatility import BollingerBands, AverageTrueRange
from ta.volume import OnBalanceVolumeIndicator
from typing import Dict


class TechnicalAnalyzer:
    """Performs technical analysis on stock price data"""

    def __init__(self):
        pass

    def calculate_indicators(self, df: pd.DataFrame) -> Dict:
        """
        Calculate technical indicators for a stock

        Args:
            df: DataFrame with OHLCV data

        Returns:
            Dictionary with technical indicators and signals
        """
        if df is None or df.empty or len(df) < 50:
            return None

        try:
            # Make a copy to avoid modifying original
            data = df.copy()

            # Moving Averages
            sma_20 = SMAIndicator(close=data['Close'], window=20).sma_indicator()
            sma_50 = SMAIndicator(close=data['Close'], window=50).sma_indicator()
            ema_12 = EMAIndicator(close=data['Close'], window=12).ema_indicator()
            ema_26 = EMAIndicator(close=data['Close'], window=26).ema_indicator()

            # RSI
            rsi = RSIIndicator(close=data['Close'], window=14).rsi()

            # MACD
            macd_indicator = MACD(close=data['Close'])
            macd = macd_indicator.macd()
            macd_signal = macd_indicator.macd_signal()
            macd_diff = macd_indicator.macd_diff()

            # Bollinger Bands
            bb = BollingerBands(close=data['Close'], window=20, window_dev=2)
            bb_upper = bb.bollinger_hband()
            bb_lower = bb.bollinger_lband()
            bb_middle = bb.bollinger_mavg()

            # Stochastic Oscillator
            stoch = StochasticOscillator(
                high=data['High'], low=data['Low'], close=data['Close']
            )
            stoch_k = stoch.stoch()
            stoch_d = stoch.stoch_signal()

            # Average True Range (Volatility)
            atr = AverageTrueRange(
                high=data['High'], low=data['Low'], close=data['Close']
            ).average_true_range()

            # On Balance Volume
            obv = OnBalanceVolumeIndicator(
                close=data['Close'], volume=data['Volume']
            ).on_balance_volume()

            # Get latest values
            current_price = data['Close'].iloc[-1]
            current_rsi = rsi.iloc[-1]
            current_macd = macd.iloc[-1]
            current_macd_signal = macd_signal.iloc[-1]
            current_sma_20 = sma_20.iloc[-1]
            current_sma_50 = sma_50.iloc[-1]
            current_stoch_k = stoch_k.iloc[-1]

            # Calculate signals
            signals = self._generate_signals(
                current_price, current_rsi, current_macd,
                current_macd_signal, current_sma_20, current_sma_50,
                current_stoch_k
            )

            # Calculate trend strength
            trend_strength = self._calculate_trend_strength(
                data, sma_20, sma_50
            )

            # Price momentum
            momentum_5d = ((current_price - data['Close'].iloc[-6]) / data['Close'].iloc[-6] * 100) if len(data) > 5 else 0
            momentum_20d = ((current_price - data['Close'].iloc[-21]) / data['Close'].iloc[-21] * 100) if len(data) > 20 else 0

            # Volatility (based on ATR)
            current_atr = atr.iloc[-1]
            volatility_pct = (current_atr / current_price) * 100

            return {
                'price': current_price,
                'rsi': current_rsi,
                'macd': current_macd,
                'macd_signal': current_macd_signal,
                'macd_diff': current_macd - current_macd_signal,
                'sma_20': current_sma_20,
                'sma_50': current_sma_50,
                'stochastic_k': current_stoch_k,
                'bb_position': self._bb_position(current_price, bb_upper.iloc[-1],
                                                 bb_lower.iloc[-1], bb_middle.iloc[-1]),
                'momentum_5d': momentum_5d,
                'momentum_20d': momentum_20d,
                'volatility_pct': volatility_pct,
                'trend_strength': trend_strength,
                'signals': signals,
                'technical_score': self._calculate_technical_score(signals, trend_strength)
            }

        except Exception as e:
            print(f"Error calculating technical indicators: {e}")
            return None

    def _generate_signals(self, price, rsi, macd, macd_signal, sma_20,
                         sma_50, stoch_k) -> Dict:
        """Generate buy/sell signals from indicators"""
        signals = {}

        # RSI signals (oversold < 30, overbought > 70)
        if rsi < 30:
            signals['rsi'] = 'oversold'
        elif rsi > 70:
            signals['rsi'] = 'overbought'
        else:
            signals['rsi'] = 'neutral'

        # MACD signal
        if macd > macd_signal:
            signals['macd'] = 'bullish'
        else:
            signals['macd'] = 'bearish'

        # Moving Average signal (Golden/Death Cross)
        if sma_20 > sma_50:
            signals['ma_cross'] = 'bullish'
        else:
            signals['ma_cross'] = 'bearish'

        # Price vs SMA
        if price > sma_20 and price > sma_50:
            signals['price_position'] = 'strong_bullish'
        elif price > sma_20:
            signals['price_position'] = 'bullish'
        elif price < sma_20 and price < sma_50:
            signals['price_position'] = 'strong_bearish'
        else:
            signals['price_position'] = 'bearish'

        # Stochastic signal
        if stoch_k < 20:
            signals['stochastic'] = 'oversold'
        elif stoch_k > 80:
            signals['stochastic'] = 'overbought'
        else:
            signals['stochastic'] = 'neutral'

        return signals

    def _calculate_trend_strength(self, df, sma_20, sma_50) -> float:
        """Calculate trend strength (0-100)"""
        try:
            # Calculate slope of moving averages
            sma_20_slope = (sma_20.iloc[-1] - sma_20.iloc[-10]) / sma_20.iloc[-10] * 100 if len(sma_20) > 10 else 0
            sma_50_slope = (sma_50.iloc[-1] - sma_50.iloc[-20]) / sma_50.iloc[-20] * 100 if len(sma_50) > 20 else 0

            # Average the slopes
            trend = (abs(sma_20_slope) + abs(sma_50_slope)) / 2

            # Normalize to 0-100 scale
            return min(trend * 10, 100)
        except:
            return 50

    def _bb_position(self, price, bb_upper, bb_lower, bb_middle) -> str:
        """Determine position relative to Bollinger Bands"""
        if price > bb_upper:
            return 'above_upper'
        elif price < bb_lower:
            return 'below_lower'
        elif price > bb_middle:
            return 'above_middle'
        else:
            return 'below_middle'

    def _calculate_technical_score(self, signals: Dict, trend_strength: float) -> float:
        """
        Calculate overall technical score (0-100)

        Args:
            signals: Dictionary of technical signals
            trend_strength: Trend strength value

        Returns:
            Technical score between 0 and 100
        """
        score = 50  # Start neutral

        # RSI scoring
        if signals.get('rsi') == 'oversold':
            score += 10  # Buying opportunity
        elif signals.get('rsi') == 'overbought':
            score -= 10

        # MACD scoring
        if signals.get('macd') == 'bullish':
            score += 15
        else:
            score -= 15

        # Moving Average scoring
        if signals.get('ma_cross') == 'bullish':
            score += 10
        else:
            score -= 10

        # Price position scoring
        price_pos = signals.get('price_position')
        if price_pos == 'strong_bullish':
            score += 15
        elif price_pos == 'bullish':
            score += 8
        elif price_pos == 'bearish':
            score -= 8
        elif price_pos == 'strong_bearish':
            score -= 15

        # Stochastic scoring
        if signals.get('stochastic') == 'oversold':
            score += 5
        elif signals.get('stochastic') == 'overbought':
            score -= 5

        # Trend strength bonus (stronger trends get higher scores)
        score += (trend_strength - 50) / 5

        # Ensure score is between 0 and 100
        return max(0, min(100, score))
