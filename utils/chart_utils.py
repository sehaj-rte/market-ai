import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
import streamlit as st

def create_candlestick_chart(data, title="Candlestick Chart", height=500, show_volume=True):
    """
    Create a candlestick chart with optional volume
    
    Parameters:
    - data: DataFrame with OHLCV data
    - title: Chart title
    - height: Chart height in pixels
    - show_volume: Whether to show volume subplot
    
    Returns:
    - Plotly figure object
    """
    if data.empty:
        fig = go.Figure()
        fig.add_annotation(
            text="No data available",
            x=0.5, y=0.5,
            xref="paper", yref="paper",
            showarrow=False,
            font=dict(size=20)
        )
        return fig
    
    # Create subplots
    if show_volume:
        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxis=True,
            vertical_spacing=0.1,
            subplot_titles=('Price', 'Volume'),
            row_heights=[0.7, 0.3]
        )
    else:
        fig = go.Figure()
    
    # Add candlestick
    candlestick = go.Candlestick(
        x=data.index,
        open=data['Open'],
        high=data['High'],
        low=data['Low'],
        close=data['Close'],
        name='Price',
        increasing_line_color='green',
        decreasing_line_color='red'
    )
    
    if show_volume:
        fig.add_trace(candlestick, row=1, col=1)
    else:
        fig.add_trace(candlestick)
    
    # Add volume if requested
    if show_volume and 'Volume' in data.columns:
        colors = ['green' if close >= open else 'red' 
                 for close, open in zip(data['Close'], data['Open'])]
        
        volume_trace = go.Bar(
            x=data.index,
            y=data['Volume'],
            name='Volume',
            marker_color=colors,
            opacity=0.6
        )
        fig.add_trace(volume_trace, row=2, col=1)
    
    # Update layout
    fig.update_layout(
        title=title,
        height=height,
        xaxis_rangeslider_visible=False,
        showlegend=True,
        template='plotly_white'
    )
    
    # Update y-axis labels
    if show_volume:
        fig.update_yaxes(title_text="Price (₹)", row=1, col=1)
        fig.update_yaxes(title_text="Volume", row=2, col=1)
    else:
        fig.update_yaxes(title_text="Price (₹)")
    
    fig.update_xaxes(title_text="Date")
    
    return fig

def add_moving_averages(fig, data, periods=[20, 50], row=1, col=1):
    """Add moving averages to existing chart"""
    colors = ['orange', 'blue', 'purple', 'brown']
    
    for i, period in enumerate(periods):
        if len(data) >= period:
            ma = data['Close'].rolling(window=period).mean()
            
            fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=ma,
                    mode='lines',
                    name=f'MA {period}',
                    line=dict(color=colors[i % len(colors)], width=1)
                ),
                row=row, col=col
            )
    
    return fig

def add_bollinger_bands(fig, data, period=20, std_dev=2, row=1, col=1):
    """Add Bollinger Bands to existing chart"""
    if len(data) < period:
        return fig
    
    # Calculate Bollinger Bands
    sma = data['Close'].rolling(window=period).mean()
    std = data['Close'].rolling(window=period).std()
    
    upper_band = sma + (std * std_dev)
    lower_band = sma - (std * std_dev)
    
    # Add upper band
    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=upper_band,
            mode='lines',
            name='BB Upper',
            line=dict(color='gray', dash='dash', width=1)
        ),
        row=row, col=col
    )
    
    # Add lower band
    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=lower_band,
            mode='lines',
            name='BB Lower',
            line=dict(color='gray', dash='dash', width=1),
            fill='tonexty',
            fillcolor='rgba(128,128,128,0.1)'
        ),
        row=row, col=col
    )
    
    # Add middle band (SMA)
    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=sma,
            mode='lines',
            name='BB Middle',
            line=dict(color='gray', width=1)
        ),
        row=row, col=col
    )
    
    return fig

def create_indicator_chart(data, indicator_name, indicator_data, title=None, height=300):
    """Create a standalone indicator chart"""
    if title is None:
        title = f"{indicator_name} Chart"
    
    fig = go.Figure()
    
    if isinstance(indicator_data, pd.Series):
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=indicator_data,
                mode='lines',
                name=indicator_name,
                line=dict(color='purple')
            )
        )
    elif isinstance(indicator_data, dict):
        colors = ['blue', 'red', 'green', 'orange', 'purple']
        for i, (key, values) in enumerate(indicator_data.items()):
            fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=values,
                    mode='lines',
                    name=key,
                    line=dict(color=colors[i % len(colors)])
                )
            )
    
    # Add common indicator levels
    if indicator_name.upper() == 'RSI':
        fig.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="Overbought (70)")
        fig.add_hline(y=30, line_dash="dash", line_color="green", annotation_text="Oversold (30)")
        fig.add_hline(y=50, line_dash="dot", line_color="gray", annotation_text="Neutral (50)")
        fig.update_yaxes(range=[0, 100])
    
    elif indicator_name.upper() == 'STOCHASTIC':
        fig.add_hline(y=80, line_dash="dash", line_color="red", annotation_text="Overbought (80)")
        fig.add_hline(y=20, line_dash="dash", line_color="green", annotation_text="Oversold (20)")
        fig.update_yaxes(range=[0, 100])
    
    fig.update_layout(
        title=title,
        height=height,
        template='plotly_white',
        showlegend=True
    )
    
    fig.update_xaxes(title_text="Date")
    fig.update_yaxes(title_text=indicator_name)
    
    return fig

def create_multi_indicator_chart(data, indicators_dict, title="Multi-Indicator Chart", height=600):
    """Create chart with multiple indicators in subplots"""
    num_indicators = len(indicators_dict)
    
    if num_indicators == 0:
        return go.Figure()
    
    # Create subplots
    subplot_titles = list(indicators_dict.keys())
    fig = make_subplots(
        rows=num_indicators + 1, cols=1,
        shared_xaxis=True,
        vertical_spacing=0.05,
        subplot_titles=['Price'] + subplot_titles,
        row_heights=[0.4] + [0.6/num_indicators] * num_indicators
    )
    
    # Add price chart
    candlestick = go.Candlestick(
        x=data.index,
        open=data['Open'],
        high=data['High'],
        low=data['Low'],
        close=data['Close'],
        name='Price'
    )
    fig.add_trace(candlestick, row=1, col=1)
    
    # Add indicators
    colors = ['purple', 'blue', 'red', 'green', 'orange']
    
    for i, (indicator_name, indicator_data) in enumerate(indicators_dict.items()):
        row = i + 2
        
        if isinstance(indicator_data, pd.Series):
            fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=indicator_data,
                    mode='lines',
                    name=indicator_name,
                    line=dict(color=colors[i % len(colors)])
                ),
                row=row, col=1
            )
        elif isinstance(indicator_data, dict):
            for j, (key, values) in enumerate(indicator_data.items()):
                fig.add_trace(
                    go.Scatter(
                        x=data.index,
                        y=values,
                        mode='lines',
                        name=f"{indicator_name} {key}",
                        line=dict(color=colors[(i+j) % len(colors)])
                    ),
                    row=row, col=1
                )
        
        # Add indicator-specific levels
        if indicator_name.upper() == 'RSI':
            fig.add_hline(y=70, line_dash="dash", line_color="red", row=row, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green", row=row, col=1)
    
    fig.update_layout(
        title=title,
        height=height,
        template='plotly_white',
        xaxis_rangeslider_visible=False
    )
    
    return fig

def add_support_resistance_lines(fig, levels, row=1, col=1):
    """Add support and resistance lines to chart"""
    for level in levels:
        line_color = 'green' if level.get('type') == 'support' else 'red'
        line_style = 'solid' if level.get('strength', 1) > 0.5 else 'dash'
        
        fig.add_hline(
            y=level['price'],
            line_dash=line_style,
            line_color=line_color,
            line_width=2,
            annotation_text=f"{level.get('type', 'Level')}: ₹{level['price']:.2f}",
            annotation_position="right" if level.get('type') == 'resistance' else "left",
            row=row, col=col
        )
    
    return fig

def create_volume_profile_chart(data, title="Volume Profile", height=500):
    """Create a volume profile chart"""
    if data.empty or 'Volume' not in data.columns:
        return go.Figure()
    
    # Calculate price levels and volume
    price_range = data['High'].max() - data['Low'].min()
    num_levels = min(50, len(data))  # Max 50 price levels
    
    price_levels = np.linspace(data['Low'].min(), data['High'].max(), num_levels)
    volume_at_level = np.zeros(len(price_levels))
    
    for i, row in data.iterrows():
        # Find which price levels this candle covers
        candle_low = row['Low']
        candle_high = row['High']
        candle_volume = row['Volume']
        
        # Distribute volume across price levels within this candle
        for j, price in enumerate(price_levels):
            if candle_low <= price <= candle_high:
                volume_at_level[j] += candle_volume / len(price_levels)
    
    # Create horizontal bar chart for volume profile
    fig = make_subplots(
        rows=1, cols=2,
        shared_yaxis=True,
        column_widths=[0.7, 0.3],
        subplot_titles=['Price Chart', 'Volume Profile']
    )
    
    # Add candlestick chart
    candlestick = go.Candlestick(
        x=data.index,
        open=data['Open'],
        high=data['High'],
        low=data['Low'],
        close=data['Close'],
        name='Price'
    )
    fig.add_trace(candlestick, row=1, col=1)
    
    # Add volume profile
    fig.add_trace(
        go.Bar(
            x=volume_at_level,
            y=price_levels,
            orientation='h',
            name='Volume Profile',
            marker_color='lightblue',
            opacity=0.7
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        title=title,
        height=height,
        template='plotly_white',
        xaxis_rangeslider_visible=False
    )
    
    fig.update_yaxes(title_text="Price (₹)")
    fig.update_xaxes(title_text="Date", row=1, col=1)
    fig.update_xaxes(title_text="Volume", row=1, col=2)
    
    return fig

def create_pattern_annotation(fig, pattern_info, data):
    """Add pattern annotations to chart"""
    if not pattern_info:
        return fig
    
    for pattern in pattern_info:
        start_idx = pattern.get('start_idx', 0)
        end_idx = pattern.get('end_idx', len(data)-1)
        
        if start_idx < len(data) and end_idx < len(data):
            start_date = data.index[start_idx]
            end_date = data.index[end_idx]
            
            # Get price range for the pattern
            pattern_data = data.iloc[start_idx:end_idx+1]
            y_min = pattern_data['Low'].min()
            y_max = pattern_data['High'].max()
            
            # Add rectangle to highlight pattern
            color = 'green' if pattern.get('signal') == 'Bullish' else 'red'
            
            fig.add_shape(
                type="rect",
                x0=start_date, x1=end_date,
                y0=y_min, y1=y_max,
                fillcolor=color,
                opacity=0.2,
                line_color=color,
                line_width=2
            )
            
            # Add annotation
            fig.add_annotation(
                x=start_date,
                y=y_max,
                text=f"{pattern.get('type', 'Pattern')}<br>{pattern.get('signal', '')}",
                showarrow=True,
                arrowhead=2,
                arrowcolor=color,
                font=dict(color=color, size=10),
                bgcolor="white",
                bordercolor=color,
                borderwidth=1
            )
    
    return fig

def create_comparison_chart(data_dict, title="Stock Comparison", height=500, normalize=True):
    """Create a comparison chart for multiple stocks"""
    fig = go.Figure()
    
    colors = ['blue', 'red', 'green', 'orange', 'purple', 'brown', 'pink', 'gray']
    
    for i, (symbol, data) in enumerate(data_dict.items()):
        if data.empty:
            continue
        
        if normalize:
            # Normalize to percentage change from start
            normalized_prices = (data['Close'] / data['Close'].iloc[0] - 1) * 100
            y_data = normalized_prices
            y_title = "Return (%)"
        else:
            y_data = data['Close']
            y_title = "Price (₹)"
        
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=y_data,
                mode='lines',
                name=symbol.replace('.NS', ''),
                line=dict(color=colors[i % len(colors)], width=2)
            )
        )
    
    fig.update_layout(
        title=title,
        height=height,
        template='plotly_white',
        showlegend=True,
        hovermode='x unified'
    )
    
    fig.update_xaxes(title_text="Date")
    fig.update_yaxes(title_text=y_title)
    
    return fig

def add_trend_lines(fig, data, method='linear', row=1, col=1):
    """Add trend lines to chart"""
    if len(data) < 10:
        return fig
    
    x_numeric = np.arange(len(data))
    
    if method == 'linear':
        # Simple linear trend for highs and lows
        high_trend = np.polyfit(x_numeric, data['High'].values, 1)
        low_trend = np.polyfit(x_numeric, data['Low'].values, 1)
        
        high_line = np.poly1d(high_trend)(x_numeric)
        low_line = np.poly1d(low_trend)(x_numeric)
        
        # Add trend lines
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=high_line,
                mode='lines',
                name='High Trend',
                line=dict(color='red', dash='dash', width=1)
            ),
            row=row, col=col
        )
        
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=low_line,
                mode='lines',
                name='Low Trend',
                line=dict(color='green', dash='dash', width=1)
            ),
            row=row, col=col
        )
    
    return fig

def format_chart_for_mobile(fig):
    """Optimize chart for mobile viewing"""
    fig.update_layout(
        font=dict(size=10),
        margin=dict(l=20, r=20, t=40, b=20),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    return fig

def create_heatmap(data, title="Correlation Heatmap"):
    """Create correlation heatmap"""
    fig = go.Figure(data=go.Heatmap(
        z=data.values,
        x=data.columns,
        y=data.columns,
        colorscale='RdYlBu_r',
        zmid=0,
        text=data.round(2).values,
        texttemplate="%{text}",
        textfont={"size": 10},
        hoverongaps=False
    ))
    
    fig.update_layout(
        title=title,
        template='plotly_white',
        height=500
    )
    
    return fig
