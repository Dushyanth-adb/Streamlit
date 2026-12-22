
import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import date, timedelta

# Page configuration
st.set_page_config(
    page_title="Moving Average Explorer",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Moving Average Explorer")
st.write("Explore stock trends using Simple Moving Averages (SMA).")

# NIFTY 50 stock list
nifty50_stocks = [
    "ADANIENT", "ADANIPORTS", "APOLLOHOSP", "ASIANPAINT",
    "AXISBANK", "BAJAJ-AUTO", "BAJFINANCE", "BAJAJFINSV",
    "BEL", "BHARTIARTL", "CIPLA", "COALINDIA",
    "DRREDDY", "EICHERMOT", "ETERNAL", "GRASIM",
    "HCLTECH", "HDFCBANK", "HDFCLIFE", "HINDALCO",
    "HINDUNILVR", "ICICIBANK", "INDIGO", "INFY",
    "ITC", "JIOFIN", "JSWSTEEL", "KOTAKBANK",
    "LT", "M&M", "MARUTI", "MAXHEALTH",
    "NESTLEIND", "NTPC", "ONGC", "POWERGRID",
    "RELIANCE", "SBILIFE", "SBIN", "SHRIRAMFIN",
    "SUNPHARMA", "TATACONSUM", "TATASTEEL", "TCS",
    "TECHM", "TITAN", "TMPV", "TRENT",
    "ULTRACEMCO"
]

# Cache historical stock data
@st.cache_data(ttl=3600)
def load_stock_data(ticker, start_date, end_date):

    stock = yf.Ticker(ticker + ".NS")

    data = stock.history(
        start=start_date,
        end=end_date,
        auto_adjust=True
    )

    return data


# Stock selection
st.subheader("Select Stock")

ticker = st.selectbox(
    "Choose NIFTY 50 Stock",
    nifty50_stocks,
    index=nifty50_stocks.index("RELIANCE")
)

# Moving average sliders
st.subheader("Moving Average Settings")

col1, col2 = st.columns(2)

with col1:
    short_ma = st.slider(
        "Short-Term Moving Average (Days)",
        min_value=5,
        max_value=50,
        value=20
    )

with col2:
    long_ma = st.slider(
        "Long-Term Moving Average (Days)",
        min_value=20,
        max_value=200,
        value=50
    )

# Date range
today = date.today()
start_date = today - timedelta(days=730)

st.write("Historical data period: Last 2 years")

if short_ma >= long_ma:
    st.error(
        "Short-term moving average must be smaller "
        "than long-term moving average."
    )

else:

    with st.spinner("Loading stock market data..."):

        try:
            data = load_stock_data(
                ticker,
                start_date,
                today + timedelta(days=1)
            )

            if data.empty:
                st.warning("No stock data available.")

            else:

                # Calculate moving averages
                data["Short MA"] = (
                    data["Close"].rolling(
                        window=short_ma
                    ).mean()
                )

                data["Long MA"] = (
                    data["Close"].rolling(
                        window=long_ma
                    ).mean()
                )

                # Identify crossovers
                data["Signal"] = ""

                golden_cross = (
                    (data["Short MA"] > data["Long MA"])
                    & (
                        data["Short MA"].shift(1)
                        <= data["Long MA"].shift(1)
                    )
                )

                death_cross = (
                    (data["Short MA"] < data["Long MA"])
                    & (
                        data["Short MA"].shift(1)
                        >= data["Long MA"].shift(1)
                    )
                )

                data.loc[golden_cross, "Signal"] = "Golden Cross"
                data.loc[death_cross, "Signal"] = "Death Cross"

                # Latest values
                latest_price = data["Close"].iloc[-1]
                latest_short = data["Short MA"].iloc[-1]
                latest_long = data["Long MA"].iloc[-1]

                st.divider()

                st.subheader(f"{ticker} Stock Analysis")

                # Metrics
                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric(
                        "Latest Closing Price",
                        f"₹{latest_price:,.2f}"
                    )

                with col2:
                    st.metric(
                        f"{short_ma}-Day SMA",
                        f"₹{latest_short:,.2f}"
                    )

                with col3:
                    st.metric(
                        f"{long_ma}-Day SMA",
                        f"₹{latest_long:,.2f}"
                    )

                # Trend analysis
                st.subheader("Trend Analysis")

                if latest_short > latest_long:
                    st.success(
                        "Bullish Trend: Short-term MA is above "
                        "Long-term MA."
                    )

                elif latest_short < latest_long:
                    st.warning(
                        "Bearish Trend: Short-term MA is below "
                        "Long-term MA."
                    )

                else:
                    st.info("Both moving averages are equal.")

                # Chart
                st.subheader("Stock Price & Moving Averages")

                chart_data = data[
                    ["Close", "Short MA", "Long MA"]
                ].dropna()

                st.line_chart(
                    chart_data,
                    x_label="Date",
                    y_label="Price (₹)"
                )

                # Crossover signals
                st.subheader("Crossover Signals")

                signals = data[
                    data["Signal"] != ""
                ][["Close", "Short MA", "Long MA", "Signal"]]

                if signals.empty:
                    st.info("No crossover signals found in this period.")

                else:
                    st.dataframe(
                        signals.sort_index(ascending=False),
                        use_container_width=True
                    )

                    latest_signal = signals.iloc[-1]

                    if latest_signal["Signal"] == "Golden Cross":
                        st.success(
                            "Latest crossover: Golden Cross (Bullish)"
                        )
                    else:
                        st.warning(
                            "Latest crossover: Death Cross (Bearish)"
                        )

                # Recent stock data
                with st.expander("View Recent Stock Data"):
                    st.dataframe(
                        data.tail(30),
                        use_container_width=True
                    )

        except Exception as e:
            st.error(f"Unable to load stock data: {e}")

st.caption(
    "Data source: Yahoo Finance using yfinance. "
    "Moving averages are based on adjusted daily closing prices. "
    "Signals are historical indicators, not guaranteed predictions."
)