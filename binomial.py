import streamlit as st
import numpy as np
import plotly.graph_objects as go
from datetime import date

st.set_page_config(page_title="Binomial Options Pricing", page_icon="🌳", layout="centered")
st.title("Binomial Options Pricing Calculator")


def binomial_price(S, K, T, r, sigma, N, option_type='call', american=False):
    dt = T / N
    u = np.exp(sigma * np.sqrt(dt))
    d = 1 / u
    p = (np.exp(r * dt) - d) / (u - d)
    discount = np.exp(-r * dt)

    j = np.arange(N + 1)
    ST = S * u**j * d**(N - j)

    V = np.maximum(ST - K, 0) if option_type == 'call' else np.maximum(K - ST, 0)

    for i in range(N - 1, -1, -1):
        V = discount * (p * V[1:i+2] + (1 - p) * V[0:i+1])
        if american:
            ST_i = S * u**np.arange(i + 1) * d**(i - np.arange(i + 1))
            intrinsic = np.maximum(ST_i - K, 0) if option_type == 'call' else np.maximum(K - ST_i, 0)
            V = np.maximum(V, intrinsic)

    return V[0]


def build_tree(S, K, T, r, sigma, N, option_type='call', american=False):
    """Returns full stock and option value trees as 2D arrays [step][up-moves]."""
    dt = T / N
    u = np.exp(sigma * np.sqrt(dt))
    d = 1 / u
    p = (np.exp(r * dt) - d) / (u - d)
    discount = np.exp(-r * dt)

    stock = [[S * u**j * d**(i - j) for j in range(i + 1)] for i in range(N + 1)]

    option = [[0.0] * (i + 1) for i in range(N + 1)]
    for j in range(N + 1):
        s = stock[N][j]
        option[N][j] = max(s - K, 0) if option_type == 'call' else max(K - s, 0)

    for i in range(N - 1, -1, -1):
        for j in range(i + 1):
            hold = discount * (p * option[i + 1][j + 1] + (1 - p) * option[i + 1][j])
            if american:
                s = stock[i][j]
                intrinsic = max(s - K, 0) if option_type == 'call' else max(K - s, 0)
                option[i][j] = max(hold, intrinsic)
            else:
                option[i][j] = hold

    return stock, option


# --- Inputs ---
col1, col2 = st.columns(2)

with col1:
    S = st.number_input("Current Stock Price (S₀)", min_value=0.01, value=100.0, step=10.0)
    K = st.number_input("Strike Price (K)", min_value=0.01, value=100.0, step=1.0)
    expiry = st.date_input("Expiry Date", min_value=date.today())

with col2:
    r = st.number_input("Risk-Free Rate (%)", min_value=0.0, max_value=100.0, step=0.1)
    sigma = st.number_input("Volatility / IV %", min_value=0.01, max_value=100.0, step=1.0)
    option_type = st.selectbox("Option Type", ["Call", "Put"])

N = st.slider("Number of Steps (N) for pricing", min_value=10, max_value=10000, value=100, step=10)
american = st.checkbox("American Option (allow early exercise)")

T = (expiry - date.today()).days / 365.0
r_dec = r / 100
sigma_dec = sigma / 100

# --- Price ---
if st.button("Calculate Price"):
    if T <= 0:
        st.warning("Expiry date must be in the future.")
    else:
        price = binomial_price(S, K, T, r_dec, sigma_dec, N, option_type.lower(), american)
        st.success(f"**{option_type} Option Price: {price:.4f}**")

# --- Tree Visualization ---
st.markdown("---")
st.subheader("🌳 Tree Visualization")

N_vis = st.slider("Steps to visualize", min_value=2, max_value=15, value=5)

if T <= 0:
    st.warning("Set a future expiry date to visualize the tree.")
else:
    stock, option = build_tree(S, K, T, r_dec, sigma_dec, N_vis, option_type.lower(), american)

    edge_x, edge_y = [], []
    node_x, node_y, node_hover, node_color, node_label = [], [], [], [], []

    for i in range(N_vis + 1):
        for j in range(i + 1):
            x = i
            y = j - i / 2  # center the tree vertically
            node_x.append(x)
            node_y.append(y)
            node_color.append(option[i][j])
            node_hover.append(
                f"<b>Step {i} | {j} up-move(s)</b><br>"
                f"Stock Price: {stock[i][j]:.2f}<br>"
                f"Option Value: {option[i][j]:.4f}"
            )
            # Only show label text for smaller trees
            node_label.append(f"{stock[i][j]:.1f}" if N_vis <= 8 else "")

            if i < N_vis:
                # Up edge: (i,j) → (i+1, j+1)
                edge_x += [x, i + 1, None]
                edge_y += [y, (j + 1) - (i + 1) / 2, None]
                # Down edge: (i,j) → (i+1, j)
                edge_x += [x, i + 1, None]
                edge_y += [y, j - (i + 1) / 2, None]

    fig = go.Figure()

    # Edges
    fig.add_trace(go.Scatter(
        x=edge_x, y=edge_y,
        mode='lines',
        line=dict(color='#aaaaaa', width=1.5),
        hoverinfo='none'
    ))

    # Nodes
    fig.add_trace(go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        marker=dict(
            size=36,
            color=node_color,
            colorscale='RdYlGn',
            showscale=True,
            colorbar=dict(title='Option Value', thickness=15),
            line=dict(width=1, color='#333333'),
        ),
        text=node_label,
        textposition='middle center',
        textfont=dict(size=9, color='black'),
        hovertext=node_hover,
        hoverinfo='text',
    ))

    fig.update_layout(
        showlegend=False,
        xaxis=dict(showgrid=False, zeroline=False, title='Time Step',
                   tickvals=list(range(N_vis + 1))),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        height=max(400, N_vis * 55),
        plot_bgcolor='white',
        margin=dict(l=20, r=20, t=20, b=40),
    )

    st.plotly_chart(fig, use_container_width=True)
    st.caption("Node color = option value (green = high, red = low). Hover a node for details.")