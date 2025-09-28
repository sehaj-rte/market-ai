import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta

def show_indicators_dashboard():
    """Main technical indicators dashboard"""
    st.header("📈 Technical Indicators Dashboard")
    
    # Stock selection
    col1, col2, col3 = st.columns(3)
    
    with col1:
        symbol = st.selectbox(
            "Select Stock",
            ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS", 
             "SBIN.NS", "ITC.NS", "HINDUNILVR.NS", "BHARTIARTL.NS", "KOTAKBANK.NS"],
            index=0
        )
    
    with col2:
        period = st.selectbox(
            "Time Period",
            ["1mo", "3mo", "6mo", "1y", "2y", "5y"],
            index=3
        )
    
    with col3:
        interval = st.selectbox(
            "Interval",
            ["1d", "1wk", "1mo"],
            index=0
        )
    
    # Fetch data
    try:
        with st.spinner("📊 Fetching market data..."):
            stock_data = yf.download(symbol, period=period, interval=interval)
            
        if stock_data.empty:
            st.error("❌ No data available for the selected stock and period.")
            return
            
        # Calculate technical indicators
        df = calculate_all_indicators(stock_data)
        
        # Display charts
        show_price_chart_with_indicators(df, symbol)
        
        # Indicator selection
        st.subheader("📊 Select Indicators to Display")
        
        indicator_cols = st.columns(4)
        
        with indicator_cols[0]:
            show_sma = st.checkbox("Simple Moving Average", value=True)
            show_ema = st.checkbox("Exponential Moving Average", value=True)
        
        with indicator_cols[1]:
            show_rsi = st.checkbox("RSI", value=True)
            show_macd = st.checkbox("MACD", value=True)
        
        with indicator_cols[2]:
            show_bb = st.checkbox("Bollinger Bands", value=True)
            show_stoch = st.checkbox("Stochastic", value=False)
        
        with indicator_cols[3]:
            show_volume = st.checkbox("Volume", value=True)
            show_atr = st.checkbox("ATR", value=False)
        
        # Show individual indicator charts
        if show_rsi:
            show_rsi_chart(df, symbol)
        
        if show_macd:
            show_macd_chart(df, symbol)
        
        if show_stoch:
            show_stochastic_chart(df, symbol)
        
        if show_atr:
            show_atr_chart(df, symbol)
        
        # Current values table
        show_current_indicator_values(df)
        
    except Exception as e:
        st.error(f"❌ Error fetching data: {str(e)}")

def calculate_all_indicators(df):
    """Calculate all technical indicators"""
    data = df.copy()
    
    # Simple Moving Averages
    data['SMA_20'] = data['Close'].rolling(window=20).mean()
    data['SMA_50'] = data['Close'].rolling(window=50).mean()
    data['SMA_200'] = data['Close'].rolling(window=200).mean()
    
    # Exponential Moving Averages
    data['EMA_12'] = data['Close'].ewm(span=12).mean()
    data['EMA_26'] = data['Close'].ewm(span=26).mean()
    
    # RSI
    data['RSI'] = calculate_rsi(data['Close'])
    
    # MACD
    data['MACD'] = data['EMA_12'] - data['EMA_26']
    data['MACD_Signal'] = data['MACD'].ewm(span=9).mean()
    data['MACD_Histogram'] = data['MACD'] - data['MACD_Signal']
    
    # Bollinger Bands
    data['BB_Middle'] = data['Close'].rolling(window=20).mean()
    bb_std = data['Close'].rolling(window=20).std()
    data['BB_Upper'] = data['BB_Middle'] + (bb_std * 2)
    data['BB_Lower'] = data['BB_Middle'] - (bb_std * 2)
    
    # Stochastic
    data['Stoch_K'], data['Stoch_D'] = calculate_stochastic(data)
    
    # ATR (Average True Range)
    data['ATR'] = calculate_atr(data)
    
    return data

def calculate_rsi(prices, period=14):
    """Calculate RSI indicator"""
    delta = prices.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def calculate_stochastic(df, k_period=14, d_period=3):
    """Calculate Stochastic oscillator"""
    low_min = df['Low'].rolling(window=k_period).min()
    high_max = df['High'].rolling(window=k_period).max()
    k = 100 * ((df['Close'] - low_min) / (high_max - low_min))
    d = k.rolling(window=d_period).mean()
    return k, d

def calculate_atr(df, period=14):
    """Calculate Average True Range"""
    high_low = df['High'] - df['Low']
    high_close = np.abs(df['High'] - df['Close'].shift())
    low_close = np.abs(df['Low'] - df['Close'].shift())
    ranges = pd.concat([high_low, high_close, low_close], axis=1)
    true_range = np.max(ranges, axis=1)
    atr = true_range.rolling(period).mean()
    return atr

def show_price_chart_with_indicators(df, symbol):
    """Display main price chart with selected indicators"""
    st.subheader(f"📈 {symbol} Price Chart with Indicators")
    
    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxis=True,
        vertical_spacing=0.05,
        subplot_titles=('Price & Moving Averages', 'Volume', 'RSI'),
        row_heights=[0.6, 0.2, 0.2]
    )
    
    # Candlestick chart
    fig.add_trace(
        go.Candlestick(
            x=df.index,
            open=df['Open'],
            high=df['High'],
            low=df['Low'],
            close=df['Close'],
            name='Price'
        ),
        row=1, col=1
    )
    
    # Moving averages
    fig.add_trace(
        go.Scatter(x=df.index, y=df['SMA_20'], name='SMA 20', line=dict(color='orange')),
        row=1, col=1
    )
    fig.add_trace(
        go.Scatter(x=df.index, y=df['SMA_50'], name='SMA 50', line=dict(color='blue')),
        row=1, col=1
    )
    
    # Bollinger Bands
    fig.add_trace(
        go.Scatter(x=df.index, y=df['BB_Upper'], name='BB Upper', line=dict(color='gray', dash='dash')),
        row=1, col=1
    )
    fig.add_trace(
        go.Scatter(x=df.index, y=df['BB_Lower'], name='BB Lower', line=dict(color='gray', dash='dash')),
        row=1, col=1
    )
    
    # Volume
    fig.add_trace(
        go.Bar(x=df.index, y=df['Volume'], name='Volume', marker_color='lightblue'),
        row=2, col=1
    )
    
    # RSI
    fig.add_trace(
        go.Scatter(x=df.index, y=df['RSI'], name='RSI', line=dict(color='purple')),
        row=3, col=1
    )
    
    # RSI levels
    fig.add_hline(y=70, line_dash="dash", line_color="red", row=3, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="green", row=3, col=1)
    
    fig.update_layout(
        height=800,
        title=f"{symbol} Technical Analysis",
        xaxis_rangeslider_visible=False
    )
    
    st.plotly_chart(fig, use_container_width=True)

def show_rsi_chart(df, symbol):
    """Display RSI chart separately"""
    st.subheader("📊 RSI (Relative Strength Index)")
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df.index,
        y=df['RSI'],
        mode='lines',
        name='RSI',
        line=dict(color='purple')
    ))
    
    # Add RSI levels
    fig.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="Overbought (70)")
    fig.add_hline(y=30, line_dash="dash", line_color="green", annotation_text="Oversold (30)")
    fig.add_hline(y=50, line_dash="dot", line_color="gray", annotation_text="Neutral (50)")
    
    fig.update_layout(
        title="RSI Indicator",
        yaxis_title="RSI Value",
        height=300,
        yaxis=dict(range=[0, 100])
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # RSI interpretation
    current_rsi = df['RSI'].iloc[-1]
    if current_rsi > 70:
        st.warning(f"🔴 RSI is {current_rsi:.2f} - Stock may be overbought")
    elif current_rsi < 30:
        st.success(f"🟢 RSI is {current_rsi:.2f} - Stock may be oversold")
    else:
        st.info(f"🟡 RSI is {current_rsi:.2f} - Stock is in neutral zone")

def show_macd_chart(df, symbol):
    """Display MACD chart separately"""
    st.subheader("📊 MACD (Moving Average Convergence Divergence)")
    
    fig = make_subplots(rows=2, cols=1, shared_xaxis=True, vertical_spacing=0.1)
    
    # MACD Line and Signal Line
    fig.add_trace(
        go.Scatter(x=df.index, y=df['MACD'], name='MACD', line=dict(color='blue')),
        row=1, col=1
    )
    fig.add_trace(
        go.Scatter(x=df.index, y=df['MACD_Signal'], name='Signal', line=dict(color='red')),
        row=1, col=1
    )
    
    # MACD Histogram
    colors = ['green' if x >= 0 else 'red' for x in df['MACD_Histogram']]
    fig.add_trace(
        go.Bar(x=df.index, y=df['MACD_Histogram'], name='Histogram', marker_color=colors),
        row=2, col=1
    )
    
    fig.update_layout(height=400, title="MACD Indicator")
    st.plotly_chart(fig, use_container_width=True)
    
    # MACD interpretation
    current_macd = df['MACD'].iloc[-1]
    current_signal = df['MACD_Signal'].iloc[-1]
    
    if current_macd > current_signal:
        st.success("🟢 MACD is above signal line - Bullish momentum")
    else:
        st.warning("🔴 MACD is below signal line - Bearish momentum")

def show_stochastic_chart(df, symbol):
    """Display Stochastic oscillator chart"""
    st.subheader("📊 Stochastic Oscillator")
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df.index,
        y=df['Stoch_K'],
        name='%K',
        line=dict(color='blue')
    ))
    
    fig.add_trace(go.Scatter(
        x=df.index,
        y=df['Stoch_D'],
        name='%D',
        line=dict(color='red')
    ))
    
    # Add levels
    fig.add_hline(y=80, line_dash="dash", line_color="red", annotation_text="Overbought (80)")
    fig.add_hline(y=20, line_dash="dash", line_color="green", annotation_text="Oversold (20)")
    
    fig.update_layout(
        title="Stochastic Oscillator",
        yaxis_title="Stochastic Value",
        height=300,
        yaxis=dict(range=[0, 100])
    )
    
    st.plotly_chart(fig, use_container_width=True)

def show_atr_chart(df, symbol):
    """Display ATR chart"""
    st.subheader("📊 ATR (Average True Range)")
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df.index,
        y=df['ATR'],
        name='ATR',
        line=dict(color='orange'),
        fill='tonexty'
    ))
    
    fig.update_layout(
        title="Average True Range (Volatility)",
        yaxis_title="ATR Value",
        height=300
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # ATR interpretation
    current_atr = df['ATR'].iloc[-1]
    avg_atr = df['ATR'].tail(50).mean()
    
    if current_atr > avg_atr * 1.2:
        st.warning(f"🔴 High volatility detected - ATR: {current_atr:.2f}")
    elif current_atr < avg_atr * 0.8:
        st.info(f"🟡 Low volatility - ATR: {current_atr:.2f}")
    else:
        st.success(f"🟢 Normal volatility - ATR: {current_atr:.2f}")

def show_current_indicator_values(df):
    """Display current values of all indicators"""
    st.subheader("📋 Current Indicator Values")
    
    latest = df.iloc[-1]
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("RSI", f"{latest['RSI']:.2f}")
        st.metric("MACD", f"{latest['MACD']:.4f}")
    
    with col2:
        st.metric("SMA 20", f"₹{latest['SMA_20']:.2f}")
        st.metric("SMA 50", f"₹{latest['SMA_50']:.2f}")
    
    with col3:
        st.metric("BB Upper", f"₹{latest['BB_Upper']:.2f}")
        st.metric("BB Lower", f"₹{latest['BB_Lower']:.2f}")
    
    with col4:
        st.metric("Stoch %K", f"{latest['Stoch_K']:.2f}")
        st.metric("ATR", f"{latest['ATR']:.2f}")
    
    # Signal summary
    st.subheader("🚦 Signal Summary")
    
    signals = []
    
    # RSI signals
    if latest['RSI'] > 70:
        signals.append("🔴 RSI Overbought")
    elif latest['RSI'] < 30:
        signals.append("🟢 RSI Oversold")
    
    # MACD signals
    if latest['MACD'] > latest['MACD_Signal']:
        signals.append("🟢 MACD Bullish")
    else:
        signals.append("🔴 MACD Bearish")
    
    # Price vs Moving Averages
    if latest['Close'] > latest['SMA_20']:
        signals.append("🟢 Above SMA 20")
    else:
        signals.append("🔴 Below SMA 20")
    
    # Bollinger Bands
    if latest['Close'] > latest['BB_Upper']:
        signals.append("🔴 Above Bollinger Upper")
    elif latest['Close'] < latest['BB_Lower']:
        signals.append("🟢 Below Bollinger Lower")
    
    if signals:
        for signal in signals:
            st.write(signal)
    else:
        st.info("🟡 No strong signals detected")
