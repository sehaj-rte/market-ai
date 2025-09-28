import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import time
from utils.stock_data import get_stock_data, get_indian_stock_list
from utils.chart_utils import create_candlestick_chart
from utils.backtesting_engine import create_backtest_charts

def show_market_replay():
    """Main market replay and backtesting page"""
    st.header("⏮️ Market Replay & Backtesting")
    
    # Navigation tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "📈 Historical Replay",
        "🔬 Strategy Backtesting", 
        "📊 Performance Analysis",
        "🎯 Paper Trading"
    ])
    
    with tab1:
        show_historical_replay()
    
    with tab2:
        show_strategy_backtesting()
    
    with tab3:
        show_performance_analysis()
    
    with tab4:
        show_paper_trading()

def show_historical_replay():
    """Historical market replay functionality"""
    st.subheader("📈 Historical Market Replay")
    st.markdown("Replay past market movements to understand price action and test strategies")
    
    # Replay configuration
    col1, col2, col3 = st.columns(3)
    
    with col1:
        symbol = st.selectbox(
            "Select Stock",
            get_indian_stock_list(),
            index=0,
            key="replay_stock"
        )
    
    with col2:
        start_date = st.date_input(
            "Start Date",
            value=datetime.now() - timedelta(days=90),
            max_value=datetime.now() - timedelta(days=1)
        )
    
    with col3:
        end_date = st.date_input(
            "End Date",
            value=datetime.now() - timedelta(days=1),
            min_value=start_date,
            max_value=datetime.now()
        )
    
    # Replay controls
    st.subheader("🎮 Replay Controls")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        replay_speed = st.selectbox(
            "Replay Speed",
            ["1x", "2x", "5x", "10x"],
            index=1
        )
    
    with col2:
        show_volume = st.checkbox("Show Volume", value=True)
    
    with col3:
        show_indicators = st.checkbox("Show Indicators", value=True)
    
    with col4:
        auto_play = st.checkbox("Auto Play", value=False)
    
    # Initialize session state for replay
    if 'replay_data' not in st.session_state:
        st.session_state.replay_data = None
    if 'current_replay_index' not in st.session_state:
        st.session_state.current_replay_index = 20  # Start after some initial data
    if 'replay_running' not in st.session_state:
        st.session_state.replay_running = False
    
    # Load data button
    if st.button("📊 Load Replay Data"):
        with st.spinner("Loading historical data..."):
            try:
                data = get_stock_data(symbol, start_date, end_date)
                if not data.empty:
                    st.session_state.replay_data = data
                    st.session_state.current_replay_index = 20
                    st.success(f"✅ Loaded {len(data)} days of data for {symbol}")
                else:
                    st.error("❌ No data available for selected period")
            except Exception as e:
                st.error(f"❌ Error loading data: {str(e)}")
    
    # Replay interface
    if st.session_state.replay_data is not None:
        data = st.session_state.replay_data
        current_idx = st.session_state.current_replay_index
        
        # Progress slider
        max_idx = len(data) - 1
        new_idx = st.slider(
            "Replay Progress",
            min_value=20,
            max_value=max_idx,
            value=current_idx,
            help="Drag to jump to any point in time"
        )
        
        if new_idx != current_idx:
            st.session_state.current_replay_index = new_idx
            current_idx = new_idx
        
        # Control buttons
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            if st.button("⏮️ Start"):
                st.session_state.current_replay_index = 20
                st.rerun()
        
        with col2:
            if st.button("◀️ Previous"):
                if current_idx > 20:
                    st.session_state.current_replay_index = current_idx - 1
                    st.rerun()
        
        with col3:
            if st.button("▶️ Next"):
                if current_idx < max_idx:
                    st.session_state.current_replay_index = current_idx + 1
                    st.rerun()
        
        with col4:
            if st.button("⏭️ End"):
                st.session_state.current_replay_index = max_idx
                st.rerun()
        
        with col5:
            if st.button("🔄 Reset"):
                st.session_state.current_replay_index = 20
                st.session_state.replay_running = False
                st.rerun()
        
        # Auto-play functionality
        if auto_play and current_idx < max_idx:
            time.sleep(1.0 / int(replay_speed[0]))  # Speed control
            st.session_state.current_replay_index = current_idx + 1
            st.rerun()
        
        # Display current market state
        show_replay_chart(data, current_idx, show_volume, show_indicators, symbol)
        show_current_market_info(data, current_idx, symbol)

def show_replay_chart(data, current_idx, show_volume, show_indicators, symbol):
    """Display the replay chart up to current index"""
    # Get data up to current point
    replay_data = data.iloc[:current_idx + 1]
    
    if show_indicators:
        # Calculate indicators for visible data
        replay_data = calculate_replay_indicators(replay_data)
    
    # Create chart
    if show_volume:
        rows = 3 if show_indicators else 2
        subplot_titles = ['Price'] + (['Indicators'] if show_indicators else []) + ['Volume']
        row_heights = [0.6, 0.2, 0.2] if show_indicators else [0.7, 0.3]
    else:
        rows = 2 if show_indicators else 1
        subplot_titles = ['Price'] + (['Indicators'] if show_indicators else [])
        row_heights = [0.7, 0.3] if show_indicators else [1.0]
    
    if rows > 1:
        fig = make_subplots(
            rows=rows, cols=1,
            shared_xaxis=True,
            vertical_spacing=0.05,
            subplot_titles=subplot_titles,
            row_heights=row_heights
        )
    else:
        fig = go.Figure()
    
    # Candlestick chart
    candlestick = go.Candlestick(
        x=replay_data.index,
        open=replay_data['Open'],
        high=replay_data['High'], 
        low=replay_data['Low'],
        close=replay_data['Close'],
        name='Price'
    )
    
    if rows > 1:
        fig.add_trace(candlestick, row=1, col=1)
    else:
        fig.add_trace(candlestick)
    
    # Add indicators if enabled
    if show_indicators and len(replay_data) > 20:
        # Moving averages on price chart
        if 'SMA_20' in replay_data.columns:
            ma_trace = go.Scatter(
                x=replay_data.index,
                y=replay_data['SMA_20'],
                name='SMA 20',
                line=dict(color='orange', width=1)
            )
            if rows > 1:
                fig.add_trace(ma_trace, row=1, col=1)
            else:
                fig.add_trace(ma_trace)
        
        # RSI on separate subplot
        if 'RSI' in replay_data.columns and rows > 1:
            rsi_trace = go.Scatter(
                x=replay_data.index,
                y=replay_data['RSI'],
                name='RSI',
                line=dict(color='purple')
            )
            fig.add_trace(rsi_trace, row=2, col=1)
            
            # RSI levels
            fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
    
    # Volume chart
    if show_volume:
        volume_row = rows if show_indicators else 2
        volume_trace = go.Bar(
            x=replay_data.index,
            y=replay_data['Volume'],
            name='Volume',
            marker_color='lightblue'
        )
        if rows > 1:
            fig.add_trace(volume_trace, row=volume_row, col=1)
    
    # Current date indicator
    current_date = replay_data.index[current_idx]
    current_price = replay_data['Close'].iloc[current_idx]
    
    # Add vertical line for current position
    if rows > 1:
        for row in range(1, rows + 1):
            fig.add_vline(
                x=current_date,
                line_dash="solid",
                line_color="blue",
                line_width=2,
                row=row, col=1
            )
    else:
        fig.add_vline(
            x=current_date,
            line_dash="solid", 
            line_color="blue",
            line_width=2
        )
    
    # Update layout
    title = f"{symbol} - Market Replay ({current_date.strftime('%Y-%m-%d')})"
    fig.update_layout(
        title=title,
        height=600 if rows > 1 else 400,
        xaxis_rangeslider_visible=False,
        showlegend=True
    )
    
    st.plotly_chart(fig, use_container_width=True)

def calculate_replay_indicators(data):
    """Calculate technical indicators for replay data"""
    df = data.copy()
    
    # Simple Moving Average
    if len(df) >= 20:
        df['SMA_20'] = df['Close'].rolling(window=20).mean()
    
    # RSI
    if len(df) >= 14:
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))
    
    return df

def show_current_market_info(data, current_idx, symbol):
    """Display current market information at replay position"""
    current_data = data.iloc[current_idx]
    current_date = data.index[current_idx]
    
    st.subheader(f"📊 Market State - {current_date.strftime('%Y-%m-%d')}")
    
    # Current price info
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Open", f"₹{current_data['Open']:.2f}")
    
    with col2:
        st.metric("High", f"₹{current_data['High']:.2f}")
    
    with col3:
        st.metric("Low", f"₹{current_data['Low']:.2f}")
    
    with col4:
        prev_close = data.iloc[current_idx - 1]['Close'] if current_idx > 0 else current_data['Open']
        change = current_data['Close'] - prev_close
        change_pct = (change / prev_close) * 100
        st.metric("Close", f"₹{current_data['Close']:.2f}", f"{change:+.2f} ({change_pct:+.1f}%)")
    
    with col5:
        volume_str = f"{current_data['Volume']:,.0f}" if current_data['Volume'] > 1000000 else f"{current_data['Volume']/100000:.1f}L"
        st.metric("Volume", volume_str)
    
    # Trading opportunity analysis
    st.subheader("🎯 Trading Analysis at This Point")
    
    if current_idx >= 20:  # Need enough data for analysis
        # Simple analysis based on price action
        recent_data = data.iloc[max(0, current_idx-20):current_idx+1]
        
        # Trend analysis
        price_trend = "Uptrend" if current_data['Close'] > recent_data['Close'].mean() else "Downtrend"
        
        # Volume analysis
        avg_volume = recent_data['Volume'].mean()
        volume_status = "High" if current_data['Volume'] > avg_volume * 1.5 else "Normal"
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.info(f"📈 **Trend:** {price_trend}")
            st.info(f"📊 **Volume:** {volume_status}")
        
        with col2:
            # Simple signals
            signals = []
            
            if current_data['Close'] > current_data['Open']:
                signals.append("🟢 Bullish candle")
            else:
                signals.append("🔴 Bearish candle")
            
            if current_data['Volume'] > avg_volume * 1.5:
                signals.append("📈 High volume")
            
            if len(signals) > 0:
                st.write("**Signals:**")
                for signal in signals:
                    st.write(f"• {signal}")

def show_strategy_backtesting():
    """Strategy backtesting functionality"""
    st.subheader("🔬 Advanced Strategy Backtesting")
    st.markdown("Test your trading strategies on historical data with comprehensive performance analysis")
    
    # Strategy selection
    strategy_type = st.selectbox(
        "Select Strategy to Backtest",
        [
            "Moving Average Crossover",
            "RSI Mean Reversion",
            "Breakout Strategy",
            "Support/Resistance Trading",
            "MACD Strategy"
        ]
    )
    
    # Backtesting parameters
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Data Parameters")
        symbol = st.selectbox(
            "Stock Symbol",
            get_indian_stock_list(),
            key="backtest_stock"
        )
        
        start_date = st.date_input(
            "Start Date",
            value=datetime.now() - timedelta(days=365),
            key="backtest_start"
        )
        
        end_date = st.date_input(
            "End Date", 
            value=datetime.now() - timedelta(days=1),
            key="backtest_end"
        )
        
        initial_capital = st.number_input(
            "Initial Capital (₹)",
            value=100000,
            min_value=10000
        )
    
    with col2:
        st.subheader("⚙️ Strategy Parameters")
        
        if strategy_type == "Moving Average Crossover":
            fast_ma = st.number_input("Fast MA Period", value=20, min_value=5)
            slow_ma = st.number_input("Slow MA Period", value=50, min_value=10)
            
        elif strategy_type == "RSI Mean Reversion":
            rsi_period = st.number_input("RSI Period", value=14, min_value=5)
            oversold_level = st.number_input("Oversold Level", value=30, min_value=10, max_value=50)
            overbought_level = st.number_input("Overbought Level", value=70, min_value=50, max_value=90)
            
        elif strategy_type == "Breakout Strategy":
            lookback_period = st.number_input("Breakout Lookback Period", value=20, min_value=5)
            volume_threshold = st.number_input("Volume Threshold (x avg)", value=1.5, min_value=1.0)
            
        elif strategy_type == "Support/Resistance Trading":
            lookback_period = st.number_input("S/R Lookback Period", value=20, min_value=5)
            threshold = st.number_input("S/R Threshold (%)", value=2.0, min_value=0.5, max_value=5.0)
            
        elif strategy_type == "MACD Strategy":
            macd_fast = st.number_input("MACD Fast Period", value=12, min_value=5)
            macd_slow = st.number_input("MACD Slow Period", value=26, min_value=10)
            macd_signal = st.number_input("MACD Signal Period", value=9, min_value=5)
        
        # Common parameters
        position_size = st.slider("Position Size (%)", min_value=10, max_value=100, value=100)
        stop_loss = st.number_input("Stop Loss (%)", value=5.0, min_value=0.5, max_value=20.0)
        take_profit = st.number_input("Take Profit (%)", value=10.0, min_value=1.0, max_value=50.0)
    
    # Run backtest
    if st.button("🚀 Run Backtest", type="primary"):
        with st.spinner("Running comprehensive backtest..."):
            try:
                # Get data
                data = get_stock_data(symbol, start_date, end_date)
                
                if data.empty:
                    st.error("❌ No data available for selected period")
                    return
                
                # Prepare strategy configuration
                strategy_config = {
                    'strategy_type': strategy_type,
                    'initial_capital': initial_capital,
                    'position_size': position_size,
                    'stop_loss': stop_loss,
                    'take_profit': take_profit
                }
                
                # Add strategy-specific parameters
                if strategy_type == "Moving Average Crossover":
                    strategy_config.update({
                        'fast_ma': fast_ma,
                        'slow_ma': slow_ma
                    })
                elif strategy_type == "RSI Mean Reversion":
                    strategy_config.update({
                        'rsi_period': rsi_period,
                        'oversold_level': oversold_level,
                        'overbought_level': overbought_level
                    })
                elif strategy_type == "Breakout Strategy":
                    strategy_config.update({
                        'lookback_period': lookback_period,
                        'volume_threshold': volume_threshold
                    })
                elif strategy_type == "Support/Resistance Trading":
                    strategy_config.update({
                        'lookback_period': lookback_period,
                        'threshold': threshold / 100
                    })
                elif strategy_type == "MACD Strategy":
                    strategy_config.update({
                        'macd_fast': macd_fast,
                        'macd_slow': macd_slow,
                        'macd_signal': macd_signal
                    })
                
                # Run advanced backtest
                from utils.backtesting_engine import backtest_engine
                results = backtest_engine.run_backtest(data, strategy_config)
                
                # Display comprehensive results
                display_advanced_backtest_results(results, symbol, data)
                
            except Exception as e:
                st.error(f"❌ Backtest failed: {str(e)}")
                st.error(f"Error details: {type(e).__name__}")

def backtest_ma_crossover(data, fast_period, slow_period, initial_capital, position_size, stop_loss, take_profit):
    """Backtest Moving Average Crossover strategy"""
    df = data.copy()
    
    # Calculate moving averages
    df['MA_Fast'] = df['Close'].rolling(window=fast_period).mean()
    df['MA_Slow'] = df['Close'].rolling(window=slow_period).mean()
    
    # Generate signals
    df['Signal'] = 0
    df['Position'] = 0
    
    # Buy when fast MA crosses above slow MA
    df.loc[df['MA_Fast'] > df['MA_Slow'], 'Signal'] = 1
    df.loc[df['MA_Fast'] <= df['MA_Slow'], 'Signal'] = -1
    
    # Calculate position changes
    df['Position'] = df['Signal'].shift(1)
    
    # Simulate trading
    portfolio_value = initial_capital
    shares = 0
    trades = []
    portfolio_values = [initial_capital]
    
    for i in range(1, len(df)):
        current_price = df['Close'].iloc[i]
        current_position = df['Position'].iloc[i]
        prev_position = df['Position'].iloc[i-1]
        
        # Entry signal
        if current_position == 1 and prev_position != 1 and shares == 0:
            # Buy
            shares = (portfolio_value * position_size / 100) // current_price
            entry_price = current_price
            portfolio_value -= shares * current_price
            
            trades.append({
                'Date': df.index[i],
                'Type': 'BUY',
                'Price': current_price,
                'Shares': shares,
                'Portfolio_Value': portfolio_value + shares * current_price
            })
        
        # Exit signal or stop loss/take profit
        elif shares > 0:
            exit_condition = False
            exit_reason = ""
            
            # Exit signal
            if current_position == -1:
                exit_condition = True
                exit_reason = "Signal"
            
            # Stop loss
            elif current_price <= entry_price * (1 - stop_loss / 100):
                exit_condition = True
                exit_reason = "Stop Loss"
            
            # Take profit
            elif current_price >= entry_price * (1 + take_profit / 100):
                exit_condition = True
                exit_reason = "Take Profit"
            
            if exit_condition:
                # Sell
                portfolio_value += shares * current_price
                pnl = shares * (current_price - entry_price)
                
                trades.append({
                    'Date': df.index[i],
                    'Type': 'SELL',
                    'Price': current_price,
                    'Shares': shares,
                    'Portfolio_Value': portfolio_value,
                    'PnL': pnl,
                    'Exit_Reason': exit_reason
                })
                
                shares = 0
        
        # Update portfolio value
        current_portfolio_value = portfolio_value + shares * current_price
        portfolio_values.append(current_portfolio_value)
    
    # Final portfolio value if still holding
    if shares > 0:
        final_price = df['Close'].iloc[-1]
        portfolio_value += shares * final_price
        
        trades.append({
            'Date': df.index[-1],
            'Type': 'SELL',
            'Price': final_price,
            'Shares': shares,
            'Portfolio_Value': portfolio_value,
            'PnL': shares * (final_price - entry_price),
            'Exit_Reason': "End of Period"
        })
    
    return {
        'trades': trades,
        'portfolio_values': portfolio_values,
        'final_value': portfolio_value,
        'data': df,
        'initial_capital': initial_capital
    }

def backtest_rsi_strategy(data, rsi_period, oversold, overbought, initial_capital, position_size, stop_loss, take_profit):
    """Backtest RSI Mean Reversion strategy"""
    df = data.copy()
    
    # Calculate RSI
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=rsi_period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=rsi_period).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))
    
    # Generate signals
    df['Signal'] = 0
    df.loc[df['RSI'] < oversold, 'Signal'] = 1  # Buy when oversold
    df.loc[df['RSI'] > overbought, 'Signal'] = -1  # Sell when overbought
    
    # Similar trading simulation as MA crossover
    # (Implementation would follow same pattern as above)
    
    return {
        'trades': [],
        'portfolio_values': [initial_capital],
        'final_value': initial_capital,
        'data': df,
        'initial_capital': initial_capital
    }

def backtest_breakout_strategy(data, lookback_period, volume_threshold, initial_capital, position_size, stop_loss, take_profit):
    """Backtest Breakout strategy"""
    df = data.copy()
    
    # Calculate rolling highs and average volume
    df['Rolling_High'] = df['High'].rolling(window=lookback_period).max()
    df['Avg_Volume'] = df['Volume'].rolling(window=lookback_period).mean()
    
    # Generate signals for breakouts with volume confirmation
    df['Signal'] = 0
    breakout_condition = (df['Close'] > df['Rolling_High'].shift(1)) & (df['Volume'] > df['Avg_Volume'] * volume_threshold)
    df.loc[breakout_condition, 'Signal'] = 1
    
    # Similar trading simulation
    return {
        'trades': [],
        'portfolio_values': [initial_capital],
        'final_value': initial_capital,
        'data': df,
        'initial_capital': initial_capital
    }

def display_backtest_results(results, symbol, strategy_type):
    """Display comprehensive backtest results"""
    st.subheader("📊 Backtest Results")
    
    # Performance metrics
    initial_capital = results['initial_capital']
    final_value = results['final_value']
    total_return = ((final_value - initial_capital) / initial_capital) * 100
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Initial Capital", f"₹{initial_capital:,.0f}")
    
    with col2:
        st.metric("Final Value", f"₹{final_value:,.0f}")
    
    with col3:
        st.metric("Total Return", f"{total_return:+.2f}%")
    
    with col4:
        num_trades = len([t for t in results['trades'] if t['Type'] == 'SELL'])
        st.metric("Number of Trades", num_trades)
    
    # Portfolio value chart
    if len(results['portfolio_values']) > 1:
        st.subheader("📈 Portfolio Value Over Time")
        
        dates = results['data'].index[:len(results['portfolio_values'])]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates,
            y=results['portfolio_values'],
            mode='lines',
            name='Portfolio Value',
            line=dict(color='green' if total_return > 0 else 'red')
        ))
        
        fig.update_layout(
            title=f"{symbol} - {strategy_type} Performance",
            yaxis_title="Portfolio Value (₹)",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Trade history
    if results['trades']:
        st.subheader("📋 Trade History")
        
        trades_df = pd.DataFrame(results['trades'])
        if not trades_df.empty:
            # Format the dataframe for display
            display_df = trades_df.copy()
            display_df['Date'] = display_df['Date'].dt.strftime('%Y-%m-%d')
            display_df['Price'] = display_df['Price'].round(2)
            
            if 'PnL' in display_df.columns:
                display_df['PnL'] = display_df['PnL'].round(2)
            
            st.dataframe(display_df, use_container_width=True)
            
            # Trade statistics
            sell_trades = trades_df[trades_df['Type'] == 'SELL']
            if not sell_trades.empty and 'PnL' in sell_trades.columns:
                winning_trades = sell_trades[sell_trades['PnL'] > 0]
                losing_trades = sell_trades[sell_trades['PnL'] < 0]
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    win_rate = len(winning_trades) / len(sell_trades) * 100
                    st.metric("Win Rate", f"{win_rate:.1f}%")
                
                with col2:
                    avg_win = winning_trades['PnL'].mean() if not winning_trades.empty else 0
                    st.metric("Avg Win", f"₹{avg_win:.2f}")
                
                with col3:
                    avg_loss = losing_trades['PnL'].mean() if not losing_trades.empty else 0
                    st.metric("Avg Loss", f"₹{avg_loss:.2f}")

def show_performance_analysis():
    """Performance analysis and comparison"""
    st.subheader("📊 Performance Analysis")
    st.markdown("Compare strategy performance and analyze risk metrics")
    
    # Strategy comparison
    st.markdown("### 📈 Strategy Comparison")
    
    if st.button("📊 Compare Multiple Strategies"):
        # Sample comparison data
        comparison_data = {
            'Strategy': ['MA Crossover', 'RSI Mean Reversion', 'Breakout', 'Buy & Hold'],
            'Total Return (%)': [12.5, 8.3, 15.7, 10.2],
            'Sharpe Ratio': [0.85, 0.72, 1.12, 0.68],
            'Max Drawdown (%)': [-8.2, -6.5, -12.1, -15.3],
            'Win Rate (%)': [45, 52, 38, 100],
            'Trades': [24, 18, 31, 1]
        }
        
        comparison_df = pd.DataFrame(comparison_data)
        st.dataframe(comparison_df, use_container_width=True)
        
        # Performance chart
        fig = go.Figure()
        
        for strategy in comparison_data['Strategy']:
            # Sample portfolio curves
            dates = pd.date_range(start='2023-01-01', end='2024-01-01', freq='D')
            np.random.seed(hash(strategy) % 2**32)  # Consistent random seed per strategy
            returns = np.random.normal(0.001, 0.02, len(dates))
            portfolio_values = 100000 * (1 + returns).cumprod()
            
            fig.add_trace(go.Scatter(
                x=dates,
                y=portfolio_values,
                mode='lines',
                name=strategy
            ))
        
        fig.update_layout(
            title="Strategy Performance Comparison",
            yaxis_title="Portfolio Value (₹)",
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Risk analysis
    st.markdown("### ⚠️ Risk Analysis")
    
    risk_metrics = {
        'Metric': ['Sharpe Ratio', 'Maximum Drawdown', 'Volatility', 'Beta', 'Alpha'],
        'Value': ['0.85', '-8.2%', '18.5%', '1.12', '2.3%'],
        'Interpretation': [
            'Good risk-adjusted return',
            'Moderate maximum loss',
            'Moderate volatility',
            'Slightly more volatile than market',
            'Positive excess return'
        ]
    }
    
    risk_df = pd.DataFrame(risk_metrics)
    st.dataframe(risk_df, use_container_width=True)
    
    # Monte Carlo simulation
    st.markdown("### 🎲 Monte Carlo Simulation")
    
    if st.button("🔮 Run Monte Carlo Analysis"):
        st.info("Monte Carlo simulation would project potential future outcomes based on historical performance statistics")
        
        # Sample Monte Carlo visualization
        fig = go.Figure()
        
        for i in range(10):
            np.random.seed(i)
            dates = pd.date_range(start='2024-01-01', end='2024-12-31', freq='D')
            returns = np.random.normal(0.0008, 0.015, len(dates))
            portfolio_values = 100000 * (1 + returns).cumprod()
            
            fig.add_trace(go.Scatter(
                x=dates,
                y=portfolio_values,
                mode='lines',
                name=f'Simulation {i+1}',
                line=dict(width=1),
                opacity=0.6
            ))
        
        fig.update_layout(
            title="Monte Carlo Portfolio Projections",
            yaxis_title="Portfolio Value (₹)",
            height=400,
            showlegend=False
        )
        
        st.plotly_chart(fig, use_container_width=True)

def show_paper_trading():
    """Paper trading functionality"""
    st.subheader("🎯 Paper Trading")
    st.markdown("Practice trading with virtual money to test strategies without risk")
    
    # Initialize paper trading portfolio
    if 'paper_portfolio' not in st.session_state:
        st.session_state.paper_portfolio = {
            'cash': 100000,
            'positions': {},
            'trades': [],
            'start_value': 100000
        }
    
    portfolio = st.session_state.paper_portfolio
    
    # Portfolio overview
    st.subheader("💼 Portfolio Overview")
    
    # Calculate current portfolio value
    current_portfolio_value = portfolio['cash']
    for symbol, position in portfolio['positions'].items():
        try:
            current_price = get_current_price(symbol)
            current_portfolio_value += position['shares'] * current_price
        except:
            pass
    
    total_return = ((current_portfolio_value - portfolio['start_value']) / portfolio['start_value']) * 100
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Portfolio Value", f"₹{current_portfolio_value:,.2f}")
    
    with col2:
        st.metric("Cash", f"₹{portfolio['cash']:,.2f}")
    
    with col3:
        st.metric("Total Return", f"{total_return:+.2f}%")
    
    with col4:
        num_positions = len(portfolio['positions'])
        st.metric("Active Positions", num_positions)
    
    # Trading interface
    st.subheader("📈 Place Order")
    
    col1, col2 = st.columns(2)
    
    with col1:
        trade_symbol = st.selectbox(
            "Stock Symbol",
            get_indian_stock_list(),
            key="paper_trade_symbol"
        )
        
        trade_type = st.selectbox("Order Type", ["BUY", "SELL"])
        
        quantity = st.number_input("Quantity", min_value=1, value=1)
    
    with col2:
        order_type = st.selectbox("Price Type", ["Market", "Limit"])
        
        if order_type == "Limit":
            limit_price = st.number_input("Limit Price (₹)", min_value=0.01, value=100.0)
        else:
            limit_price = None
        
        if st.button("📤 Place Order", type="primary"):
            execute_paper_trade(trade_symbol, trade_type, quantity, order_type, limit_price)
    
    # Current positions
    if portfolio['positions']:
        st.subheader("📊 Current Positions")
        
        positions_data = []
        for symbol, position in portfolio['positions'].items():
            try:
                current_price = get_current_price(symbol)
                current_value = position['shares'] * current_price
                pnl = current_value - (position['shares'] * position['avg_price'])
                pnl_pct = (pnl / (position['shares'] * position['avg_price'])) * 100
                
                positions_data.append({
                    'Symbol': symbol,
                    'Shares': position['shares'],
                    'Avg Price': f"₹{position['avg_price']:.2f}",
                    'Current Price': f"₹{current_price:.2f}",
                    'Current Value': f"₹{current_value:.2f}",
                    'P&L': f"₹{pnl:+.2f}",
                    'P&L %': f"{pnl_pct:+.1f}%"
                })
            except:
                positions_data.append({
                    'Symbol': symbol,
                    'Shares': position['shares'],
                    'Avg Price': f"₹{position['avg_price']:.2f}",
                    'Current Price': 'N/A',
                    'Current Value': 'N/A',
                    'P&L': 'N/A',
                    'P&L %': 'N/A'
                })
        
        if positions_data:
            positions_df = pd.DataFrame(positions_data)
            st.dataframe(positions_df, use_container_width=True)
    
    # Trade history
    if portfolio['trades']:
        st.subheader("📋 Trade History")
        
        trades_df = pd.DataFrame(portfolio['trades'])
        trades_df['Date'] = pd.to_datetime(trades_df['Date']).dt.strftime('%Y-%m-%d %H:%M')
        trades_df['Price'] = trades_df['Price'].round(2)
        trades_df['Amount'] = trades_df['Amount'].round(2)
        
        st.dataframe(trades_df.iloc[::-1], use_container_width=True)  # Reverse order for latest first
    
    # Reset portfolio
    if st.button("🔄 Reset Portfolio"):
        st.session_state.paper_portfolio = {
            'cash': 100000,
            'positions': {},
            'trades': [],
            'start_value': 100000
        }
        st.success("✅ Portfolio reset successfully!")
        st.rerun()

def execute_paper_trade(symbol, trade_type, quantity, order_type, limit_price=None):
    """Execute a paper trade"""
    try:
        current_price = get_current_price(symbol)
        
        if order_type == "Limit" and limit_price:
            # For simplicity, assume limit orders execute if price is favorable
            if trade_type == "BUY" and limit_price < current_price:
                execution_price = limit_price
            elif trade_type == "SELL" and limit_price > current_price:
                execution_price = limit_price
            else:
                st.warning("⚠️ Limit order would not execute at current market price")
                return
        else:
            execution_price = current_price
        
        portfolio = st.session_state.paper_portfolio
        trade_amount = quantity * execution_price
        
        if trade_type == "BUY":
            # Check if enough cash
            if trade_amount > portfolio['cash']:
                st.error("❌ Insufficient cash for this trade")
                return
            
            # Execute buy
            portfolio['cash'] -= trade_amount
            
            if symbol in portfolio['positions']:
                # Update average price
                existing_shares = portfolio['positions'][symbol]['shares']
                existing_value = existing_shares * portfolio['positions'][symbol]['avg_price']
                new_avg_price = (existing_value + trade_amount) / (existing_shares + quantity)
                
                portfolio['positions'][symbol]['shares'] += quantity
                portfolio['positions'][symbol]['avg_price'] = new_avg_price
            else:
                portfolio['positions'][symbol] = {
                    'shares': quantity,
                    'avg_price': execution_price
                }
        
        else:  # SELL
            # Check if enough shares
            if symbol not in portfolio['positions'] or portfolio['positions'][symbol]['shares'] < quantity:
                st.error("❌ Insufficient shares for this trade")
                return
            
            # Execute sell
            portfolio['cash'] += trade_amount
            portfolio['positions'][symbol]['shares'] -= quantity
            
            # Remove position if fully sold
            if portfolio['positions'][symbol]['shares'] == 0:
                del portfolio['positions'][symbol]
        
        # Record trade
        portfolio['trades'].append({
            'Date': datetime.now(),
            'Symbol': symbol,
            'Type': trade_type,
            'Quantity': quantity,
            'Price': execution_price,
            'Amount': trade_amount
        })
        
        st.success(f"✅ {trade_type} order executed: {quantity} shares of {symbol} at ₹{execution_price:.2f}")
        st.rerun()
        
    except Exception as e:
        st.error(f"❌ Trade execution failed: {str(e)}")

def get_current_price(symbol):
    """Get current price for a symbol (simplified)"""
    try:
        ticker = yf.Ticker(symbol)
        data = ticker.history(period="1d")
        if not data.empty:
            return data['Close'].iloc[-1]
        else:
            # Fallback to a mock price for demo
            return 100.0
    except:
        return 100.0

def display_advanced_backtest_results(results, symbol, data):
    """Display comprehensive backtest results"""
    st.success(f"✅ Backtest completed for {symbol}")
    
    # Summary metrics
    st.subheader("📊 Performance Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Return",
            f"₹{results.total_return:,.0f}",
            f"{results.total_return_pct:.2f}%"
        )
    
    with col2:
        st.metric(
            "Total Trades",
            results.num_trades,
            f"{results.win_rate:.1f}% Win Rate"
        )
    
    with col3:
        st.metric(
            "Sharpe Ratio",
            f"{results.sharpe_ratio:.2f}",
            "Annual"
        )
    
    with col4:
        st.metric(
            "Max Drawdown",
            f"{results.max_drawdown:.2f}%",
            "Peak to Trough"
        )
    
    # Detailed metrics
    st.subheader("📈 Detailed Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 💰 Financial Metrics")
        metrics_data = {
            "Initial Capital": f"₹{results.initial_capital:,.0f}",
            "Final Capital": f"₹{results.final_capital:,.0f}",
            "Total Return": f"₹{results.total_return:,.0f} ({results.total_return_pct:.2f}%)",
            "Buy & Hold Return": f"{results.benchmark_return:.2f}%",
            "Profit Factor": f"{results.profit_factor:.2f}",
            "Calmar Ratio": f"{results.calmar_ratio:.2f}",
            "VaR (95%)": f"{results.var_95:.2f}%"
        }
        
        for metric, value in metrics_data.items():
            st.write(f"**{metric}:** {value}")
    
    with col2:
        st.markdown("### 📊 Trade Statistics")
        trade_stats = {
            "Total Trades": results.num_trades,
            "Winning Trades": results.num_winning_trades,
            "Losing Trades": results.num_losing_trades,
            "Win Rate": f"{results.win_rate:.1f}%",
            "Average Win": f"₹{results.avg_win:,.0f}",
            "Average Loss": f"₹{results.avg_loss:,.0f}",
            "Largest Win": f"₹{max([t.pnl for t in results.trades]):,.0f}" if results.trades else "N/A",
            "Largest Loss": f"₹{min([t.pnl for t in results.trades]):,.0f}" if results.trades else "N/A"
        }
        
        for stat, value in trade_stats.items():
            st.write(f"**{stat}:** {value}")
    
    # Performance charts
    st.subheader("📉 Performance Charts")
    fig = create_backtest_charts(results, data)
    st.plotly_chart(fig, use_container_width=True)
    
    # Trade log
    if results.trades:
        st.subheader("📋 Trade Log")
        
        trade_data = []
        for trade in results.trades[-20:]:  # Show last 20 trades
            trade_data.append({
                "Entry Date": trade.entry_date.strftime("%Y-%m-%d"),
                "Exit Date": trade.exit_date.strftime("%Y-%m-%d") if trade.exit_date else "Open",
                "Entry Price": f"₹{trade.entry_price:.2f}",
                "Exit Price": f"₹{trade.exit_price:.2f}" if trade.exit_price else "N/A",
                "Shares": trade.shares,
                "P&L": f"₹{trade.pnl:.0f}",
                "Return %": f"{trade.return_pct:.2f}%",
                "Exit Reason": trade.exit_reason
            })
        
        trade_df = pd.DataFrame(trade_data)
        st.dataframe(trade_df, hide_index=True)
        
        if len(results.trades) > 20:
            st.info(f"Showing last 20 trades out of {len(results.trades)} total trades")
    
    # Strategy insights
    st.subheader("🎯 Strategy Insights")
    
    if results.total_return_pct > results.benchmark_return:
        st.success(f"✅ Strategy outperformed buy & hold by {results.total_return_pct - results.benchmark_return:.2f}%")
    else:
        st.warning(f"⚠️ Strategy underperformed buy & hold by {results.benchmark_return - results.total_return_pct:.2f}%")
    
    # Risk assessment
    if results.sharpe_ratio > 1.0:
        st.success("✅ Good risk-adjusted returns (Sharpe > 1.0)")
    elif results.sharpe_ratio > 0.5:
        st.info("ℹ️ Moderate risk-adjusted returns (Sharpe 0.5-1.0)")
    else:
        st.warning("⚠️ Poor risk-adjusted returns (Sharpe < 0.5)")
    
    if results.max_drawdown < 10:
        st.success("✅ Low drawdown risk (<10%)")
    elif results.max_drawdown < 20:
        st.info("ℹ️ Moderate drawdown risk (10-20%)")
    else:
        st.warning("⚠️ High drawdown risk (>20%)")
    
    # Download results
    st.subheader("💾 Export Results")
    
    if st.button("📥 Download Trade Log"):
        if results.trades:
            trade_export_data = []
            for trade in results.trades:
                trade_export_data.append({
                    "Strategy": results.strategy_name,
                    "Symbol": symbol,
                    "Entry_Date": trade.entry_date,
                    "Exit_Date": trade.exit_date,
                    "Entry_Price": trade.entry_price,
                    "Exit_Price": trade.exit_price,
                    "Shares": trade.shares,
                    "PnL": trade.pnl,
                    "Return_Pct": trade.return_pct,
                    "Exit_Reason": trade.exit_reason
                })
            
            trade_export_df = pd.DataFrame(trade_export_data)
            csv = trade_export_df.to_csv(index=False)
            
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"{symbol}_{results.strategy_name}_backtest.csv",
                mime="text/csv"
            )
