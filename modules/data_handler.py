import streamlit as st
import pandas as pd
import io

def show_upload_section():
    st.header("📤 Upload Trading Data")
    st.markdown("Upload your CSV file containing trading history for AI-powered analysis")
    
    # File upload
    uploaded_file = st.file_uploader(
        "Choose a CSV file",
        type=['csv'],
        help="Upload your trading data in CSV format"
    )
    
    if uploaded_file is not None:
        try:
            # Read the CSV file
            df = pd.read_csv(uploaded_file)
            
            st.success(f"✅ File uploaded successfully! Found {len(df)} records.")
            
            # Show data preview
            st.subheader("Data Preview")
            st.dataframe(df.head(10))
            
            # Data validation and formatting
            validated_data = validate_and_format_data(df)
            
            if validated_data is not None:
                st.session_state.uploaded_data = validated_data
                st.success("✅ Data validation completed successfully!")
                
                # Show data statistics
                show_data_statistics(validated_data)
            
        except Exception as e:
            st.error(f"❌ Error reading file: {str(e)}")
            st.info("Please ensure your CSV file is properly formatted.")
    
    # Show expected format
    show_expected_format()

def validate_and_format_data(df):
    """Validate and format the uploaded trading data"""
    st.subheader("Data Validation")
    
    # Expected columns (flexible matching)
    expected_columns = {
        'date': ['date', 'Date', 'DATE', 'timestamp', 'Timestamp'],
        'symbol': ['symbol', 'Symbol', 'SYMBOL', 'stock', 'Stock', 'scrip'],
        'action': ['action', 'Action', 'ACTION', 'type', 'Type', 'side'],
        'quantity': ['quantity', 'Quantity', 'QUANTITY', 'qty', 'Qty'],
        'price': ['price', 'Price', 'PRICE', 'rate', 'Rate'],
        'amount': ['amount', 'Amount', 'AMOUNT', 'value', 'Value']
    }
    
    # Try to map columns
    column_mapping = {}
    missing_columns = []
    
    for expected, possible_names in expected_columns.items():
        found = False
        for col in df.columns:
            if col in possible_names:
                column_mapping[expected] = col
                found = True
                break
        if not found:
            missing_columns.append(expected)
    
    if missing_columns:
        st.error(f"❌ Missing required columns: {missing_columns}")
        st.info("Please ensure your CSV contains columns for: date, symbol, action, quantity, price")
        return None
    
    # Create standardized dataframe
    try:
        validated_df = pd.DataFrame()
        validated_df['date'] = pd.to_datetime(df[column_mapping['date']])
        validated_df['symbol'] = df[column_mapping['symbol']].astype(str)
        validated_df['action'] = df[column_mapping['action']].astype(str).str.upper()
        validated_df['quantity'] = pd.to_numeric(df[column_mapping['quantity']])
        validated_df['price'] = pd.to_numeric(df[column_mapping['price']])
        
        # Calculate amount if not present
        if 'amount' in column_mapping:
            validated_df['amount'] = pd.to_numeric(df[column_mapping['amount']])
        else:
            validated_df['amount'] = validated_df['quantity'] * validated_df['price']
        
        # Sort by date
        validated_df = validated_df.sort_values('date')
        
        st.success("✅ Data validation successful!")
        return validated_df
        
    except Exception as e:
        st.error(f"❌ Data validation failed: {str(e)}")
        return None

def show_data_statistics(df):
    """Display statistics about the uploaded data"""
    st.subheader("📊 Data Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Trades", len(df))
    
    with col2:
        buy_trades = len(df[df['action'].isin(['BUY', 'B'])])
        st.metric("Buy Trades", buy_trades)
    
    with col3:
        sell_trades = len(df[df['action'].isin(['SELL', 'S'])])
        st.metric("Sell Trades", sell_trades)
    
    with col4:
        unique_stocks = df['symbol'].nunique()
        st.metric("Unique Stocks", unique_stocks)
    
    # Date range
    date_range = f"{df['date'].min().strftime('%Y-%m-%d')} to {df['date'].max().strftime('%Y-%m-%d')}"
    st.info(f"📅 Date Range: {date_range}")
    
    # Top traded stocks
    st.subheader("Top Traded Stocks")
    top_stocks = df.groupby('symbol').agg({
        'quantity': 'sum',
        'amount': 'sum'
    }).sort_values('amount', ascending=False).head(5)
    
    st.dataframe(top_stocks)

def show_expected_format():
    """Show expected CSV format to users"""
    st.subheader("📋 Expected CSV Format")
    
    sample_data = {
        'Date': ['2024-01-15', '2024-01-15', '2024-01-16'],
        'Symbol': ['RELIANCE', 'RELIANCE', 'TCS'],
        'Action': ['BUY', 'SELL', 'BUY'],
        'Quantity': [100, 50, 25],
        'Price': [2450.50, 2460.75, 3890.25],
        'Amount': [245050, 123037.5, 97256.25]
    }
    
    sample_df = pd.DataFrame(sample_data)
    st.dataframe(sample_df)
    
    st.markdown("""
    **Required Columns:**
    - **Date**: Trade date (YYYY-MM-DD format preferred)
    - **Symbol**: Stock symbol (e.g., RELIANCE, TCS)
    - **Action**: BUY or SELL
    - **Quantity**: Number of shares
    - **Price**: Price per share
    - **Amount**: Total trade value (calculated if not provided)
    
    **Flexible Column Names:** The system accepts various column name formats (Date/date/DATE, Symbol/symbol, etc.)
    """)
