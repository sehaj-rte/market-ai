import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import streamlit as st

def get_indian_stock_list():
    """Get list of popular Indian stocks for selection"""
    return [
        "RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS",
        "SBIN.NS", "ITC.NS", "HINDUNILVR.NS", "BHARTIARTL.NS", "KOTAKBANK.NS",
        "LT.NS", "ASIANPAINT.NS", "MARUTI.NS", "TITAN.NS", "NESTLEIND.NS",
        "WIPRO.NS", "ULTRACEMCO.NS", "BAJFINANCE.NS", "HCLTECH.NS", "POWERGRID.NS",
        "NTPC.NS", "COALINDIA.NS", "DRREDDY.NS", "SUNPHARMA.NS", "BAJAJFINSV.NS",
        "TECHM.NS", "TATAMOTORS.NS", "GRASIM.NS", "ADANIPORTS.NS", "JSWSTEEL.NS",
        "TATASTEEL.NS", "HINDALCO.NS", "CIPLA.NS", "DIVISLAB.NS", "BRITANNIA.NS",
        "HEROMOTOCO.NS", "EICHERMOT.NS", "BAJAJ-AUTO.NS", "SHREECEM.NS", "BPCL.NS",
        "IOC.NS", "ONGC.NS", "VEDL.NS", "HINDZINC.NS", "APOLLOHOSP.NS",
        "AXISBANK.NS", "INDUSINDBK.NS", "BANKBARODA.NS", "PNB.NS", "CANBK.NS"
    ]

@st.cache_data(ttl=60)  # Cache for 1 minute for real-time data
def get_stock_data(symbol, start_date=None, end_date=None, period="1y", interval="1d"):
    """
    Fetch stock data from Yahoo Finance
    
    Parameters:
    - symbol: Stock symbol (e.g., 'RELIANCE.NS')
    - start_date: Start date for data fetch
    - end_date: End date for data fetch  
    - period: Period for data (1d,5d,1mo,3mo,6mo,1y,2y,5y,10y,ytd,max)
    - interval: Data interval (1m,2m,5m,15m,30m,60m,90m,1h,1d,5d,1wk,1mo,3mo)
    
    Returns:
    - DataFrame with OHLCV data
    """
    try:
        ticker = yf.Ticker(symbol)
        
        if start_date and end_date:
            data = ticker.history(start=start_date, end=end_date, interval=interval)
        else:
            data = ticker.history(period=period, interval=interval)
        
        if data.empty:
            st.warning(f"No data available for {symbol}")
            return pd.DataFrame()
        
        # Clean the data
        data = data.dropna()
        
        # Ensure column names are consistent
        data.columns = ['Open', 'High', 'Low', 'Close', 'Volume', 'Dividends', 'Stock Splits']
        data = data[['Open', 'High', 'Low', 'Close', 'Volume']]  # Keep only OHLCV
        
        return data
        
    except Exception as e:
        st.error(f"Error fetching data for {symbol}: {str(e)}")
        return pd.DataFrame()

def get_current_price(symbol):
    """Get current/latest price for a stock symbol"""
    try:
        ticker = yf.Ticker(symbol)
        data = ticker.history(period="1d", interval="1m")
        
        if not data.empty:
            return data['Close'].iloc[-1]
        else:
            # Fallback to daily data
            data = ticker.history(period="1d")
            if not data.empty:
                return data['Close'].iloc[-1]
            else:
                return None
                
    except Exception as e:
        st.error(f"Error getting current price for {symbol}: {str(e)}")
        return None

def get_stock_info(symbol):
    """Get basic information about a stock"""
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        
        return {
            'name': info.get('longName', symbol),
            'sector': info.get('sector', 'N/A'),
            'industry': info.get('industry', 'N/A'),
            'market_cap': info.get('marketCap', 0),
            'pe_ratio': info.get('forwardPE', 0),
            'dividend_yield': info.get('dividendYield', 0),
            'beta': info.get('beta', 0),
            '52_week_high': info.get('fiftyTwoWeekHigh', 0),
            '52_week_low': info.get('fiftyTwoWeekLow', 0)
        }
        
    except Exception as e:
        st.error(f"Error getting stock info for {symbol}: {str(e)}")
        return {}

def calculate_returns(data, period='daily'):
    """Calculate returns for given data"""
    if data.empty:
        return pd.Series()
    
    if period == 'daily':
        returns = data['Close'].pct_change()
    elif period == 'weekly':
        weekly_data = data['Close'].resample('W').last()
        returns = weekly_data.pct_change()
    elif period == 'monthly':
        monthly_data = data['Close'].resample('M').last()
        returns = monthly_data.pct_change()
    else:
        returns = data['Close'].pct_change()
    
    return returns.dropna()

def calculate_volatility(data, window=20):
    """Calculate rolling volatility"""
    if data.empty:
        return pd.Series()
    
    returns = calculate_returns(data)
    volatility = returns.rolling(window=window).std() * np.sqrt(252)  # Annualized
    
    return volatility

def get_market_indices():
    """Get major Indian market indices data"""
    indices = {
        'NIFTY 50': '^NSEI',
        'SENSEX': '^BSESN',
        'NIFTY BANK': '^NSEBANK',
        'NIFTY IT': '^CNXIT',
        'NIFTY AUTO': '^CNXAUTO'
    }
    
    index_data = {}
    
    for name, symbol in indices.items():
        try:
            data = get_stock_data(symbol, period="1d")
            if not data.empty:
                current_price = data['Close'].iloc[-1]
                prev_price = data['Close'].iloc[-2] if len(data) > 1 else current_price
                change = current_price - prev_price
                change_pct = (change / prev_price) * 100
                
                index_data[name] = {
                    'price': current_price,
                    'change': change,
                    'change_pct': change_pct
                }
        except:
            continue
    
    return index_data

def validate_symbol(symbol):
    """Validate if a stock symbol is valid and has data"""
    try:
        ticker = yf.Ticker(symbol)
        data = ticker.history(period="1d")
        return not data.empty
    except:
        return False

def get_sector_stocks(sector_stocks=None):
    """Get stocks by sector"""
    if sector_stocks is None:
        sector_stocks = {
            'Banking': ['HDFCBANK.NS', 'ICICIBANK.NS', 'SBIN.NS', 'AXISBANK.NS', 'KOTAKBANK.NS'],
            'IT': ['TCS.NS', 'INFY.NS', 'WIPRO.NS', 'HCLTECH.NS', 'TECHM.NS'],
            'Oil & Gas': ['RELIANCE.NS', 'ONGC.NS', 'IOC.NS', 'BPCL.NS'],
            'Auto': ['MARUTI.NS', 'TATAMOTORS.NS', 'BAJAJ-AUTO.NS', 'HEROMOTOCO.NS', 'EICHERMOT.NS'],
            'Pharma': ['SUNPHARMA.NS', 'DRREDDY.NS', 'CIPLA.NS', 'DIVISLAB.NS'],
            'FMCG': ['HINDUNILVR.NS', 'ITC.NS', 'NESTLEIND.NS', 'BRITANNIA.NS'],
            'Metals': ['TATASTEEL.NS', 'JSWSTEEL.NS', 'HINDALCO.NS', 'VEDL.NS', 'HINDZINC.NS']
        }
    
    return sector_stocks

def get_market_status():
    """Check if Indian markets are open"""
    now = datetime.now()
    
    # Indian market hours: 9:15 AM to 3:30 PM IST, Monday to Friday
    market_open_time = now.replace(hour=9, minute=15, second=0, microsecond=0)
    market_close_time = now.replace(hour=15, minute=30, second=0, microsecond=0)
    
    # Check if it's a weekend
    if now.weekday() >= 5:  # Saturday = 5, Sunday = 6
        return {'status': 'closed', 'reason': 'Weekend'}
    
    # Check if market is open
    if market_open_time <= now <= market_close_time:
        return {'status': 'open', 'reason': 'Market hours'}
    elif now < market_open_time:
        return {'status': 'closed', 'reason': 'Pre-market'}
    else:
        return {'status': 'closed', 'reason': 'After-market'}

def format_indian_currency(amount):
    """Format amount in Indian currency style"""
    if amount >= 10000000:  # 1 crore
        return f"₹{amount/10000000:.2f} Cr"
    elif amount >= 100000:  # 1 lakh
        return f"₹{amount/100000:.2f} L"
    elif amount >= 1000:  # 1 thousand
        return f"₹{amount/1000:.2f} K"
    else:
        return f"₹{amount:.2f}"

def get_stock_news(symbol, max_items=5):
    """Get latest news for a stock (simplified implementation)"""
    try:
        ticker = yf.Ticker(symbol)
        news = ticker.news
        
        if news and len(news) > 0:
            formatted_news = []
            for item in news[:max_items]:
                formatted_news.append({
                    'title': item.get('title', 'No title'),
                    'link': item.get('link', ''),
                    'publisher': item.get('publisher', 'Unknown'),
                    'publish_time': item.get('providerPublishTime', 0)
                })
            return formatted_news
        else:
            return []
            
    except Exception as e:
        st.error(f"Error fetching news for {symbol}: {str(e)}")
        return []

def calculate_technical_levels(data, method='pivot'):
    """Calculate key technical levels like pivot points"""
    if data.empty or len(data) < 1:
        return {}
    
    latest = data.iloc[-1]
    high = latest['High']
    low = latest['Low'] 
    close = latest['Close']
    
    if method == 'pivot':
        # Standard pivot points
        pivot = (high + low + close) / 3
        
        levels = {
            'pivot': pivot,
            'r1': 2 * pivot - low,
            'r2': pivot + (high - low),
            'r3': high + 2 * (pivot - low),
            's1': 2 * pivot - high,
            's2': pivot - (high - low),
            's3': low - 2 * (high - pivot)
        }
        
        return levels
    
    return {}

def get_correlation_matrix(symbols, period="6mo"):
    """Calculate correlation matrix for given symbols"""
    try:
        price_data = pd.DataFrame()
        
        for symbol in symbols:
            data = get_stock_data(symbol, period=period)
            if not data.empty:
                price_data[symbol] = data['Close']
        
        if not price_data.empty:
            returns = price_data.pct_change().dropna()
            correlation_matrix = returns.corr()
            return correlation_matrix
        else:
            return pd.DataFrame()
            
    except Exception as e:
        st.error(f"Error calculating correlation matrix: {str(e)}")
        return pd.DataFrame()

def detect_market_regime(data, lookback=50):
    """Detect current market regime (trending vs ranging)"""
    if data.empty or len(data) < lookback:
        return "Unknown"
    
    recent_data = data.tail(lookback)
    
    # Calculate ADX-like measure for trend strength
    high_low = recent_data['High'] - recent_data['Low']
    high_close = np.abs(recent_data['High'] - recent_data['Close'].shift())
    low_close = np.abs(recent_data['Low'] - recent_data['Close'].shift())
    
    true_range = np.maximum(high_low, np.maximum(high_close, low_close))
    atr = true_range.rolling(14).mean().iloc[-1]
    
    # Calculate price range
    price_range = recent_data['High'].max() - recent_data['Low'].min()
    avg_price = recent_data['Close'].mean()
    
    # Normalize range by average price
    normalized_range = price_range / avg_price
    
    # Simple regime detection
    if normalized_range > 0.15 and atr > avg_price * 0.02:
        return "Trending"
    elif normalized_range < 0.08:
        return "Ranging"
    else:
        return "Transitional"
