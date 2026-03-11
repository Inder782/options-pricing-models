# Black-Scholes Options Pricing Calculator

A simple and interactive options pricing calculator built with Streamlit, implementing the Black-Scholes model.

## Preview

![App Preview](\assets\ui_options.png)

## Features

- Calculate **Call** and **Put** option prices using the Black-Scholes formula
- Input expiry as a **calendar date** — automatically converted to time in years
- Displays key **Greeks**: Delta, Gamma, Theta, and Vega
- Clean two-column layout

## Inputs

| Parameter                | Description                                                 |
| ------------------------ | ----------------------------------------------------------- |
| Current Stock Price (S₀) | The current market price of the underlying asset            |
| Strike Price (K)         | The option's strike/exercise price                          |
| Expiry Date              | Option expiration date (converted to T in years internally) |
| Risk-Free Rate (%)       | Annualized risk-free interest rate (e.g. 5 for 5%)          |
| Volatility / IV (%)      | Implied or historical volatility (e.g. 20 for 20%)          |
| Option Type              | Call or Put                                                 |

## Greeks

| Greek     | Meaning                                         |
| --------- | ----------------------------------------------- |
| Delta (Δ) | Price sensitivity per $1 move in the underlying |
| Gamma (Γ) | Rate of change of Delta                         |
| Theta (Θ) | Time decay per day                              |
| Vega (ν)  | Price sensitivity per 1% change in IV           |

## Setup

```bash
# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate       # Windows
source venv/bin/activate    # macOS/Linux

# Install dependencies
pip install streamlit numpy scipy

# Run the app
streamlit run app.py
```
