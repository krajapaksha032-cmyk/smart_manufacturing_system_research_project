import streamlit as st
import pandas as pd
from datetime import date

# 1. Page Configuration (Must be first Streamlit command)
st.set_page_config(page_title="Production Risk Management", page_icon="⚙️", layout="wide")

# 2. Import custom modules directly from main folder
from data_loader import available_order_dates, load_all_data, orders_for_date
from sidebar import render_sidebar
from alerts import render_alerts
from tab_inventory import render_tab3_inventory
from forecast import build_seven_day_forecast

# App Title
st.title("Smart Manufacturing: Production Risk & Overtime Dashboard")

# 3. Load dated order source and select the detail date.
products_df, workers_df, inventory_df, customers_df, all_orders_df = load_all_data()
available_dates = available_order_dates(all_orders_df)
today = date.today()
default_date = today if today in available_dates else min(available_dates, key=lambda item: abs(item - today))

with st.container(border=True):
    date_col, source_col = st.columns([1, 1.4], gap="large")
    with date_col:
        selected_date = st.date_input(
            "Order date",
            value=default_date,
            min_value=min(available_dates),
            max_value=max(available_dates),
            format="DD/MM/YYYY",
        )
    with source_col:
        st.markdown("**Selected schedule**")
        st.write(selected_date.strftime("%d %b %Y"))
        st.caption(
            f"Data available from {min(available_dates).strftime('%d %b %Y')} "
            f"to {max(available_dates).strftime('%d %b %Y')}"
        )

orders_df = orders_for_date(all_orders_df, selected_date)
if orders_df.empty:
    st.warning("No scheduled orders are available for this date. Daily demand and capacity metrics are zero.")

# 4. Render deterministic operating assumptions.
machine_eff, present_workers_count, absent_workers_count = render_sidebar(workers_df)

# 6. Update Worker Attendance Dynamically & Reduce Individual Daily Targets
updated_workers_df = workers_df.copy()
updated_workers_df['status'] = ['Present 🟢' if i < present_workers_count else 'Absent 🔴' for i in range(len(updated_workers_df))]

if 'daily_target_units' in updated_workers_df.columns:
    updated_workers_df['daily_target_units'] = 950

if 'actual_produced_units' in updated_workers_df.columns:
    updated_workers_df.loc[updated_workers_df['status'] == 'Absent 🔴', 'actual_produced_units'] = 0

if 'daily_target_units' in updated_workers_df.columns:
    updated_workers_df.loc[updated_workers_df['status'] == 'Absent 🔴', 'daily_target_units'] = 0

# 5. Selected-day calculations.
active_capacity = present_workers_count * 7 * 300 * machine_eff if present_workers_count > 0 else 0.0
total_target_units = orders_df["target_units"].sum()
total_mat_required = round(orders_df["req_material_kg"].sum(), 2)

shortfall = max(0, total_target_units - active_capacity)
risk_pct = round((shortfall / total_target_units) * 100, 2) if total_target_units > 0 else 0.0

if risk_pct == 0:
    risk_level = "LOW"
elif risk_pct < 20:
    risk_level = "MEDIUM"
else:
    risk_level = "HIGH"

# Deterministic overtime heuristic shared conceptually with the forecast module.
if shortfall > 0:
    predicted_ot = shortfall / 350.0  # උදාහරණයක් ලෙස පැයකට නිෂ්පාදනය වන ඒකක මත
else:
    # Efficiency එක 70% ට වඩා අඩු නම්, Shortfall එකක් නැතත් පරීක්ෂා කිරීමට සුළු OT එකක් පෙන්වීම
    predicted_ot = max(0.0, (0.80 - machine_eff) * 15.0) if machine_eff < 0.80 else 0.0
# Format OT for realistic display in Hours and Minutes
ot_hours = int(predicted_ot)
ot_minutes = int(round((predicted_ot - ot_hours) * 60))

if ot_minutes == 60:
    ot_hours += 1
    ot_minutes = 0

if predicted_ot <= 0 or (ot_hours == 0 and ot_minutes == 0):
    ot_status_text = "0 Hrs (No OT)"
elif ot_hours > 0 and ot_minutes > 0:
    ot_status_text = f"{ot_hours}h {ot_minutes}m ⏱️"
elif ot_hours > 0:
    ot_status_text = f"{ot_hours} Hrs ⏱️"
else:
    ot_status_text = f"{ot_minutes} Mins ⏱️"

# 6. Selected-day key metrics.
col1, col2, col3, col4 = st.columns(4)
col1.metric(f"Target ({selected_date})", f"{total_target_units:,} Units")
col2.metric("Active Factory Capacity", f"{int(active_capacity):,} Units")
col3.metric("Shortfall Units", f"{int(shortfall):,} Units", delta_color="inverse")
col4.metric("Heuristic OT Required", ot_status_text)

st.markdown("---")

# 7. Selected-day alerts.
render_alerts(risk_level, predicted_ot, machine_eff, inventory_df, total_mat_required)

st.markdown("---")

# 8. Main tabs keep the forecast separate from selected-day detail.
tab_forecast, tab1, tab2, tab3 = st.tabs(["7-Day Forecast", f"Orders ({selected_date})", "Worker Attendance", "Analytics & Stock"])

with tab_forecast:
    st.subheader("Seven-Day Production Forecast")
    st.caption("Forecast starts today and uses scheduled orders or the historical daily average when a future date has no orders.")
    forecast_df = build_seven_day_forecast(all_orders_df, present_workers_count, machine_eff, today)
    forecast_display = forecast_df.rename(columns={
        "forecast_date": "Date",
        "target_units": "Demand (Units)",
        "active_capacity": "Capacity (Units)",
        "shortfall_units": "Shortfall (Units)",
        "risk_percentage": "Risk (%)",
        "risk_level": "Risk",
        "overtime_hours": "OT (Hours)",
        "demand_source": "Demand Source",
    })
    st.dataframe(forecast_display, width="stretch", hide_index=True)

    import plotly.express as px
    forecast_chart = forecast_df.melt(
        id_vars=["forecast_date"],
        value_vars=["target_units", "active_capacity"],
        var_name="Metric",
        value_name="Units",
    )
    forecast_chart["Metric"] = forecast_chart["Metric"].map({
        "target_units": "Demand",
        "active_capacity": "Capacity",
    })
    fig_forecast = px.line(forecast_chart, x="forecast_date", y="Units", color="Metric", markers=True, title="Demand vs Capacity")
    fig_forecast.update_layout(margin=dict(l=10, r=10, t=50, b=10), legend_title_text="")
    st.plotly_chart(fig_forecast, width="stretch", key="seven_day_forecast_chart")

with tab1:
    st.subheader(f"Production Orders for {selected_date}")
    if not orders_df.empty:
        fig_product = px.scatter(
            orders_df,
            x="due_in_days",
            y="target_units",
            size="target_units",
            color="priority_tier",
            hover_name="product_name",
            hover_data=["order_id", "req_material_kg"],
            title="Orders by Delivery Due Date & Priority Tier",
            labels={"due_in_days": "Delivery Required Within (Days)", "target_units": "Target Units", "priority_tier": "Priority Tier"},
            size_max=40,
        )
        fig_product.update_layout(xaxis_type="category")
        st.plotly_chart(fig_product, width="stretch", key="unique_order_due_days_chart")
    
    st.markdown("### Full Orders List Table")
    st.dataframe(orders_df, width="stretch", hide_index=True)

with tab2:
    st.subheader(f"Workers Status ({present_workers_count} Present / {absent_workers_count} Absent)")
    st.caption("Worker attendance and inventory are current operating assumptions when viewing a historical order date.")
    st.dataframe(updated_workers_df, width="stretch", hide_index=True)

with tab3:
    render_tab3_inventory(inventory_df, total_mat_required, present_workers_count, active_capacity, total_target_units, machine_eff, orders_df)