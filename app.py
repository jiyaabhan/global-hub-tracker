import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

from data import save_data
from analysis import (
    load_data, filter_period, compute_returns,
    compute_cumulative_growth, compute_rolling_volatility,
    compute_correlation, compute_summary_stats,
    compute_benchmark_relative
)

st.set_page_config(page_title="Global Financial Hub Tracker", layout="wide")

st.title("Global Financial Hub Tracker")
st.write(
    "I've lived in Hong Kong, Singapore, Mumbai, and Boston — so I built a tool to compare "
    "the stock markets in each city. Everything is converted to USD so the comparison is actually fair."
)

# ── SIDEBAR ──
with st.sidebar:
    st.header("Settings")
    usd_adjusted = st.toggle("USD-Adjusted Returns", value=True)
    period_label = st.selectbox("Time Period", ['6 Months', '1 Year', '2 Years'], index=1)
    period_map = {'6 Months': '6mo', '1 Year': '1y', '2 Years': '2y'}
    if st.button("Refresh Data"):
        with st.spinner("Fetching data..."):
            save_data(period=period_map[period_label])
        st.rerun()

# ── LOAD DATA ──
try:
    raw_df = load_data(usd=usd_adjusted)
except FileNotFoundError:
    st.info("Fetching data for the first time — takes about 30 seconds...")
    with st.spinner("Downloading..."):
        save_data(period=period_map[period_label])
    raw_df = load_data(usd=usd_adjusted)

df = filter_period(raw_df, period_label)

if df.empty or len(df) < 5:
    st.error("Not enough data. Try refreshing in the sidebar.")
    st.stop()

# ── GROWTH CHART ──
st.subheader("Where would $1,000 have gone?")

growth = compute_cumulative_growth(df)
fig1, ax1 = plt.subplots(figsize=(10, 4))
for col in growth.columns:
    ax1.plot(growth.index, growth[col], label=col, linewidth=2)
ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x:,.0f}'))
ax1.legend(fontsize=9)
ax1.grid(alpha=0.2)
plt.tight_layout()
st.pyplot(fig1)
plt.close()

st.divider()

# ── BENCHMARK-RELATIVE RETURNS ──
st.subheader("Performance vs S&P 500")
st.caption("Each line shows how much a market is ahead or behind the US benchmark. 0% = matching the S&P exactly.")

rel = compute_benchmark_relative(df)
non_sp = [c for c in rel.columns if c != 'USA (S&P 500)']

fig_rel, ax_rel = plt.subplots(figsize=(10, 4))
for col in non_sp:
    ax_rel.plot(rel.index, rel[col], label=col, linewidth=2)
ax_rel.axhline(0, color='black', linewidth=1, linestyle='--', alpha=0.5, label='S&P 500 (benchmark)')
ax_rel.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x:+.1f}%'))
ax_rel.legend(fontsize=9)
ax_rel.grid(alpha=0.2)
plt.tight_layout()
st.pyplot(fig_rel)
plt.close()

st.divider()

# ── SUMMARY TABLE ──
st.subheader("Performance Summary")
stats = compute_summary_stats(df)
st.dataframe(stats, use_container_width=True)

st.divider()

# ── VOLATILITY ──
st.subheader("30-Day Rolling Volatility")
st.caption("Annualized. Higher = more price swings.")

vol = compute_rolling_volatility(df)
fig2, ax2 = plt.subplots(figsize=(10, 3.5))
for col in vol.columns:
    ax2.plot(vol.index, vol[col], label=col, linewidth=1.8)
ax2.legend(fontsize=9)
ax2.grid(alpha=0.2)
plt.tight_layout()
st.pyplot(fig2)
plt.close()

st.divider()

# ── CORRELATION ──
st.subheader("Market Correlation")

corr = compute_correlation(df)
fig3, ax3 = plt.subplots(figsize=(5, 4))
sns.heatmap(corr, annot=True, fmt='.2f', cmap='RdYlGn', center=0,
            ax=ax3, square=True, linewidths=0.5)
plt.tight_layout()
st.pyplot(fig3)
plt.close()

st.info("India and the US have been less correlated than expected — which is interesting given how much US institutional money flows into Indian equities.")

st.divider()

# ── DEEP DIVE ──
st.subheader("Deep Dive")

selected = st.selectbox("Pick a market", df.columns.tolist())
market_data = df[selected].dropna()
returns_data = compute_returns(df)[selected].dropna()

col1, col2 = st.columns(2)

with col1:
    fig4, ax4 = plt.subplots(figsize=(6, 3))
    ax4.plot(market_data.index, market_data, linewidth=1.8)
    ax4.set_title(f"{selected} — Price", fontsize=10)
    ax4.grid(alpha=0.2)
    plt.tight_layout()
    st.pyplot(fig4)
    plt.close()

with col2:
    bar_colors = ['steelblue' if r >= 0 else '#cc3333' for r in returns_data]
    fig5, ax5 = plt.subplots(figsize=(6, 3))
    ax5.bar(returns_data.index, returns_data * 100, color=bar_colors, width=1.5, alpha=0.8)
    ax5.set_title(f"{selected} — Daily Returns (%)", fontsize=10)
    ax5.axhline(0, color='black', linewidth=0.5)
    ax5.grid(alpha=0.2)
    plt.tight_layout()
    st.pyplot(fig5)
    plt.close()