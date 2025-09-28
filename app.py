import streamlit as st
import pandas as pd
from modules import data_handler, ai_analyzer, technical_indicators, support_resistance
from modules import pattern_recognition, market_replay, education, ai_trading_assistant
from utils.realtime_data import get_market_dashboard_data

# Configure page
st.set_page_config(
    page_title="Indian Stock Market Analysis",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'uploaded_data' not in st.session_state:
    st.session_state.uploaded_data = None
if 'selected_stock' not in st.session_state:
    st.session_state.selected_stock = 'RELIANCE.NS'

def main():
    st.title("🇮🇳 Indian Stock Market Analysis Platform")
    st.markdown("### AI-Powered Trading Analysis & Education")
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a section:",
        [
            "📊 Dashboard",
            "📤 Upload & AI Analysis", 
            "📈 Technical Indicators",
            "🎯 Support & Resistance",
            "🔍 Pattern Recognition",
            "⏮️ Market Replay",
            "🤖 AI Trading Assistant",
            "📚 Trading Education"
        ]
    )
    
    # Main content based on selected page
    if page == "📊 Dashboard":
        show_dashboard()
    elif page == "📤 Upload & AI Analysis":
        data_handler.show_upload_section()
        if st.session_state.uploaded_data is not None:
            ai_analyzer.analyze_trades(st.session_state.uploaded_data)
    elif page == "📈 Technical Indicators":
        technical_indicators.show_indicators_dashboard()
    elif page == "🎯 Support & Resistance":
        support_resistance.show_support_resistance()
    elif page == "🔍 Pattern Recognition":
        pattern_recognition.show_pattern_guide()
    elif page == "⏮️ Market Replay":
        market_replay.show_market_replay()
    elif page == "🤖 AI Trading Assistant":
        ai_trading_assistant.show_ai_trading_assistant()
    elif page == "📚 Trading Education":
        education.show_education_content()

def show_dashboard():
    st.header("Market Overview Dashboard")
    
    # Get real-time market data
    with st.spinner("Loading real-time market data..."):
        dashboard_data = get_market_dashboard_data()
    
    # Market status
    market_status = dashboard_data['market_status']
    if market_status['is_open']:
        st.success(f"🟢 {market_status['status']}")
    else:
        st.info(f"🔴 {market_status['status']}")
    
    # Major indices with real-time data
    st.subheader("📊 Major Indices")
    indices = dashboard_data['indices']
    
    if indices:
        cols = st.columns(len(indices))
        for i, (name, data) in enumerate(indices.items()):
            with cols[i]:
                change = data['change']
                delta_str = f"{change['absolute']:+.1f} ({change['percentage']:+.1f}%)"
                st.metric(
                    name, 
                    f"₹{data['price']:,.0f}",
                    delta_str
                )
    
    # Portfolio metrics (from uploaded data)
    st.subheader("📈 Your Portfolio")
    col1, col2, col3, col4 = st.columns(4)
    
    # Calculate portfolio stats from uploaded data
    portfolio_stats = calculate_portfolio_stats()
    
    with col1:
        st.metric("Total Trades", portfolio_stats['total_trades'], portfolio_stats['trades_change'])
    with col2:
        st.metric("Success Rate", f"{portfolio_stats['success_rate']:.1f}%", f"{portfolio_stats['success_change']:+.1f}%")
    with col3:
        st.metric("Total P&L", f"₹{portfolio_stats['total_pnl']:,.0f}", f"₹{portfolio_stats['pnl_change']:+,.0f}")
    with col4:
        st.metric("Win/Loss Ratio", f"{portfolio_stats['win_loss_ratio']:.2f}", f"{portfolio_stats['ratio_change']:+.2f}")
    
    # Top movers
    st.subheader("🚀 Top Movers")
    top_movers = dashboard_data['top_movers']
    
    if top_movers:
        movers_df = pd.DataFrame(top_movers)
        movers_df['Change %'] = movers_df['change_pct'].apply(lambda x: f"{x:+.2f}%")
        movers_df['Price'] = movers_df['price'].apply(lambda x: f"₹{x:,.2f}")
        movers_df = movers_df[['symbol', 'Price', 'Change %']].head(5)
        movers_df.columns = ['Stock', 'Price', 'Change %']
        st.dataframe(movers_df, hide_index=True)
    
    # Sector performance
    st.subheader("🏭 Sector Performance")
    sector_data = dashboard_data['sector_performance']
    
    if sector_data:
        sector_cols = st.columns(min(4, len(sector_data)))
        for i, (sector, data) in enumerate(sector_data.items()):
            if i < len(sector_cols):
                with sector_cols[i]:
                    color = "🟢" if data['change_pct'] > 0 else "🔴"
                    st.metric(
                        f"{color} {sector}",
                        f"₹{data['price']:,.0f}",
                        f"{data['change_pct']:+.1f}%"
                    )
    
    # Quick actions
    st.subheader("⚡ Quick Actions")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("📤 **Upload Your Trading Data**\nAnalyze your past trades with AI-powered insights")
        if st.button("Go to Upload Section"):
            st.session_state.page = "📤 Upload & AI Analysis"
            st.rerun()
    
    with col2:
        st.info("📈 **View Technical Indicators**\nExplore advanced technical analysis tools")
        if st.button("View Indicators"):
            st.session_state.page = "📈 Technical Indicators"
            st.rerun()

def calculate_portfolio_stats():
    """Calculate portfolio statistics from uploaded data"""
    if st.session_state.uploaded_data is not None:
        df = st.session_state.uploaded_data
        
        # Filter sell trades for P&L calculation
        sell_trades = df[df['action'].isin(['SELL', 'S']) & (df.get('pnl', 0) != 0)]
        
        if not sell_trades.empty:
            total_trades = len(sell_trades)
            winning_trades = len(sell_trades[sell_trades.get('pnl', 0) > 0])
            success_rate = (winning_trades / total_trades) * 100 if total_trades > 0 else 0
            total_pnl = sell_trades.get('pnl', 0).sum()
            
            # Calculate win/loss ratio
            losing_trades = len(sell_trades[sell_trades.get('pnl', 0) < 0])
            win_loss_ratio = winning_trades / losing_trades if losing_trades > 0 else winning_trades
            
            return {
                'total_trades': total_trades,
                'trades_change': "+1" if total_trades > 0 else "0",
                'success_rate': success_rate,
                'success_change': 0,  # Could calculate change over time
                'total_pnl': total_pnl,
                'pnl_change': 0,  # Could calculate change over time
                'win_loss_ratio': win_loss_ratio,
                'ratio_change': 0  # Could calculate change over time
            }
    
    # Default values when no data is uploaded
    return {
        'total_trades': 0,
        'trades_change': "0",
        'success_rate': 0,
        'success_change': 0,
        'total_pnl': 0,
        'pnl_change': 0,
        'win_loss_ratio': 0,
        'ratio_change': 0
    }

if __name__ == "__main__":
    main()
