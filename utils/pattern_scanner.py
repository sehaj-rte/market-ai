import yfinance as yf
import pandas as pd
import numpy as np
import streamlit as st
from datetime import datetime, timedelta
import talib
from typing import List, Dict, Optional
from utils.stock_data import get_indian_stock_list

class PatternScanner:
    """Real-time pattern scanner for Indian stocks"""
    
    def __init__(self):
        self.stock_list = get_indian_stock_list()
        self.cache = {}
        self.cache_duration = 300  # 5 minutes
    
    def scan_for_patterns(self, scan_criteria: Dict) -> List[Dict]:
        """
        Scan stocks for specific patterns based on criteria
        
        Parameters:
        scan_criteria: Dict containing scan parameters
        """
        results = []
        scan_type = scan_criteria.get('scan_type', 'Breakout Setups')
        max_stocks = min(50, len(self.stock_list))  # Limit to avoid API rate limits
        
        progress_bar = st.progress(0)
        for i, symbol in enumerate(self.stock_list[:max_stocks]):
            try:
                # Update progress
                progress_bar.progress((i + 1) / max_stocks, f"Scanning {symbol}")
                    
                    # Get stock data
                    stock_data = self._get_stock_data(symbol)
                    if stock_data is None or len(stock_data) < 50:
                        continue
                    
                    # Apply basic filters
                    if not self._passes_basic_filters(stock_data, scan_criteria):
                        continue
                    
                    # Detect patterns based on scan type
                    pattern_result = None
                    if scan_type == "Breakout Setups":
                        pattern_result = self._detect_breakout_setup(symbol, stock_data)
                    elif scan_type == "Mean Reversion Setups":
                        pattern_result = self._detect_mean_reversion_setup(symbol, stock_data)
                    elif scan_type == "Trend Following Setups":
                        pattern_result = self._detect_trend_following_setup(symbol, stock_data)
                    elif scan_type == "Momentum Setups":
                        pattern_result = self._detect_momentum_setup(symbol, stock_data)
                    
                    if pattern_result:
                        # Apply additional filters
                        if self._passes_additional_filters(pattern_result, scan_criteria):
                            results.append(pattern_result)
                
                except Exception as e:
                    continue  # Skip stocks with errors
        
        # Sort by signal strength/quality
        results.sort(key=lambda x: x.get('signal_strength', 0), reverse=True)
        return results[:20]  # Return top 20 results
    
    def _get_stock_data(self, symbol: str) -> Optional[pd.DataFrame]:
        """Get cached or fresh stock data"""
        cache_key = f"{symbol}_data"
        now = datetime.now()
        
        # Check cache
        if cache_key in self.cache:
            cached_data, timestamp = self.cache[cache_key]
            if (now - timestamp).seconds < self.cache_duration:
                return cached_data
        
        try:
            # Fetch fresh data
            ticker = yf.Ticker(symbol)
            data = ticker.history(period="3mo", interval="1d")
            
            if not data.empty:
                # Cache the data
                self.cache[cache_key] = (data, now)
                return data
        except:
            pass
        
        return None
    
    def _passes_basic_filters(self, data: pd.DataFrame, criteria: Dict) -> bool:
        """Apply basic price and volume filters"""
        current_price = data['Close'].iloc[-1]
        current_volume = data['Volume'].iloc[-1]
        
        # Price filters
        min_price = criteria.get('min_price', 0)
        max_price = criteria.get('max_price', float('inf'))
        
        if not (min_price <= current_price <= max_price):
            return False
        
        # Volume filter (convert to lakhs)
        min_volume_lakhs = criteria.get('min_volume', 0) * 100000
        if current_volume < min_volume_lakhs:
            return False
        
        return True
    
    def _detect_breakout_setup(self, symbol: str, data: pd.DataFrame) -> Optional[Dict]:
        """Detect breakout patterns"""
        try:
            closes = data['Close'].values
            highs = data['High'].values
            lows = data['Low'].values
            volumes = data['Volume'].values
            
            current_price = closes[-1]
            current_volume = volumes[-1]
            avg_volume = np.mean(volumes[-20:])
            
            # Calculate resistance levels (highest highs in last 20 days)
            resistance_period = 20
            resistance_high = np.max(highs[-resistance_period:])
            
            # Check for breakout conditions
            volume_surge = current_volume > avg_volume * 1.5
            price_breakout = current_price > resistance_high * 0.998  # Within 0.2% of resistance
            
            if volume_surge and price_breakout:
                # Calculate RSI for signal strength
                rsi = talib.RSI(closes, timeperiod=14)[-1]
                
                # Calculate signal strength
                volume_factor = min(current_volume / avg_volume, 5)  # Cap at 5x
                price_factor = (current_price / resistance_high - 1) * 100 + 1
                signal_strength = (volume_factor + price_factor) / 2
                
                return {
                    'symbol': symbol.replace('.NS', ''),
                    'price': f"₹{current_price:,.2f}",
                    'change': self._calculate_change_percent(data),
                    'volume': f"{current_volume / avg_volume:.1f}x avg",
                    'rsi': f"{rsi:.0f}",
                    'setup': 'Resistance Breakout',
                    'signal': 'Bullish' if rsi < 80 else 'Overbought',
                    'signal_strength': signal_strength,
                    'resistance_level': resistance_high,
                    'volume_surge': volume_surge
                }
        except:
            pass
        
        return None
    
    def _detect_mean_reversion_setup(self, symbol: str, data: pd.DataFrame) -> Optional[Dict]:
        """Detect mean reversion patterns"""
        try:
            closes = data['Close'].values
            highs = data['High'].values
            lows = data['Low'].values
            volumes = data['Volume'].values
            
            current_price = closes[-1]
            current_volume = volumes[-1]
            avg_volume = np.mean(volumes[-20:])
            
            # Calculate moving averages
            sma_20 = talib.SMA(closes, timeperiod=20)[-1]
            sma_50 = talib.SMA(closes, timeperiod=50)[-1]
            
            # Calculate Bollinger Bands
            bb_upper, bb_middle, bb_lower = talib.BBANDS(closes, timeperiod=20)
            
            # Calculate RSI
            rsi = talib.RSI(closes, timeperiod=14)[-1]
            
            # Mean reversion conditions
            oversold_rsi = rsi < 30
            near_support = current_price <= bb_lower[-1] * 1.02  # Within 2% of lower band
            above_long_ma = sma_50 > sma_20 * 0.95  # General uptrend
            
            if oversold_rsi and near_support and above_long_ma:
                signal_strength = (30 - rsi) / 10 + (bb_lower[-1] / current_price - 1) * 100
                
                return {
                    'symbol': symbol.replace('.NS', ''),
                    'price': f"₹{current_price:,.2f}",
                    'change': self._calculate_change_percent(data),
                    'volume': f"{current_volume / avg_volume:.1f}x avg",
                    'rsi': f"{rsi:.0f}",
                    'setup': 'Mean Reversion',
                    'signal': 'Bullish',
                    'signal_strength': signal_strength,
                    'support_level': bb_lower[-1],
                    'ma_trend': 'Bullish' if sma_20 > sma_50 else 'Bearish'
                }
        except:
            pass
        
        return None
    
    def _detect_trend_following_setup(self, symbol: str, data: pd.DataFrame) -> Optional[Dict]:
        """Detect trend following patterns"""
        try:
            closes = data['Close'].values
            volumes = data['Volume'].values
            
            current_price = closes[-1]
            current_volume = volumes[-1]
            avg_volume = np.mean(volumes[-20:])
            
            # Calculate moving averages
            sma_20 = talib.SMA(closes, timeperiod=20)
            sma_50 = talib.SMA(closes, timeperiod=50)
            
            # Calculate MACD
            macd, macd_signal, macd_hist = talib.MACD(closes)
            
            # Trend following conditions
            strong_uptrend = (sma_20[-1] > sma_50[-1] and 
                            sma_20[-1] > sma_20[-5] and
                            current_price > sma_20[-1])
            
            macd_bullish = macd[-1] > macd_signal[-1] and macd_hist[-1] > 0
            
            if strong_uptrend and macd_bullish:
                # Calculate trend strength
                price_above_ma = (current_price / sma_20[-1] - 1) * 100
                ma_slope = (sma_20[-1] / sma_20[-10] - 1) * 100
                signal_strength = (price_above_ma + ma_slope) / 2
                
                return {
                    'symbol': symbol.replace('.NS', ''),
                    'price': f"₹{current_price:,.2f}",
                    'change': self._calculate_change_percent(data),
                    'volume': f"{current_volume / avg_volume:.1f}x avg",
                    'rsi': f"{talib.RSI(closes, timeperiod=14)[-1]:.0f}",
                    'setup': 'Trend Following',
                    'signal': 'Bullish',
                    'signal_strength': signal_strength,
                    'trend_strength': 'Strong' if signal_strength > 2 else 'Moderate'
                }
        except:
            pass
        
        return None
    
    def _detect_momentum_setup(self, symbol: str, data: pd.DataFrame) -> Optional[Dict]:
        """Detect momentum patterns"""
        try:
            closes = data['Close'].values
            volumes = data['Volume'].values
            
            current_price = closes[-1]
            current_volume = volumes[-1]
            avg_volume = np.mean(volumes[-20:])
            
            # Calculate momentum indicators
            rsi = talib.RSI(closes, timeperiod=14)[-1]
            roc = talib.ROC(closes, timeperiod=10)[-1]  # Rate of change
            
            # Price momentum (last 5 days)
            price_momentum = (current_price / closes[-5] - 1) * 100
            
            # Volume momentum
            volume_momentum = current_volume / avg_volume
            
            # Momentum conditions
            strong_momentum = (abs(roc) > 5 and 
                             abs(price_momentum) > 3 and
                             volume_momentum > 1.5)
            
            if strong_momentum:
                signal_strength = (abs(roc) + abs(price_momentum) + volume_momentum) / 3
                signal_direction = 'Bullish' if roc > 0 else 'Bearish'
                
                return {
                    'symbol': symbol.replace('.NS', ''),
                    'price': f"₹{current_price:,.2f}",
                    'change': self._calculate_change_percent(data),
                    'volume': f"{current_volume / avg_volume:.1f}x avg",
                    'rsi': f"{rsi:.0f}",
                    'setup': 'Momentum Breakout',
                    'signal': signal_direction,
                    'signal_strength': signal_strength,
                    'momentum': f"{price_momentum:+.1f}%"
                }
        except:
            pass
        
        return None
    
    def _calculate_change_percent(self, data: pd.DataFrame) -> str:
        """Calculate daily price change percentage"""
        if len(data) >= 2:
            current = data['Close'].iloc[-1]
            previous = data['Close'].iloc[-2]
            change_pct = (current - previous) / previous * 100
            return f"{change_pct:+.1f}%"
        return "0.0%"
    
    def _passes_additional_filters(self, result: Dict, criteria: Dict) -> bool:
        """Apply additional RSI, volume, and other filters"""
        # RSI filter
        if criteria.get('rsi_filter', False):
            rsi_value = float(result['rsi'])
            rsi_min = criteria.get('rsi_min', 0)
            rsi_max = criteria.get('rsi_max', 100)
            
            if not (rsi_min <= rsi_value <= rsi_max):
                return False
        
        # Volume surge filter
        if criteria.get('volume_filter', False):
            volume_str = result['volume']
            if 'x avg' in volume_str:
                volume_multiplier = float(volume_str.split('x')[0])
                if volume_multiplier < 1.5:  # Less than 50% surge
                    return False
        
        return True

# Global scanner instance
pattern_scanner = PatternScanner()

def run_pattern_scan(criteria: Dict) -> List[Dict]:
    """Convenience function to run pattern scan"""
    return pattern_scanner.scan_for_patterns(criteria)