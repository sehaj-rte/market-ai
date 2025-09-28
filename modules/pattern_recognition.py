import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

def show_pattern_guide():
    """Main pattern recognition and trading strategies page"""
    st.header("🔍 Pattern Recognition & Trading Strategies")
    
    # Navigation tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Live Pattern Detection",
        "📚 Pattern Library", 
        "💡 Trading Strategies",
        "🎯 Setup Scanner"
    ])
    
    with tab1:
        show_live_pattern_detection()
    
    with tab2:
        show_pattern_library()
    
    with tab3:
        show_trading_strategies()
    
    with tab4:
        show_setup_scanner()

def show_live_pattern_detection():
    """Live pattern detection for selected stock"""
    st.subheader("📈 Real-time Pattern Detection")
    
    # Stock selection
    col1, col2 = st.columns(2)
    
    with col1:
        symbol = st.selectbox(
            "Select Stock for Analysis",
            ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS", 
             "SBIN.NS", "ITC.NS", "HINDUNILVR.NS", "BHARTIARTL.NS", "KOTAKBANK.NS"],
            key="pattern_stock"
        )
    
    with col2:
        timeframe = st.selectbox(
            "Timeframe",
            ["1d", "1wk", "1mo"],
            index=0
        )
    
    # Fetch data and detect patterns
    try:
        with st.spinner("🔍 Analyzing patterns..."):
            stock_data = yf.download(symbol, period="6mo", interval=timeframe)
            
        if stock_data.empty:
            st.error("❌ No data available")
            return
        
        # Detect patterns
        detected_patterns = detect_patterns(stock_data)
        
        # Display chart with patterns
        show_pattern_chart(stock_data, detected_patterns, symbol)
        
        # Show detected patterns
        show_detected_patterns(detected_patterns)
        
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")

def detect_patterns(df):
    """Detect common chart patterns"""
    patterns = []
    
    # Pattern detection logic
    patterns.extend(detect_head_and_shoulders(df))
    patterns.extend(detect_double_top_bottom(df))
    patterns.extend(detect_triangles(df))
    patterns.extend(detect_flags_pennants(df))
    patterns.extend(detect_cup_and_handle(df))
    
    return patterns

def detect_head_and_shoulders(df):
    """Detect Head and Shoulders pattern"""
    patterns = []
    
    if len(df) < 50:
        return patterns
    
    # Simplified head and shoulders detection
    highs = df['High'].rolling(window=10).max()
    high_peaks = []
    
    for i in range(10, len(df) - 10):
        if df['High'].iloc[i] == highs.iloc[i]:
            high_peaks.append((i, df['High'].iloc[i]))
    
    # Look for three peaks pattern
    if len(high_peaks) >= 3:
        for i in range(len(high_peaks) - 2):
            left_peak = high_peaks[i]
            head = high_peaks[i + 1]
            right_peak = high_peaks[i + 2]
            
            # Check if middle peak is highest
            if (head[1] > left_peak[1] * 1.02 and 
                head[1] > right_peak[1] * 1.02 and
                abs(left_peak[1] - right_peak[1]) / left_peak[1] < 0.05):
                
                patterns.append({
                    'type': 'Head and Shoulders',
                    'start_idx': left_peak[0],
                    'end_idx': right_peak[0],
                    'confidence': 0.7,
                    'signal': 'Bearish',
                    'description': 'Potential trend reversal pattern detected'
                })
    
    return patterns

def detect_double_top_bottom(df):
    """Detect Double Top/Bottom patterns"""
    patterns = []
    
    if len(df) < 30:
        return patterns
    
    # Double top detection
    highs = df['High'].rolling(window=5).max()
    high_peaks = []
    
    for i in range(5, len(df) - 5):
        if df['High'].iloc[i] == highs.iloc[i]:
            high_peaks.append((i, df['High'].iloc[i]))
    
    # Look for two similar peaks
    for i in range(len(high_peaks) - 1):
        peak1 = high_peaks[i]
        peak2 = high_peaks[i + 1]
        
        price_diff = abs(peak1[1] - peak2[1]) / peak1[1]
        time_diff = peak2[0] - peak1[0]
        
        if price_diff < 0.03 and 10 < time_diff < 50:
            patterns.append({
                'type': 'Double Top',
                'start_idx': peak1[0],
                'end_idx': peak2[0],
                'confidence': 0.6,
                'signal': 'Bearish',
                'description': 'Double top pattern - potential resistance'
            })
    
    # Double bottom detection (similar logic for lows)
    lows = df['Low'].rolling(window=5).min()
    low_peaks = []
    
    for i in range(5, len(df) - 5):
        if df['Low'].iloc[i] == lows.iloc[i]:
            low_peaks.append((i, df['Low'].iloc[i]))
    
    for i in range(len(low_peaks) - 1):
        trough1 = low_peaks[i]
        trough2 = low_peaks[i + 1]
        
        price_diff = abs(trough1[1] - trough2[1]) / trough1[1]
        time_diff = trough2[0] - trough1[0]
        
        if price_diff < 0.03 and 10 < time_diff < 50:
            patterns.append({
                'type': 'Double Bottom',
                'start_idx': trough1[0],
                'end_idx': trough2[0],
                'confidence': 0.6,
                'signal': 'Bullish',
                'description': 'Double bottom pattern - potential support'
            })
    
    return patterns

def detect_triangles(df):
    """Detect triangle patterns"""
    patterns = []
    
    if len(df) < 40:
        return patterns
    
    # Ascending triangle detection
    for i in range(20, len(df) - 20):
        window = df.iloc[i-20:i+20]
        
        # Look for horizontal resistance and rising support
        recent_highs = window['High'].tail(10)
        recent_lows = window['Low'].tail(10)
        
        # Check for flat top
        high_variance = recent_highs.var() / recent_highs.mean()
        
        # Check for rising lows
        low_trend = np.polyfit(range(len(recent_lows)), recent_lows.values, 1)[0]
        
        if high_variance < 0.001 and low_trend > 0:
            patterns.append({
                'type': 'Ascending Triangle',
                'start_idx': i - 20,
                'end_idx': i + 20,
                'confidence': 0.5,
                'signal': 'Bullish',
                'description': 'Ascending triangle - bullish continuation pattern'
            })
    
    return patterns

def detect_flags_pennants(df):
    """Detect flag and pennant patterns"""
    patterns = []
    
    # Flag pattern detection (simplified)
    for i in range(30, len(df) - 10):
        # Look for strong move followed by consolidation
        strong_move = (df['Close'].iloc[i] - df['Close'].iloc[i-20]) / df['Close'].iloc[i-20]
        
        if abs(strong_move) > 0.10:  # 10% move
            # Check for consolidation
            consolidation_range = df['High'].iloc[i:i+10].max() - df['Low'].iloc[i:i+10].min()
            avg_price = df['Close'].iloc[i:i+10].mean()
            
            if consolidation_range / avg_price < 0.05:  # Tight consolidation
                signal = 'Bullish' if strong_move > 0 else 'Bearish'
                patterns.append({
                    'type': 'Flag Pattern',
                    'start_idx': i - 20,
                    'end_idx': i + 10,
                    'confidence': 0.6,
                    'signal': signal,
                    'description': f'{signal} flag pattern - continuation expected'
                })
    
    return patterns

def detect_cup_and_handle(df):
    """Detect cup and handle pattern"""
    patterns = []
    
    if len(df) < 60:
        return patterns
    
    # Simplified cup and handle detection
    for i in range(30, len(df) - 30):
        window = df.iloc[i-30:i+30]
        
        # Look for U-shaped bottom
        left_high = window['High'].iloc[:15].max()
        bottom = window['Low'].iloc[15:45].min()
        right_high = window['High'].iloc[45:].max()
        
        # Check cup criteria
        if (abs(left_high - right_high) / left_high < 0.05 and
            (left_high - bottom) / left_high > 0.15):
            
            patterns.append({
                'type': 'Cup and Handle',
                'start_idx': i - 30,
                'end_idx': i + 30,
                'confidence': 0.7,
                'signal': 'Bullish',
                'description': 'Cup and handle - strong bullish pattern'
            })
    
    return patterns

def show_pattern_chart(df, patterns, symbol):
    """Display chart with detected patterns"""
    st.subheader(f"📊 {symbol} - Pattern Analysis")
    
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
    
    # Add pattern annotations
    colors = {'Bullish': 'green', 'Bearish': 'red', 'Neutral': 'blue'}
    
    for pattern in patterns:
        start_date = df.index[pattern['start_idx']]
        end_date = df.index[pattern['end_idx']]
        color = colors.get(pattern['signal'], 'blue')
        
        # Add pattern rectangle
        fig.add_shape(
            type="rect",
            x0=start_date,
            x1=end_date,
            y0=df['Low'].iloc[pattern['start_idx']:pattern['end_idx']].min(),
            y1=df['High'].iloc[pattern['start_idx']:pattern['end_idx']].max(),
            fillcolor=color,
            opacity=0.2,
            line_color=color,
            line_width=2
        )
        
        # Add annotation
        fig.add_annotation(
            x=start_date,
            y=df['High'].iloc[pattern['start_idx']:pattern['end_idx']].max(),
            text=f"{pattern['type']}<br>{pattern['signal']}",
            showarrow=True,
            arrowhead=2,
            arrowcolor=color,
            font=dict(color=color)
        )
    
    fig.update_layout(
        title=f"{symbol} Pattern Analysis",
        height=600,
        xaxis_rangeslider_visible=False
    )
    
    st.plotly_chart(fig, use_container_width=True)

def show_detected_patterns(patterns):
    """Display list of detected patterns"""
    st.subheader("🔍 Detected Patterns")
    
    if not patterns:
        st.info("No significant patterns detected in the current timeframe.")
        return
    
    for i, pattern in enumerate(patterns):
        with st.expander(f"{pattern['type']} - {pattern['signal']} Signal"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Pattern Type", pattern['type'])
            
            with col2:
                st.metric("Signal", pattern['signal'])
            
            with col3:
                confidence_pct = int(pattern['confidence'] * 100)
                st.metric("Confidence", f"{confidence_pct}%")
            
            st.write(f"**Description:** {pattern['description']}")
            
            # Trading recommendations based on pattern
            if pattern['signal'] == 'Bullish':
                st.success("🟢 **Bullish Signal** - Consider long positions")
                st.write("• Wait for breakout confirmation")
                st.write("• Use proper risk management")
                st.write("• Watch for volume increase")
            elif pattern['signal'] == 'Bearish':
                st.error("🔴 **Bearish Signal** - Consider short positions or exit longs")
                st.write("• Wait for breakdown confirmation")
                st.write("• Protect existing positions")
                st.write("• Watch for volume increase")

def show_pattern_library():
    """Educational content about chart patterns"""
    st.subheader("📚 Chart Pattern Library")
    
    pattern_categories = [
        "Reversal Patterns",
        "Continuation Patterns", 
        "Bilateral Patterns"
    ]
    
    selected_category = st.selectbox("Select Pattern Category", pattern_categories)
    
    if selected_category == "Reversal Patterns":
        show_reversal_patterns()
    elif selected_category == "Continuation Patterns":
        show_continuation_patterns()
    else:
        show_bilateral_patterns()

def show_reversal_patterns():
    """Show reversal pattern information"""
    st.markdown("### 🔄 Reversal Patterns")
    
    patterns = {
        "Head and Shoulders": {
            "description": "A bearish reversal pattern consisting of three peaks, with the middle peak being the highest.",
            "signal": "Bearish",
            "reliability": "High",
            "target": "Distance from head to neckline, projected downward from breakout point"
        },
        "Inverse Head and Shoulders": {
            "description": "A bullish reversal pattern with three troughs, middle being the lowest.",
            "signal": "Bullish", 
            "reliability": "High",
            "target": "Distance from head to neckline, projected upward from breakout point"
        },
        "Double Top": {
            "description": "Two peaks at approximately the same level, indicating resistance.",
            "signal": "Bearish",
            "reliability": "Medium",
            "target": "Distance between peaks and valley, projected downward"
        },
        "Double Bottom": {
            "description": "Two troughs at approximately the same level, indicating support.",
            "signal": "Bullish",
            "reliability": "Medium", 
            "target": "Distance between troughs and peak, projected upward"
        }
    }
    
    for name, info in patterns.items():
        with st.expander(f"{name} Pattern"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Description:** {info['description']}")
                st.write(f"**Signal:** {info['signal']}")
            
            with col2:
                st.write(f"**Reliability:** {info['reliability']}")
                st.write(f"**Price Target:** {info['target']}")

def show_continuation_patterns():
    """Show continuation pattern information"""
    st.markdown("### ➡️ Continuation Patterns")
    
    patterns = {
        "Flag": {
            "description": "Brief consolidation after strong directional move, resembling a flag on a pole.",
            "signal": "Continuation of prior trend",
            "duration": "1-3 weeks",
            "volume": "Should decrease during formation, increase on breakout"
        },
        "Pennant": {
            "description": "Triangular consolidation after strong move, converging trend lines.",
            "signal": "Continuation of prior trend",
            "duration": "1-3 weeks", 
            "volume": "Decreases during formation"
        },
        "Rectangle": {
            "description": "Horizontal consolidation between support and resistance.",
            "signal": "Continuation (direction depends on breakout)",
            "duration": "Several weeks to months",
            "volume": "Watch for breakout volume"
        }
    }
    
    for name, info in patterns.items():
        with st.expander(f"{name} Pattern"):
            st.write(f"**Description:** {info['description']}")
            st.write(f"**Signal:** {info['signal']}")
            st.write(f"**Duration:** {info['duration']}")
            st.write(f"**Volume:** {info['volume']}")

def show_bilateral_patterns():
    """Show bilateral pattern information"""
    st.markdown("### ⚖️ Bilateral Patterns")
    
    patterns = {
        "Symmetrical Triangle": {
            "description": "Converging trend lines with equal slopes, breakout direction uncertain.",
            "breakout": "Can break either direction with equal probability",
            "volume": "Decreases during formation, increases on breakout",
            "target": "Distance of widest part projected from breakout point"
        },
        "Ascending Triangle": {
            "description": "Horizontal resistance with rising support line.",
            "breakout": "Usually bullish (upward breakout more common)",
            "volume": "Watch for volume confirmation",
            "target": "Height of triangle projected upward"
        },
        "Descending Triangle": {
            "description": "Horizontal support with declining resistance line.",
            "breakout": "Usually bearish (downward breakout more common)",
            "volume": "Volume confirmation important",
            "target": "Height of triangle projected downward"
        }
    }
    
    for name, info in patterns.items():
        with st.expander(f"{name} Pattern"):
            st.write(f"**Description:** {info['description']}")
            st.write(f"**Breakout Bias:** {info['breakout']}")
            st.write(f"**Volume:** {info['volume']}")
            st.write(f"**Price Target:** {info['target']}")

def show_trading_strategies():
    """Show common trading strategies"""
    st.subheader("💡 Trading Strategies")
    
    strategy_types = [
        "Trend Following",
        "Mean Reversion",
        "Breakout Trading",
        "Momentum Trading"
    ]
    
    selected_strategy = st.selectbox("Select Strategy Type", strategy_types)
    
    if selected_strategy == "Trend Following":
        show_trend_following_strategies()
    elif selected_strategy == "Mean Reversion":
        show_mean_reversion_strategies()
    elif selected_strategy == "Breakout Trading":
        show_breakout_strategies()
    else:
        show_momentum_strategies()

def show_trend_following_strategies():
    """Show trend following strategies"""
    st.markdown("### 📈 Trend Following Strategies")
    
    strategies = {
        "Moving Average Crossover": {
            "setup": "Buy when fast MA crosses above slow MA, sell when fast MA crosses below slow MA",
            "parameters": "Common: 50-day and 200-day MAs",
            "pros": ["Simple to understand", "Works well in trending markets", "Clear signals"],
            "cons": ["Lagging indicator", "Whipsaws in sideways markets", "Late entries/exits"],
            "risk_management": "Use ATR-based stops, position sizing based on volatility"
        },
        "Trend Line Trading": {
            "setup": "Buy at trend line support in uptrend, sell at trend line resistance in downtrend",
            "parameters": "Draw trend lines connecting at least 2 points",
            "pros": ["Dynamic support/resistance", "Early entry signals", "Visual clarity"],
            "cons": ["Subjective line drawing", "False breakouts", "Requires practice"],
            "risk_management": "Stop below/above trend line, target previous highs/lows"
        },
        "Channel Trading": {
            "setup": "Buy at channel bottom, sell at channel top",
            "parameters": "Parallel lines containing price action",
            "pros": ["Clear entry/exit points", "Good risk-reward ratio", "Works in ranging markets"],
            "cons": ["Channels eventually break", "Need to identify channel early", "Subjective"],
            "risk_management": "Stop outside channel, target opposite channel line"
        }
    }
    
    for name, info in strategies.items():
        with st.expander(f"{name} Strategy"):
            st.write(f"**Setup:** {info['setup']}")
            st.write(f"**Parameters:** {info['parameters']}")
            
            col1, col2 = st.columns(2)
            with col1:
                st.write("**Pros:**")
                for pro in info['pros']:
                    st.write(f"• {pro}")
            
            with col2:
                st.write("**Cons:**") 
                for con in info['cons']:
                    st.write(f"• {con}")
            
            st.write(f"**Risk Management:** {info['risk_management']}")

def show_mean_reversion_strategies():
    """Show mean reversion strategies"""
    st.markdown("### 🔄 Mean Reversion Strategies")
    
    st.info("Mean reversion strategies assume that prices will return to their average over time.")
    
    strategies = {
        "RSI Oversold/Overbought": {
            "setup": "Buy when RSI < 30, sell when RSI > 70",
            "parameters": "RSI period: 14 days typically",
            "best_markets": "Ranging, low-volatility markets",
            "confirmation": "Wait for RSI to turn before entering"
        },
        "Bollinger Band Bounce": {
            "setup": "Buy when price touches lower band, sell when price touches upper band",
            "parameters": "20-period MA, 2 standard deviations",
            "best_markets": "Non-trending, stable markets",
            "confirmation": "Look for reversal candlestick patterns"
        },
        "Support/Resistance Bounce": {
            "setup": "Buy at strong support, sell at strong resistance",
            "parameters": "Identify key levels from previous price action",
            "best_markets": "Range-bound markets",
            "confirmation": "Volume confirmation on bounce"
        }
    }
    
    for name, info in strategies.items():
        with st.expander(f"{name} Strategy"):
            for key, value in info.items():
                st.write(f"**{key.replace('_', ' ').title()}:** {value}")

def show_breakout_strategies():
    """Show breakout trading strategies"""
    st.markdown("### 🚀 Breakout Trading Strategies")
    
    st.warning("Breakout trading requires quick execution and strict risk management due to false breakouts.")
    
    strategies = {
        "Support/Resistance Breakout": {
            "entry": "Buy on break above resistance with volume, sell on break below support",
            "confirmation": "Volume 50%+ above average, decisive close beyond level",
            "target": "Previous swing high/low or measured move",
            "stop_loss": "Back inside the broken level"
        },
        "Triangle Breakout": {
            "entry": "Buy upward breakout from triangle, sell downward breakout",
            "confirmation": "Volume increase, clean break of triangle boundary",
            "target": "Height of triangle projected from breakout point",
            "stop_loss": "Back inside triangle"
        },
        "Flag/Pennant Breakout": {
            "entry": "Buy breakout in direction of prior trend",
            "confirmation": "Volume surge, break of pattern boundary",
            "target": "Length of flagpole projected from breakout",
            "stop_loss": "Back inside pattern"
        }
    }
    
    for name, info in strategies.items():
        with st.expander(f"{name} Strategy"):
            for key, value in info.items():
                st.write(f"**{key.replace('_', ' ').title()}:** {value}")
            
            st.warning("⚠️ False breakouts are common - always use stop losses!")

def show_momentum_strategies():
    """Show momentum trading strategies"""
    st.markdown("### ⚡ Momentum Trading Strategies")
    
    st.info("Momentum strategies capitalize on strong directional moves in price.")
    
    strategies = {
        "Gap Trading": {
            "setup": "Trade stocks that gap up/down significantly at market open",
            "entry": "Buy gap up on first pullback, short gap down on first bounce",
            "risk": "High - gaps can fill quickly",
            "target": "Previous day's high/low or gap fill"
        },
        "News-Based Momentum": {
            "setup": "Trade stocks moving on significant news/events",
            "entry": "Enter on initial momentum with volume confirmation",
            "risk": "Very high - news can reverse quickly",
            "target": "Ride momentum until reversal signals appear"
        },
        "Earnings Momentum": {
            "setup": "Trade stocks moving strongly after earnings announcements",
            "entry": "Enter on continued momentum in earnings direction",
            "risk": "High volatility post-earnings",
            "target": "Previous resistance/support levels"
        }
    }
    
    for name, info in strategies.items():
        with st.expander(f"{name} Strategy"):
            for key, value in info.items():
                st.write(f"**{key.replace('_', ' ').title()}:** {value}")
            
            if "High" in str(info.get('risk', '')):
                st.error("⚠️ HIGH RISK STRATEGY - Use small position sizes!")

def show_setup_scanner():
    """Show trading setup scanner"""
    st.subheader("🎯 Trading Setup Scanner")
    
    st.info("Scan for trading opportunities across multiple stocks based on technical criteria.")
    
    # Scanner parameters
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Scanner Criteria")
        
        scan_type = st.selectbox(
            "Scan Type",
            [
                "Breakout Setups",
                "Mean Reversion Setups", 
                "Trend Following Setups",
                "Momentum Setups"
            ]
        )
        
        min_volume = st.number_input("Minimum Volume (lakhs)", value=10, min_value=1)
        min_price = st.number_input("Minimum Price (₹)", value=50, min_value=1)
        max_price = st.number_input("Maximum Price (₹)", value=5000, min_value=1)
    
    with col2:
        st.markdown("### Additional Filters")
        
        rsi_filter = st.checkbox("RSI Filter")
        rsi_min = rsi_max = None
        if rsi_filter:
            rsi_min = st.slider("RSI Min", 0, 100, 30)
            rsi_max = st.slider("RSI Max", 0, 100, 70)
        
        volume_filter = st.checkbox("Volume Surge (>50% avg)")
        price_filter = st.checkbox("Near 52-week high/low")
        
        market_cap_filter = st.selectbox(
            "Market Cap",
            ["All", "Large Cap", "Mid Cap", "Small Cap"]
        )
    
    if st.button("🔍 Run Scanner", type="primary"):
        # Prepare scan criteria
        scan_criteria = {
            'scan_type': scan_type,
            'min_volume': min_volume,
            'min_price': min_price,
            'max_price': max_price,
            'rsi_filter': rsi_filter,
            'rsi_min': rsi_min,
            'rsi_max': rsi_max,
            'volume_filter': volume_filter,
            'price_filter': price_filter,
            'market_cap_filter': market_cap_filter
        }
        
        # Run real scanner
        from utils.pattern_scanner import run_pattern_scan
        results = run_pattern_scan(scan_criteria)
        
        if results:
            st.success(f"✅ Found {len(results)} potential setups")
            
            # Display results
            for result in results:
                with st.expander(f"{result['symbol']} - {result['setup']}"):
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("Price", result['price'], result['change'])
                    
                    with col2:
                        st.metric("Volume", result['volume'])
                    
                    with col3:
                        st.metric("RSI", result['rsi'])
                    
                    with col4:
                        signal_color = "🟢" if result['signal'] == "Bullish" else "🟡" if result['signal'] == "Watch" else "🔴"
                        st.metric("Signal", f"{signal_color} {result['signal']}")
                    
                    st.write(f"**Setup Type:** {result['setup']}")
                    
                    # Additional details based on setup type
                    if 'resistance_level' in result:
                        st.write(f"**Resistance Level:** ₹{result['resistance_level']:,.2f}")
                    if 'support_level' in result:
                        st.write(f"**Support Level:** ₹{result['support_level']:,.2f}")
                    if 'trend_strength' in result:
                        st.write(f"**Trend Strength:** {result['trend_strength']}")
                    if 'momentum' in result:
                        st.write(f"**Price Momentum:** {result['momentum']}")
                    
                    # Signal strength indicator
                    signal_strength = result.get('signal_strength', 0)
                    if signal_strength > 0:
                        st.progress(min(signal_strength / 10, 1.0), f"Signal Strength: {signal_strength:.1f}/10")
                    
                    if result['signal'] == "Bullish":
                        st.success("✅ Consider for long position")
                    elif result['signal'] == "Bearish":
                        st.error("🔻 Consider for short position")
                    else:
                        st.info("👁️ Monitor for development")
        else:
            st.warning("No stocks found matching the current criteria. Try adjusting the filters.")
    
    # Educational note
    st.markdown("### 📝 Scanner Usage Tips")
    st.markdown("""
    **Best Practices:**
    - Run scans after market hours for next day preparation
    - Combine multiple criteria for higher probability setups
    - Always verify signals manually before trading
    - Use paper trading to test scanner effectiveness
    - Adjust criteria based on market conditions
    
    **Remember:** Scanners identify potential opportunities - always do your own analysis!
    """)
