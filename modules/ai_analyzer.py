import streamlit as st
import pandas as pd
import json
import os
from openai import OpenAI
from datetime import datetime, timedelta
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# the newest OpenAI model is "gpt-5" which was released August 7, 2025.
# do not change this unless explicitly requested by the user
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
openai = OpenAI(api_key=OPENAI_API_KEY)

def analyze_trades(df):
    """Main function to analyze trades using AI"""
    st.header("🤖 AI-Powered Trade Analysis")
    
    if df is None or df.empty:
        st.warning("⚠️ No trading data available. Please upload your CSV file first.")
        return
    
    # Calculate P&L for analysis
    df_with_pnl = calculate_pnl(df)
    
    # Show overall performance
    show_performance_summary(df_with_pnl)
    
    # AI Analysis sections
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🔍 Analyze Winning Trades", use_container_width=True):
            analyze_winning_trades(df_with_pnl)
    
    with col2:
        if st.button("❌ Analyze Losing Trades", use_container_width=True):
            analyze_losing_trades(df_with_pnl)
    
    # Additional analysis options
    st.subheader("Advanced Analysis")
    
    analysis_type = st.selectbox(
        "Choose analysis type:",
        [
            "Overall Trading Pattern Analysis",
            "Risk Management Analysis", 
            "Timing Analysis",
            "Stock Selection Analysis"
        ]
    )
    
    if st.button("🚀 Run Advanced Analysis"):
        run_advanced_analysis(df_with_pnl, analysis_type)

def calculate_pnl(df):
    """Calculate profit and loss for each trade pair"""
    df_calc = df.copy()
    df_calc['pnl'] = 0
    df_calc['pnl_percentage'] = 0
    
    # Group by symbol to calculate P&L
    for symbol in df_calc['symbol'].unique():
        symbol_trades = df_calc[df_calc['symbol'] == symbol].copy()
        symbol_trades = symbol_trades.sort_values('date')
        
        position = 0
        avg_price = 0
        
        for idx, trade in symbol_trades.iterrows():
            if trade['action'] in ['BUY', 'B']:
                if position <= 0:
                    position = trade['quantity']
                    avg_price = trade['price']
                else:
                    # Averaging up
                    total_value = (position * avg_price) + (trade['quantity'] * trade['price'])
                    position += trade['quantity']
                    avg_price = total_value / position
            
            elif trade['action'] in ['SELL', 'S']:
                if position > 0:
                    sell_qty = min(trade['quantity'], position)
                    pnl = sell_qty * (trade['price'] - avg_price)
                    pnl_pct = ((trade['price'] - avg_price) / avg_price) * 100
                    
                    df_calc.loc[idx, 'pnl'] = pnl
                    df_calc.loc[idx, 'pnl_percentage'] = pnl_pct
                    
                    position -= sell_qty
    
    return df_calc

def show_performance_summary(df):
    """Display overall performance metrics"""
    st.subheader("📊 Performance Summary")
    
    # Filter only sell trades for P&L calculation
    sell_trades = df[df['action'].isin(['SELL', 'S']) & (df['pnl'] != 0)]
    
    if sell_trades.empty:
        st.warning("⚠️ No completed trades found for P&L analysis.")
        return
    
    total_pnl = sell_trades['pnl'].sum()
    winning_trades = sell_trades[sell_trades['pnl'] > 0]
    losing_trades = sell_trades[sell_trades['pnl'] < 0]
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total P&L", f"₹{total_pnl:,.2f}")
    
    with col2:
        win_rate = len(winning_trades) / len(sell_trades) * 100
        st.metric("Win Rate", f"{win_rate:.1f}%")
    
    with col3:
        avg_win = winning_trades['pnl'].mean() if not winning_trades.empty else 0
        st.metric("Avg Win", f"₹{avg_win:,.2f}")
    
    with col4:
        avg_loss = losing_trades['pnl'].mean() if not losing_trades.empty else 0
        st.metric("Avg Loss", f"₹{avg_loss:,.2f}")
    
    # P&L Chart
    if not sell_trades.empty:
        fig = go.Figure()
        
        # Cumulative P&L
        sell_trades_sorted = sell_trades.sort_values('date')
        cumulative_pnl = sell_trades_sorted['pnl'].cumsum()
        
        fig.add_trace(go.Scatter(
            x=sell_trades_sorted['date'],
            y=cumulative_pnl,
            mode='lines+markers',
            name='Cumulative P&L',
            line=dict(color='green' if total_pnl > 0 else 'red')
        ))
        
        fig.update_layout(
            title="Cumulative P&L Over Time",
            xaxis_title="Date",
            yaxis_title="P&L (₹)",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)

def analyze_winning_trades(df):
    """Analyze winning trades using AI"""
    sell_trades = df[df['action'].isin(['SELL', 'S']) & (df['pnl'] > 0)]
    
    if sell_trades.empty:
        st.warning("⚠️ No winning trades found.")
        return
    
    st.subheader("🏆 Winning Trades Analysis")
    
    with st.spinner("🤖 AI is analyzing your winning trades..."):
        # Prepare data for AI analysis
        analysis_data = prepare_trade_analysis_data(sell_trades, "winning")
        
        try:
            response = openai.chat.completions.create(
                model="gpt-5",
                messages=[
                    {
                        "role": "system",
                        "content": """You are an expert stock market analyst. Analyze the winning trades data and provide insights on what the trader did right. Focus on patterns in timing, stock selection, holding periods, and market conditions. Provide actionable insights in JSON format with the following structure:
                        {
                            "key_patterns": ["pattern1", "pattern2"],
                            "timing_insights": "insights about timing",
                            "stock_selection": "insights about stock choices",
                            "recommendations": ["recommendation1", "recommendation2"],
                            "risk_management": "risk management observations"
                        }"""
                    },
                    {
                        "role": "user", 
                        "content": f"Analyze these winning trades and identify success patterns: {analysis_data}"
                    }
                ],
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            if content:
                analysis = json.loads(content)
            else:
                analysis = {}
            display_trade_analysis(analysis, "winning")
            
        except Exception as e:
            st.error(f"❌ AI analysis failed: {str(e)}")

def analyze_losing_trades(df):
    """Analyze losing trades using AI"""
    sell_trades = df[df['action'].isin(['SELL', 'S']) & (df['pnl'] < 0)]
    
    if sell_trades.empty:
        st.warning("⚠️ No losing trades found.")
        return
    
    st.subheader("❌ Losing Trades Analysis")
    
    with st.spinner("🤖 AI is analyzing your losing trades..."):
        # Prepare data for AI analysis
        analysis_data = prepare_trade_analysis_data(sell_trades, "losing")
        
        try:
            response = openai.chat.completions.create(
                model="gpt-5",
                messages=[
                    {
                        "role": "system",
                        "content": """You are an expert stock market analyst. Analyze the losing trades data and identify what went wrong. Focus on patterns in timing, stock selection, holding periods, and market conditions. Provide actionable insights to avoid future losses in JSON format with the following structure:
                        {
                            "key_mistakes": ["mistake1", "mistake2"],
                            "timing_issues": "insights about poor timing",
                            "stock_selection_errors": "insights about poor stock choices",
                            "improvements": ["improvement1", "improvement2"],
                            "risk_management_failures": "risk management observations"
                        }"""
                    },
                    {
                        "role": "user",
                        "content": f"Analyze these losing trades and identify failure patterns: {analysis_data}"
                    }
                ],
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            if content:
                analysis = json.loads(content)
            else:
                analysis = {}
            display_trade_analysis(analysis, "losing")
            
        except Exception as e:
            st.error(f"❌ AI analysis failed: {str(e)}")

def prepare_trade_analysis_data(trades_df, trade_type):
    """Prepare trade data for AI analysis"""
    analysis_data = {
        "trade_type": trade_type,
        "total_trades": len(trades_df),
        "date_range": {
            "start": trades_df['date'].min().strftime('%Y-%m-%d'),
            "end": trades_df['date'].max().strftime('%Y-%m-%d')
        },
        "stocks_traded": trades_df['symbol'].unique().tolist(),
        "pnl_stats": {
            "total": trades_df['pnl'].sum(),
            "average": trades_df['pnl'].mean(),
            "median": trades_df['pnl'].median(),
            "max": trades_df['pnl'].max(),
            "min": trades_df['pnl'].min()
        },
        "top_performers": trades_df.nlargest(5, 'pnl')[['symbol', 'date', 'pnl', 'pnl_percentage']].to_dict('records'),
        "time_distribution": trades_df.groupby(trades_df['date'].dt.hour)['pnl'].mean().to_dict(),
        "day_of_week": trades_df.groupby(trades_df['date'].dt.day_name())['pnl'].mean().to_dict()
    }
    
    return json.dumps(analysis_data)

def display_trade_analysis(analysis, trade_type):
    """Display AI analysis results"""
    if trade_type == "winning":
        st.success("🏆 **Winning Trade Patterns Identified**")
        
        st.subheader("🎯 Key Success Patterns")
        for pattern in analysis.get("key_patterns", []):
            st.write(f"✅ {pattern}")
        
        st.subheader("⏰ Timing Insights")
        st.info(analysis.get("timing_insights", "No timing insights available"))
        
        st.subheader("📈 Stock Selection")
        st.info(analysis.get("stock_selection", "No stock selection insights available"))
        
        st.subheader("💡 Recommendations")
        for rec in analysis.get("recommendations", []):
            st.write(f"🎯 {rec}")
        
        st.subheader("🛡️ Risk Management")
        st.info(analysis.get("risk_management", "No risk management insights available"))
        
    else:  # losing trades
        st.error("❌ **Areas for Improvement Identified**")
        
        st.subheader("⚠️ Key Mistakes")
        for mistake in analysis.get("key_mistakes", []):
            st.write(f"❌ {mistake}")
        
        st.subheader("⏰ Timing Issues")
        st.warning(analysis.get("timing_issues", "No timing issues identified"))
        
        st.subheader("📉 Stock Selection Errors")
        st.warning(analysis.get("stock_selection_errors", "No stock selection errors identified"))
        
        st.subheader("🔧 Suggested Improvements")
        for improvement in analysis.get("improvements", []):
            st.write(f"💡 {improvement}")
        
        st.subheader("🛡️ Risk Management Failures")
        st.warning(analysis.get("risk_management_failures", "No risk management failures identified"))

def run_advanced_analysis(df, analysis_type):
    """Run advanced AI analysis based on selected type"""
    st.subheader(f"🔬 {analysis_type}")
    
    with st.spinner("🤖 Running advanced AI analysis..."):
        analysis_prompts = {
            "Overall Trading Pattern Analysis": "Analyze the overall trading patterns, frequency, and behavior. Identify the trader's style and provide insights on consistency.",
            "Risk Management Analysis": "Analyze risk management practices including position sizing, stop losses, and portfolio diversification.",
            "Timing Analysis": "Analyze entry and exit timing patterns, including time of day, day of week, and market condition preferences.",
            "Stock Selection Analysis": "Analyze stock selection criteria and preferences, sector exposure, and performance across different stock categories."
        }
        
        prompt = analysis_prompts.get(analysis_type, "Provide general trading analysis.")
        
        try:
            # Prepare comprehensive data
            sell_trades = df[df['action'].isin(['SELL', 'S']) & (df['pnl'] != 0)]
            analysis_data = prepare_trade_analysis_data(sell_trades, "comprehensive")
            
            response = openai.chat.completions.create(
                model="gpt-5",
                messages=[
                    {
                        "role": "system",
                        "content": f"""You are an expert stock market analyst. {prompt} Provide detailed insights and actionable recommendations in JSON format with the following structure:
                        {{
                            "analysis_type": "{analysis_type}",
                            "key_findings": ["finding1", "finding2"],
                            "strengths": ["strength1", "strength2"],
                            "weaknesses": ["weakness1", "weakness2"],
                            "recommendations": ["rec1", "rec2"],
                            "action_items": ["action1", "action2"]
                        }}"""
                    },
                    {
                        "role": "user",
                        "content": f"Perform {analysis_type.lower()} on this trading data: {analysis_data}"
                    }
                ],
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            if content:
                analysis = json.loads(content)
            else:
                analysis = {}
            
            # Display results
            st.success(f"✅ {analysis_type} Complete")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🔍 Key Findings")
                for finding in analysis.get("key_findings", []):
                    st.write(f"• {finding}")
                
                st.subheader("💪 Strengths")
                for strength in analysis.get("strengths", []):
                    st.success(f"✅ {strength}")
            
            with col2:
                st.subheader("⚠️ Areas for Improvement")
                for weakness in analysis.get("weaknesses", []):
                    st.warning(f"⚠️ {weakness}")
                
                st.subheader("🎯 Action Items")
                for action in analysis.get("action_items", []):
                    st.info(f"📋 {action}")
            
            st.subheader("💡 Recommendations")
            for rec in analysis.get("recommendations", []):
                st.write(f"🎯 {rec}")
                
        except Exception as e:
            st.error(f"❌ Advanced analysis failed: {str(e)}")
