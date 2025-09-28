import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np

def show_education_content():
    """Main education and learning center"""
    st.header("📚 Trading Education Center")
    
    # Navigation tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🎓 Basics",
        "📊 Technical Analysis", 
        "💡 Strategies",
        "🧠 Psychology",
        "🎯 Roadmap"
    ])
    
    with tab1:
        show_trading_basics()
    
    with tab2:
        show_technical_analysis_education()
    
    with tab3:
        show_strategies_education()
    
    with tab4:
        show_trading_psychology()
    
    with tab5:
        show_learning_roadmap()

def show_trading_basics():
    """Basic trading concepts and terminology"""
    st.subheader("🎓 Trading Basics")
    
    # Introduction
    st.markdown("""
    ### Welcome to Stock Market Trading! 🚀
    
    Trading involves buying and selling stocks to profit from price movements. 
    Before diving into complex strategies, it's crucial to understand the fundamentals.
    """)
    
    # Basic concepts tabs
    concept_tabs = st.tabs([
        "📈 Market Basics",
        "💰 Order Types",
        "⏰ Market Sessions", 
        "📊 Key Terms",
        "⚖️ Risk Management"
    ])
    
    with concept_tabs[0]:
        show_market_basics()
    
    with concept_tabs[1]:
        show_order_types()
    
    with concept_tabs[2]:
        show_market_sessions()
    
    with concept_tabs[3]:
        show_key_terms()
    
    with concept_tabs[4]:
        show_risk_management_basics()

def show_market_basics():
    """Market fundamentals"""
    st.markdown("### 📈 Stock Market Basics")
    
    st.info("""
    **What is the Stock Market?**
    
    The stock market is where shares of publicly traded companies are bought and sold. 
    In India, the main exchanges are NSE (National Stock Exchange) and BSE (Bombay Stock Exchange).
    """)
    
    # Market participants
    st.markdown("#### 👥 Market Participants")
    
    participants = {
        "🏦 Institutional Investors": "Mutual funds, insurance companies, pension funds",
        "🏢 Retail Investors": "Individual traders and investors like you",
        "🎯 Day Traders": "Buy and sell within the same day",
        "📈 Swing Traders": "Hold positions for days to weeks",
        "💎 Long-term Investors": "Hold positions for months to years",
        "🏛️ Market Makers": "Provide liquidity by constantly buying and selling"
    }
    
    for participant, description in participants.items():
        st.write(f"**{participant}:** {description}")
    
    # Market indices
    st.markdown("#### 📊 Major Indian Indices")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("""
        **NIFTY 50**
        - Top 50 companies by market cap
        - Benchmark index for NSE
        - Represents ~60% of total market cap
        """)
    
    with col2:
        st.info("""
        **SENSEX**
        - Top 30 companies on BSE
        - Oldest index in India
        - Represents major sectors
        """)
    
    # How prices move
    st.markdown("#### 📈 How Stock Prices Move")
    
    st.write("""
    Stock prices are determined by **supply and demand**:
    
    - **More buyers than sellers** → Price goes UP ⬆️
    - **More sellers than buyers** → Price goes DOWN ⬇️
    - **Equal buyers and sellers** → Price stays STABLE ➡️
    
    Factors affecting supply and demand:
    - Company earnings and news
    - Economic conditions
    - Market sentiment
    - Global events
    - Sector trends
    """)

def show_order_types():
    """Different types of orders"""
    st.markdown("### 💰 Order Types")
    
    st.markdown("Understanding order types is crucial for executing trades effectively.")
    
    # Basic order types
    basic_orders = {
        "Market Order": {
            "description": "Buy/sell immediately at current market price",
            "pros": ["Guaranteed execution", "Fast"],
            "cons": ["Price uncertainty", "May get poor price in volatile markets"],
            "when_to_use": "When you want immediate execution"
        },
        "Limit Order": {
            "description": "Buy/sell only at specified price or better",
            "pros": ["Price control", "Better execution price"],
            "cons": ["May not execute", "Can miss opportunities"],
            "when_to_use": "When you have a target price in mind"
        },
        "Stop Loss Order": {
            "description": "Sell when price falls to specified level",
            "pros": ["Limits losses", "Automatic execution"],
            "cons": ["May trigger on temporary dips", "Not guaranteed price"],
            "when_to_use": "To protect against major losses"
        }
    }
    
    for order_type, details in basic_orders.items():
        with st.expander(f"📋 {order_type}"):
            st.write(f"**Description:** {details['description']}")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.success("**Pros:**")
                for pro in details['pros']:
                    st.write(f"✅ {pro}")
            
            with col2:
                st.warning("**Cons:**")
                for con in details['cons']:
                    st.write(f"⚠️ {con}")
            
            st.info(f"**When to use:** {details['when_to_use']}")
    
    # Advanced order types
    st.markdown("#### 🔧 Advanced Order Types")
    
    advanced_orders = {
        "Stop Loss Limit": "Combines stop loss with limit order",
        "Bracket Order": "Combines target and stop loss in one order",
        "Cover Order": "Market order with mandatory stop loss",
        "After Market Order (AMO)": "Place orders outside market hours"
    }
    
    for order, description in advanced_orders.items():
        st.write(f"**{order}:** {description}")

def show_market_sessions():
    """Market timing and sessions"""
    st.markdown("### ⏰ Market Sessions")
    
    # Indian market timings
    st.info("""
    **Indian Stock Market Timings**
    
    📅 **Trading Days:** Monday to Friday (Excluding holidays)
    ⏰ **Market Hours:** 9:15 AM to 3:30 PM IST
    """)
    
    # Session breakdown
    sessions = {
        "Pre-Market (9:00 - 9:15 AM)": {
            "activity": "Order collection, no trades executed",
            "purpose": "Price discovery for opening"
        },
        "Opening Bell (9:15 AM)": {
            "activity": "Market opens, active trading begins",
            "purpose": "First trades based on pre-market orders"
        },
        "Regular Session (9:15 AM - 3:30 PM)": {
            "activity": "Normal trading hours",
            "purpose": "Main trading session with highest liquidity"
        },
        "Closing Bell (3:30 PM)": {
            "activity": "Regular trading ends",
            "purpose": "Final prices determined"
        },
        "Post-Market (3:40 - 4:00 PM)": {
            "activity": "Limited trading allowed",
            "purpose": "Extended trading for certain orders"
        }
    }
    
    for session, details in sessions.items():
        with st.expander(f"🕐 {session}"):
            st.write(f"**Activity:** {details['activity']}")
            st.write(f"**Purpose:** {details['purpose']}")
    
    # Best times to trade
    st.markdown("#### 🎯 Best Times to Trade")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.success("""
        **High Activity Periods:**
        - First 30 minutes (9:15-9:45 AM)
        - Last 30 minutes (3:00-3:30 PM)
        - News announcement times
        """)
    
    with col2:
        st.warning("""
        **Lower Activity Periods:**
        - Lunch time (12:00-1:00 PM)
        - Mid-afternoon (2:00-2:30 PM)
        - Fridays (often lower volume)
        """)

def show_key_terms():
    """Important trading terminology"""
    st.markdown("### 📊 Key Trading Terms")
    
    # Organize terms by category
    term_categories = {
        "💹 Price & Volume": {
            "Bid Price": "Highest price a buyer is willing to pay",
            "Ask Price": "Lowest price a seller is willing to accept",
            "Spread": "Difference between bid and ask price",
            "Volume": "Number of shares traded",
            "Liquidity": "How easily a stock can be bought/sold"
        },
        "📈 Market Movements": {
            "Bull Market": "Market with rising prices",
            "Bear Market": "Market with falling prices",
            "Volatility": "Degree of price fluctuation",
            "Gap": "Price difference between close and next open",
            "Breakout": "Price moving above resistance or below support"
        },
        "💰 Financial Metrics": {
            "Market Cap": "Total value of company's shares",
            "P/E Ratio": "Price to Earnings ratio",
            "Dividend": "Company's profit shared with shareholders",
            "Beta": "Measure of stock's volatility vs market",
            "52-Week High/Low": "Highest/lowest price in past year"
        },
        "⚖️ Risk & Return": {
            "Stop Loss": "Predetermined exit point to limit losses",
            "Take Profit": "Predetermined exit point to secure gains",
            "Risk-Reward Ratio": "Potential profit vs potential loss",
            "Drawdown": "Peak-to-trough decline in portfolio value",
            "Diversification": "Spreading investments across different assets"
        }
    }
    
    for category, terms in term_categories.items():
        with st.expander(f"{category}"):
            for term, definition in terms.items():
                st.write(f"**{term}:** {definition}")

def show_risk_management_basics():
    """Basic risk management principles"""
    st.markdown("### ⚖️ Risk Management Fundamentals")
    
    st.warning("""
    **⚠️ Important:** Risk management is the most crucial aspect of trading. 
    Even the best strategies are useless without proper risk control.
    """)
    
    # Core principles
    st.markdown("#### 🎯 Core Risk Management Principles")
    
    principles = {
        "1️⃣ Never Risk More Than You Can Afford to Lose": "Only trade with money you can completely lose without affecting your lifestyle",
        "2️⃣ Position Sizing": "Don't put all eggs in one basket - limit position sizes",
        "3️⃣ Stop Losses": "Always have an exit plan before entering a trade",
        "4️⃣ Risk-Reward Ratio": "Aim for at least 1:2 ratio (risk ₹1 to make ₹2)",
        "5️⃣ Diversification": "Spread risk across different stocks and sectors",
        "6️⃣ Emotional Control": "Don't let fear or greed drive your decisions"
    }
    
    for principle, explanation in principles.items():
        st.info(f"**{principle}:** {explanation}")
    
    # Position sizing example
    st.markdown("#### 💡 Position Sizing Example")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **Conservative Approach:**
        - Portfolio: ₹1,00,000
        - Risk per trade: 2% = ₹2,000
        - If stop loss is 5% below entry
        - Maximum position: ₹40,000
        """)
    
    with col2:
        st.markdown("""
        **Calculation:**
        - Risk amount ÷ Stop loss % = Position size
        - ₹2,000 ÷ 5% = ₹40,000
        - This limits your loss to ₹2,000 per trade
        """)
    
    # Interactive risk calculator
    st.markdown("#### 🧮 Risk Calculator")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        portfolio_value = st.number_input("Portfolio Value (₹)", value=100000, min_value=1000)
        risk_per_trade = st.slider("Risk per Trade (%)", min_value=0.5, max_value=5.0, value=2.0, step=0.5)
    
    with col2:
        entry_price = st.number_input("Entry Price (₹)", value=100.0, min_value=1.0)
        stop_loss_price = st.number_input("Stop Loss Price (₹)", value=95.0, min_value=1.0)
    
    with col3:
        risk_amount = portfolio_value * (risk_per_trade / 100)
        price_risk = abs(entry_price - stop_loss_price)
        price_risk_pct = (price_risk / entry_price) * 100
        
        if price_risk_pct > 0:
            max_position = risk_amount / (price_risk_pct / 100)
            max_shares = int(max_position / entry_price)
            
            st.metric("Risk Amount", f"₹{risk_amount:,.0f}")
            st.metric("Max Position", f"₹{max_position:,.0f}")
            st.metric("Max Shares", f"{max_shares:,}")

def show_technical_analysis_education():
    """Technical analysis education"""
    st.subheader("📊 Technical Analysis Education")
    
    st.markdown("""
    Technical analysis involves studying price charts and patterns to predict future price movements.
    It's based on the belief that all information is reflected in the price.
    """)
    
    # Technical analysis tabs
    ta_tabs = st.tabs([
        "📈 Chart Types",
        "📊 Indicators", 
        "🎯 Support & Resistance",
        "📐 Patterns",
        "📈 Trends"
    ])
    
    with ta_tabs[0]:
        show_chart_types_education()
    
    with ta_tabs[1]:
        show_indicators_education()
    
    with ta_tabs[2]:
        show_support_resistance_education()
    
    with ta_tabs[3]:
        show_patterns_education()
    
    with ta_tabs[4]:
        show_trends_education()

def show_chart_types_education():
    """Chart types explanation"""
    st.markdown("### 📈 Chart Types")
    
    # Line chart
    st.markdown("#### 📈 Line Chart")
    st.write("Connects closing prices over time. Simple but limited information.")
    
    # Create sample line chart
    dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
    np.random.seed(42)
    prices = 100 + np.cumsum(np.random.randn(30) * 0.5)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=dates, y=prices, mode='lines', name='Price', line=dict(color='blue')))
    fig.update_layout(title="Line Chart Example", height=300)
    st.plotly_chart(fig, use_container_width=True)
    
    # Candlestick chart
    st.markdown("#### 🕯️ Candlestick Chart")
    st.write("Shows open, high, low, and close prices. Most popular for trading.")
    
    # Create sample candlestick data
    ohlc_data = []
    current_price = 100
    for i in range(15):
        open_price = current_price
        change = np.random.randn() * 2
        close_price = open_price + change
        high_price = max(open_price, close_price) + abs(np.random.randn() * 1)
        low_price = min(open_price, close_price) - abs(np.random.randn() * 1)
        
        ohlc_data.append({
            'Date': dates[i],
            'Open': open_price,
            'High': high_price,
            'Low': low_price,
            'Close': close_price
        })
        current_price = close_price
    
    ohlc_df = pd.DataFrame(ohlc_data)
    
    fig = go.Figure(data=go.Candlestick(
        x=ohlc_df['Date'],
        open=ohlc_df['Open'],
        high=ohlc_df['High'],
        low=ohlc_df['Low'],
        close=ohlc_df['Close']
    ))
    fig.update_layout(title="Candlestick Chart Example", height=300, xaxis_rangeslider_visible=False)
    st.plotly_chart(fig, use_container_width=True)
    
    # Candlestick interpretation
    st.markdown("#### 🕯️ Reading Candlesticks")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.success("""
        **Bullish (Green) Candle:**
        - Close > Open
        - Buying pressure
        - Optimistic sentiment
        """)
    
    with col2:
        st.error("""
        **Bearish (Red) Candle:**
        - Close < Open  
        - Selling pressure
        - Pessimistic sentiment
        """)
    
    # Candle components
    st.info("""
    **Candle Components:**
    - **Body:** Area between open and close
    - **Upper Shadow:** Line from body to high
    - **Lower Shadow:** Line from body to low
    - **Large Body:** Strong momentum
    - **Small Body:** Indecision
    - **Long Shadows:** Rejection of higher/lower prices
    """)

def show_indicators_education():
    """Technical indicators explanation"""
    st.markdown("### 📊 Technical Indicators")
    
    indicator_categories = {
        "📈 Trend Indicators": {
            "Moving Averages": "Average price over specific period - shows trend direction",
            "MACD": "Moving Average Convergence Divergence - momentum and trend",
            "ADX": "Average Directional Index - trend strength"
        },
        "⚡ Momentum Indicators": {
            "RSI": "Relative Strength Index - overbought/oversold conditions",
            "Stochastic": "Compares closing price to price range",
            "ROC": "Rate of Change - price momentum"
        },
        "🌊 Volatility Indicators": {
            "Bollinger Bands": "Price channels based on standard deviation",
            "ATR": "Average True Range - volatility measurement",
            "VIX": "Volatility Index - market fear gauge"
        },
        "📊 Volume Indicators": {
            "OBV": "On Balance Volume - volume and price relationship",
            "Volume MA": "Moving average of volume",
            "VWAP": "Volume Weighted Average Price"
        }
    }
    
    for category, indicators in indicator_categories.items():
        with st.expander(f"{category}"):
            for indicator, description in indicators.items():
                st.write(f"**{indicator}:** {description}")
    
    # RSI example
    st.markdown("#### 📊 RSI Example")
    
    # Generate sample RSI data
    dates = pd.date_range(start='2024-01-01', periods=50, freq='D')
    prices = 100 + np.cumsum(np.random.randn(50) * 0.8)
    
    # Calculate simple RSI approximation
    gains = []
    losses = []
    rsi_values = []
    
    for i in range(1, len(prices)):
        change = prices[i] - prices[i-1]
        if change > 0:
            gains.append(change)
            losses.append(0)
        else:
            gains.append(0)
            losses.append(abs(change))
        
        if i >= 14:
            avg_gain = np.mean(gains[-14:])
            avg_loss = np.mean(losses[-14:])
            rs = avg_gain / avg_loss if avg_loss != 0 else 100
            rsi = 100 - (100 / (1 + rs))
            rsi_values.append(rsi)
        else:
            rsi_values.append(50)  # Neutral
    
    # Plot RSI
    from plotly.subplots import make_subplots
    fig = make_subplots(rows=2, cols=1, shared_xaxis=True, 
                        subplot_titles=('Price', 'RSI'),
                        row_heights=[0.7, 0.3])
    
    fig.add_trace(go.Scatter(x=dates, y=prices, name='Price'), row=1, col=1)
    fig.add_trace(go.Scatter(x=dates[1:], y=rsi_values, name='RSI', line=dict(color='purple')), row=2, col=1)
    
    fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
    
    fig.update_layout(height=500, title="RSI Indicator Example")
    st.plotly_chart(fig, use_container_width=True)
    
    st.info("""
    **RSI Interpretation:**
    - RSI > 70: Potentially overbought (sell signal)
    - RSI < 30: Potentially oversold (buy signal)
    - RSI around 50: Neutral momentum
    """)

def show_support_resistance_education():
    """Support and resistance concepts"""
    st.markdown("### 🎯 Support & Resistance")
    
    st.info("""
    **Support and Resistance are the foundation of technical analysis:**
    
    - **Support:** Price level where buying interest emerges (floor)
    - **Resistance:** Price level where selling interest emerges (ceiling)
    """)
    
    # Visual example
    st.markdown("#### 📊 Visual Example")
    
    # Create sample data with clear support/resistance
    dates = pd.date_range(start='2024-01-01', periods=60, freq='D')
    np.random.seed(123)
    
    # Create price movement with clear levels
    base_prices = []
    current_price = 100
    
    for i in range(60):
        # Add some bounce off support (95) and resistance (105)
        if current_price <= 96:
            change = abs(np.random.randn() * 0.5)  # Bounce up from support
        elif current_price >= 104:
            change = -abs(np.random.randn() * 0.5)  # Bounce down from resistance
        else:
            change = np.random.randn() * 0.8
        
        current_price += change
        current_price = max(92, min(108, current_price))  # Keep in range
        base_prices.append(current_price)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=dates, y=base_prices, mode='lines', name='Price', line=dict(color='blue')))
    
    # Add support and resistance lines
    fig.add_hline(y=95, line_dash="solid", line_color="green", line_width=2, 
                  annotation_text="Support Level", annotation_position="left")
    fig.add_hline(y=105, line_dash="solid", line_color="red", line_width=2,
                  annotation_text="Resistance Level", annotation_position="right")
    
    fig.update_layout(title="Support & Resistance Example", height=400)
    st.plotly_chart(fig, use_container_width=True)
    
    # Key concepts
    st.markdown("#### 🔑 Key Concepts")
    
    concepts = {
        "Role Reversal": "Support becomes resistance when broken, and vice versa",
        "Strength": "More tests = stronger level",
        "Volume": "High volume at levels increases significance",
        "Time Frame": "Levels on higher timeframes are more significant",
        "Round Numbers": "Psychological levels (₹100, ₹500, etc.) often act as S&R"
    }
    
    for concept, explanation in concepts.items():
        st.write(f"**{concept}:** {explanation}")
    
    # Trading with S&R
    st.markdown("#### 💡 Trading with Support & Resistance")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.success("""
        **Buy Signals:**
        - Bounce off strong support
        - Breakout above resistance
        - Pullback to broken resistance (now support)
        """)
    
    with col2:
        st.error("""
        **Sell Signals:**
        - Rejection at strong resistance
        - Breakdown below support
        - Pullback to broken support (now resistance)
        """)

def show_patterns_education():
    """Chart patterns education"""
    st.markdown("### 📐 Chart Patterns")
    
    st.info("""
    Chart patterns are formations created by price movements that tend to repeat over time.
    They help predict future price direction based on historical behavior.
    """)
    
    # Pattern categories
    pattern_tabs = st.tabs(["🔄 Reversal", "➡️ Continuation", "📐 Triangle"])
    
    with pattern_tabs[0]:
        show_reversal_patterns_education()
    
    with pattern_tabs[1]:
        show_continuation_patterns_education()
    
    with pattern_tabs[2]:
        show_triangle_patterns_education()

def show_reversal_patterns_education():
    """Reversal patterns"""
    st.markdown("#### 🔄 Reversal Patterns")
    
    st.write("These patterns signal potential trend reversals.")
    
    patterns = {
        "Head and Shoulders": {
            "signal": "Bearish reversal",
            "description": "Three peaks with middle peak highest",
            "target": "Neckline to head distance projected down",
            "reliability": "High"
        },
        "Double Top": {
            "signal": "Bearish reversal", 
            "description": "Two peaks at similar levels",
            "target": "Distance between peaks and valley",
            "reliability": "Medium"
        },
        "Double Bottom": {
            "signal": "Bullish reversal",
            "description": "Two troughs at similar levels", 
            "target": "Distance between troughs and peak",
            "reliability": "Medium"
        }
    }
    
    for pattern, details in patterns.items():
        with st.expander(f"📊 {pattern}"):
            st.write(f"**Signal:** {details['signal']}")
            st.write(f"**Description:** {details['description']}")
            st.write(f"**Price Target:** {details['target']}")
            st.write(f"**Reliability:** {details['reliability']}")

def show_continuation_patterns_education():
    """Continuation patterns"""
    st.markdown("#### ➡️ Continuation Patterns")
    
    st.write("These patterns suggest the current trend will continue.")
    
    patterns = {
        "Flag": {
            "signal": "Trend continuation",
            "description": "Brief consolidation after strong move",
            "duration": "1-3 weeks",
            "volume": "Decreases during formation"
        },
        "Pennant": {
            "signal": "Trend continuation",
            "description": "Triangular consolidation after strong move",
            "duration": "1-3 weeks", 
            "volume": "Decreases during formation"
        },
        "Rectangle": {
            "signal": "Direction of breakout",
            "description": "Horizontal trading range",
            "duration": "Several weeks to months",
            "volume": "Variable"
        }
    }
    
    for pattern, details in patterns.items():
        with st.expander(f"📊 {pattern}"):
            for key, value in details.items():
                st.write(f"**{key.title()}:** {value}")

def show_triangle_patterns_education():
    """Triangle patterns"""
    st.markdown("#### 📐 Triangle Patterns")
    
    st.write("Triangles show converging trend lines and often precede significant moves.")
    
    # Create visual examples
    fig = make_subplots(rows=3, cols=1, 
                        subplot_titles=('Ascending Triangle', 'Descending Triangle', 'Symmetrical Triangle'))
    
    # Sample data for triangles
    x = list(range(20))
    
    # Ascending triangle
    highs1 = [105] * 20  # Flat resistance
    lows1 = [95 + i * 0.3 for i in x]  # Rising support
    fig.add_trace(go.Scatter(x=x, y=highs1, mode='lines', name='Resistance', line=dict(color='red')), row=1, col=1)
    fig.add_trace(go.Scatter(x=x, y=lows1, mode='lines', name='Support', line=dict(color='green')), row=1, col=1)
    
    # Descending triangle  
    highs2 = [105 - i * 0.3 for i in x]  # Declining resistance
    lows2 = [95] * 20  # Flat support
    fig.add_trace(go.Scatter(x=x, y=highs2, mode='lines', name='Resistance', line=dict(color='red'), showlegend=False), row=2, col=1)
    fig.add_trace(go.Scatter(x=x, y=lows2, mode='lines', name='Support', line=dict(color='green'), showlegend=False), row=2, col=1)
    
    # Symmetrical triangle
    highs3 = [105 - i * 0.2 for i in x]  # Declining resistance
    lows3 = [95 + i * 0.2 for i in x]   # Rising support
    fig.add_trace(go.Scatter(x=x, y=highs3, mode='lines', name='Resistance', line=dict(color='red'), showlegend=False), row=3, col=1)
    fig.add_trace(go.Scatter(x=x, y=lows3, mode='lines', name='Support', line=dict(color='green'), showlegend=False), row=3, col=1)
    
    fig.update_layout(height=600, title="Triangle Pattern Examples")
    st.plotly_chart(fig, use_container_width=True)
    
    # Triangle characteristics
    triangle_info = {
        "Ascending Triangle": "Usually bullish - horizontal resistance, rising support",
        "Descending Triangle": "Usually bearish - horizontal support, declining resistance", 
        "Symmetrical Triangle": "Neutral - can break either direction"
    }
    
    for triangle, info in triangle_info.items():
        st.write(f"**{triangle}:** {info}")

def show_trends_education():
    """Trend analysis education"""
    st.markdown("### 📈 Trend Analysis")
    
    st.info("""
    **"The trend is your friend"** - One of the most important trading principles.
    Understanding trends helps you trade in the direction of the market.
    """)
    
    # Trend types
    st.markdown("#### 📊 Types of Trends")
    
    # Create trend examples
    fig = make_subplots(rows=3, cols=1,
                        subplot_titles=('Uptrend', 'Downtrend', 'Sideways Trend'))
    
    x = list(range(30))
    
    # Uptrend
    uptrend = [100 + i * 0.5 + np.random.randn() * 2 for i in x]
    fig.add_trace(go.Scatter(x=x, y=uptrend, mode='lines', name='Uptrend', line=dict(color='green')), row=1, col=1)
    
    # Downtrend
    downtrend = [115 - i * 0.5 + np.random.randn() * 2 for i in x]
    fig.add_trace(go.Scatter(x=x, y=downtrend, mode='lines', name='Downtrend', line=dict(color='red')), row=2, col=1)
    
    # Sideways
    sideways = [100 + np.random.randn() * 3 for i in x]
    fig.add_trace(go.Scatter(x=x, y=sideways, mode='lines', name='Sideways', line=dict(color='blue')), row=3, col=1)
    
    fig.update_layout(height=600, title="Trend Types")
    st.plotly_chart(fig, use_container_width=True)
    
    # Trend characteristics
    trend_info = {
        "🟢 Uptrend": "Higher highs and higher lows - bullish market",
        "🔴 Downtrend": "Lower highs and lower lows - bearish market",
        "🔵 Sideways": "Horizontal movement - range-bound market"
    }
    
    for trend, description in trend_info.items():
        st.write(f"**{trend}:** {description}")
    
    # Trading with trends
    st.markdown("#### 💡 Trading with Trends")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.success("""
        **Trend Following Rules:**
        - Buy in uptrends, sell in downtrends
        - Wait for pullbacks to enter
        - Use moving averages for trend confirmation
        - Higher timeframe trends are stronger
        """)
    
    with col2:
        st.warning("""
        **Trend Reversal Signals:**
        - Break of trend line
        - Lower high in uptrend
        - Higher low in downtrend
        - Divergence with indicators
        """)

def show_strategies_education():
    """Trading strategies education"""
    st.subheader("💡 Trading Strategies")
    
    st.markdown("""
    A trading strategy is a systematic approach to buying and selling stocks.
    Different strategies work better in different market conditions.
    """)
    
    # Strategy categories
    strategy_tabs = st.tabs([
        "📈 Trend Following",
        "🔄 Mean Reversion", 
        "🚀 Momentum",
        "📊 Scalping",
        "⏰ Swing Trading"
    ])
    
    with strategy_tabs[0]:
        show_trend_following_strategies()
    
    with strategy_tabs[1]:
        show_mean_reversion_strategies()
    
    with strategy_tabs[2]:
        show_momentum_strategies()
    
    with strategy_tabs[3]:
        show_scalping_strategies()
    
    with strategy_tabs[4]:
        show_swing_trading_strategies()

def show_trend_following_strategies():
    """Trend following strategies"""
    st.markdown("### 📈 Trend Following Strategies")
    
    st.info("Trend following strategies aim to profit from sustained directional moves in price.")
    
    strategies = {
        "Moving Average Crossover": {
            "concept": "Buy when fast MA crosses above slow MA",
            "pros": ["Simple to understand", "Works in trending markets", "Clear signals"],
            "cons": ["Lagging signals", "Whipsaws in choppy markets", "Late entries"],
            "best_for": "Strong trending markets"
        },
        "Breakout Trading": {
            "concept": "Buy when price breaks above resistance with volume",
            "pros": ["Early entry in trends", "High profit potential", "Clear risk levels"],
            "cons": ["False breakouts", "Requires quick execution", "High volatility"],
            "best_for": "Volatile markets with clear levels"
        },
        "Trend Line Trading": {
            "concept": "Buy at rising trend line support in uptrends",
            "pros": ["Dynamic support/resistance", "Good risk-reward", "Visual clarity"],
            "cons": ["Subjective line drawing", "Trend lines break", "Requires practice"],
            "best_for": "Clear trending markets"
        }
    }
    
    for strategy, details in strategies.items():
        with st.expander(f"📊 {strategy}"):
            st.write(f"**Concept:** {details['concept']}")
            st.write(f"**Best for:** {details['best_for']}")
            
            col1, col2 = st.columns(2)
            with col1:
                st.success("**Pros:**")
                for pro in details['pros']:
                    st.write(f"✅ {pro}")
            
            with col2:
                st.warning("**Cons:**")
                for con in details['cons']:
                    st.write(f"⚠️ {con}")

def show_mean_reversion_strategies():
    """Mean reversion strategies"""
    st.markdown("### 🔄 Mean Reversion Strategies")
    
    st.info("Mean reversion strategies assume prices will return to their average over time.")
    
    strategies = {
        "RSI Oversold/Overbought": {
            "concept": "Buy when RSI < 30, sell when RSI > 70",
            "timeframe": "Works best in ranging markets",
            "risk": "Can stay oversold/overbought longer than expected"
        },
        "Bollinger Band Bounce": {
            "concept": "Buy at lower band, sell at upper band",
            "timeframe": "Works in non-trending markets", 
            "risk": "Bands can expand during strong trends"
        },
        "Support/Resistance Bounce": {
            "concept": "Buy at support, sell at resistance",
            "timeframe": "Works in range-bound markets",
            "risk": "Levels can break leading to losses"
        }
    }
    
    for strategy, details in strategies.items():
        with st.expander(f"📊 {strategy}"):
            for key, value in details.items():
                st.write(f"**{key.title()}:** {value}")

def show_momentum_strategies():
    """Momentum trading strategies"""
    st.markdown("### 🚀 Momentum Strategies")
    
    st.warning("⚠️ Momentum strategies are high-risk, high-reward approaches requiring quick decisions.")
    
    strategies = {
        "Gap Trading": {
            "description": "Trade stocks that gap significantly at market open",
            "execution": "Enter on pullback (gap up) or bounce (gap down)",
            "risk_level": "Very High",
            "time_horizon": "Intraday"
        },
        "News-Based Trading": {
            "description": "Trade on significant news events and earnings",
            "execution": "Enter on initial momentum with volume confirmation",
            "risk_level": "Very High",
            "time_horizon": "Minutes to hours"
        },
        "Volume Breakouts": {
            "description": "Trade breakouts confirmed by unusual volume",
            "execution": "Enter on breakout with 2x+ average volume",
            "risk_level": "High",
            "time_horizon": "Intraday to swing"
        }
    }
    
    for strategy, details in strategies.items():
        with st.expander(f"📊 {strategy}"):
            for key, value in details.items():
                st.write(f"**{key.replace('_', ' ').title()}:** {value}")
            
            if details.get('risk_level') in ['High', 'Very High']:
                st.error("⚠️ HIGH RISK - Use small position sizes and strict stops!")

def show_scalping_strategies():
    """Scalping strategies"""
    st.markdown("### ⚡ Scalping Strategies")
    
    st.warning("""
    ⚠️ **Important:** Scalping requires:
    - Very fast execution
    - Low brokerage costs
    - High focus and discipline
    - Significant time commitment
    """)
    
    st.info("Scalping involves making many small trades throughout the day to capture small price movements.")
    
    scalping_tips = {
        "Time Management": "Focus during high-volume periods (9:15-10:00 AM, 3:00-3:30 PM)",
        "Stock Selection": "Choose highly liquid stocks with tight spreads",
        "Position Sizing": "Use smaller positions to manage risk",
        "Quick Exits": "Take profits quickly, don't let winners turn into losers",
        "Technology": "Use fast internet and reliable trading platform"
    }
    
    for tip, description in scalping_tips.items():
        st.write(f"**{tip}:** {description}")

def show_swing_trading_strategies():
    """Swing trading strategies"""
    st.markdown("### ⏰ Swing Trading Strategies")
    
    st.info("Swing trading involves holding positions for days to weeks to capture medium-term price swings.")
    
    swing_strategies = {
        "Support/Resistance Swings": {
            "approach": "Buy near support, sell near resistance",
            "holding_period": "3-10 days",
            "analysis": "Daily charts, key levels"
        },
        "Trend Pullback Trading": {
            "approach": "Buy pullbacks in uptrends",
            "holding_period": "5-15 days", 
            "analysis": "Weekly trend, daily entry"
        },
        "Pattern-Based Swings": {
            "approach": "Trade chart pattern breakouts",
            "holding_period": "1-4 weeks",
            "analysis": "Daily/weekly patterns"
        }
    }
    
    for strategy, details in swing_strategies.items():
        with st.expander(f"📊 {strategy}"):
            for key, value in details.items():
                st.write(f"**{key.replace('_', ' ').title()}:** {value}")

def show_trading_psychology():
    """Trading psychology and mindset"""
    st.subheader("🧠 Trading Psychology")
    
    st.warning("""
    **90% of trading success is mental!**
    
    Technical analysis and strategies are only 10% of the equation. 
    Managing emotions and maintaining discipline separates winners from losers.
    """)
    
    # Psychology topics
    psych_tabs = st.tabs([
        "😨 Fear & Greed",
        "🎯 Discipline", 
        "💪 Confidence",
        "📚 Learning",
        "🧘 Mindfulness"
    ])
    
    with psych_tabs[0]:
        show_fear_greed()
    
    with psych_tabs[1]:
        show_discipline()
    
    with psych_tabs[2]:
        show_confidence()
    
    with psych_tabs[3]:
        show_learning_mindset()
    
    with psych_tabs[4]:
        show_mindfulness()

def show_fear_greed():
    """Fear and greed in trading"""
    st.markdown("### 😨 Fear & Greed")
    
    st.info("Fear and greed are the two primary emotions that drive market movements and individual trading decisions.")
    
    # Fear
    st.markdown("#### 😨 Fear in Trading")
    
    fear_scenarios = {
        "Fear of Missing Out (FOMO)": "Jumping into trades without proper analysis",
        "Fear of Losing Money": "Exiting profitable trades too early",
        "Fear of Being Wrong": "Not taking valid setups due to past losses",
        "Fear of Large Losses": "Not using stop losses, hoping trades recover"
    }
    
    for fear_type, description in fear_scenarios.items():
        st.error(f"**{fear_type}:** {description}")
    
    # Greed
    st.markdown("#### 🤑 Greed in Trading")
    
    greed_scenarios = {
        "Profit Maximization": "Holding winners too long, letting them turn into losers",
        "Over-Trading": "Taking too many trades to increase profits",
        "Position Size Increase": "Risking too much on 'sure thing' trades",
        "Ignoring Risk Management": "Skipping stops to maximize potential gains"
    }
    
    for greed_type, description in greed_scenarios.items():
        st.error(f"**{greed_type}:** {description}")
    
    # Solutions
    st.markdown("#### 💡 Managing Fear & Greed")
    
    solutions = [
        "🎯 **Stick to Your Plan:** Pre-define entry, exit, and position size",
        "📊 **Use Stop Losses:** Limit downside regardless of emotions",
        "⏰ **Take Regular Breaks:** Step away when emotions run high", 
        "📝 **Keep a Trading Journal:** Review emotional decisions",
        "💰 **Risk Only What You Can Afford:** Reduces emotional attachment",
        "🧘 **Practice Mindfulness:** Stay present and objective"
    ]
    
    for solution in solutions:
        st.success(solution)

def show_discipline():
    """Trading discipline"""
    st.markdown("### 🎯 Trading Discipline")
    
    st.info("Discipline is the ability to stick to your trading plan even when emotions or market conditions tempt you to deviate.")
    
    # Components of discipline
    discipline_areas = {
        "📋 Plan Adherence": {
            "description": "Following your predetermined trading strategy",
            "tips": ["Write down your plan", "Review it daily", "Track deviations"]
        },
        "⏰ Time Management": {
            "description": "Trading only during optimal hours and timeframes",
            "tips": ["Set trading hours", "Avoid overtrading", "Take breaks"]
        },
        "💰 Risk Management": {
            "description": "Never risking more than planned per trade",
            "tips": ["Calculate position size first", "Set stops before entry", "Stick to risk limits"]
        },
        "📈 Trade Management": {
            "description": "Managing open positions according to plan",
            "tips": ["Move stops to breakeven", "Take partial profits", "Let winners run"]
        }
    }
    
    for area, details in discipline_areas.items():
        with st.expander(f"{area}"):
            st.write(f"**Description:** {details['description']}")
            st.write("**Tips:**")
            for tip in details['tips']:
                st.write(f"• {tip}")
    
    # Building discipline
    st.markdown("#### 🏗️ Building Trading Discipline")
    
    discipline_builders = [
        "📝 **Start Small:** Practice with small positions until discipline becomes habit",
        "📊 **Track Everything:** Record all trades and emotional states",
        "🎯 **Set Clear Rules:** Define exactly when to enter and exit",
        "⏰ **Practice Routine:** Same preparation process every trading day",
        "🚫 **Avoid Impulsive Trades:** Count to 10 before any unplanned trade",
        "💪 **Physical Exercise:** Regular exercise improves mental discipline"
    ]
    
    for builder in discipline_builders:
        st.info(builder)

def show_confidence():
    """Building trading confidence"""
    st.markdown("### 💪 Building Trading Confidence")
    
    st.info("Confidence in trading comes from competence, preparation, and experience. It's different from arrogance or overconfidence.")
    
    # Healthy vs unhealthy confidence
    col1, col2 = st.columns(2)
    
    with col1:
        st.success("""
        **Healthy Confidence:**
        - Based on proven track record
        - Acknowledges mistakes
        - Continues learning
        - Respects the market
        - Uses proper risk management
        """)
    
    with col2:
        st.error("""
        **Overconfidence (Dangerous):**
        - Based on lucky streaks
        - Ignores losses
        - Stops learning
        - Fights the market
        - Ignores risk management
        """)
    
    # Building confidence steps
    st.markdown("#### 🏗️ Steps to Build Confidence")
    
    confidence_steps = [
        "📚 **Education First:** Learn before you earn",
        "📊 **Paper Trading:** Practice without real money",
        "💰 **Start Small:** Build track record with small positions",
        "📝 **Document Success:** Keep record of winning trades and why they worked",
        "🔍 **Analyze Mistakes:** Learn from losses without dwelling on them",
        "🎯 **Set Realistic Goals:** Achievable targets build momentum",
        "👥 **Find Mentors:** Learn from experienced traders",
        "🧠 **Develop Process:** Confidence comes from repeatable processes"
    ]
    
    for step in confidence_steps:
        st.info(step)

def show_learning_mindset():
    """Learning and improvement mindset"""
    st.markdown("### 📚 Continuous Learning")
    
    st.info("The market is constantly evolving. Successful traders never stop learning and adapting.")
    
    # Growth mindset
    st.markdown("#### 🌱 Growth Mindset in Trading")
    
    mindset_comparison = {
        "Fixed Mindset": {
            "beliefs": ["I'm naturally good/bad at trading", "Losses mean I'm a failure", "I should know everything"],
            "behaviors": ["Avoids challenges", "Gives up quickly", "Ignores feedback"],
            "color": "error"
        },
        "Growth Mindset": {
            "beliefs": ["I can improve with practice", "Losses are learning opportunities", "I can develop skills"],
            "behaviors": ["Embraces challenges", "Persists through setbacks", "Learns from criticism"],
            "color": "success"
        }
    }
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.error("**❌ Fixed Mindset**")
        for belief in mindset_comparison["Fixed Mindset"]["beliefs"]:
            st.write(f"• {belief}")
        st.write("**Behaviors:**")
        for behavior in mindset_comparison["Fixed Mindset"]["behaviors"]:
            st.write(f"• {behavior}")
    
    with col2:
        st.success("**✅ Growth Mindset**")
        for belief in mindset_comparison["Growth Mindset"]["beliefs"]:
            st.write(f"• {belief}")
        st.write("**Behaviors:**")
        for behavior in mindset_comparison["Growth Mindset"]["behaviors"]:
            st.write(f"• {behavior}")
    
    # Learning resources
    st.markdown("#### 📚 Learning Resources")
    
    resources = {
        "📖 Books": ["Market Wizards", "Trading in the Zone", "Technical Analysis of Financial Markets"],
        "🎓 Courses": ["Online trading courses", "Webinars", "Trading simulators"],
        "👥 Communities": ["Trading forums", "Local trading groups", "Mentorship programs"],
        "📊 Practice": ["Paper trading", "Backtesting", "Market replay tools"],
        "📰 Market News": ["Financial newspapers", "Market analysis", "Economic calendars"]
    }
    
    for resource_type, examples in resources.items():
        with st.expander(f"{resource_type}"):
            for example in examples:
                st.write(f"• {example}")

def show_mindfulness():
    """Mindfulness in trading"""
    st.markdown("### 🧘 Mindfulness in Trading")
    
    st.info("Mindfulness helps traders stay present, objective, and emotionally balanced during trading.")
    
    # Benefits of mindfulness
    st.markdown("#### 🎯 Benefits for Traders")
    
    benefits = [
        "🧠 **Emotional Regulation:** Better control over fear and greed",
        "🎯 **Focus:** Improved concentration on market analysis",
        "⚖️ **Objectivity:** Less emotional attachment to trades",
        "🔍 **Awareness:** Better recognition of emotional states",
        "😌 **Stress Reduction:** Lower anxiety and pressure",
        "🎪 **Patience:** Ability to wait for quality setups"
    ]
    
    for benefit in benefits:
        st.success(benefit)
    
    # Mindfulness techniques
    st.markdown("#### 🧘 Practical Techniques")
    
    techniques = {
        "Pre-Trading Meditation": "5-10 minutes of breathing before market open",
        "Breathing Breaks": "Deep breaths between trades to reset emotions",
        "Body Scan": "Check for physical tension during stressful periods",
        "Thought Observation": "Notice emotional thoughts without acting on them",
        "Present Moment Awareness": "Focus on current market conditions, not past losses/wins"
    }
    
    for technique, description in techniques.items():
        st.info(f"**{technique}:** {description}")
    
    # Quick mindfulness exercise
    st.markdown("#### 🧘‍♂️ Quick Exercise")
    
    if st.button("🧘 Try 1-Minute Mindfulness"):
        st.info("""
        **1-Minute Trading Mindfulness:**
        
        1. **Breathe (20 seconds):** Take 4 deep breaths, focusing only on breathing
        2. **Body Check (20 seconds):** Notice any tension in shoulders, jaw, or hands
        3. **Mind Check (20 seconds):** Observe your current emotional state without judgment
        
        Now you're ready to make objective trading decisions! 🎯
        """)

def show_learning_roadmap():
    """Trading learning roadmap"""
    st.subheader("🎯 Learning Roadmap")
    
    st.markdown("""
    ### 🗺️ Your Trading Journey
    
    Every successful trader follows a learning path. Here's a structured roadmap to guide your development.
    """)
    
    # Progress tracking
    if 'learning_progress' not in st.session_state:
        st.session_state.learning_progress = {
            'beginner': {'completed': 0, 'total': 5},
            'intermediate': {'completed': 0, 'total': 6},
            'advanced': {'completed': 0, 'total': 5}
        }
    
    # Roadmap stages
    roadmap_tabs = st.tabs([
        "🌱 Beginner (0-3 months)",
        "📈 Intermediate (3-12 months)", 
        "🎯 Advanced (1+ years)",
        "🏆 Mastery Path"
    ])
    
    with roadmap_tabs[0]:
        show_beginner_roadmap()
    
    with roadmap_tabs[1]:
        show_intermediate_roadmap()
    
    with roadmap_tabs[2]:
        show_advanced_roadmap()
    
    with roadmap_tabs[3]:
        show_mastery_roadmap()

def show_beginner_roadmap():
    """Beginner learning path"""
    st.markdown("### 🌱 Beginner Level (0-3 months)")
    
    st.info("Focus on building a strong foundation. Don't rush into live trading!")
    
    beginner_tasks = [
        {
            "title": "📚 Learn Market Basics",
            "description": "Understand what stocks are, how markets work, and basic terminology",
            "duration": "Week 1-2",
            "resources": ["Market basics section", "Financial news websites", "Introductory books"],
            "checkpoint": "Can explain what a stock is and how prices are determined"
        },
        {
            "title": "📊 Chart Reading Fundamentals", 
            "description": "Learn to read candlestick charts and identify basic patterns",
            "duration": "Week 2-4",
            "resources": ["Chart types education", "Free charting platforms", "Pattern recognition"],
            "checkpoint": "Can read candlestick charts and identify basic patterns"
        },
        {
            "title": "⚖️ Risk Management",
            "description": "Understand position sizing, stop losses, and capital preservation",
            "duration": "Week 3-6",
            "resources": ["Risk management section", "Position sizing calculators"],
            "checkpoint": "Can calculate proper position size and stop loss levels"
        },
        {
            "title": "🎯 Paper Trading",
            "description": "Practice trading with virtual money for at least 2 months",
            "duration": "Week 4-12",
            "resources": ["Trading simulators", "Paper trading apps"],
            "checkpoint": "Profitable for 2 consecutive months in paper trading"
        },
        {
            "title": "📝 Trading Plan",
            "description": "Develop your first trading strategy and written plan",
            "duration": "Week 8-12",
            "resources": ["Strategy templates", "Trading plan examples"],
            "checkpoint": "Written trading plan with clear entry/exit rules"
        }
    ]
    
    progress = st.session_state.learning_progress['beginner']
    st.progress(progress['completed'] / progress['total'])
    st.write(f"Progress: {progress['completed']}/{progress['total']} completed")
    
    for i, task in enumerate(beginner_tasks):
        completed = st.checkbox(f"✅ {task['title']}", key=f"beginner_{i}")
        
        if completed and i < progress['total']:
            st.session_state.learning_progress['beginner']['completed'] = max(
                st.session_state.learning_progress['beginner']['completed'], i + 1
            )
        
        with st.expander(f"📋 {task['title']} Details"):
            st.write(f"**Description:** {task['description']}")
            st.write(f"**Duration:** {task['duration']}")
            st.write(f"**Checkpoint:** {task['checkpoint']}")
            st.write("**Resources:**")
            for resource in task['resources']:
                st.write(f"• {resource}")

def show_intermediate_roadmap():
    """Intermediate learning path"""
    st.markdown("### 📈 Intermediate Level (3-12 months)")
    
    st.info("Time to develop your skills and start live trading with small amounts.")
    
    intermediate_tasks = [
        {
            "title": "💰 Live Trading (Small)",
            "description": "Start with small real money positions (₹500-2000 per trade)",
            "duration": "Month 3-4",
            "focus": "Focus on execution and emotional control, not profits"
        },
        {
            "title": "📊 Advanced Technical Analysis",
            "description": "Master multiple indicators, chart patterns, and timeframe analysis",
            "duration": "Month 4-6", 
            "focus": "Learn RSI, MACD, Bollinger Bands, and complex patterns"
        },
        {
            "title": "🎯 Strategy Specialization",
            "description": "Choose and master 1-2 specific trading strategies",
            "duration": "Month 5-8",
            "focus": "Become expert in your chosen approach"
        },
        {
            "title": "📈 Market Analysis",
            "description": "Learn fundamental analysis and market correlation",
            "duration": "Month 6-9",
            "focus": "Understand economic indicators and sector analysis"
        },
        {
            "title": "💪 Psychology Mastery",
            "description": "Develop emotional control and trading discipline",
            "duration": "Month 7-12",
            "focus": "Consistent execution of trading plan"
        },
        {
            "title": "📊 Performance Analysis",
            "description": "Regular review and optimization of trading performance",
            "duration": "Ongoing",
            "focus": "Track metrics and continuously improve"
        }
    ]
    
    progress = st.session_state.learning_progress['intermediate']
    st.progress(progress['completed'] / progress['total'])
    st.write(f"Progress: {progress['completed']}/{progress['total']} completed")
    
    for i, task in enumerate(intermediate_tasks):
        completed = st.checkbox(f"✅ {task['title']}", key=f"intermediate_{i}")
        
        if completed and i < progress['total']:
            st.session_state.learning_progress['intermediate']['completed'] = max(
                st.session_state.learning_progress['intermediate']['completed'], i + 1
            )
        
        with st.expander(f"📋 {task['title']} Details"):
            st.write(f"**Description:** {task['description']}")
            st.write(f"**Duration:** {task['duration']}")
            st.write(f"**Focus:** {task['focus']}")

def show_advanced_roadmap():
    """Advanced learning path"""
    st.markdown("### 🎯 Advanced Level (1+ years)")
    
    st.info("Focus on consistency, advanced techniques, and potential specialization.")
    
    advanced_tasks = [
        {
            "title": "🔬 Strategy Development",
            "description": "Create and backtest your own unique trading strategies",
            "skills": ["Python/coding for backtesting", "Statistical analysis", "Strategy optimization"]
        },
        {
            "title": "📊 Multi-Timeframe Analysis", 
            "description": "Master analysis across multiple timeframes simultaneously",
            "skills": ["Weekly/monthly trend analysis", "Daily/hourly entry timing", "Intraday execution"]
        },
        {
            "title": "🌐 Market Correlation",
            "description": "Understand relationships between different markets and assets",
            "skills": ["Global market awareness", "Currency impacts", "Commodity correlations"]
        },
        {
            "title": "💼 Portfolio Management",
            "description": "Manage multiple positions and overall portfolio risk",
            "skills": ["Position correlation", "Portfolio heat", "Sector allocation"]
        },
        {
            "title": "🎓 Teaching/Mentoring",
            "description": "Share knowledge and learn through teaching others",
            "skills": ["Communication", "Strategy documentation", "Mentorship"]
        }
    ]
    
    progress = st.session_state.learning_progress['advanced']
    st.progress(progress['completed'] / progress['total'])
    st.write(f"Progress: {progress['completed']}/{progress['total']} completed")
    
    for i, task in enumerate(advanced_tasks):
        completed = st.checkbox(f"✅ {task['title']}", key=f"advanced_{i}")
        
        if completed and i < progress['total']:
            st.session_state.learning_progress['advanced']['completed'] = max(
                st.session_state.learning_progress['advanced']['completed'], i + 1
            )
        
        with st.expander(f"📋 {task['title']} Details"):
            st.write(f"**Description:** {task['description']}")
            st.write("**Skills to Develop:**")
            for skill in task['skills']:
                st.write(f"• {skill}")

def show_mastery_roadmap():
    """Mastery and career paths"""
    st.markdown("### 🏆 Mastery Path")
    
    st.info("After achieving consistency, consider these advanced paths and specializations.")
    
    # Career paths
    st.markdown("#### 🛣️ Career Paths in Trading")
    
    career_paths = {
        "📈 Professional Day Trader": {
            "description": "Full-time trading as primary income source",
            "requirements": ["Consistent profitability", "Sufficient capital", "Risk management mastery"],
            "considerations": ["High stress", "Income volatility", "Continuous learning needed"]
        },
        "💼 Portfolio Manager": {
            "description": "Manage money for individuals or institutions",
            "requirements": ["Strong track record", "Formal education", "Professional certifications"],
            "considerations": ["Regulatory requirements", "Client management", "Performance pressure"]
        },
        "🎓 Trading Educator": {
            "description": "Teach trading strategies and market analysis",
            "requirements": ["Proven expertise", "Communication skills", "Teaching ability"],
            "considerations": ["Multiple income streams", "Building reputation", "Content creation"]
        },
        "🔬 Quantitative Analyst": {
            "description": "Develop algorithmic trading strategies",
            "requirements": ["Programming skills", "Mathematical background", "Statistical knowledge"],
            "considerations": ["Technology-focused", "Continuous research", "Model validation"]
        }
    }
    
    for path, details in career_paths.items():
        with st.expander(f"{path}"):
            st.write(f"**Description:** {details['description']}")
            
            col1, col2 = st.columns(2)
            with col1:
                st.write("**Requirements:**")
                for req in details['requirements']:
                    st.write(f"• {req}")
            
            with col2:
                st.write("**Considerations:**")
                for consideration in details['considerations']:
                    st.write(f"• {consideration}")
    
    # Mastery indicators
    st.markdown("#### 🎯 Signs of Trading Mastery")
    
    mastery_signs = [
        "🎯 **Consistent Profitability:** Profitable for 12+ consecutive months",
        "😌 **Emotional Control:** No longer stressed by individual trade outcomes",
        "📊 **Process Focus:** More concerned with following process than profits",
        "🧠 **Adaptability:** Can adjust strategies based on market conditions",
        "💰 **Risk Management:** Never risks more than planned, regardless of confidence",
        "📚 **Continuous Learning:** Always seeking to improve and adapt",
        "🎓 **Teaching Ability:** Can explain concepts clearly to others",
        "⚖️ **Work-Life Balance:** Trading doesn't consume entire life"
    ]
    
    for sign in mastery_signs:
        st.success(sign)
    
    # Final motivation
    st.markdown("#### 🚀 Final Thoughts")
    
    st.info("""
    **Remember:**
    - Mastery takes years, not months
    - Focus on process, not profits
    - Every trader's journey is unique
    - Continuous learning never stops
    - Enjoy the journey of improvement!
    
    **The goal isn't to become rich overnight, but to become consistently profitable over time.** 🎯
    """)
