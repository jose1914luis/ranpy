"""
Price target analysis using technical analysis and analyst estimates
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple


class PriceTargetAnalyzer:
    """Analyzes and calculates price targets for stocks"""

    def __init__(self):
        # Fibonacci levels
        self.fib_retracement_levels = [0.236, 0.382, 0.500, 0.618, 0.786]
        self.fib_extension_levels = [1.272, 1.414, 1.618, 2.000, 2.618]

    def analyze_targets(self, df: pd.DataFrame, info: Dict, current_price: float) -> Dict:
        """
        Calculate comprehensive price targets

        Args:
            df: DataFrame with OHLCV data
            info: Stock fundamental information
            current_price: Current stock price

        Returns:
            Dictionary with various price targets and analysis
        """
        if df is None or df.empty or current_price is None:
            return None

        try:
            targets = {}

            # Analyst targets (from fundamental data)
            analyst_targets = self._get_analyst_targets(info, current_price)
            targets['analyst'] = analyst_targets

            # Technical targets
            fibonacci_targets = self._calculate_fibonacci_targets(df, current_price)
            targets['fibonacci'] = fibonacci_targets

            support_resistance = self._calculate_support_resistance(df, current_price)
            targets['support_resistance'] = support_resistance

            moving_average_targets = self._calculate_ma_targets(df, current_price)
            targets['moving_averages'] = moving_average_targets

            bollinger_targets = self._calculate_bollinger_targets(df, current_price)
            targets['bollinger_bands'] = bollinger_targets

            pivot_points = self._calculate_pivot_points(df)
            targets['pivot_points'] = pivot_points

            atr_targets = self._calculate_atr_targets(df, current_price)
            targets['atr_based'] = atr_targets

            # Calculate recommended target and upside potential
            recommended = self._calculate_recommended_target(targets, current_price)
            targets['recommended'] = recommended

            return targets

        except Exception as e:
            print(f"Error calculating price targets: {e}")
            return None

    def _get_analyst_targets(self, info: Dict, current_price: float) -> Dict:
        """Get analyst price targets from fundamental data"""
        target_mean = info.get('targetMeanPrice')
        target_high = info.get('targetHighPrice')
        target_low = info.get('targetLowPrice')
        target_median = info.get('targetMedianPrice')
        num_analysts = info.get('numberOfAnalystOpinions')

        result = {
            'mean': target_mean,
            'high': target_high,
            'low': target_low,
            'median': target_median,
            'num_analysts': num_analysts,
        }

        if target_mean and current_price:
            result['upside'] = ((target_mean - current_price) / current_price) * 100
        else:
            result['upside'] = None

        return result

    def _calculate_fibonacci_targets(self, df: pd.DataFrame, current_price: float) -> Dict:
        """Calculate Fibonacci retracement and extension levels"""
        # Get 52-week high and low
        high_52w = df['High'].tail(252).max() if len(df) >= 252 else df['High'].max()
        low_52w = df['Low'].tail(252).min() if len(df) >= 252 else df['Low'].min()

        price_range = high_52w - low_52w

        # Determine if we're in uptrend or downtrend
        sma_50 = df['Close'].tail(50).mean()
        is_uptrend = current_price > sma_50

        targets = {
            'high_52w': high_52w,
            'low_52w': low_52w,
            'is_uptrend': is_uptrend,
        }

        if is_uptrend:
            # Calculate retracement levels (support) from 52w high
            retracement = {}
            for level in self.fib_retracement_levels:
                price = high_52w - (price_range * level)
                retracement[f'fib_{level:.3f}'] = price
            targets['retracement'] = retracement

            # Calculate extension levels (resistance/targets) from recent low
            recent_low = df['Low'].tail(60).min()
            recent_high = df['High'].tail(60).max()
            recent_range = recent_high - recent_low

            extension = {}
            for level in self.fib_extension_levels:
                price = recent_high + (recent_range * (level - 1))
                extension[f'fib_{level:.3f}'] = price
            targets['extension'] = extension

        else:
            # In downtrend, calculate retracement from low (resistance)
            retracement = {}
            for level in self.fib_retracement_levels:
                price = low_52w + (price_range * level)
                retracement[f'fib_{level:.3f}'] = price
            targets['retracement'] = retracement

            # Extension targets below (downside targets)
            recent_low = df['Low'].tail(60).min()
            recent_high = df['High'].tail(60).max()
            recent_range = recent_high - recent_low

            extension = {}
            for level in self.fib_extension_levels:
                price = recent_low - (recent_range * (level - 1))
                extension[f'fib_{level:.3f}'] = price
            targets['extension'] = extension

        return targets

    def _calculate_support_resistance(self, df: pd.DataFrame, current_price: float) -> Dict:
        """Calculate support and resistance levels based on price history"""
        # Use rolling windows to find local peaks and troughs
        window = 20

        if len(df) < window * 2:
            return {'support': [], 'resistance': []}

        # Find local maxima (resistance)
        local_max = df['High'].rolling(window=window, center=True).max()
        resistance_levels = []

        for i in range(window, len(df) - window):
            if df['High'].iloc[i] == local_max.iloc[i]:
                price = df['High'].iloc[i]
                # Only add if not too close to existing level
                if not any(abs(price - r) / r < 0.02 for r in resistance_levels):
                    resistance_levels.append(price)

        # Find local minima (support)
        local_min = df['Low'].rolling(window=window, center=True).min()
        support_levels = []

        for i in range(window, len(df) - window):
            if df['Low'].iloc[i] == local_min.iloc[i]:
                price = df['Low'].iloc[i]
                # Only add if not too close to existing level
                if not any(abs(price - s) / s < 0.02 for s in support_levels):
                    support_levels.append(price)

        # Sort and filter to get most relevant levels
        resistance_levels = sorted([r for r in resistance_levels if r > current_price])[:3]
        support_levels = sorted([s for s in support_levels if s < current_price], reverse=True)[:3]

        return {
            'resistance': resistance_levels,
            'support': support_levels,
            'nearest_resistance': resistance_levels[0] if resistance_levels else None,
            'nearest_support': support_levels[0] if support_levels else None,
        }

    def _calculate_ma_targets(self, df: pd.DataFrame, current_price: float) -> Dict:
        """Calculate moving average based targets"""
        ma_20 = df['Close'].tail(20).mean()
        ma_50 = df['Close'].tail(50).mean() if len(df) >= 50 else None
        ma_100 = df['Close'].tail(100).mean() if len(df) >= 100 else None
        ma_200 = df['Close'].tail(200).mean() if len(df) >= 200 else None

        targets = {
            'ma_20': ma_20,
            'ma_50': ma_50,
            'ma_100': ma_100,
            'ma_200': ma_200,
        }

        # Calculate which MAs are acting as support/resistance
        targets['ma_20_type'] = 'support' if current_price > ma_20 else 'resistance'
        if ma_50:
            targets['ma_50_type'] = 'support' if current_price > ma_50 else 'resistance'
        if ma_200:
            targets['ma_200_type'] = 'support' if current_price > ma_200 else 'resistance'

        return targets

    def _calculate_bollinger_targets(self, df: pd.DataFrame, current_price: float) -> Dict:
        """Calculate Bollinger Band targets"""
        window = 20
        if len(df) < window:
            return {}

        sma = df['Close'].tail(window).mean()
        std = df['Close'].tail(window).std()

        upper_1 = sma + std
        upper_2 = sma + (2 * std)
        lower_1 = sma - std
        lower_2 = sma - (2 * std)

        # Calculate BB %
        bb_percent = ((current_price - lower_2) / (upper_2 - lower_2)) * 100 if (upper_2 - lower_2) != 0 else 50

        return {
            'upper_band_2std': upper_2,
            'upper_band_1std': upper_1,
            'middle_band': sma,
            'lower_band_1std': lower_1,
            'lower_band_2std': lower_2,
            'bb_percent': bb_percent,
            'position': self._get_bb_position(bb_percent)
        }

    def _get_bb_position(self, bb_percent: float) -> str:
        """Determine position within Bollinger Bands"""
        if bb_percent > 100:
            return 'above_upper'
        elif bb_percent > 80:
            return 'near_upper'
        elif bb_percent > 50:
            return 'above_middle'
        elif bb_percent > 20:
            return 'below_middle'
        elif bb_percent > 0:
            return 'near_lower'
        else:
            return 'below_lower'

    def _calculate_pivot_points(self, df: pd.DataFrame) -> Dict:
        """Calculate pivot points for day trading targets"""
        if df.empty:
            return {}

        # Use last trading day
        last_day = df.iloc[-1]
        high = last_day['High']
        low = last_day['Low']
        close = last_day['Close']

        # Standard pivot points
        pivot = (high + low + close) / 3

        # Resistance levels
        r1 = (2 * pivot) - low
        r2 = pivot + (high - low)
        r3 = high + 2 * (pivot - low)

        # Support levels
        s1 = (2 * pivot) - high
        s2 = pivot - (high - low)
        s3 = low - 2 * (high - pivot)

        return {
            'pivot': pivot,
            'r1': r1,
            'r2': r2,
            'r3': r3,
            's1': s1,
            's2': s2,
            's3': s3,
        }

    def _calculate_atr_targets(self, df: pd.DataFrame, current_price: float) -> Dict:
        """Calculate ATR-based targets"""
        if len(df) < 14:
            return {}

        # Calculate ATR
        high_low = df['High'] - df['Low']
        high_close = abs(df['High'] - df['Close'].shift())
        low_close = abs(df['Low'] - df['Close'].shift())

        true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        atr = true_range.tail(14).mean()

        # Conservative targets (1 ATR)
        target_conservative_up = current_price + atr
        target_conservative_down = current_price - atr

        # Aggressive targets (2 ATR)
        target_aggressive_up = current_price + (2 * atr)
        target_aggressive_down = current_price - (2 * atr)

        # Stop loss (0.5 ATR)
        stop_loss = current_price - (0.5 * atr)

        return {
            'atr': atr,
            'atr_percent': (atr / current_price) * 100,
            'conservative_upside': target_conservative_up,
            'conservative_downside': target_conservative_down,
            'aggressive_upside': target_aggressive_up,
            'aggressive_downside': target_aggressive_down,
            'stop_loss': stop_loss,
        }

    def _calculate_recommended_target(self, targets: Dict, current_price: float) -> Dict:
        """Calculate recommended price target based on all analysis"""
        upside_targets = []
        downside_targets = []

        # Collect analyst target
        if targets['analyst'].get('mean'):
            upside_targets.append(targets['analyst']['mean'])

        # Collect fibonacci extension targets (upside)
        fib = targets.get('fibonacci', {})
        if fib.get('is_uptrend') and fib.get('extension'):
            # Use 1.272 and 1.618 extensions as reasonable targets
            if 'fib_1.272' in fib['extension']:
                upside_targets.append(fib['extension']['fib_1.272'])
            if 'fib_1.618' in fib['extension']:
                upside_targets.append(fib['extension']['fib_1.618'])

        # Collect resistance levels
        sr = targets.get('support_resistance', {})
        if sr.get('nearest_resistance'):
            upside_targets.append(sr['nearest_resistance'])

        # Collect support levels for downside
        if sr.get('nearest_support'):
            downside_targets.append(sr['nearest_support'])

        # ATR targets
        atr = targets.get('atr_based', {})
        if atr.get('conservative_upside'):
            upside_targets.append(atr['conservative_upside'])
        if atr.get('conservative_downside'):
            downside_targets.append(atr['conservative_downside'])

        # Calculate recommended target (weighted average of upside targets)
        if upside_targets:
            # Filter out extreme outliers (more than 50% from current)
            reasonable_targets = [t for t in upside_targets if t < current_price * 1.5]

            if reasonable_targets:
                recommended_target = np.mean(reasonable_targets)
            else:
                recommended_target = np.mean(upside_targets)

            upside_potential = ((recommended_target - current_price) / current_price) * 100
        else:
            recommended_target = None
            upside_potential = None

        # Calculate downside risk
        if downside_targets:
            recommended_support = np.mean(downside_targets)
            downside_risk = ((current_price - recommended_support) / current_price) * 100
        else:
            recommended_support = None
            downside_risk = None

        # Risk/Reward ratio
        if upside_potential and downside_risk and downside_risk > 0:
            risk_reward = upside_potential / downside_risk
        else:
            risk_reward = None

        return {
            'price_target': recommended_target,
            'upside_potential': upside_potential,
            'support_level': recommended_support,
            'downside_risk': downside_risk,
            'risk_reward_ratio': risk_reward,
            'num_targets_analyzed': len(upside_targets),
        }

    def format_targets_summary(self, targets: Dict, current_price: float) -> str:
        """Format price targets as readable summary"""
        if not targets:
            return "No price target data available"

        lines = []

        # Recommended targets
        rec = targets.get('recommended', {})
        if rec.get('price_target'):
            lines.append(f"    Price Target:        ${rec['price_target']:.2f}")
            lines.append(f"    Upside Potential:    {rec['upside_potential']:.2f}%")

        if rec.get('support_level'):
            lines.append(f"    Support Level:       ${rec['support_level']:.2f}")
            lines.append(f"    Downside Risk:       {rec['downside_risk']:.2f}%")

        if rec.get('risk_reward_ratio'):
            lines.append(f"    Risk/Reward Ratio:   {rec['risk_reward_ratio']:.2f}")

        # Analyst targets
        analyst = targets.get('analyst', {})
        if analyst.get('mean'):
            lines.append(f"\n    Analyst Target:      ${analyst['mean']:.2f}")
            if analyst.get('num_analysts'):
                lines.append(f"    Analysts Covering:   {analyst['num_analysts']}")
            if analyst.get('high') and analyst.get('low'):
                lines.append(f"    Analyst Range:       ${analyst['low']:.2f} - ${analyst['high']:.2f}")

        # Key technical levels
        sr = targets.get('support_resistance', {})
        if sr.get('nearest_resistance'):
            lines.append(f"\n    Nearest Resistance:  ${sr['nearest_resistance']:.2f}")
        if sr.get('nearest_support'):
            lines.append(f"    Nearest Support:     ${sr['nearest_support']:.2f}")

        return "\n".join(lines) if lines else "Insufficient data for price targets"
