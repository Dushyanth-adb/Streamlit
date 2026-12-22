
import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import date, timedelta

# Page configuration
st.set_page_config(
    page_title="Stock Price Viewer",
    page_icon="📈",
    layout="wide"
)

# Application title
st.title("📈 Stock Price Viewer")

st.write(
    "View historical stock prices and analyze "
    "market movements using live market data."
)

# Stock ticker input
ticker = st.text_input(
    "Enter Stock Ticker",
    value="RELIANCE.NS",
    placeholder="Example: RELIANCE.NS"
).strip().upper()

# Date range input
today = date.today()

date_range = st.date_input(
    "Select Date Range",
    value=(today - timedelta(days=365), today),
    max_value=today
)

# Fetch stock data
if st.button("Get Stock Prices", type="primary"):

    if not ticker:
        st.error("Please enter a stock ticker.")

    elif len(date_range) != 2:
        st.warning("Please select both start and end dates.")

    else:
        start_date, end_date = date_range

        if start_date >= end_date:
            st.error("End date must be after start date.")

        else:
            with st.spinner("Fetching stock data..."):

                try:
                    # Download historical data
                    stock = yf.Ticker(ticker)

                    data = stock.history(
                        start=start_date,
                        end=end_date + timedelta(days=1),
                        auto_adjust=True
                    )

                    if data.empty:
                        st.error(
                            "No stock data found. "
                            "Please check the ticker symbol."
                        )

                    else:
                        # Display stock information
                        st.success(
                            f"Data loaded successfully for {ticker}"
                        )

                        st.subheader(
                            f"{ticker} - Historical Stock Prices"
                        )

                        # Latest closing price
                        latest_price = data["Close"].iloc[-1]

                        # Display metrics
                        col1, col2 = st.columns(2)

                        with col1:
                            st.metric(
                                "Latest Closing Price",
                                f"₹{latest_price:,.2f}"
                            )

                        with col2:
                            st.metric(
                                "Trading Days",
                                len(data)
                            )

                        # Line chart
                        st.subheader("Stock Price Chart")

                        chart_data = data[["Close"]].copy()

                        chart_data.index = (
                            chart_data.index.strftime("%Y-%m-%d")
                        )

                        st.line_chart(
                            chart_data,
                            x_label="Date",
                            y_label="Price (₹)"
                        )

                        # Display historical data
                        with st.expander("View Historical Data"):

                            st.dataframe(
                                data,
                                use_container_width=True
                            )

                except Exception as e:
                    st.error(f"Error fetching stock data: {e}")

st.caption(
    "Data provided by Yahoo Finance through yfinance. "
    "Market data may be delayed or incomplete."
)
