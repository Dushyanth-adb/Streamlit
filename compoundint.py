
import streamlit as st

# Application title
st.title("🏦 Compound Interest / FD Calculator")

st.write("Calculate your Fixed Deposit maturity amount.")

# Input: Principal amount
principal = st.number_input(
    "Initial Deposit Amount (₹)",
    min_value=1000,
    value=10000,
    step=1000
)

# Input: Interest rate
rate = st.number_input(
    "Annual Interest Rate (%)",
    min_value=0.0,
    max_value=30.0,
    value=7.0,
    step=0.5
)

# Input: Time period
years = st.number_input(
    "Investment Period (Years)",
    min_value=1,
    max_value=50,
    value=5
)

# Compounding frequency
frequency = st.selectbox(
    "Compounding Frequency",
    ["Yearly", "Half-Yearly", "Quarterly", "Monthly"]
)

# Investment type
investment_type = st.radio(
    "Choose Investment Type",
    ["Fixed Deposit", "Compound Interest"]
)

# Map frequency to number of compounds per year
frequency_map = {
    "Yearly": 1,
    "Half-Yearly": 2,
    "Quarterly": 4,
    "Monthly": 12
}

n = frequency_map[frequency]

# Compound interest calculation
r = rate / 100

maturity_amount = principal * (1 + r / n) ** (n * years)

compound_interest = maturity_amount - principal

# Display results
st.subheader("Investment Results")

st.metric(
    "Maturity Amount",
    f"₹{maturity_amount:,.2f}"
)

st.metric(
    "Initial Investment",
    f"₹{principal:,.2f}"
)

st.metric(
    "Total Interest Earned",
    f"₹{compound_interest:,.2f}"
)

st.success(f"Your {investment_type} calculation is complete!")

st.info(
    f"Interest is compounded {frequency.lower()}."
)

st.caption("Note: Actual FD rates and payout rules vary by bank.")