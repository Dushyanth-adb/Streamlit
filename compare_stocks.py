
import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import date, timedelta

# Page configuration
st.set_page_config(
    page_title="Stock Comparison Dashboard",
    page_icon="📊",
    layout="wide"
)

# Application title
st.title("📊 Stock Comparison Dashboard")

st.write(
    "Compare multiple stocks and analyze their "
    "performance using normalized returns."
)

# Available stocks
stock_options = {
    "Reliance": "RELIANCE.NS",
    "TCS": "TCS.NS",
    "Infosys": "INFY.NS",
    "HDFC Bank": "HDFCBANK.NS",
    "ICICI Bank": "ICICIBANK.NS",
    "ITC": "ITC.NS",
    "Wipro": "WIPRO.NS",
    "Tata Motors": "TATAMOTORS.NS"
}

# Stock selection
selected_stocks = st.multiselect(
    "Select stocks to compare",
    options=list(stock_options.keys()),
    default=["Reliance", "TCS", "Infosys"]
)

# Date selection
today = date.today()

date_range = st.date_input(
    "Select comparison period",
    value=(
        today - timedelta(days=365),
        today
    ),
    max_value=today
)

# Fetch and compare button
if st.button("Compare Stocks", type="primary"):

    if not selected_stocks:
        st.warning("Please select at least one stock.")

    elif len(date_range) != 2:
        st.warning("Please select both start and end dates.")

    else:
        start_date, end_date = date_range

        if start_date >= end_date:
            st.error("End date must be after start date.")

        else:
            with st.spinner("Fetching stock prices..."):

                try:
                    # Get selected ticker symbols
                    tickers = [
                        stock_options[name]
                        for name in selected_stocks
                    ]

                    # Download stock data
                    raw_data = yf.download(
                        tickers,
                        start=start_date,
                        end=end_date + timedelta(days=1),
                        auto_adjust=True,
                        progress=False
                    )

                    if raw_data.empty:
                        st.error("No stock data available.")
                        st.stop()

                    # Extract closing prices
                    if len(tickers) == 1:
                        prices = raw_data[["Close"]].copy()
                        prices.columns = tickers
                    else:
                        prices = raw_data["Close"].copy()

                    # Keep only selected tickers with data
                    prices = prices.dropna(how="all")

                    valid_tickers = [
                        ticker for ticker in tickers
                        if ticker in prices.columns
                        and prices[ticker].notna().any()
                    ]

                    prices = prices[valid_tickers]

                    if prices.empty:
                        st.error("No valid stock prices found.")
                        st.stop()

                    # Forward fill missing values
                    prices = prices.ffill()

                    # Normalize all stocks to base value 100
                    normalized = (
                        prices / prices.iloc[0]
                    ) * 100

                    # Calculate percentage returns
                    returns = (
                        (normalized.iloc[-1] - 100)
                    )

                    st.success("Stock comparison completed!")

                    # Performance summary
                    st.subheader("Stock Performance Summary")

                    summary = pd.DataFrame({
                        "Stock": [
                            next(
                                name for name, symbol
                                in stock_options.items()
                                if symbol == ticker
                            )
                            for ticker in valid_tickers
                        ],
                        "Ticker": valid_tickers,
                        "Normalized Value": [
                            round(normalized[t].iloc[-1], 2)
                            for t in valid_tickers
                        ],
                        "Return (%)": [
                            round(returns[t], 2)
                            for t in valid_tickers
                        ]
                    })

                    st.dataframe(
                        summary,
                        use_container_width=True,
                        hide_index=True
                    )

                    # Normalized stock chart
                    st.subheader("📈 Normalized Returns Chart")

                    st.line_chart(
                        normalized,
                        x_label="Date",
                        y_label="Normalized Price (Base = 100)"
                    )

                    # Detailed data
                    with st.expander("View Historical Stock Prices"):
                        st.dataframe(
                            prices,
                            use_container_width=True
                        )

                    with st.expander("View Normalized Stock Data"):
                        st.dataframe(
                            normalized,
                            use_container_width=True
                        )

                except Exception as e:
                    st.error(f"Unable to compare stocks: {e}")

st.caption(
    "Data source: Yahoo Finance via yfinance. "
    "Historical performance does not guarantee future returns."
)