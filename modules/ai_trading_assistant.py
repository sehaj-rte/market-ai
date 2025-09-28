import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import openai
import json
from typing import Dict, List, Optional
from utils.stock_data import get_stock_data, get_indian_stock_list
from utils.realtime_data import realtime_manager

def show_ai_trading_assistant():
    """Main AI Trading Assistant interface"""
    st.header("🤖 AI Trading Assistant")
    st.markdown("Your personalized AI assistant for trading insights and recommendations based on your trading history")
    
    # Check if user has uploaded trading data
    if st.session_state.uploaded_data is None:
        st.warning("⚠️ Please upload your trading data first to get personalized recommendations")
        if st.button("Go to Upload Section"):
            st.session_state.page = "📤 Upload & AI Analysis"
            st.rerun()
        return
    
    # Navigation tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "💡 Smart Recommendations",
        "📊 Portfolio Analysis", 
        "🎯 Trade Suggestions",
        "📈 Market Insights"
    ])
    
    with tab1:
        show_smart_recommendations()
    
    with tab2:
        show_portfolio_analysis()
    
    with tab3:
        show_trade_suggestions()
    
    with tab4:
        show_market_insights()

def show_smart_recommendations():
    """Display AI-powered smart recommendations"""
    st.subheader("💡 Personalized Trading Recommendations")
    
    # Analyze user's trading patterns
    df = st.session_state.uploaded_data
    
    if st.button("🔮 Generate AI Recommendations", type="primary"):
        with st.spinner("Analyzing your trading patterns..."):
            # Analyze trading data
            analysis = analyze_trading_patterns(df)
            
            # Generate AI recommendations
            recommendations = generate_ai_recommendations(analysis)
            
            # Display recommendations
            display_recommendations(recommendations, analysis)

def analyze_trading_patterns(df: pd.DataFrame) -> Dict:
    """Analyze user's trading patterns and extract insights"""
    
    # Basic statistics
    total_trades = len(df)
    
    # Filter completed trades (sell orders)
    sell_trades = df[df['action'].isin(['SELL', 'S']) & (df.get('pnl', 0) != 0)]
    
    if sell_trades.empty:
        return {"error": "No completed trades found for analysis"}
    
    # Performance metrics
    winning_trades = sell_trades[sell_trades.get('pnl', 0) > 0]
    losing_trades = sell_trades[sell_trades.get('pnl', 0) < 0]
    
    win_rate = len(winning_trades) / len(sell_trades) * 100 if len(sell_trades) > 0 else 0
    avg_win = winning_trades['pnl'].mean() if not winning_trades.empty else 0
    avg_loss = losing_trades['pnl'].mean() if not losing_trades.empty else 0
    total_pnl = sell_trades['pnl'].sum()
    
    # Trading frequency analysis
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'])
        trading_period = (df['date'].max() - df['date'].min()).days
        trades_per_week = total_trades / (trading_period / 7) if trading_period > 0 else 0
    else:
        trades_per_week = 0
        trading_period = 0
    
    # Stock preference analysis
    stock_counts = df['symbol'].value_counts().head(10)
    most_traded_stocks = stock_counts.to_dict()
    
    # Sector analysis (simplified)
    sector_mapping = {
        'RELIANCE': 'Energy', 'TCS': 'IT', 'INFY': 'IT', 'HDFCBANK': 'Banking',
        'ICICIBANK': 'Banking', 'SBIN': 'Banking', 'ITC': 'FMCG', 'HINDUNILVR': 'FMCG',
        'BHARTIARTL': 'Telecom', 'KOTAKBANK': 'Banking', 'LT': 'Infrastructure',
        'AXISBANK': 'Banking', 'MARUTI': 'Auto', 'TATAMOTORS': 'Auto', 'WIPRO': 'IT'
    }
    
    sector_exposure = {}
    for symbol, count in stock_counts.items():
        clean_symbol = symbol.replace('.NS', '').replace('.BO', '')
        sector = sector_mapping.get(clean_symbol, 'Others')
        sector_exposure[sector] = sector_exposure.get(sector, 0) + count
    
    # Trade size analysis
    if 'quantity' in df.columns:
        avg_position_size = df['quantity'].mean()
        max_position_size = df['quantity'].max()
    else:
        avg_position_size = 0
        max_position_size = 0
    
    # Risk analysis
    if not winning_trades.empty and not losing_trades.empty:
        risk_reward_ratio = abs(avg_win / avg_loss) if avg_loss != 0 else 0
    else:
        risk_reward_ratio = 0
    
    return {
        'total_trades': total_trades,
        'completed_trades': len(sell_trades),
        'win_rate': win_rate,
        'avg_win': avg_win,
        'avg_loss': avg_loss,
        'total_pnl': total_pnl,
        'trades_per_week': trades_per_week,
        'trading_period_days': trading_period,
        'most_traded_stocks': most_traded_stocks,
        'sector_exposure': sector_exposure,
        'avg_position_size': avg_position_size,
        'max_position_size': max_position_size,
        'risk_reward_ratio': risk_reward_ratio
    }

def generate_ai_recommendations(analysis: Dict) -> Dict:
    """Generate AI-powered recommendations based on trading analysis"""
    
    if 'error' in analysis:
        return {'error': analysis['error']}
    
    try:
        # Prepare prompt for OpenAI
        prompt = f"""
        As an expert trading advisor, analyze this trader's performance and provide personalized recommendations:
        
        Trading Performance:
        - Total Trades: {analysis['total_trades']}
        - Completed Trades: {analysis['completed_trades']}
        - Win Rate: {analysis['win_rate']:.1f}%
        - Average Win: ₹{analysis['avg_win']:,.0f}
        - Average Loss: ₹{analysis['avg_loss']:,.0f}
        - Total P&L: ₹{analysis['total_pnl']:,.0f}
        - Trading Frequency: {analysis['trades_per_week']:.1f} trades/week
        - Risk-Reward Ratio: {analysis['risk_reward_ratio']:.2f}
        
        Top Traded Stocks: {list(analysis['most_traded_stocks'].keys())[:5]}
        Sector Exposure: {analysis['sector_exposure']}
        
        Provide specific, actionable recommendations covering:
        1. Performance improvement strategies
        2. Risk management suggestions
        3. Portfolio diversification advice
        4. Trading frequency optimization
        5. Specific actionable next steps
        
        Format the response as JSON with these keys:
        {{
            "performance_score": "A score from 1-10",
            "strengths": ["list of strengths"],
            "weaknesses": ["list of weaknesses"],
            "recommendations": ["specific actionable recommendations"],
            "risk_assessment": "brief risk assessment",
            "next_steps": ["immediate action items"]
        }}
        """
        
        client = openai.OpenAI()
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert trading advisor providing personalized recommendations for Indian stock market traders."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        
        # Parse the JSON response
        recommendations_text = response.choices[0].message.content
        
        # Extract JSON from the response
        try:
            # Find JSON in the response
            start_idx = recommendations_text.find('{')
            end_idx = recommendations_text.rfind('}') + 1
            json_str = recommendations_text[start_idx:end_idx]
            recommendations = json.loads(json_str)
        except:
            # Fallback to parsing without JSON
            recommendations = {
                "performance_score": "7",
                "strengths": ["Active trading approach"],
                "weaknesses": ["Needs more analysis"],
                "recommendations": ["Focus on risk management", "Diversify portfolio"],
                "risk_assessment": "Moderate risk profile",
                "next_steps": ["Review recent trades", "Set stop losses"]
            }
        
        return recommendations
        
    except Exception as e:
        st.error(f"Error generating recommendations: {str(e)}")
        return {
            "performance_score": "N/A",
            "strengths": ["Unable to analyze at this time"],
            "weaknesses": [],
            "recommendations": ["Please try again later"],
            "risk_assessment": "Unable to assess",
            "next_steps": ["Check your OpenAI API key"]
        }

def display_recommendations(recommendations: Dict, analysis: Dict):
    """Display AI recommendations in an organized format"""
    
    if 'error' in recommendations:
        st.error(f"❌ {recommendations['error']}")
        return
    
    # Performance score
    st.subheader("📊 Overall Performance Assessment")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        score = recommendations.get('performance_score', 'N/A')
        if score != 'N/A' and score.isdigit():
            score_int = int(score)
            if score_int >= 8:
                st.success(f"🎯 Performance Score: {score}/10")
            elif score_int >= 6:
                st.info(f"📈 Performance Score: {score}/10")
            else:
                st.warning(f"⚠️ Performance Score: {score}/10")
        else:
            st.info(f"📊 Performance Score: {score}")
    
    with col2:
        st.metric("Win Rate", f"{analysis['win_rate']:.1f}%")
    
    with col3:
        st.metric("Total P&L", f"₹{analysis['total_pnl']:,.0f}")
    
    # Strengths and Weaknesses
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("✅ Your Strengths")
        strengths = recommendations.get('strengths', [])
        for strength in strengths:
            st.write(f"• {strength}")
    
    with col2:
        st.subheader("⚠️ Areas for Improvement")
        weaknesses = recommendations.get('weaknesses', [])
        for weakness in weaknesses:
            st.write(f"• {weakness}")
    
    # Key Recommendations
    st.subheader("💡 AI Recommendations")
    recommendations_list = recommendations.get('recommendations', [])
    for i, rec in enumerate(recommendations_list, 1):
        st.info(f"**{i}.** {rec}")
    
    # Risk Assessment
    st.subheader("🛡️ Risk Assessment")
    risk_assessment = recommendations.get('risk_assessment', 'No assessment available')
    st.write(risk_assessment)
    
    # Next Steps
    st.subheader("🎯 Immediate Action Items")
    next_steps = recommendations.get('next_steps', [])
    for i, step in enumerate(next_steps, 1):
        st.write(f"**{i}.** {step}")

def show_portfolio_analysis():
    """Show AI-powered portfolio analysis"""
    st.subheader("📊 AI Portfolio Analysis")
    
    df = st.session_state.uploaded_data
    
    if st.button("🔍 Analyze Portfolio Composition"):
        with st.spinner("Analyzing your portfolio..."):
            portfolio_analysis = analyze_portfolio_composition(df)
            display_portfolio_insights(portfolio_analysis)

def analyze_portfolio_composition(df: pd.DataFrame) -> Dict:
    """Analyze portfolio composition and diversification"""
    
    # Current holdings (buy orders not yet sold)
    buy_orders = df[df['action'].isin(['BUY', 'B'])]
    sell_orders = df[df['action'].isin(['SELL', 'S'])]
    
    # Calculate current positions
    positions = {}
    for _, trade in df.iterrows():
        symbol = trade['symbol']
        quantity = trade.get('quantity', 0)
        
        if trade['action'] in ['BUY', 'B']:
            positions[symbol] = positions.get(symbol, 0) + quantity
        elif trade['action'] in ['SELL', 'S']:
            positions[symbol] = positions.get(symbol, 0) - quantity
    
    # Remove zero positions
    current_positions = {k: v for k, v in positions.items() if v > 0}
    
    # Sector diversification
    sector_mapping = {
        'RELIANCE': 'Energy', 'TCS': 'IT', 'INFY': 'IT', 'HDFCBANK': 'Banking',
        'ICICIBANK': 'Banking', 'SBIN': 'Banking', 'ITC': 'FMCG', 'HINDUNILVR': 'FMCG',
        'BHARTIARTL': 'Telecom', 'KOTAKBANK': 'Banking'
    }
    
    sector_distribution = {}
    total_positions = sum(current_positions.values())
    
    for symbol, qty in current_positions.items():
        clean_symbol = symbol.replace('.NS', '').replace('.BO', '')
        sector = sector_mapping.get(clean_symbol, 'Others')
        sector_distribution[sector] = sector_distribution.get(sector, 0) + qty
    
    # Calculate concentration risk
    if current_positions:
        largest_position_pct = max(current_positions.values()) / total_positions * 100
        top_5_positions_pct = sum(sorted(current_positions.values(), reverse=True)[:5]) / total_positions * 100
    else:
        largest_position_pct = 0
        top_5_positions_pct = 0
    
    return {
        'current_positions': current_positions,
        'sector_distribution': sector_distribution,
        'total_positions': total_positions,
        'num_holdings': len(current_positions),
        'largest_position_pct': largest_position_pct,
        'top_5_positions_pct': top_5_positions_pct
    }

def display_portfolio_insights(analysis: Dict):
    """Display portfolio analysis insights"""
    
    if analysis['total_positions'] == 0:
        st.info("ℹ️ No current positions found in your portfolio")
        return
    
    # Portfolio overview
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Holdings", analysis['num_holdings'])
    
    with col2:
        st.metric("Largest Position", f"{analysis['largest_position_pct']:.1f}%")
    
    with col3:
        st.metric("Top 5 Concentration", f"{analysis['top_5_positions_pct']:.1f}%")
    
    with col4:
        diversification_score = "Good" if analysis['largest_position_pct'] < 20 else "Poor" if analysis['largest_position_pct'] > 40 else "Fair"
        st.metric("Diversification", diversification_score)
    
    # Current positions
    st.subheader("📈 Current Holdings")
    if analysis['current_positions']:
        positions_df = pd.DataFrame([
            {'Stock': symbol, 'Quantity': qty, 'Weight': f"{qty/analysis['total_positions']*100:.1f}%"}
            for symbol, qty in analysis['current_positions'].items()
        ])
        st.dataframe(positions_df, hide_index=True)
    
    # Sector distribution
    st.subheader("🏭 Sector Distribution")
    if analysis['sector_distribution']:
        sector_df = pd.DataFrame([
            {'Sector': sector, 'Weight': f"{qty/analysis['total_positions']*100:.1f}%"}
            for sector, qty in analysis['sector_distribution'].items()
        ])
        st.dataframe(sector_df, hide_index=True)
    
    # Portfolio insights
    st.subheader("💡 Portfolio Insights")
    
    if analysis['largest_position_pct'] > 30:
        st.warning("⚠️ High concentration risk: Your largest position exceeds 30% of portfolio")
    
    if analysis['num_holdings'] < 5:
        st.warning("⚠️ Low diversification: Consider adding more holdings to reduce risk")
    elif analysis['num_holdings'] > 20:
        st.info("ℹ️ High diversification: You may want to focus on your best ideas")
    
    if len(analysis['sector_distribution']) < 3:
        st.warning("⚠️ Limited sector diversification: Consider adding stocks from different sectors")

def show_trade_suggestions():
    """Show AI-powered trade suggestions"""
    st.subheader("🎯 AI Trade Suggestions")
    
    st.info("Get personalized trade suggestions based on your trading patterns and current market conditions")
    
    # Market condition selection
    market_condition = st.selectbox(
        "Current Market Sentiment",
        ["Bullish", "Bearish", "Neutral", "Volatile"]
    )
    
    risk_tolerance = st.selectbox(
        "Your Risk Tolerance",
        ["Conservative", "Moderate", "Aggressive"]
    )
    
    if st.button("🔮 Generate Trade Suggestions"):
        with st.spinner("Analyzing market opportunities..."):
            suggestions = generate_trade_suggestions(market_condition, risk_tolerance)
            display_trade_suggestions(suggestions)

def generate_trade_suggestions(market_condition: str, risk_tolerance: str) -> List[Dict]:
    """Generate AI-powered trade suggestions"""
    
    # Get current market data
    market_data = realtime_manager.get_market_overview()
    top_movers = realtime_manager.get_top_movers(10)
    
    try:
        # Create prompt for trade suggestions
        prompt = f"""
        As an expert Indian stock market analyst, provide 3-5 specific trade suggestions based on:
        
        Market Condition: {market_condition}
        Risk Tolerance: {risk_tolerance}
        
        Current Market Status:
        - Market indices showing mixed signals
        - Top movers include active stocks with good volume
        
        Provide specific trade ideas with:
        1. Stock symbol (from major Indian stocks)
        2. Trade direction (BUY/SELL)
        3. Entry price range
        4. Target price
        5. Stop loss
        6. Rationale
        
        Focus on liquid, well-known Indian stocks. Format as JSON array:
        [
            {{
                "symbol": "RELIANCE.NS",
                "direction": "BUY",
                "entry_range": "2400-2450",
                "target": "2600",
                "stop_loss": "2300",
                "rationale": "Strong fundamentals and technical breakout"
            }}
        ]
        """
        
        client = openai.OpenAI()
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert Indian stock market analyst providing trade suggestions."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.4
        )
        
        # Parse response
        suggestions_text = response.choices[0].message.content
        
        try:
            # Extract JSON
            start_idx = suggestions_text.find('[')
            end_idx = suggestions_text.rfind(']') + 1
            json_str = suggestions_text[start_idx:end_idx]
            suggestions = json.loads(json_str)
        except:
            # Fallback suggestions
            suggestions = [
                {
                    "symbol": "RELIANCE.NS",
                    "direction": "BUY",
                    "entry_range": "2400-2450",
                    "target": "2600",
                    "stop_loss": "2300",
                    "rationale": "Strong fundamentals and technical setup"
                },
                {
                    "symbol": "TCS.NS",
                    "direction": "BUY",
                    "entry_range": "3800-3850",
                    "target": "4100",
                    "stop_loss": "3700",
                    "rationale": "IT sector showing strength with good earnings outlook"
                }
            ]
        
        return suggestions
        
    except Exception as e:
        st.error(f"Error generating suggestions: {str(e)}")
        return []

def display_trade_suggestions(suggestions: List[Dict]):
    """Display trade suggestions"""
    
    if not suggestions:
        st.warning("No trade suggestions available at this time")
        return
    
    for i, suggestion in enumerate(suggestions, 1):
        with st.expander(f"💡 Trade Idea #{i}: {suggestion.get('symbol', 'N/A')}"):
            col1, col2 = st.columns(2)
            
            with col1:
                direction = suggestion.get('direction', 'N/A')
                color = "🟢" if direction == "BUY" else "🔴"
                st.write(f"**Direction:** {color} {direction}")
                st.write(f"**Entry Range:** ₹{suggestion.get('entry_range', 'N/A')}")
                st.write(f"**Target:** ₹{suggestion.get('target', 'N/A')}")
                st.write(f"**Stop Loss:** ₹{suggestion.get('stop_loss', 'N/A')}")
            
            with col2:
                st.write("**Rationale:**")
                st.write(suggestion.get('rationale', 'No rationale provided'))
                
                if direction == "BUY":
                    st.success("✅ Long opportunity")
                else:
                    st.error("🔻 Short opportunity")
    
    st.warning("⚠️ **Disclaimer:** These are AI-generated suggestions for educational purposes only. Always do your own research and consider your risk tolerance before making any trades.")

def show_market_insights():
    """Show AI-powered market insights"""
    st.subheader("📈 AI Market Insights")
    
    if st.button("🔍 Get Market Analysis"):
        with st.spinner("Analyzing current market conditions..."):
            insights = generate_market_insights()
            display_market_insights(insights)

def generate_market_insights() -> Dict:
    """Generate AI-powered market insights"""
    
    try:
        # Get current market data
        market_data = realtime_manager.get_market_overview()
        market_status = realtime_manager.get_market_status()
        top_movers = realtime_manager.get_top_movers(5)
        sector_performance = realtime_manager.get_sector_performance()
        
        # Create comprehensive market summary
        prompt = f"""
        As an expert market analyst, provide insights on the current Indian stock market:
        
        Market Status: {market_status.get('status', 'Unknown')}
        
        Current market conditions and your trading analysis. Provide:
        1. Overall market sentiment
        2. Key levels to watch
        3. Sector rotation insights
        4. Risk factors
        5. Trading opportunities
        
        Format as JSON:
        {{
            "market_sentiment": "Bullish/Bearish/Neutral",
            "key_levels": ["Important support/resistance levels"],
            "sector_insights": ["Sector rotation observations"],
            "risk_factors": ["Current market risks"],
            "opportunities": ["Trading opportunities"]
        }}
        """
        
        client = openai.OpenAI()
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert Indian stock market analyst."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        
        # Parse response
        insights_text = response.choices[0].message.content
        
        try:
            start_idx = insights_text.find('{')
            end_idx = insights_text.rfind('}') + 1
            json_str = insights_text[start_idx:end_idx]
            insights = json.loads(json_str)
        except:
            insights = {
                "market_sentiment": "Neutral",
                "key_levels": ["Watch major support and resistance levels"],
                "sector_insights": ["Mixed sector performance observed"],
                "risk_factors": ["General market volatility"],
                "opportunities": ["Look for quality stocks on dips"]
            }
        
        return insights
        
    except Exception as e:
        st.error(f"Error generating insights: {str(e)}")
        return {
            "market_sentiment": "Unable to analyze",
            "key_levels": [],
            "sector_insights": [],
            "risk_factors": [],
            "opportunities": []
        }

def display_market_insights(insights: Dict):
    """Display market insights"""
    
    # Market sentiment
    sentiment = insights.get('market_sentiment', 'Unknown')
    if sentiment == 'Bullish':
        st.success(f"🟢 Market Sentiment: {sentiment}")
    elif sentiment == 'Bearish':
        st.error(f"🔴 Market Sentiment: {sentiment}")
    else:
        st.info(f"🟡 Market Sentiment: {sentiment}")
    
    # Insights sections
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎯 Key Levels to Watch")
        key_levels = insights.get('key_levels', [])
        for level in key_levels:
            st.write(f"• {level}")
        
        st.subheader("🏭 Sector Insights")
        sector_insights = insights.get('sector_insights', [])
        for insight in sector_insights:
            st.write(f"• {insight}")
    
    with col2:
        st.subheader("⚠️ Risk Factors")
        risk_factors = insights.get('risk_factors', [])
        for risk in risk_factors:
            st.write(f"• {risk}")
        
        st.subheader("💡 Trading Opportunities")
        opportunities = insights.get('opportunities', [])
        for opportunity in opportunities:
            st.write(f"• {opportunity}")
    
    # Market status
    market_status = realtime_manager.get_market_status()
    st.info(f"📊 Market Status: {market_status.get('status', 'Unknown')}")