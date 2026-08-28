import streamlit as st

def render_alerts(risk_level, predicted_ot, machine_eff, inventory_df, total_mat_required):
    """AI Decision Alerts for Supervisor & Inventory Manager"""
    
    # Calculate Hours and Minutes for Alerts display safely
    ot_hours = int(predicted_ot)
    ot_minutes = int(round((predicted_ot - ot_hours) * 60))
    if ot_minutes == 60:
        ot_hours += 1
        ot_minutes = 0
        
    if predicted_ot <= 0 or (ot_hours == 0 and ot_minutes == 0):
        ot_display_text = "0 Minutes (No OT)"
    elif ot_hours > 0 and ot_minutes > 0:
        ot_display_text = f"{ot_hours} Hours and {ot_minutes} Minutes"
    elif ot_hours > 0:
        ot_display_text = f"{ot_hours} Hours"
    else:
        ot_display_text = f"{ot_minutes} Minutes"

    st.markdown("### 🤖 AI Smart Decision & Department Action Alerts")

    with st.expander("💡 View System Recommendations & Department Alerts", expanded=True):
        col_ai1, col_ai2 = st.columns(2)

        # Production Supervisor Alert
        with col_ai1:
            st.subheader("👨‍🏭 Production Supervisor Alert")
            if risk_level == "HIGH":
                st.error(f"""
                **High Risk Action Plan:**
                1. 🚨 **Immediate OT:** Allocate **{ot_display_text}** overtime for active workers.
                2. ⚠️ **Machine Speed:** Increase machine efficiency or inspect bottlenecks immediately.
                """)
            elif risk_level == "MEDIUM":
                st.warning(f"""
                **Medium Risk Action Plan:**
                1. ⚡ **Moderate OT:** Allocate **{ot_display_text}** overtime to cover shortfalls.
                """)
            else:
                st.success("""
                **Low Risk Status:**
                1. ✅ Production is running smoothly. No overtime required.
                """)

        # Inventory Manager Alert
        with col_ai2:
            st.subheader("📦 Inventory Manager Alert")
            st.info(f"""
            **Material Status:**
            * Total Raw Material Required: **{total_mat_required:,.2f} KG**
            * Check stock levels in Tab 3 to prevent shortages.
            """)