
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="Stock P&L Calculator",
    page_icon="📈",
    layout="centered"
)

# Application title
st.title("📈 Stock Profit & Loss Calculator")
st.write("Calculate your stock market profit or loss.")

# Side-by-side input layout
col1, col2 = st.columns(2)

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

# Quantity input
quantity = st.number_input(
    "Number of Shares",
    min_value=1,
    value=10,
    step=1
)

# Calculations
investment = buy_price * quantity
selling_value = sell_price * quantity

profit_loss = selling_value - investment

# Calculate percentage
profit_loss_percent = (profit_loss / investment) * 100

# Display results
st.subheader("Trade Summary")

col3, col4 = st.columns(2)

with col3:
    st.metric(
        label="Total Investment",
        value=f"₹{investment:,.2f}"
    )

with col4:
    st.metric(
        label="Selling Value",
        value=f"₹{selling_value:,.2f}"
    )

# Profit or loss display
st.subheader("Profit / Loss")

if profit_loss > 0:
    st.metric(
        label="Profit",
        value=f"₹{profit_loss:,.2f}",
        delta=f"{profit_loss_percent:.2f}%"
    )

elif profit_loss < 0:
    st.metric(
        label="Loss",
        value=f"₹{abs(profit_loss):,.2f}",
        delta=f"{profit_loss_percent:.2f}%",
        delta_color="inverse"
    )

else:
    st.metric(
        label="No Profit / No Loss",
        value="₹0.00",
        delta="0.00%"
    )

# Final message
if profit_loss > 0:
    st.success("Congratulations! You made a profit! 🎉")

elif profit_loss < 0:
    st.error("You incurred a loss. 📉")

else:
    st.info("Your trade is at breakeven.")

st.caption(
    "Note: Brokerage, taxes and other transaction charges are excluded."
)
