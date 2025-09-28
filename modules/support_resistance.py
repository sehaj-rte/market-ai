import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from scipy.signal import find_peaks
from datetime import datetime, timedelta

def show_support_resistance():
    """Main support and resistance analysis page"""
    st.header("🎯 Support & Resistance Analysis")
    
    # Stock selection and parameters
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
            ["3mo", "6mo", "1y", "2y"],
            index=2
        )
    
    with col3:
        sensitivity = st.slider(
            "Detection Sensitivity",
            min_value=1,
            max_value=10,
            value=5,
            help="Higher values detect more levels"
        )
    
    # Fetch and analyze data
    try:
        with st.spinner("📊 Fetching data and identifying levels..."):
            stock_data = yf.download(symbol, period=period)
            
        if stock_data.empty:
            st.error("❌ No data available for the selected stock.")
            return
        
        # Identify support and resistance levels
        support_levels, resistance_levels = identify_support_resistance(
            stock_data, sensitivity
        )
        
        # Display analysis
        show_support_resistance_chart(stock_data, support_levels, resistance_levels, symbol)
        show_level_analysis(stock_data, support_levels, resistance_levels)
        show_trading_zones(stock_data, support_levels, resistance_levels)
        
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")

def identify_support_resistance(df, sensitivity=5):
    """Identify support and resistance levels using peak detection"""
    
    # Calculate parameters based on sensitivity
    min_distance = max(5, 20 - sensitivity * 2)  # Distance between peaks
    prominence = df['Close'].std() * (0.5 + sensitivity * 0.1)  # Price significance
    
    # Find peaks (resistance) and troughs (support)
    high_peaks, _ = find_peaks(
        df['High'].values, 
        distance=min_distance, 
        prominence=prominence
    )
    
    low_peaks, _ = find_peaks(
        -df['Low'].values, 
        distance=min_distance, 
        prominence=prominence
    )
    
    # Extract resistance levels
    resistance_levels = []
    for peak in high_peaks:
        price = df['High'].iloc[peak]
        date = df.index[peak]
        
        # Count how many times price has tested this level
        tests = count_level_tests(df, price, 0.02)  # 2% tolerance
        
        resistance_levels.append({
            'price': price,
            'date': date,
            'tests': tests,
            'strength': calculate_level_strength(tests, df, price)
        })
    
    # Extract support levels
    support_levels = []
    for peak in low_peaks:
        price = df['Low'].iloc[peak]
        date = df.index[peak]
        
        tests = count_level_tests(df, price, 0.02)
        
        support_levels.append({
            'price': price,
            'date': date,
            'tests': tests,
            'strength': calculate_level_strength(tests, df, price)
        })
    
    # Sort by strength and keep top levels
    resistance_levels = sorted(resistance_levels, key=lambda x: x['strength'], reverse=True)[:10]
    support_levels = sorted(support_levels, key=lambda x: x['strength'], reverse=True)[:10]
    
    return support_levels, resistance_levels

def count_level_tests(df, price, tolerance=0.02):
    """Count how many times price has tested a particular level"""
    upper_bound = price * (1 + tolerance)
    lower_bound = price * (1 - tolerance)
    
    # Count touches in high/low data
    high_tests = ((df['High'] >= lower_bound) & (df['High'] <= upper_bound)).sum()
    low_tests = ((df['Low'] >= lower_bound) & (df['Low'] <= upper_bound)).sum()
    
    return max(high_tests, low_tests)

def calculate_level_strength(tests, df, price):
    """Calculate strength of support/resistance level"""
    # Base strength from number of tests
    strength = tests * 10
    
    # Add volume factor (if available)
    if 'Volume' in df.columns:
        avg_volume = df['Volume'].mean()
        nearby_volume = df[
            (df['High'] >= price * 0.98) & (df['High'] <= price * 1.02)
        ]['Volume'].mean()
        
        if nearby_volume > avg_volume:
            strength += 20
    
    # Add recency factor
    current_price = df['Close'].iloc[-1]
    distance_factor = 1 / (1 + abs(current_price - price) / current_price)
    strength *= distance_factor
    
    return strength

def show_support_resistance_chart(df, support_levels, resistance_levels, symbol):
    """Display chart with support and resistance levels"""
    st.subheader(f"📈 {symbol} - Support & Resistance Levels")
    
    fig = go.Figure()
    
    # Candlestick chart
    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df['Open'],
        high=df['High'],
        low=df['Low'],
        close=df['Close'],
        name='Price'
    ))
    
    # Add support levels
    for level in support_levels:
        fig.add_hline(
            y=level['price'],
            line_dash="solid",
            line_color="green",
            line_width=2,
            annotation_text=f"Support: ₹{level['price']:.2f} (Tests: {level['tests']})",
            annotation_position="left"
        )
    
    # Add resistance levels
    for level in resistance_levels:
        fig.add_hline(
            y=level['price'],
            line_dash="solid",
            line_color="red",
            line_width=2,
            annotation_text=f"Resistance: ₹{level['price']:.2f} (Tests: {level['tests']})",
            annotation_position="right"
        )
    
    # Current price line
    current_price = df['Close'].iloc[-1]
    fig.add_hline(
        y=current_price,
        line_dash="dot",
        line_color="blue",
        line_width=3,
        annotation_text=f"Current: ₹{current_price:.2f}"
    )
    
    fig.update_layout(
        title=f"{symbol} Support & Resistance Analysis",
        yaxis_title="Price (₹)",
        height=600,
        xaxis_rangeslider_visible=False
    )
    
    st.plotly_chart(fig, use_container_width=True)

def show_level_analysis(df, support_levels, resistance_levels):
    """Show detailed analysis of support and resistance levels"""
    st.subheader("📋 Level Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🟢 Support Levels")
        if support_levels:
            support_df = pd.DataFrame(support_levels)
            support_df['price'] = support_df['price'].round(2)
            support_df['strength'] = support_df['strength'].round(1)
            support_df = support_df.sort_values('strength', ascending=False)
            
            st.dataframe(
                support_df[['price', 'tests', 'strength']].head(5),
                column_config={
                    'price': st.column_config.NumberColumn('Price (₹)', format="₹%.2f"),
                    'tests': st.column_config.NumberColumn('Tests'),
                    'strength': st.column_config.NumberColumn('Strength')
                }
            )
        else:
            st.info("No support levels detected")
    
    with col2:
        st.markdown("### 🔴 Resistance Levels")
        if resistance_levels:
            resistance_df = pd.DataFrame(resistance_levels)
            resistance_df['price'] = resistance_df['price'].round(2)
            resistance_df['strength'] = resistance_df['strength'].round(1)
            resistance_df = resistance_df.sort_values('strength', ascending=False)
            
            st.dataframe(
                resistance_df[['price', 'tests', 'strength']].head(5),
                column_config={
                    'price': st.column_config.NumberColumn('Price (₹)', format="₹%.2f"),
                    'tests': st.column_config.NumberColumn('Tests'),
                    'strength': st.column_config.NumberColumn('Strength')
                }
            )
        else:
            st.info("No resistance levels detected")

def show_trading_zones(df, support_levels, resistance_levels):
    """Show trading zones and recommendations"""
    st.subheader("🎯 Trading Zones & Recommendations")
    
    current_price = df['Close'].iloc[-1]
    
    # Find nearest support and resistance
    nearest_support = None
    nearest_resistance = None
    
    if support_levels:
        below_supports = [s for s in support_levels if s['price'] < current_price]
        if below_supports:
            nearest_support = max(below_supports, key=lambda x: x['price'])
    
    if resistance_levels:
        above_resistances = [r for r in resistance_levels if r['price'] > current_price]
        if above_resistances:
            nearest_resistance = min(above_resistances, key=lambda x: x['price'])
    
    # Display trading zones
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if nearest_support:
            support_distance = ((current_price - nearest_support['price']) / current_price) * 100
            st.metric(
                "Nearest Support",
                f"₹{nearest_support['price']:.2f}",
                f"-{support_distance:.1f}%"
            )
            
            if support_distance < 2:
                st.success("🟢 Near strong support - Good buying zone")
            elif support_distance < 5:
                st.warning("🟡 Approaching support level")
        else:
            st.info("No support level identified below current price")
    
    with col2:
        st.metric("Current Price", f"₹{current_price:.2f}")
    
    with col3:
        if nearest_resistance:
            resistance_distance = ((nearest_resistance['price'] - current_price) / current_price) * 100
            st.metric(
                "Nearest Resistance", 
                f"₹{nearest_resistance['price']:.2f}",
                f"+{resistance_distance:.1f}%"
            )
            
            if resistance_distance < 2:
                st.warning("🔴 Near strong resistance - Consider profit booking")
            elif resistance_distance < 5:
                st.info("🟡 Approaching resistance level")
        else:
            st.info("No resistance level identified above current price")
    
    # Trading recommendations
    st.subheader("💡 Trading Recommendations")
    
    recommendations = []
    
    if nearest_support and nearest_resistance:
        zone_range = nearest_resistance['price'] - nearest_support['price']
        current_position = (current_price - nearest_support['price']) / zone_range
        
        if current_position < 0.3:
            recommendations.append("🟢 **BUY ZONE**: Price is near strong support")
            recommendations.append(f"🎯 Target: ₹{nearest_resistance['price']:.2f}")
            recommendations.append(f"🛡️ Stop Loss: ₹{nearest_support['price'] * 0.98:.2f}")
        
        elif current_position > 0.7:
            recommendations.append("🔴 **SELL ZONE**: Price is near strong resistance")
            recommendations.append("📈 Consider profit booking or short positions")
            recommendations.append(f"🛡️ Stop Loss: ₹{nearest_resistance['price'] * 1.02:.2f}")
        
        else:
            recommendations.append("🟡 **NEUTRAL ZONE**: Price is in the middle of range")
            recommendations.append("⏳ Wait for price to reach support or resistance")
    
    # Risk management
    recommendations.append("⚠️ **Risk Management**:")
    recommendations.append("• Always use stop losses")
    recommendations.append("• Position size should be based on risk tolerance")
    recommendations.append("• Confirm signals with volume and other indicators")
    
    for rec in recommendations:
        if rec.startswith("🟢"):
            st.success(rec)
        elif rec.startswith("🔴"):
            st.error(rec)
        elif rec.startswith("🟡"):
            st.warning(rec)
        else:
            st.info(rec)

    # Breakout potential analysis
    st.subheader("🚀 Breakout Analysis")
    
    if nearest_resistance:
        # Calculate breakout probability based on multiple factors
        resistance_strength = nearest_resistance['strength']
        distance_to_resistance = resistance_distance
        
        # Volume analysis
        recent_volume = df['Volume'].tail(5).mean()
        avg_volume = df['Volume'].mean()
        volume_factor = recent_volume / avg_volume
        
        breakout_score = 0
        
        if distance_to_resistance < 3:
            breakout_score += 30
        
        if volume_factor > 1.5:
            breakout_score += 25
        
        if resistance_strength < 50:  # Weaker resistance
            breakout_score += 20
        
        # Price momentum
        price_change_5d = ((current_price - df['Close'].iloc[-6]) / df['Close'].iloc[-6]) * 100
        if price_change_5d > 2:
            breakout_score += 25
        
        st.metric("Breakout Probability", f"{breakout_score}%")
        
        if breakout_score > 70:
            st.success("🚀 High probability of upward breakout!")
        elif breakout_score > 40:
            st.warning("🟡 Moderate breakout potential")
        else:
            st.info("🔵 Low breakout probability currently")
