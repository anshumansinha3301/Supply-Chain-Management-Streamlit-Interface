import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(page_title="Supply Chain Control Tower", layout="wide")

# =========================
# CUSTOM CSS
# =========================
st.markdown("""
<style>
.metric-card {
    background-color: #161b22;
    padding: 18px;
    border-radius: 10px;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)

# =========================
# HEADER
# =========================
st.title("📦 Supply Chain Control Tower")
st.caption("Interactive • Modular • Decision Dashboard")

# =========================
# SIDEBAR INPUTS
# =========================
st.sidebar.header("⚙️ Supply Chain Inputs")

demand_mean = st.sidebar.slider("Average Demand", 50, 500, 150)
demand_std = st.sidebar.slider("Demand Variability", 5, 100, 30)
lead_time = st.sidebar.slider("Lead Time", 1, 30, 7)
holding_cost = st.sidebar.slider("Holding Cost", 1, 20, 5)
ordering_cost = st.sidebar.slider("Ordering Cost", 50, 500, 100)

# =========================
# RIGHT CONTROL PANEL
# =========================
st.sidebar.markdown("---")
st.sidebar.header("📊 Visualization Controls")

show_kpis = st.sidebar.checkbox("KPI Dashboard", True)
show_demand = st.sidebar.checkbox("Demand Forecast", True)
show_inventory = st.sidebar.checkbox("Inventory Levels", True)
show_monte = st.sidebar.checkbox("Monte Carlo Simulation", False)
show_supplier = st.sidebar.checkbox("Supplier Analysis", True)
show_bullwhip = st.sidebar.checkbox("Bullwhip Effect", True)
show_scenario = st.sidebar.checkbox("Scenario Analysis", True)
show_data = st.sidebar.checkbox("Raw Data Table", False)

# =========================
# DATA GENERATION
# =========================
np.random.seed(42)
days = 120
demand = np.random.normal(demand_mean, demand_std, days).astype(int)

df = pd.DataFrame({"Day": range(days), "Demand": demand})

# =========================
# FORECASTING
# =========================
df["Moving Avg"] = df["Demand"].rolling(7).mean()
df["Exp Smooth"] = df["Demand"].ewm(alpha=0.3).mean()

# =========================
# EOQ + INVENTORY
# =========================
annual_demand = demand_mean * 365
EOQ = np.sqrt((2 * annual_demand * ordering_cost) / holding_cost)

z = 1.65
safety_stock = z * demand_std * np.sqrt(lead_time)
reorder_point = (demand_mean * lead_time) + safety_stock

inventory = 1000
inventory_levels = []
stockouts = 0

for d in demand:
    inventory -= d
    if inventory < reorder_point:
        inventory += EOQ
    if inventory < 0:
        stockouts += 1
        inventory = 0
    inventory_levels.append(inventory)

df["Inventory"] = inventory_levels

# =========================
# MONTE CARLO
# =========================
sim = [np.sum(np.random.normal(demand_mean, demand_std, days)) for _ in range(200)]

# =========================
# SUPPLIER SCORING
# =========================
suppliers = pd.DataFrame({
    "Supplier": ["A", "B", "C"],
    "Cost": [80, 70, 90],
    "Lead Time": [5, 8, 6],
    "Reliability": [0.9, 0.8, 0.95]
})

suppliers["Score"] = (
    0.4 * (1 / suppliers["Cost"]) +
    0.3 * (1 / suppliers["Lead Time"]) +
    0.3 * suppliers["Reliability"]
)

# =========================
# BULLWHIP EFFECT
# =========================
orders = df["Demand"].rolling(3).mean() * 1.2
bullwhip = np.var(orders) / np.var(df["Demand"])

# =========================
# KPIs
# =========================
service_level = 1 - (stockouts / days)
avg_inventory = np.mean(inventory_levels)
fill_rate = 1 - (stockouts / np.sum(demand))

# =========================
# KPI DASHBOARD
# =========================
if show_kpis:
    st.markdown("### 📊 Key Metrics")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("EOQ", f"{EOQ:.0f}")
    c2.metric("Safety Stock", f"{safety_stock:.0f}")
    c3.metric("Reorder Point", f"{reorder_point:.0f}")
    c4.metric("Service Level", f"{service_level*100:.1f}%")

# =========================
# DEMAND FORECAST
# =========================
if show_demand:
    with st.expander("📈 Demand Forecasting", expanded=False):
        st.line_chart(df[["Demand", "Moving Avg", "Exp Smooth"]])

# =========================
# INVENTORY
# =========================
if show_inventory:
    with st.expander("📦 Inventory Levels", expanded=False):
        st.line_chart(df["Inventory"])

# =========================
# MONTE CARLO
# =========================
if show_monte:
    with st.expander("🎲 Monte Carlo Simulation", expanded=False):
        fig, ax = plt.subplots()
        ax.hist(sim, bins=25)
        st.pyplot(fig)

# =========================
# SUPPLIER ANALYSIS
# =========================
if show_supplier:
    with st.expander("🏭 Supplier Analysis", expanded=False):
        st.dataframe(suppliers, use_container_width=True)

# =========================
# BULLWHIP EFFECT
# =========================
if show_bullwhip:
    with st.expander("🔁 Bullwhip Effect", expanded=False):
        st.write(f"Amplification Ratio: {bullwhip:.2f}")
        st.line_chart(pd.DataFrame({
            "Demand": df["Demand"],
            "Orders": orders
        }))

# =========================
# SCENARIO ANALYSIS
# =========================
if show_scenario:
    with st.expander("🔮 Scenario Analysis", expanded=False):
        increase = st.slider("Demand Increase %", 0, 100, 10)
        new_demand = demand_mean * (1 + increase / 100)
        st.info(f"Projected Demand: {new_demand:.2f}")

# =========================
# RAW DATA
# =========================
if show_data:
    with st.expander("📄 Raw Data", expanded=False):
        st.dataframe(df, use_container_width=True)

# =========================
# DOWNLOAD
# =========================
st.download_button(
    "📥 Download Data",
    df.to_csv(index=False),
    file_name="supply_chain_data.csv"
)