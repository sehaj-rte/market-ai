import streamlit as st
import pandas as pd
from modules import data_handler, ai_analyzer, technical_indicators, support_resistance
from modules import pattern_recognition, market_replay, education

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
    elif page == "📚 Trading Education":
        education.show_education_content()

def show_dashboard():
    st.header("Market Overview Dashboard")
    
    # Quick stats section
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("NIFTY 50", "19,750", "125 (0.63%)")
    with col2:
        st.metric("SENSEX", "66,230", "410 (0.62%)")
    with col3:
        st.metric("Total Trades", "0", "0")
    with col4:
        st.metric("Success Rate", "0%", "0%")
    
    # Recent market activity
    st.subheader("Quick Actions")
    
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
    
    # Market news placeholder
    st.subheader("Market Insights")
    st.markdown("""
    - 🟢 **Market Trend**: Bullish momentum continues
    - 📊 **Volume**: Above average trading activity
    - ⚠️ **Volatility**: Moderate levels observed
    - 🎯 **Key Levels**: Watch 19,700 support for NIFTY
    """)

if __name__ == "__main__":
    main()
