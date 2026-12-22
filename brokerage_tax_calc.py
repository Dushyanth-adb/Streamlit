
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="Brokerage & Tax Calculator",
    page_icon="💰",
    layout="wide"
)

# Application title
st.title("💰 Brokerage & Tax Calculator")
st.write("Calculate your actual trading profit after taxes and charges.")

# Select trading type
trade_type = st.radio(
    "Select Trading Type",
    ["Intraday", "Delivery"],
    horizontal=True
)

# Stock inputs
st.subheader("Trade Details")

col1, col2, col3 = st.columns(3)

with col1:
    buy_price = st.number_input(
        "Buy Price (₹)",
        min_value=0.01,
        value=100.0,
        step=1.0
    )

with col2:
    sell_price = st.number_input(
        "Sell Price (₹)",
        min_value=0.01,
        value=120.0,
        step=1.0
    )

with col3:
    quantity = st.number_input(
        "Quantity (Shares)",
        min_value=1,
        value=100,
        step=1
    )

# Brokerage settings
st.subheader("Brokerage Settings")

include_brokerage = st.toggle(
    "Include Brokerage Charges",
    value=True
)

if include_brokerage:
    brokerage_per_order = st.number_input(
        "Brokerage Per Order (₹)",
        min_value=0.0,
        value=20.0,
        step=1.0
    )
else:
    brokerage_per_order = 0.0

# Calculate turnover
buy_value = buy_price * quantity
sell_value = sell_price * quantity

total_turnover = buy_value + sell_value

# Gross profit/loss
gross_profit = sell_value - buy_value

# Brokerage (one buy and one sell order)
brokerage = brokerage_per_order * 2

# STT calculation
if trade_type == "Intraday":
    stt = sell_value * 0.00025
    stamp_duty = buy_value * 0.00003

else:
    stt = total_turnover * 0.001
    stamp_duty = buy_value * 0.00015

# Exchange transaction charges (illustrative NSE rate)
exchange_charges = total_turnover * 0.0000307

# SEBI turnover charges
sebi_charges = total_turnover * 0.000001

# GST at 18% on applicable service charges
gst = (
    brokerage + exchange_charges + sebi_charges
) * 0.18

# Total charges
total_charges = (
    brokerage
    + stt
    + stamp_duty
    + exchange_charges
    + sebi_charges
    + gst
)

# Final net profit/loss
net_profit = gross_profit - total_charges

# Net return percentage
net_percentage = (net_profit / buy_value) * 100

# Display results
st.divider()
st.subheader("📊 Trading Results")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Gross Profit / Loss",
        f"₹{gross_profit:,.2f}"
    )

with col2:
    st.metric(
        "Total Trading Charges",
        f"₹{total_charges:,.2f}"
    )

with col3:
    st.metric(
        "Net Profit / Loss",
        f"₹{net_profit:,.2f}",
        delta=f"{net_percentage:.2f}%"
    )

# Profit or loss message
if net_profit > 0:
    st.success("Congratulations! You made a net profit. 🎉")

elif net_profit < 0:
    st.error("Your trade resulted in a net loss. 📉")

else:
    st.info("Your trade is at breakeven.")

# Detailed charges breakdown
with st.expander("🔍 View Detailed Brokerage & Tax Breakdown"):

    st.subheader("Transaction Details")

    col1, col2 = st.columns(2)

    with col1:
        st.write(f"**Trading Type:** {trade_type}")
        st.write(f"**Buy Value:** ₹{buy_value:,.2f}")
        st.write(f"**Sell Value:** ₹{sell_value:,.2f}")

    with col2:
        st.write(f"**Quantity:** {quantity}")
        st.write(f"**Total Turnover:** ₹{total_turnover:,.2f}")
        st.write(f"**Gross P&L:** ₹{gross_profit:,.2f}")

    st.divider()

    st.subheader("Tax & Charges")

    charges = {
        "Brokerage": brokerage,
        "STT": stt,
        "Exchange Charges": exchange_charges,
        "SEBI Charges": sebi_charges,
        "Stamp Duty": stamp_duty,
        "GST (18%)": gst
    }

    for name, amount in charges.items():
        st.write(f"{name}: ₹{amount:,.2f}")

    st.divider()

    st.metric(
        "Total Charges",
        f"₹{total_charges:,.2f}"
    )

    st.metric(
        "Final Net Profit / Loss",
        f"₹{net_profit:,.2f}"
    )

# Disclaimer
st.caption(
    "Educational calculator using illustrative NSE equity charge rates. "
    "Actual charges vary by broker and applicable regulations. "
    "DP charges, slippage and income tax are excluded."
)
