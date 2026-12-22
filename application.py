import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import date, timedelta

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------
st.set_page_config(
    page_title="FinTech Learning Dashboard",
    page_icon="📈",
    layout="wide"
)

st.title("📈 FinTech Learning Dashboard")
st.caption("Financial calculators • Stock analysis • Watchlist • Paper trading")

# --------------------------------------------------
# SHARED HELPER FUNCTIONS
# --------------------------------------------------

@st.cache_data(ttl=3600)
def get_stock_data(ticker, start_date, end_date):
    """Download and cache historical stock data for one hour."""
    try:
        data = yf.Ticker(ticker).history(
            start=start_date,
            end=end_date,
            auto_adjust=True
        )
        if data.empty:
            return pd.DataFrame()
        return data.dropna(subset=["Close"])
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=300)
def get_latest_price(ticker):
    """Fetch a recent closing price, cached for five minutes."""
    try:
        data = yf.Ticker(ticker).history(period="5d", auto_adjust=True)
        if data.empty:
            return None
        return float(data["Close"].dropna().iloc[-1])
    except Exception:
        return None


def format_inr(value):
    return f"₹{value:,.2f}"


def normalize_ticker(ticker):
    return ticker.strip().upper()


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

pages = [
    "🏠 Home",
    "1. SIP Calculator",
    "2. Compound Interest / FD",
    "3. Stock P&L Calculator",
    "4. Brokerage & Tax Calculator",
    "5. Position Size Calculator",
    "6. Stock Price Viewer",
    "7. Compare Stocks",
    "8. Moving Average Explorer",
    "9. Watchlist",
    "10. Paper Trading Portfolio"
]

page = st.sidebar.selectbox("Choose an application", pages)

st.sidebar.divider()
st.sidebar.info(
    "Educational project. Market data is supplied by Yahoo Finance. "
    "Calculations and trading simulations are not financial advice."
)


# ==================================================
# HOME
# ==================================================

if page == "🏠 Home":

    st.header("Welcome to your FinTech Dashboard")

    st.write(
        "Use the sidebar to explore ten mini-applications covering "
        "investing calculations, stock-market data, technical analysis, "
        "and simulated trading."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Financial calculators", "5")
    col2.metric("Stock analysis tools", "3")
    col3.metric("Portfolio tools", "2")

    st.subheader("Applications included")

    st.markdown("""
    **Basic calculators**
    1. SIP Calculator
    2. Compound Interest / FD Calculator
    3. Stock P&L Calculator
    4. Brokerage & Tax Calculator
    5. Position Size Calculator

    **Stock data and charts**
    6. Stock Price Viewer
    7. Compare Stocks
    8. Moving Average Explorer

    **Portfolio applications**
    9. Watchlist
    10. Paper Trading Portfolio
    """)

    st.success("Select an application from the sidebar to get started.")


# ==================================================
# 1. SIP CALCULATOR
# ==================================================

elif page == "1. SIP Calculator":

    st.header("1. SIP Calculator")
    st.write("Estimate the future value of a monthly investment.")

    col1, col2 = st.columns(2)

    with col1:
        monthly_investment = st.number_input(
            "Monthly investment (₹)",
            min_value=100,
            max_value=10000000,
            value=5000,
            step=500
        )

        years = st.slider(
            "Investment period (years)",
            min_value=1,
            max_value=40,
            value=10
        )

    with col2:
        annual_return = st.slider(
            "Expected annual return (%)",
            min_value=1.0,
            max_value=30.0,
            value=12.0,
            step=0.5
        )

    months = years * 12
    monthly_rate = annual_return / 100 / 12

    if monthly_rate == 0:
        future_value = monthly_investment * months
    else:
        future_value = monthly_investment * (
            ((1 + monthly_rate) ** months - 1) / monthly_rate
        )

    invested_amount = monthly_investment * months
    estimated_gain = future_value - invested_amount

    st.divider()

    c1, c2, c3 = st.columns(3)

    c1.metric("Total invested", format_inr(invested_amount))
    c2.metric("Estimated returns", format_inr(estimated_gain))
    c3.metric("Estimated future value", format_inr(future_value))

    chart_data = pd.DataFrame({
        "Amount": [invested_amount, estimated_gain],
    }, index=["Invested", "Estimated returns"])

    st.bar_chart(chart_data)

    st.caption(
        "Assumes contributions are made at the end of each month "
        "and a constant monthly rate equivalent to the selected annual rate."
    )


# ==================================================
# 2. COMPOUND INTEREST / FD CALCULATOR
# ==================================================

elif page == "2. Compound Interest / FD":

    st.header("2. Compound Interest / FD Calculator")

    principal = st.number_input(
        "Initial deposit (₹)",
        min_value=1000.0,
        value=100000.0,
        step=5000.0
    )

    annual_rate = st.number_input(
        "Annual interest rate (%)",
        min_value=0.0,
        max_value=50.0,
        value=7.0,
        step=0.25
    )

    duration = st.slider(
        "Investment period (years)",
        min_value=1,
        max_value=40,
        value=5
    )

    compounding_frequency = st.selectbox(
        "Compounding frequency",
        ["Annually", "Half-yearly", "Quarterly", "Monthly", "Daily"]
    )

    interest_type = st.radio(
        "Interest calculation",
        ["Compound interest", "Simple interest"],
        horizontal=True
    )

    frequency_map = {
        "Annually": 1,
        "Half-yearly": 2,
        "Quarterly": 4,
        "Monthly": 12,
        "Daily": 365
    }

    n = frequency_map[compounding_frequency]
    rate = annual_rate / 100

    if interest_type == "Compound interest":
        maturity_value = principal * (1 + rate / n) ** (n * duration)
    else:
        maturity_value = principal * (1 + rate * duration)

    interest_earned = maturity_value - principal

    st.divider()

    col1, col2 = st.columns(2)

    col1.metric("Maturity value", format_inr(maturity_value))
    col2.metric("Interest earned", format_inr(interest_earned))

    st.bar_chart(pd.DataFrame({
        "Amount": [principal, interest_earned]
    }, index=["Principal", "Interest earned"]))


# ==================================================
# 3. STOCK P&L CALCULATOR
# ==================================================

elif page == "3. Stock P&L Calculator":

    st.header("3. Stock P&L Calculator")

    col1, col2 = st.columns(2)

    with col1:
        buy_price = st.number_input(
            "Buy price (₹)",
            min_value=0.01,
            value=100.0
        )

        quantity = st.number_input(
            "Quantity",
            min_value=1,
            value=10,
            step=1
        )

    with col2:
        sell_price = st.number_input(
            "Sell price (₹)",
            min_value=0.01,
            value=120.0
        )

    investment = buy_price * quantity
    sale_value = sell_price * quantity
    profit_loss = sale_value - investment
    return_pct = (profit_loss / investment) * 100

    st.divider()

    c1, c2, c3 = st.columns(3)

    c1.metric("Investment", format_inr(investment))
    c2.metric("Sale value", format_inr(sale_value))

    c3.metric(
        "Profit / Loss",
        format_inr(profit_loss),
        delta=f"{return_pct:.2f}%",
        delta_color="normal"
    )

    if profit_loss > 0:
        st.success("This trade generated a profit.")
    elif profit_loss < 0:
        st.error("This trade resulted in a loss.")
    else:
        st.info("This trade broke even.")

    st.caption("Brokerage, taxes and other transaction costs are not included.")


# ==================================================
# 4. BROKERAGE & TAX CALCULATOR
# ==================================================

elif page == "4. Brokerage & Tax Calculator":

    st.header("4. Brokerage & Tax Calculator")

    col1, col2 = st.columns(2)

    with col1:
        buy_price = st.number_input(
            "Buy price (₹)",
            min_value=0.01,
            value=100.0,
            key="broker_buy"
        )

        quantity = st.number_input(
            "Quantity",
            min_value=1,
            value=100,
            key="broker_qty"
        )

    with col2:
        sell_price = st.number_input(
            "Sell price (₹)",
            min_value=0.01,
            value=110.0,
            key="broker_sell"
        )

        is_delivery = st.toggle(
            "Delivery trade?",
            value=True
        )

    buy_turnover = buy_price * quantity
    sell_turnover = sell_price * quantity
    gross_profit = sell_turnover - buy_turnover
    total_turnover = buy_turnover + sell_turnover

    # Illustrative assumptions only; verify current charges with your broker.
    brokerage = min(20, buy_turnover * 0.0003) + min(
        20, sell_turnover * 0.0003
    )

    exchange_rate = 0.0000307
    sebi_rate = 0.000001

    exchange_charges = total_turnover * exchange_rate
    sebi_charges = total_turnover * sebi_rate

    if is_delivery:
        stt = total_turnover * 0.001
        stamp_duty = buy_turnover * 0.00015
        trade_type = "Delivery"
    else:
        stt = sell_turnover * 0.00025
        stamp_duty = buy_turnover * 0.00003
        trade_type = "Intraday"

    gst = 0.18 * (brokerage + exchange_charges + sebi_charges)

    total_charges = (
        brokerage
        + exchange_charges
        + sebi_charges
        + stt
        + stamp_duty
        + gst
    )

    net_profit = gross_profit - total_charges

    st.subheader(f"{trade_type} trade summary")

    col1, col2, col3 = st.columns(3)

    col1.metric("Gross P&L", format_inr(gross_profit))
    col2.metric("Estimated charges", format_inr(total_charges))
    col3.metric(
        "Net P&L",
        format_inr(net_profit),
        delta=format_inr(net_profit),
        delta_color="normal"
    )

    with st.expander("View charge breakdown"):

        breakdown = pd.DataFrame({
            "Charge": [
                "Brokerage",
                "STT",
                "Exchange charges",
                "SEBI charges",
                "GST",
                "Stamp duty"
            ],
            "Estimated amount": [
                brokerage,
                stt,
                exchange_charges,
                sebi_charges,
                gst,
                stamp_duty
            ]
        })

        st.dataframe(breakdown, use_container_width=True, hide_index=True)

        st.write("**Total estimated charges:**", format_inr(total_charges))
        st.write("**Gross P&L:**", format_inr(gross_profit))
        st.write("**Net P&L:**", format_inr(net_profit))

    st.warning(
        "Illustrative charge assumptions only. Actual charges depend on your "
        "broker, exchange, instrument and current tax rules. This estimate "
        "excludes DP charges, slippage and income tax."
    )


# ==================================================
# 5. POSITION SIZE CALCULATOR
# ==================================================

elif page == "5. Position Size Calculator":

    st.header("5. Position Size Calculator")
    st.write("Calculate how many shares you can buy based on your risk limit.")

    capital = st.number_input(
        "Total trading capital (₹)",
        min_value=1000.0,
        value=100000.0,
        step=5000.0
    )

    risk_percent = st.slider(
        "Risk per trade (%)",
        min_value=0.5,
        max_value=10.0,
        value=2.0,
        step=0.5
    )

    entry_price = st.number_input(
        "Entry price (₹)",
        min_value=0.01,
        value=500.0
    )

    stop_loss = st.number_input(
        "Stop-loss price (₹)",
        min_value=0.0,
        value=480.0
    )

    risk_amount = capital * risk_percent / 100
    risk_per_share = entry_price - stop_loss

    if risk_per_share <= 0:
        st.error("Stop-loss must be below the entry price.")
    else:
        shares_by_risk = int(risk_amount // risk_per_share)
        shares_by_capital = int(capital // entry_price)
        shares_to_buy = min(shares_by_risk, shares_by_capital)

        actual_investment = shares_to_buy * entry_price
        potential_loss = shares_to_buy * risk_per_share

        c1, c2, c3 = st.columns(3)

        c1.metric("Maximum risk budget", format_inr(risk_amount))
        c2.metric("Shares to buy", f"{shares_to_buy:,}")
        c3.metric("Investment required", format_inr(actual_investment))

        st.metric("Estimated loss at stop-loss", format_inr(potential_loss))

        if shares_to_buy == 0:
            st.warning("Your capital or risk budget is too small for one share.")


# ==================================================
# 6. STOCK PRICE VIEWER
# ==================================================

elif page == "6. Stock Price Viewer":

    st.header("6. Stock Price Viewer")

    ticker = normalize_ticker(
        st.text_input("Enter stock ticker", "RELIANCE.NS")
    )

    col1, col2 = st.columns(2)

    with col1:
        start_date = st.date_input(
            "Start date",
            value=date.today() - timedelta(days=365),
            key="viewer_start"
        )

    with col2:
        end_date = st.date_input(
            "End date",
            value=date.today(),
            key="viewer_end"
        )

    if start_date >= end_date:
        st.error("The end date must be after the start date.")
    elif st.button("Load stock data", type="primary"):
        data = get_stock_data(
            ticker,
            start_date,
            end_date + timedelta(days=1)
        )

        if data.empty:
            st.error("No data found. Check the ticker and date range.")
        else:
            st.subheader(f"{ticker} historical price")

            st.line_chart(data["Close"])

            latest_close = float(data["Close"].iloc[-1])
            first_close = float(data["Close"].iloc[0])
            change = latest_close - first_close

            c1, c2, c3 = st.columns(3)

            c1.metric("Latest available close", format_inr(latest_close))
            c2.metric("Starting close", format_inr(first_close))
            c3.metric(
                "Price change",
                format_inr(change),
                delta=f"{(change / first_close) * 100:.2f}%"
            )

            with st.expander("View historical data"):
                st.dataframe(data, use_container_width=True)


# ==================================================
# 7. COMPARE STOCKS
# ==================================================

elif page == "7. Compare Stocks":

    st.header("7. Compare Stocks")
    st.write("Compare percentage returns from a common starting point.")

    default_stocks = [
        "RELIANCE.NS",
        "TCS.NS",
        "INFY.NS",
        "HDFCBANK.NS",
        "ICICIBANK.NS",
        "SBIN.NS",
        "ITC.NS",
        "LT.NS",
        "BHARTIARTL.NS"
    ]

    selected_stocks = st.multiselect(
        "Choose stocks to compare",
        options=default_stocks,
        default=["RELIANCE.NS", "TCS.NS", "INFY.NS"]
    )

    col1, col2 = st.columns(2)

    with col1:
        compare_start = st.date_input(
            "Start date",
            value=date.today() - timedelta(days=365),
            key="compare_start"
        )

    with col2:
        compare_end = st.date_input(
            "End date",
            value=date.today(),
            key="compare_end"
        )

    if st.button("Compare selected stocks", type="primary"):

        if not selected_stocks:
            st.warning("Select at least one stock.")
        elif compare_start >= compare_end:
            st.error("The end date must be after the start date.")
        else:
            normalized_data = pd.DataFrame()

            for stock in selected_stocks:
                stock_data = get_stock_data(
                    stock,
                    compare_start,
                    compare_end + timedelta(days=1)
                )

                if not stock_data.empty:
                    close = stock_data["Close"].dropna()
                    if len(close) > 0 and close.iloc[0] != 0:
                        normalized_data[stock] = (
                            close / close.iloc[0] * 100
                        )

            if normalized_data.empty:
                st.error("Could not retrieve data for the selected stocks.")
            else:
                st.subheader("Normalized stock performance")
                st.line_chart(normalized_data)

                st.caption(
                    "Each stock starts at 100. A value of 110 represents "
                    "a 10% increase from its first available price."
                )

                returns = (
                    normalized_data.ffill().iloc[-1] - 100
                ).sort_values(ascending=False)

                st.subheader("Approximate returns")

                st.dataframe(
                    returns.rename("Return (%)").to_frame(),
                    use_container_width=True
                )


# ==================================================
# 8. MOVING AVERAGE EXPLORER
# ==================================================

elif page == "8. Moving Average Explorer":

    st.header("8. Moving Average Explorer")
    st.write("Explore moving averages and identify potential crossovers.")

    ticker = normalize_ticker(
        st.text_input("Enter stock ticker", "RELIANCE.NS", key="ma_ticker")
    )

    col1, col2 = st.columns(2)

    with col1:
        short_window = st.slider(
            "Short moving average (days)",
            min_value=5,
            max_value=50,
            value=20
        )

    with col2:
        long_window = st.slider(
            "Long moving average (days)",
            min_value=20,
            max_value=200,
            value=50
        )

    if short_window >= long_window:
        st.warning("The short moving average must be smaller than the long one.")
    else:
        # Cached data means changing sliders does not re-download the stock.
        ma_data = get_stock_data(
            ticker,
            date.today() - timedelta(days=730),
            date.today() + timedelta(days=1)
        )

        if ma_data.empty:
            st.error("No stock data found. Check the ticker.")
        else:
            ma_data = ma_data.copy()

            ma_data["Short_MA"] = ma_data["Close"].rolling(
                short_window
            ).mean()

            ma_data["Long_MA"] = ma_data["Close"].rolling(
                long_window
            ).mean()

            ma_data["Previous_Short"] = ma_data["Short_MA"].shift(1)
            ma_data["Previous_Long"] = ma_data["Long_MA"].shift(1)

            ma_data["Signal"] = ""

            golden_cross = (
                (ma_data["Previous_Short"] <= ma_data["Previous_Long"])
                & (ma_data["Short_MA"] > ma_data["Long_MA"])
            )

            death_cross = (
                (ma_data["Previous_Short"] >= ma_data["Previous_Long"])
                & (ma_data["Short_MA"] < ma_data["Long_MA"])
            )

            ma_data.loc[golden_cross, "Signal"] = "Golden Cross"
            ma_data.loc[death_cross, "Signal"] = "Death Cross"

            chart_data = ma_data[
                ["Close", "Short_MA", "Long_MA"]
            ].dropna()

            if chart_data.empty:
                st.warning("Not enough historical data to calculate these averages.")
            else:
                st.subheader(f"{ticker} moving averages")
                st.line_chart(chart_data)

                latest = chart_data.iloc[-1]

                c1, c2, c3 = st.columns(3)

                c1.metric("Latest close", format_inr(latest["Close"]))
                c2.metric(
                    f"{short_window}-day MA",
                    format_inr(latest["Short_MA"])
                )
                c3.metric(
                    f"{long_window}-day MA",
                    format_inr(latest["Long_MA"])
                )

                signals = ma_data[
                    ma_data["Signal"] != ""
                ][["Close", "Short_MA", "Long_MA", "Signal"]]

                st.subheader("Crossover signals")

                if signals.empty:
                    st.info("No crossover signals found in this period.")
                else:
                    st.dataframe(
                        signals.tail(20).sort_index(ascending=False),
                        use_container_width=True
                    )

                st.caption(
                    "A Golden Cross occurs when the short MA crosses above "
                    "the long MA. A Death Cross occurs when it crosses below. "
                    "These are historical signals, not guarantees of future returns."
                )


# ==================================================
# 9. WATCHLIST
# ==================================================

elif page == "9. Watchlist":

    st.header("9. Stock Watchlist")
    st.write("Add stocks and check their latest available prices.")

    if "watchlist" not in st.session_state:
        st.session_state.watchlist = [
            "RELIANCE.NS",
            "TCS.NS",
            "INFY.NS"
        ]

    with st.form("add_watchlist_form"):
        new_ticker = st.text_input(
            "Enter a ticker (example: HDFCBANK.NS)"
        )
        add_submitted = st.form_submit_button("Add to watchlist")

    if add_submitted:
        new_ticker = normalize_ticker(new_ticker)

        if new_ticker and new_ticker not in st.session_state.watchlist:
            st.session_state.watchlist.append(new_ticker)
            st.success(f"{new_ticker} added.")
        elif new_ticker:
            st.warning("This stock is already in your watchlist.")
        else:
            st.warning("Enter a ticker first.")

    st.subheader("Your stocks")

    if not st.session_state.watchlist:
        st.info("Your watchlist is empty.")
    else:
        watchlist_rows = []

        for stock in st.session_state.watchlist:
            price = get_latest_price(stock)

            watchlist_rows.append({
                "Ticker": stock,
                "Latest available price": (
                    format_inr(price) if price is not None else "Unavailable"
                )
            })

        st.dataframe(
            pd.DataFrame(watchlist_rows),
            use_container_width=True,
            hide_index=True
        )

        remove_ticker = st.selectbox(
            "Select a stock to remove",
            options=st.session_state.watchlist
        )

        if st.button("Remove selected stock"):
            st.session_state.watchlist.remove(remove_ticker)
            st.rerun()

    st.caption(
        "The watchlist is stored in session state and may reset when the "
        "session ends or the app is restarted."
    )


# ==================================================
# 10. PAPER-TRADING PORTFOLIO
# ==================================================

elif page == "10. Paper Trading Portfolio":

    st.header("10. Paper Trading Portfolio")
    st.write("Practise buying and selling stocks using virtual money.")

    # Initialize portfolio state.
    if "paper_cash" not in st.session_state:
        st.session_state.paper_cash = 100000.0

    if "paper_holdings" not in st.session_state:
        st.session_state.paper_holdings = {}

    st.info("Starting virtual cash: ₹1,00,000")

    # ----------------------------------------------
    # BUY / SELL FORM
    # ----------------------------------------------

    with st.form("paper_trade_form"):

        trade_type = st.radio(
            "Trade action",
            ["Buy", "Sell"],
            horizontal=True
        )

        trade_ticker = st.text_input(
            "Stock ticker",
            value="RELIANCE.NS"
        )

        trade_quantity = st.number_input(
            "Quantity",
            min_value=1,
            value=1,
            step=1
        )

        trade_submitted = st.form_submit_button("Execute paper trade")

    if trade_submitted:

        trade_ticker = normalize_ticker(trade_ticker)
        trade_price = get_latest_price(trade_ticker)

        if not trade_ticker:
            st.error("Enter a valid ticker.")
        elif trade_price is None:
            st.error("Could not retrieve a price for this ticker.")
        elif trade_type == "Buy":

            trade_cost = trade_price * trade_quantity

            if trade_cost > st.session_state.paper_cash:
                st.error("Insufficient virtual cash for this purchase.")
            else:
                old_holding = st.session_state.paper_holdings.get(
                    trade_ticker,
                    {"quantity": 0, "average_price": 0.0}
                )

                old_quantity = old_holding["quantity"]
                old_average = old_holding["average_price"]

                new_quantity = old_quantity + trade_quantity

                new_average = (
                    old_quantity * old_average + trade_quantity * trade_price
                ) / new_quantity

                st.session_state.paper_holdings[trade_ticker] = {
                    "quantity": new_quantity,
                    "average_price": new_average
                }

                st.session_state.paper_cash -= trade_cost

                st.success(
                    f"Bought {trade_quantity} shares of {trade_ticker} "
                    f"at {format_inr(trade_price)}."
                )

        elif trade_type == "Sell":

            holding = st.session_state.paper_holdings.get(trade_ticker)

            if holding is None or holding["quantity"] < trade_quantity:
                st.error("You do not have enough shares to sell.")
            else:
                sale_value = trade_price * trade_quantity

                holding["quantity"] -= trade_quantity
                st.session_state.paper_cash += sale_value

                if holding["quantity"] == 0:
                    del st.session_state.paper_holdings[trade_ticker]

                st.success(
                    f"Sold {trade_quantity} shares of {trade_ticker} "
                    f"at {format_inr(trade_price)}."
                )

    # ----------------------------------------------
    # PORTFOLIO VALUATION
    # ----------------------------------------------

    st.divider()
    st.subheader("Portfolio summary")

    portfolio_rows = []
    total_market_value = 0.0
    total_cost_value = 0.0

    for stock, holding in st.session_state.paper_holdings.items():

        current_price = get_latest_price(stock)

        if current_price is None:
            current_price = holding["average_price"]

        quantity = holding["quantity"]
        average_price = holding["average_price"]

        market_value = quantity * current_price
        cost_value = quantity * average_price
        unrealized_pnl = market_value - cost_value

        total_market_value += market_value
        total_cost_value += cost_value

        portfolio_rows.append({
            "Ticker": stock,
            "Quantity": quantity,
            "Average buy price": average_price,
            "Latest price": current_price,
            "Market value": market_value,
            "Unrealized P&L": unrealized_pnl
        })

    total_portfolio_value = (
        st.session_state.paper_cash + total_market_value
    )

    total_unrealized_pnl = total_market_value - total_cost_value

    c1, c2, c3 = st.columns(3)

    c1.metric("Available virtual cash", format_inr(st.session_state.paper_cash))
    c2.metric("Stock market value", format_inr(total_market_value))
    c3.metric("Total portfolio value", format_inr(total_portfolio_value))

    st.metric(
        "Unrealized P&L on current holdings",
        format_inr(total_unrealized_pnl),
        delta=format_inr(total_unrealized_pnl),
        delta_color="normal"
    )

    # ----------------------------------------------
    # HOLDINGS TABLE
    # ----------------------------------------------

    st.subheader("Your holdings")

    if portfolio_rows:

        holdings_df = pd.DataFrame(portfolio_rows)

        st.dataframe(
            holdings_df.style.format({
                "Average buy price": "₹{:,.2f}",
                "Latest price": "₹{:,.2f}",
                "Market value": "₹{:,.2f}",
                "Unrealized P&L": "₹{:,.2f}"
            }),
            use_container_width=True,
            hide_index=True
        )

        # Allocation chart
        allocation = pd.Series({
            "Cash": st.session_state.paper_cash,
            **{
                row["Ticker"]: row["Market value"]
                for row in portfolio_rows
            }
        })

        allocation = allocation[allocation > 0]

        st.subheader("Portfolio allocation")
        st.bar_chart(allocation)

    else:
        st.info("No holdings yet. Use the form above to make your first paper trade.")

    st.warning(
        "Paper trading uses simulated cash and does not place real orders. "
        "The app does not currently track realized P&L separately or include "
        "brokerage, taxes or slippage."
    )

    if st.button("Reset paper portfolio"):
        st.session_state.paper_cash = 100000.0
        st.session_state.paper_holdings = {}
        st.rerun()