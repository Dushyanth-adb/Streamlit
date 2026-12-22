
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="Position Size Calculator",
    page_icon="📊",
    layout="centered"
)

# Application title
st.title("📊 Position Size Calculator")

st.write(
    "Calculate how many shares you can buy "
    "based on your trading risk."
)

# Capital input
capital = st.number_input(
    "Total Trading Capital (₹)",
    min_value=1000.0,
    value=100000.0,
    step=5000.0
)

# Risk percentage
risk_percent = st.slider(
    "Risk Per Trade (%)",
    min_value=0.5,
    max_value=5.0,
    value=2.0,
    step=0.5
)

# Entry and stop-loss inputs
col1, col2 = st.columns(2)

with col1:
    entry_price = st.number_input(
        "Entry Price (₹)",
        min_value=0.01,
        value=100.0,
        step=1.0
    )

with col2:
    stop_loss = st.number_input(
        "Stop-Loss Price (₹)",
        min_value=0.01,
        value=95.0,
        step=1.0
    )

st.divider()

# Position size calculation
if stop_loss >= entry_price:

    st.error(
        "Stop-loss must be below the entry price "
        "for a long stock position."
    )

else:

    # Maximum amount willing to risk
    risk_amount = capital * risk_percent / 100

    # Risk per share
    risk_per_share = entry_price - stop_loss

    # Number of shares
    quantity = int(risk_amount // risk_per_share)

    # Total investment
    investment = quantity * entry_price

    # Actual trade risk
    actual_risk = quantity * risk_per_share

    # Remaining capital
    remaining_capital = capital - investment

    # Display results
    st.subheader("Position Size Results")

    col3, col4 = st.columns(2)

    with col3:
        st.metric(
            "Shares to Buy",
            f"{quantity:,}"
        )

    with col4:
        st.metric(
            "Maximum Risk Amount",
            f"₹{risk_amount:,.2f}"
        )

    st.divider()

    st.subheader("Trade Details")

    st.metric(
        "Total Investment",
        f"₹{investment:,.2f}"
    )

    st.metric(
        "Risk Per Share",
        f"₹{risk_per_share:,.2f}"
    )

    st.metric(
        "Actual Trade Risk",
        f"₹{actual_risk:,.2f}"
    )

    st.metric(
        "Remaining Capital",
        f"₹{remaining_capital:,.2f}"
    )

    if quantity == 0:
        st.warning(
            "Your risk budget is too small to purchase "
            "even one share at this stop-loss distance."
        )
    else:
        st.success(
            f"You can buy {quantity:,} shares "
            "within your selected risk limit."
        )

st.caption(
    "Note: Calculations exclude brokerage, taxes, slippage "
    "and gaps in stock prices."
)
