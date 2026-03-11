import streamlit as st
import numpy as np
from scipy.stats import norm
from datetime import date



def black_scholes(S, K, T, r, sigma, option_type="call"):
    if T < 0:
        return 0.0

    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)

    if option_type == "call":
        return S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    else:
        return K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)


st.title("Black-Scholes Options Pricing calculator")
st.set_page_config(
    page_title= "Options Pricing ",
    page_icon="➕",
    layout="centered"
)

col1, col2 = st.columns(2)

with col1:
    S = st.number_input(
        "Current Stock Price (So) ", min_value=0.01, value=100.0, step=10.0
    )
    K = st.number_input("Strike Price (K)", min_value=0.01, value=100.0, step=1.0)
    expiry = st.date_input("Expiry Date", min_value=date.today())

with col2:
    r = st.number_input("Risk-Free Rate (%)", min_value=0.0, max_value=100.0, step=0.1)
    sigma = st.number_input(
        "Volatility / IV %", min_value=0.01, max_value=100.0, step=1.0
    )
    option_type = st.selectbox("Option Type", ["Call", "Put"])

T = (expiry - date.today()).days / 365.0

r_dec = r / 100
sigma_dec = sigma / 100

# -- Calculate

if st.button("Calculate Price"):
    price = black_scholes(S, K, T, r_dec, sigma_dec, option_type.lower())
    st.success(f"** {option_type} Option Price : {price:.4f}**")

    if T > 0:
        d1 = (np.log(S / K) + (r_dec + 0.5 * sigma_dec**2) * T) / (
            sigma_dec * np.sqrt(T)
        )
        d2 = d1 - sigma_dec * np.sqrt(T)
        delta = norm.cdf(d1) if option_type == "Call" else -norm.cdf(-d1)
        gamma = norm.pdf(d1) / (S * sigma_dec * np.sqrt(T))
        theta_call = -(S * norm.pdf(d1) * sigma_dec) / (
            2 * np.sqrt(T)
        ) - r_dec * K * np.exp(-r_dec * T) * norm.cdf(d2)
        theta = (
            theta_call / 365
            if option_type == "Call"
            else (theta_call + r_dec * K * np.exp(-r_dec * T)) / 365
        )
        vega = S * norm.pdf(d1) * np.sqrt(T) / 100

        st.markdown("### Greeks")
        g1, g2, g3, g4 = st.columns(4)
        g1.metric("Delta (Δ)", f"{delta:.4f}")
        g2.metric("Gamma (Γ)", f"{gamma:.4f}")
        g3.metric("Theta (Θ) /day", f"{theta:.4f}")
        g4.metric("Vega (ν) /1%IV", f"{vega:.4f}")
