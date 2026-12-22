
import streamlit as st

# Application title
st.title("📈 SIP Calculator")
st.write("Calculate the future value of your monthly SIP investment.")

# User inputs
monthly_amount = st.number_input(
    "Monthly Investment Amount (₹)",
    min_value=500,
    max_value=1000000,
    value=5000,
    step=500
)

years = st.slider(
    "Investment Period (Years)",
    min_value=1,
    max_value=40,
    value=10
)

expected_return = st.slider(
    "Expected Annual Return (%)",
    min_value=1,
    max_value=30,
    value=12
)

# SIP calculation
months = years * 12
monthly_rate = expected_return / 100 / 12

if monthly_rate == 0:
    future_value = monthly_amount * months
else:
    future_value = monthly_amount * (
        ((1 + monthly_rate) ** months - 1)
        / monthly_rate
    ) * (1 + monthly_rate)

# Calculate investment details
total_investment = monthly_amount * months
estimated_returns = future_value - total_investment

# Display results
st.subheader("Your SIP Results")

st.metric(
    label="Final Investment Value",
    value=f"₹{future_value:,.2f}"
)

st.metric(
    label="Total Amount Invested",
    value=f"₹{total_investment:,.2f}"
)

st.metric(
    label="Estimated Returns",
    value=f"₹{estimated_returns:,.2f}"
)

st.success("SIP calculation completed!")

st.caption("Note: Returns are estimated and not guaranteed.")
