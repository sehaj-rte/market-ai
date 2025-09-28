import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional
from datetime import datetime
import streamlit as st

@dataclass
class Trade:
    """Represents a single trade"""
    entry_date: datetime
    exit_date: Optional[datetime]
    entry_price: float
    exit_price: Optional[float]
    shares: int
    trade_type: str  # 'LONG' or 'SHORT'
    exit_reason: str = ""
    pnl: float = 0.0
    return_pct: float = 0.0

@dataclass
class BacktestResults:
    """Comprehensive backtest results"""
    trades: List[Trade]
    portfolio_values: List[float]
    dates: List[datetime]
    initial_capital: float
    final_capital: float
    total_return: float
    total_return_pct: float
    num_trades: int
    num_winning_trades: int
    num_losing_trades: int
    win_rate: float
    avg_win: float
    avg_loss: float
    profit_factor: float
    max_drawdown: float
    max_drawdown_duration: int
    sharpe_ratio: float
    calmar_ratio: float
    var_95: float
    strategy_name: str
    benchmark_return: float = 0.0

class AdvancedBacktestingEngine:
    """Advanced backtesting engine for trading strategies"""
    
    def __init__(self):
        self.commission = 0.0025  # 0.25% per trade
        self.slippage = 0.001  # 0.1% slippage
    
    def run_backtest(self, data: pd.DataFrame, strategy_config: Dict) -> BacktestResults:
        """
        Run comprehensive backtest
        
        Parameters:
        data: OHLCV data
        strategy_config: Strategy configuration
        """
        strategy_type = strategy_config['strategy_type']
        
        if strategy_type == "Moving Average Crossover":
            return self._backtest_ma_crossover(data, strategy_config)
        elif strategy_type == "RSI Mean Reversion":
            return self._backtest_rsi_strategy(data, strategy_config)
        elif strategy_type == "Breakout Strategy":
            return self._backtest_breakout_strategy(data, strategy_config)
        elif strategy_type == "Support/Resistance Trading":
            return self._backtest_support_resistance(data, strategy_config)
        elif strategy_type == "MACD Strategy":
            return self._backtest_macd_strategy(data, strategy_config)
        else:
            raise ValueError(f"Unknown strategy type: {strategy_type}")
    
    def _backtest_ma_crossover(self, data: pd.DataFrame, config: Dict) -> BacktestResults:
        """Backtest Moving Average Crossover strategy"""
        df = data.copy()
        
        # Parameters
        fast_period = config.get('fast_ma', 20)
        slow_period = config.get('slow_ma', 50)
        initial_capital = config.get('initial_capital', 100000)
        position_size = config.get('position_size', 100) / 100
        stop_loss = config.get('stop_loss', 5) / 100
        take_profit = config.get('take_profit', 10) / 100
        
        # Calculate indicators
        df['MA_Fast'] = df['Close'].rolling(window=fast_period).mean()
        df['MA_Slow'] = df['Close'].rolling(window=slow_period).mean()
        
        # Generate signals
        df['Signal'] = 0
        df.loc[df['MA_Fast'] > df['MA_Slow'], 'Signal'] = 1
        df.loc[df['MA_Fast'] <= df['MA_Slow'], 'Signal'] = -1
        
        # Remove initial NaN values
        df = df.dropna()
        
        return self._simulate_trading(df, initial_capital, position_size, stop_loss, take_profit, "MA Crossover")
    
    def _backtest_rsi_strategy(self, data: pd.DataFrame, config: Dict) -> BacktestResults:
        """Backtest RSI Mean Reversion strategy"""
        df = data.copy()
        
        # Parameters
        rsi_period = config.get('rsi_period', 14)
        oversold = config.get('oversold_level', 30)
        overbought = config.get('overbought_level', 70)
        initial_capital = config.get('initial_capital', 100000)
        position_size = config.get('position_size', 100) / 100
        stop_loss = config.get('stop_loss', 5) / 100
        take_profit = config.get('take_profit', 10) / 100
        
        # Calculate RSI
        df['RSI'] = self._calculate_rsi(df['Close'], rsi_period)
        
        # Generate signals
        df['Signal'] = 0
        df.loc[df['RSI'] < oversold, 'Signal'] = 1  # Buy oversold
        df.loc[df['RSI'] > overbought, 'Signal'] = -1  # Sell overbought
        
        df = df.dropna()
        
        return self._simulate_trading(df, initial_capital, position_size, stop_loss, take_profit, "RSI Mean Reversion")
    
    def _backtest_breakout_strategy(self, data: pd.DataFrame, config: Dict) -> BacktestResults:
        """Backtest Breakout strategy"""
        df = data.copy()
        
        # Parameters
        lookback = config.get('lookback_period', 20)
        volume_threshold = config.get('volume_threshold', 1.5)
        initial_capital = config.get('initial_capital', 100000)
        position_size = config.get('position_size', 100) / 100
        stop_loss = config.get('stop_loss', 5) / 100
        take_profit = config.get('take_profit', 10) / 100
        
        # Calculate indicators
        df['High_Max'] = df['High'].rolling(window=lookback).max()
        df['Low_Min'] = df['Low'].rolling(window=lookback).min()
        df['Volume_MA'] = df['Volume'].rolling(window=lookback).mean()
        
        # Generate signals
        df['Signal'] = 0
        
        # Bullish breakout: price breaks above recent high with volume
        breakout_condition = (
            (df['Close'] > df['High_Max'].shift(1)) & 
            (df['Volume'] > df['Volume_MA'] * volume_threshold)
        )
        df.loc[breakout_condition, 'Signal'] = 1
        
        # Bearish breakdown: price breaks below recent low with volume
        breakdown_condition = (
            (df['Close'] < df['Low_Min'].shift(1)) & 
            (df['Volume'] > df['Volume_MA'] * volume_threshold)
        )
        df.loc[breakdown_condition, 'Signal'] = -1
        
        df = df.dropna()
        
        return self._simulate_trading(df, initial_capital, position_size, stop_loss, take_profit, "Breakout Strategy")
    
    def _backtest_support_resistance(self, data: pd.DataFrame, config: Dict) -> BacktestResults:
        """Backtest Support/Resistance strategy"""
        df = data.copy()
        
        # Parameters
        lookback = config.get('lookback_period', 20)
        threshold = config.get('threshold', 0.02)  # 2% threshold
        initial_capital = config.get('initial_capital', 100000)
        position_size = config.get('position_size', 100) / 100
        stop_loss = config.get('stop_loss', 5) / 100
        take_profit = config.get('take_profit', 10) / 100
        
        # Find support and resistance levels
        df['Resistance'] = df['High'].rolling(window=lookback).max()
        df['Support'] = df['Low'].rolling(window=lookback).min()
        
        # Generate signals using proper proximity logic
        df['Signal'] = 0
        
        # Buy when price is near support (within threshold)
        support_proximity = abs((df['Close'] - df['Support']) / df['Support'])
        support_buy = (support_proximity <= threshold) & (df['Close'] > df['Support'])
        df.loc[support_buy, 'Signal'] = 1
        
        # Sell when price is near resistance (within threshold)
        resistance_proximity = abs((df['Close'] - df['Resistance']) / df['Resistance'])
        resistance_sell = (resistance_proximity <= threshold) & (df['Close'] < df['Resistance'])
        df.loc[resistance_sell, 'Signal'] = -1
        
        df = df.dropna()
        
        return self._simulate_trading(df, initial_capital, position_size, stop_loss, take_profit, "Support/Resistance")
    
    def _backtest_macd_strategy(self, data: pd.DataFrame, config: Dict) -> BacktestResults:
        """Backtest MACD strategy"""
        df = data.copy()
        
        # Parameters
        fast_period = config.get('macd_fast', 12)
        slow_period = config.get('macd_slow', 26)
        signal_period = config.get('macd_signal', 9)
        initial_capital = config.get('initial_capital', 100000)
        position_size = config.get('position_size', 100) / 100
        stop_loss = config.get('stop_loss', 5) / 100
        take_profit = config.get('take_profit', 10) / 100
        
        # Calculate MACD
        df['EMA_Fast'] = df['Close'].ewm(span=fast_period).mean()
        df['EMA_Slow'] = df['Close'].ewm(span=slow_period).mean()
        df['MACD'] = df['EMA_Fast'] - df['EMA_Slow']
        df['MACD_Signal'] = df['MACD'].ewm(span=signal_period).mean()
        df['MACD_Hist'] = df['MACD'] - df['MACD_Signal']
        
        # Generate signals
        df['Signal'] = 0
        
        # Buy when MACD crosses above signal line
        bullish_cross = (df['MACD'] > df['MACD_Signal']) & (df['MACD'].shift(1) <= df['MACD_Signal'].shift(1))
        df.loc[bullish_cross, 'Signal'] = 1
        
        # Sell when MACD crosses below signal line
        bearish_cross = (df['MACD'] < df['MACD_Signal']) & (df['MACD'].shift(1) >= df['MACD_Signal'].shift(1))
        df.loc[bearish_cross, 'Signal'] = -1
        
        df = df.dropna()
        
        return self._simulate_trading(df, initial_capital, position_size, stop_loss, take_profit, "MACD Strategy")
    
    def _simulate_trading(self, df: pd.DataFrame, initial_capital: float, position_size: float, 
                         stop_loss: float, take_profit: float, strategy_name: str) -> BacktestResults:
        """Simulate actual trading with proper position management (long and short)"""
        
        portfolio_value = initial_capital
        cash = initial_capital
        shares = 0
        trades = []
        portfolio_values = [initial_capital]
        dates = [df.index[0]]
        
        current_trade = None
        
        for i in range(1, len(df)):
            current_price = df['Close'].iloc[i]
            current_high = df['High'].iloc[i]
            current_low = df['Low'].iloc[i]
            current_date = df.index[i]
            current_signal = df['Signal'].iloc[i]
            prev_signal = df['Signal'].iloc[i-1]
            
            # Check for exit conditions if in position
            if current_trade is not None:
                exit_condition = False
                exit_reason = ""
                exit_price = current_price
                
                if current_trade.trade_type == 'LONG':
                    # Stop loss check using intrabar low
                    if current_low <= current_trade.entry_price * (1 - stop_loss):
                        exit_condition = True
                        exit_reason = "Stop Loss"
                        exit_price = current_trade.entry_price * (1 - stop_loss)
                    
                    # Take profit check using intrabar high
                    elif current_high >= current_trade.entry_price * (1 + take_profit):
                        exit_condition = True
                        exit_reason = "Take Profit"
                        exit_price = current_trade.entry_price * (1 + take_profit)
                    
                    # Signal exit check
                    elif current_signal == -1 and prev_signal != -1:
                        exit_condition = True
                        exit_reason = "Signal Exit"
                
                elif current_trade.trade_type == 'SHORT':
                    # Stop loss check using intrabar high
                    if current_high >= current_trade.entry_price * (1 + stop_loss):
                        exit_condition = True
                        exit_reason = "Stop Loss"
                        exit_price = current_trade.entry_price * (1 + stop_loss)
                    
                    # Take profit check using intrabar low
                    elif current_low <= current_trade.entry_price * (1 - take_profit):
                        exit_condition = True
                        exit_reason = "Take Profit"
                        exit_price = current_trade.entry_price * (1 - take_profit)
                    
                    # Signal exit check
                    elif current_signal == 1 and prev_signal != 1:
                        exit_condition = True
                        exit_reason = "Signal Exit"
                
                # Execute exit
                if exit_condition:
                    if current_trade.trade_type == 'LONG':
                        # Long exit
                        adjusted_exit_price = exit_price * (1 - self.slippage)
                        gross_proceeds = shares * adjusted_exit_price
                        net_proceeds = gross_proceeds * (1 - self.commission)
                        cash += net_proceeds
                        
                        # Calculate P&L
                        entry_cost = shares * current_trade.entry_price * (1 + self.commission)
                        current_trade.pnl = net_proceeds - entry_cost
                        
                    else:  # SHORT
                        # Short exit (buy to cover)
                        adjusted_exit_price = exit_price * (1 + self.slippage)
                        cover_cost = shares * adjusted_exit_price * (1 + self.commission)
                        cash -= cover_cost
                        
                        # Calculate P&L for short
                        entry_proceeds = shares * current_trade.entry_price * (1 - self.commission)
                        current_trade.pnl = entry_proceeds - cover_cost
                    
                    # Complete the trade
                    current_trade.exit_date = current_date
                    current_trade.exit_price = adjusted_exit_price
                    current_trade.exit_reason = exit_reason
                    current_trade.return_pct = (current_trade.pnl / (shares * current_trade.entry_price)) * 100
                    
                    trades.append(current_trade)
                    shares = 0
                    current_trade = None
            
            # Check for entry conditions if not in position
            if current_trade is None:
                # Long entry
                if current_signal == 1 and prev_signal != 1:
                    trade_amount = cash * position_size
                    adjusted_price = current_price * (1 + self.slippage)
                    max_shares = int(trade_amount / (adjusted_price * (1 + self.commission)))
                    
                    if max_shares > 0:
                        shares = max_shares
                        cost = shares * adjusted_price * (1 + self.commission)
                        cash -= cost
                        
                        current_trade = Trade(
                            entry_date=current_date,
                            exit_date=None,
                            entry_price=adjusted_price,
                            exit_price=None,
                            shares=shares,
                            trade_type='LONG'
                        )
                
                # Short entry
                elif current_signal == -1 and prev_signal != -1:
                    trade_amount = cash * position_size
                    adjusted_price = current_price * (1 - self.slippage)
                    max_shares = int(trade_amount / (adjusted_price * (1 + self.commission)))
                    
                    if max_shares > 0:
                        shares = max_shares
                        proceeds = shares * adjusted_price * (1 - self.commission)
                        cash += proceeds
                        
                        current_trade = Trade(
                            entry_date=current_date,
                            exit_date=None,
                            entry_price=adjusted_price,
                            exit_price=None,
                            shares=shares,
                            trade_type='SHORT'
                        )
            
            # Update portfolio value
            if shares > 0 and current_trade:
                if current_trade.trade_type == 'LONG':
                    portfolio_value = cash + (shares * current_price)
                else:  # SHORT
                    # For short positions, value decreases as price increases
                    unrealized_pnl = shares * (current_trade.entry_price - current_price)
                    portfolio_value = cash + unrealized_pnl
            else:
                portfolio_value = cash
                
            portfolio_values.append(portfolio_value)
            dates.append(current_date)
        
        # Calculate comprehensive metrics
        return self._calculate_metrics(trades, portfolio_values, dates, initial_capital, strategy_name, df)
    
    def _calculate_metrics(self, trades: List[Trade], portfolio_values: List[float], 
                          dates: List[datetime], initial_capital: float, 
                          strategy_name: str, df: pd.DataFrame) -> BacktestResults:
        """Calculate comprehensive backtest metrics"""
        
        final_capital = portfolio_values[-1]
        total_return = final_capital - initial_capital
        total_return_pct = (total_return / initial_capital) * 100
        
        # Trade statistics
        num_trades = len(trades)
        winning_trades = [t for t in trades if t.pnl > 0]
        losing_trades = [t for t in trades if t.pnl < 0]
        
        num_winning_trades = len(winning_trades)
        num_losing_trades = len(losing_trades)
        win_rate = (num_winning_trades / num_trades * 100) if num_trades > 0 else 0
        
        avg_win = np.mean([t.pnl for t in winning_trades]) if winning_trades else 0
        avg_loss = np.mean([t.pnl for t in losing_trades]) if losing_trades else 0
        
        # Profit factor
        gross_profits = sum([t.pnl for t in winning_trades])
        gross_losses = abs(sum([t.pnl for t in losing_trades]))
        profit_factor = gross_profits / gross_losses if gross_losses > 0 else float('inf')
        
        # Risk metrics
        if len(portfolio_values) > 1:
            returns = np.diff(portfolio_values) / np.array(portfolio_values[:-1])
            returns = returns[np.isfinite(returns)]  # Remove inf/nan values
        else:
            returns = np.array([])
        
        # Maximum drawdown and duration
        portfolio_array = np.asarray(portfolio_values)
        peak_values = np.maximum.accumulate(portfolio_array)
        drawdowns = (portfolio_array - peak_values) / peak_values
        max_drawdown = float(-np.min(drawdowns)) * 100 if drawdowns.size > 0 else 0
        
        # Calculate maximum drawdown duration
        max_drawdown_duration = 0
        current_dd_duration = 0
        for i, dd in enumerate(drawdowns):
            if dd < 0:
                current_dd_duration += 1
            else:
                max_drawdown_duration = max(max_drawdown_duration, current_dd_duration)
                current_dd_duration = 0
        max_drawdown_duration = max(max_drawdown_duration, current_dd_duration)
        
        # Sharpe ratio (assuming risk-free rate of 6%)
        risk_free_rate = 0.06 / 252  # Daily risk-free rate
        if len(returns) > 1:
            excess_returns = returns - risk_free_rate
            sharpe_ratio = np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(252) if np.std(excess_returns) > 0 else 0
        else:
            sharpe_ratio = 0
        
        # Calmar ratio (correct annualization)
        if len(portfolio_values) > 1:
            trading_days = len(portfolio_values) - 1
            annual_return = ((final_capital / initial_capital) ** (252 / trading_days)) - 1 if trading_days > 0 else 0
            calmar_ratio = annual_return / (max_drawdown / 100) if max_drawdown > 0 else 0
        else:
            annual_return = 0
            calmar_ratio = 0
        
        # Value at Risk (95% confidence) with safety check
        if len(returns) > 0:
            var_95 = np.percentile(returns, 5) * 100
        else:
            var_95 = 0
        
        # Benchmark return (buy and hold)
        benchmark_return = ((df['Close'].iloc[-1] / df['Close'].iloc[0]) - 1) * 100
        
        return BacktestResults(
            trades=trades,
            portfolio_values=portfolio_values,
            dates=dates,
            initial_capital=initial_capital,
            final_capital=final_capital,
            total_return=total_return,
            total_return_pct=total_return_pct,
            num_trades=num_trades,
            num_winning_trades=num_winning_trades,
            num_losing_trades=num_losing_trades,
            win_rate=win_rate,
            avg_win=avg_win,
            avg_loss=avg_loss,
            profit_factor=profit_factor,
            max_drawdown=max_drawdown,
            max_drawdown_duration=max_drawdown_duration,
            sharpe_ratio=sharpe_ratio,
            calmar_ratio=calmar_ratio,
            var_95=var_95,
            strategy_name=strategy_name,
            benchmark_return=benchmark_return
        )
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate RSI indicator"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

def create_backtest_charts(results: BacktestResults, df: pd.DataFrame) -> go.Figure:
    """Create comprehensive backtest visualization"""
    
    # Create subplots
    fig = make_subplots(
        rows=3, cols=2,
        subplot_titles=[
            'Portfolio Value Over Time',
            'Drawdown',
            'Trade Distribution',
            'Monthly Returns',
            'Risk-Return Scatter',
            'Rolling Sharpe Ratio'
        ],
        specs=[[{"secondary_y": False}, {"secondary_y": False}],
               [{"secondary_y": False}, {"secondary_y": False}],
               [{"secondary_y": False}, {"secondary_y": False}]]
    )
    
    # Portfolio value chart
    fig.add_trace(
        go.Scatter(
            x=results.dates,
            y=results.portfolio_values,
            name='Portfolio Value',
            line=dict(color='blue', width=2)
        ),
        row=1, col=1
    )
    
    # Benchmark comparison
    benchmark_values = [results.initial_capital * (1 + results.benchmark_return/100 * i/len(results.dates)) 
                       for i in range(len(results.dates))]
    fig.add_trace(
        go.Scatter(
            x=results.dates,
            y=benchmark_values,
            name='Buy & Hold',
            line=dict(color='gray', width=1, dash='dash')
        ),
        row=1, col=1
    )
    
    # Drawdown
    peak_values = np.maximum.accumulate(results.portfolio_values)
    drawdowns = [(val - peak) / peak * 100 for val, peak in zip(results.portfolio_values, peak_values)]
    
    fig.add_trace(
        go.Scatter(
            x=results.dates,
            y=drawdowns,
            name='Drawdown %',
            fill='tonexty',
            fillcolor='rgba(255,0,0,0.3)',
            line=dict(color='red')
        ),
        row=1, col=2
    )
    
    # Trade distribution
    if results.trades:
        trade_pnls = [trade.pnl for trade in results.trades]
        fig.add_trace(
            go.Histogram(
                x=trade_pnls,
                name='Trade P&L',
                nbinsx=20,
                marker_color='lightblue'
            ),
            row=2, col=1
        )
    
    # Monthly returns
    portfolio_df = pd.DataFrame({
        'Date': results.dates,
        'Value': results.portfolio_values
    })
    portfolio_df.set_index('Date', inplace=True)
    monthly_returns = portfolio_df['Value'].resample('M').last().pct_change() * 100
    
    colors = ['green' if ret > 0 else 'red' for ret in monthly_returns]
    fig.add_trace(
        go.Bar(
            x=monthly_returns.index,
            y=monthly_returns.values,
            name='Monthly Returns %',
            marker_color=colors
        ),
        row=2, col=2
    )
    
    # Update layout
    fig.update_layout(
        height=800,
        title_text=f"Comprehensive Backtest Results - {results.strategy_name}",
        showlegend=True
    )
    
    return fig

# Global instance
backtest_engine = AdvancedBacktestingEngine()