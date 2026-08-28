import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

def render_tab3_inventory(inventory_df, total_mat_required, present_workers_count, active_capacity, total_target_units, machine_eff, orders_df):
    """Render inventory and capacity using the loaded inventory source values."""
    st.subheader("Raw Material Inventory Status")
    
    daily_req = {
        "Flour": total_mat_required * 0.60,
        "Sugar": total_mat_required * 0.20,
        "Chocolate": total_mat_required * 0.12,
        "Coconut": total_mat_required * 0.08
    }
    
    inv_display = inventory_df.copy()
    
    if 'item_name' in inv_display.columns:
        inv_display = inv_display[inv_display['item_name'].str.lower() != 'material_name']
    
    consumption_factor = active_capacity / max(1, total_target_units)
    
    def requirement_for_material(material_name):
        material_name = str(material_name).lower()
        for material, requirement in daily_req.items():
            if material.lower() in material_name:
                return requirement
        return total_mat_required

    inv_display["1-Day Req (KG)"] = inv_display["item_name"].apply(requirement_for_material).round(1)
    
    inv_display["available_stock_kg"] = inv_display["available_stock_kg"].astype(float).round(1)
    
    inv_display["Consumed Today (KG)"] = (inv_display["1-Day Req (KG)"] * consumption_factor).round(1)
    inv_display["Live Remaining Stock (KG)"] = (inv_display["available_stock_kg"] - inv_display["Consumed Today (KG)"]).round(1)
    inv_display["Stock Days Left"] = (inv_display["Live Remaining Stock (KG)"] / np.maximum(1, inv_display["1-Day Req (KG)"])).round(1)
    
    inv_display["Status"] = np.where(
        inv_display["Stock Days Left"] >= 3, 
        "Healthy Stock 🟢", 
        "Low Stock 🔴"
    )
    
    clean_df = inv_display[["item_name", "available_stock_kg", "1-Day Req (KG)", "Consumed Today (KG)", "Live Remaining Stock (KG)", "Stock Days Left", "Status"]]
    st.dataframe(clean_df, width="stretch", hide_index=True)

    # Low stock ඇති ද්‍රව්‍ය මොනවාදැයි පරීක්ෂා කර AI Alert පෙන්වීම
    low_stock_items = clean_df[clean_df["Stock Days Left"] < 3]
    if not low_stock_items.empty:
        for _, row in low_stock_items.iterrows():
            st.error(f"⚠️ **AI Alert:** Raw Material '{row['item_name']}' is running low! Only {row['Stock Days Left']} days of stock remaining.")
    else:
        st.success("🟢 **AI Inventory Status:** All Raw Materials currently have sufficient stock buffers.")

    # 2. PLOTLY CHARTS
    df_melted = clean_df.melt(
        id_vars=["item_name"], 
        value_vars=["Live Remaining Stock (KG)", "1-Day Req (KG)"],
        var_name="Metric", 
        value_name="Quantity (KG)"
    )
    df_melted["Metric"] = df_melted["Metric"].replace({
        "Live Remaining Stock (KG)": "Live Available Stock",
        "1-Day Req (KG)": "1-Day Requirement"
    })

    fig_stock = px.bar(
        df_melted, 
        x="item_name", 
        y="Quantity (KG)",
        color="Metric",
        barmode="group",
        title="Live Available Stock vs Daily Required Material (KG)",
        labels={"item_name": "Raw Material"},
        color_discrete_map={"Live Available Stock": "#636EFA", "1-Day Requirement": "#EF553B"}
    )
    st.plotly_chart(fig_stock, width="stretch", key="unique_inventory_daily_chart_tab3")

    st.markdown("---")
    
    st.subheader(f"Production Capacity vs Target Demand ({present_workers_count} Active Workers)")
    live_data = pd.DataFrame({
        "Category": ["Total Target Demand", "Active Factory Capacity"],
        "Units": [int(total_target_units), int(active_capacity)],
        "Type": ["Demand 📦", "Capacity 🏭"]
    })

    fig_live = px.bar(
        live_data, 
        x="Category", 
        y="Units", 
        color="Type",
        text="Units",
        title=f"Real-time Production Capacity: {present_workers_count} Workers @ {int(machine_eff*100)}% Speed",
        color_discrete_map={"Demand 📦": "#FFA500", "Capacity 🏭": "#00CC96" if active_capacity >= total_target_units else "#FF2B2B"}
    )
    fig_live.update_traces(texttemplate='%{text:,}', textposition='outside')
    st.plotly_chart(fig_live, width="stretch", key=f"dynamic_capacity_chart_{present_workers_count}_{int(machine_eff*100)}")

    st.markdown("---")

    st.subheader("Production Target Breakdown by Product & Tier")
    if orders_df.empty:
        st.info("No product breakdown is available for this date.")
    else:
        fig_product = px.bar(
            orders_df,
            x="product_name",
            y="target_units",
            color="priority_tier",
            title="Production Target Units by Product Priority Tier",
        )
        st.plotly_chart(fig_product, width="stretch", key="static_product_chart_tab3")

    # 3. CUSTOMER-FACING DEADLINE TRACKER
    st.markdown("---")
    st.subheader("🚚 Customer Order Adaptive Deadline Risk Tracker")
    st.caption("මෙය Customer Portal එකට සජීවීව පෙන්වීමට යොදාගත හැක.")

    shortfall_units = max(0, total_target_units - active_capacity)
    progress_pct = min(100.0, round((active_capacity / max(1, total_target_units)) * 100, 1))

    c1, c2, c3 = st.columns(3, gap="medium")
    c1.metric("Target Order Volume", f"{int(total_target_units):,} Units")
    c2.metric("Current Factory Output Rate", f"{int(active_capacity):,} Units")
    c3.metric("Predicted Shortfall", f"{int(shortfall_units):,} Units", delta=f"-{int(shortfall_units)}" if shortfall_units > 0 else "On Time 🟢")

    st.write(f"**Live Order Completion Probability:** {progress_pct}%")
    st.progress(progress_pct / 100.0)

    if shortfall_units == 0:
        st.success("🟢 **Customer Order Status:** On Schedule! Delivery will be completed within the promised deadline.")
    else:
        st.error(f"🔴 **Customer Order Status:** High Risk of Delay! Capacity shortfall detected ({int(shortfall_units):,} units). Overtime allocation in progress to meet deadline.")