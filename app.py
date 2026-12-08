import streamlit as st
import plotly.express as px
from src.liquidity_engine import load_liquidity_mart, simulate_intervention
from src.ai_ops_memo import generate_product_ops_memo

st.set_page_config(page_title="Marketplace Liquidity & P&L Engine", layout="wide")
st.title("⚖️ Multi-Vertical Marketplace Liquidity & Unit Economics Engine")
st.caption("Micro-Cell Supply-Demand Diagnostics, What-If P&L Simulator & AI Product Ops Memo")

VERTICAL_OPTIONS = {
    "ALL": "All Consumer Marketplaces (Unified View)",
    "mobility_delivery": "1. Ride-Hailing & Delivery (Glovo / Cabify / Bolt)",
    "travel_chauffeur": "2. Chauffeur & Travel Bookings (Blacklane / eDreams)",
    "hospitality_stays": "3. Short-Term Stays & Hospitality (Airbnb Barcelona)",
    "tutoring_services": "4. 1-on-1 Tutoring & Skills (Preply)",
}

selected_vertical = st.sidebar.selectbox(
    "Select Marketplace Vertical",
    options=list(VERTICAL_OPTIONS.keys()),
    format_func=lambda k: VERTICAL_OPTIONS[k],
)

df = load_liquidity_mart(selected_vertical)

# Top KPI Row
total_gbv = df["gross_booking_value_eur"].sum()
total_net = df["net_contribution_eur"].sum()
avg_fulfillment = df["fulfilled_orders"].sum() / max(1, df["demand_requests"].sum()) * 100
lost_rev = df[df["liquidity_quadrant"] == "SUPPLY_DEFICIT"]["lost_revenue_opportunity_eur"].sum()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Gross Booking Value (GBV)", f"€{total_gbv:,.0f}")
k2.metric("Net Contribution Margin", f"€{total_net:,.0f}")
k3.metric("Marketplace Fulfillment Rate", f"{avg_fulfillment:.1f}%")
k4.metric("Unfulfilled Revenue Opportunity", f"€{lost_rev:,.0f}", delta="Deficit Cells", delta_color="inverse")

st.divider()

# Section 1: Micro-Cell Quadrant Scatter & Breakdown
c1, c2 = st.columns([3, 2])
with c1:
    st.subheader("1. Micro-Cell Liquidity Quadrant (Supply/Demand vs. Net Margin)")
    fig = px.scatter(
        df,
        x="supply_demand_ratio",
        y="net_contribution_eur",
        color="liquidity_quadrant",
        size="demand_requests",
        hover_data=["market_segment", "time_window", "fulfillment_rate_pct", "incentive_spend_eur"],
        color_discrete_map={
            "HEALTHY_LIQUIDITY": "#2ecc71",
            "SUPPLY_DEFICIT": "#e74c3c",
            "OVER_SUBSIDIZED": "#f39c12",
            "LOW_DEMAND": "#95a5a6",
        },
        labels={"supply_demand_ratio": "Supply-to-Demand Ratio", "net_contribution_eur": "Net Contribution (€)"},
    )
    fig.add_vline(x=0.85, line_dash="dash", line_color="red")
    fig.add_hline(y=0, line_dash="dash", line_color="orange")
    st.plotly_chart(fig, width='stretch')

with c2:
    st.subheader("Quadrant Distribution")
    quad_summary = df.groupby("liquidity_quadrant").agg(
        cells=("market_segment", "count"),
        net_margin_eur=("net_contribution_eur", "sum"),
        lost_rev_eur=("lost_revenue_opportunity_eur", "sum"),
    ).reset_index()
    st.dataframe(quad_summary, width='stretch', hide_index=True)

st.divider()

# Section 2: Interactive What-If Product & Ops Simulator
st.subheader("2. Product & Ops 'What-If' P&L Simulator")
s1, s2, s3 = st.columns(3)
bonus_lift = s1.slider("Supply Deficit Bonus Increase (%)", 0, 50, 15, step=5)
promo_cut = s2.slider("Over-Subsidized Promo Burn Cut (%)", 0, 60, 30, step=5)
fee_delta = s3.slider("Platform Take-Rate Adjustment (% pts)", -3.0, 3.0, 0.0, step=0.5)

sim_res = simulate_intervention(df, bonus_lift, promo_cut, fee_delta)

m1, m2, m3 = st.columns(3)
m1.metric("Simulated GBV", f"€{sim_res['sim_gbv_eur']:,.0f}", delta=f"€{sim_res['gbv_delta_eur']:+,.0f}")
m2.metric("Simulated Net Contribution", f"€{sim_res['sim_net_eur']:,.0f}", delta=f"€{sim_res['net_delta_eur']:+,.0f}")
m3.metric("Simulated Fulfillment Rate", f"{sim_res['sim_fulfillment_pct']:.1f}%", delta=f"{sim_res['fulfillment_delta_pct']:+.1f}%")

st.divider()

# Section 3: AI Product Ops Memo & Raw SQL Table
st.subheader("3. AI Product & Ops Action Memo (Local LLM)")
if st.button("Generate Executive Liquidity Memo"):
    with st.spinner("Synthesizing SQL bottlenecks via local Ollama..."):
        st.markdown(generate_product_ops_memo(df))

with st.expander("Inspect Granular SQL Micro-Cell Table"):
    st.dataframe(df, width='stretch', hide_index=True)