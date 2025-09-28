import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import streamlit as st
import threading
import time
from typing import Dict, List, Optional, Callable

class RealTimeDataManager:
    """Manages real-time stock data updates and caching"""
    
    def __init__(self):
        self.data_cache = {}
        self.last_update = {}
        self.update_interval = 60  # seconds
        self.subscribers = {}  # symbol -> list of callbacks
    
    def get_real_time_price(self, symbol: str) -> Optional[float]:
        """Get current real-time price for a symbol"""
        try:
            ticker = yf.Ticker(symbol)
            
            # Try to get most recent price from 1-minute data
            data = ticker.history(period="1d", interval="1m")
            
            if not data.empty:
                current_price = data['Close'].iloc[-1]
                
                # Update cache
                self.data_cache[symbol] = {
                    'price': current_price,
                    'timestamp': datetime.now(),
                    'change': self._calculate_change(symbol, current_price),
                    'volume': data['Volume'].iloc[-1] if 'Volume' in data else 0
                }
                
                return current_price
            else:
                # Fallback to daily data
                daily_data = ticker.history(period="1d")
                if not daily_data.empty:
                    return daily_data['Close'].iloc[-1]
                    
        except Exception as e:
            st.warning(f"Error fetching real-time data for {symbol}: {str(e)}")
            
        return None
    
    def _calculate_change(self, symbol: str, current_price: float) -> Dict:
        """Calculate price change from previous day"""
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period="2d")
            
            if len(data) >= 2:
                prev_close = data['Close'].iloc[-2]
                change = current_price - prev_close
                change_pct = (change / prev_close) * 100
                
                return {
                    'absolute': change,
                    'percentage': change_pct
                }
        except:
            pass
            
        return {'absolute': 0, 'percentage': 0}
    
    def get_market_overview(self) -> Dict:
        """Get overview of major Indian market indices"""
        indices = {
            'NIFTY 50': '^NSEI',
            'SENSEX': '^BSESN',
            'NIFTY BANK': '^NSEBANK',
            'NIFTY IT': '^CNXIT'
        }
        
        overview = {}
        
        for name, symbol in indices.items():
            price = self.get_real_time_price(symbol)
            if price:
                cached_data = self.data_cache.get(symbol, {})
                overview[name] = {
                    'price': price,
                    'change': cached_data.get('change', {'absolute': 0, 'percentage': 0}),
                    'timestamp': cached_data.get('timestamp', datetime.now())
                }
        
        return overview
    
    def get_top_movers(self, limit: int = 10) -> List[Dict]:
        """Get top moving stocks from popular Indian stocks"""
        from utils.stock_data import get_indian_stock_list
        
        stocks = get_indian_stock_list()[:20]  # Limit to avoid API rate limits
        movers = []
        
        for symbol in stocks:
            price = self.get_real_time_price(symbol)
            if price:
                cached_data = self.data_cache.get(symbol, {})
                change_pct = cached_data.get('change', {}).get('percentage', 0)
                
                if abs(change_pct) > 0.5:  # Only significant moves
                    movers.append({
                        'symbol': symbol.replace('.NS', ''),
                        'price': price,
                        'change_pct': change_pct,
                        'volume': cached_data.get('volume', 0)
                    })
        
        # Sort by absolute percentage change
        movers.sort(key=lambda x: abs(x['change_pct']), reverse=True)
        return movers[:limit]
    
    def get_sector_performance(self) -> Dict:
        """Get sector-wise performance"""
        sector_indices = {
            'Banking': '^NSEBANK',
            'IT': '^CNXIT',
            'Auto': '^CNXAUTO',
            'Pharma': '^CNXPHARMA',
            'FMCG': '^CNXFMCG',
            'Metal': '^CNXMETAL',
            'Energy': '^CNXENERGY'
        }
        
        sector_data = {}
        
        for sector, symbol in sector_indices.items():
            try:
                ticker = yf.Ticker(symbol)
                data = ticker.history(period="2d")
                
                if len(data) >= 2:
                    current = data['Close'].iloc[-1]
                    previous = data['Close'].iloc[-2]
                    change_pct = ((current - previous) / previous) * 100
                    
                    sector_data[sector] = {
                        'price': current,
                        'change_pct': change_pct
                    }
            except:
                continue
                
        return sector_data
    
    def is_market_open(self) -> bool:
        """Check if Indian stock market is currently open"""
        now = datetime.now()
        
        # Market hours: 9:15 AM to 3:30 PM IST, Monday to Friday
        if now.weekday() >= 5:  # Weekend
            return False
            
        market_open = now.replace(hour=9, minute=15, second=0, microsecond=0)
        market_close = now.replace(hour=15, minute=30, second=0, microsecond=0)
        
        return market_open <= now <= market_close
    
    def get_market_status(self) -> Dict:
        """Get detailed market status"""
        now = datetime.now()
        is_open = self.is_market_open()
        
        if is_open:
            market_close = now.replace(hour=15, minute=30, second=0, microsecond=0)
            time_to_close = market_close - now
            status_msg = f"Market Open - Closes in {str(time_to_close).split('.')[0]}"
        else:
            if now.weekday() >= 5:
                status_msg = "Market Closed - Weekend"
            elif now.hour < 9 or (now.hour == 9 and now.minute < 15):
                market_open = now.replace(hour=9, minute=15, second=0, microsecond=0)
                time_to_open = market_open - now
                status_msg = f"Market Closed - Opens in {str(time_to_open).split('.')[0]}"
            else:
                status_msg = "Market Closed - After Hours"
        
        return {
            'is_open': is_open,
            'status': status_msg,
            'timestamp': now
        }

# Global instance
realtime_manager = RealTimeDataManager()

def get_live_price(symbol: str) -> Optional[float]:
    """Convenience function to get live price"""
    return realtime_manager.get_real_time_price(symbol)

def get_market_dashboard_data() -> Dict:
    """Get all data needed for market dashboard"""
    return {
        'market_status': realtime_manager.get_market_status(),
        'indices': realtime_manager.get_market_overview(),
        'top_movers': realtime_manager.get_top_movers(),
        'sector_performance': realtime_manager.get_sector_performance()
    }