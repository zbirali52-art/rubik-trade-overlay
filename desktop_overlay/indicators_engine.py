#!/usr/bin/env python3
"""
Precision Indicators Engine for Rubik Trade Overlay
Calculates MA5/10/20, Bollinger Bands, RSI(14), MACD(12, 26, 9), and KDJ
based on real-time price ticks captured directly from the official app.
"""

import math
from collections import deque

class PrecisionIndicators:
    def __init__(self, max_ticks=300):
        self.prices = deque(maxlen=max_ticks)
        self.highs = deque(maxlen=max_ticks)
        self.lows = deque(maxlen=max_ticks)
        self.timestamps = deque(maxlen=max_ticks)
        
    def add_tick(self, price, timestamp=None):
        if price is None or price <= 0:
            return
        self.prices.append(price)
        self.highs.append(price)
        self.lows.append(price)
        if timestamp:
            self.timestamps.append(timestamp)

    def get_ma(self, period):
        if len(self.prices) < period:
            return None
        recent = list(self.prices)[-period:]
        return sum(recent) / period

    def get_bollinger(self, period=20, num_std=2.0):
        if len(self.prices) < period:
            return None, None, None
        recent = list(self.prices)[-period:]
        sma = sum(recent) / period
        variance = sum((p - sma) ** 2 for p in recent) / period
        std = math.sqrt(variance)
        upper = sma + (num_std * std)
        lower = sma - (num_std * std)
        return upper, sma, lower

    def get_ema(self, period):
        prices = list(self.prices)
        if len(prices) < period:
            return None
        k = 2.0 / (period + 1.0)
        ema = prices[0]
        for p in prices[1:]:
            ema = (p * k) + (ema * (1.0 - k))
        return ema

    def get_rsi(self, period=14):
        prices = list(self.prices)
        if len(prices) <= period:
            return 50.0
        gains = 0.0
        losses = 0.0
        for i in range(1, period + 1):
            diff = prices[i] - prices[i - 1]
            if diff >= 0:
                gains += diff
            else:
                losses -= diff
        avg_gain = gains / period
        avg_loss = losses / period

        for i in range(period + 1, len(prices)):
            diff = prices[i] - prices[i - 1]
            gain = diff if diff > 0 else 0.0
            loss = -diff if diff < 0 else 0.0
            avg_gain = (avg_gain * (period - 1) + gain) / period
            avg_loss = (avg_loss * (period - 1) + loss) / period

        if avg_loss == 0:
            return 100.0
        rs = avg_gain / avg_loss
        return 100.0 - (100.0 / (1.0 + rs))

    def get_macd(self, fast=12, slow=26, signal=9):
        prices = list(self.prices)
        if len(prices) < slow:
            return 0.0, 0.0, 0.0
        
        # Fast & Slow EMAs
        k_fast = 2.0 / (fast + 1)
        k_slow = 2.0 / (slow + 1)
        ema_f = prices[0]
        ema_s = prices[0]
        dif_history = []
        for p in prices:
            ema_f = p * k_fast + ema_f * (1 - k_fast)
            ema_s = p * k_slow + ema_s * (1 - k_slow)
            dif_history.append(ema_f - ema_s)
        
        dif = dif_history[-1]
        
        # Signal EMA of DIF
        k_sig = 2.0 / (signal + 1)
        dea = dif_history[0]
        for d in dif_history[1:]:
            dea = d * k_sig + dea * (1 - k_sig)
            
        hist = (dif - dea) * 2.0
        return dif, dea, hist

    def get_kdj(self, n=9):
        prices = list(self.prices)
        if len(prices) < n:
            return 50.0, 50.0, 50.0
        
        k = 50.0
        d = 50.0
        for i in range(n - 1, len(prices)):
            window = prices[i - n + 1: i + 1]
            hn = max(window)
            ln = min(window)
            c = prices[i]
            rsv = 50.0 if hn == ln else ((c - ln) / (hn - ln)) * 100.0
            k = (2.0 / 3.0) * k + (1.0 / 3.0) * rsv
            d = (2.0 / 3.0) * d + (1.0 / 3.0) * k
        j = 3.0 * k - 2.0 * d
        return k, d, j

    def get_comprehensive_signal(self):
        """
        Analyzes all active indicators and returns:
        - Signal: 'STRONG_CALL', 'CALL', 'NEUTRAL', 'PUT', 'STRONG_PUT'
        - Score: -100 to +100
        - Summary reasons
        """
        if len(self.prices) < 20:
            return 'COLLECTING_DATA', 0, ['Collecting real-time price ticks...']

        score = 0
        reasons = []
        cur_p = self.prices[-1]

        # 1. RSI Check
        rsi = self.get_rsi(14)
        if rsi <= 25:
            score += 35
            reasons.append(f"RSI extreme oversold ({rsi:.1f})")
        elif rsi <= 35:
            score += 20
            reasons.append(f"RSI oversold zone ({rsi:.1f})")
        elif rsi >= 75:
            score -= 35
            reasons.append(f"RSI extreme overbought ({rsi:.1f})")
        elif rsi >= 65:
            score -= 20
            reasons.append(f"RSI overbought zone ({rsi:.1f})")

        # 2. Bollinger Bands Check
        upper, mid, lower = self.get_bollinger(20, 2.0)
        if lower and cur_p <= lower:
            score += 30
            reasons.append("Price pierced Bollinger Lower Band (reversal expected)")
        elif upper and cur_p >= upper:
            score -= 30
            reasons.append("Price pierced Bollinger Upper Band (reversal expected)")

        # 3. MA Crossover Check
        ma5 = self.get_ma(5)
        ma10 = self.get_ma(10)
        ma20 = self.get_ma(20)
        if ma5 and ma10:
            if ma5 > ma10:
                score += 15
                reasons.append("MA5 crossed above MA10")
            else:
                score -= 15
                reasons.append("MA5 crossed below MA10")

        # 4. MACD Check
        dif, dea, hist = self.get_macd(12, 26, 9)
        if hist > 0:
            score += 15
        elif hist < 0:
            score -= 15

        # Decision
        if score >= 50:
            signal = 'STRONG_CALL'
        elif score >= 20:
            signal = 'CALL'
        elif score <= -50:
            signal = 'STRONG_PUT'
        elif score <= -20:
            signal = 'PUT'
        else:
            signal = 'NEUTRAL'

        return signal, score, reasons
