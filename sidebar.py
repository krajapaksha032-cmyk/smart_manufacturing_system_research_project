import streamlit as st

def render_sidebar(workers_df):
    """Render deterministic operating assumptions used by the dashboard."""
    st.sidebar.title("Factory Operating Assumptions")
    
    total_workers = len(workers_df)
    
    machine_eff_pct = st.sidebar.slider(
        "Machine Efficiency (%)", 
        min_value=0,
        max_value=100, 
        value=80,
        step=1,
        key="machine_efficiency_pct"
    )
    machine_eff = machine_eff_pct / 100.0

    st.sidebar.markdown("---")
    st.sidebar.markdown("### Workforce Availability")

    present_workers_count = st.sidebar.slider(
        "Present workers",
        min_value=0,
        max_value=total_workers,
        value=min(40, total_workers),
        step=1,
        key="present_workers_count"
    )
    absent_workers_count = total_workers - present_workers_count

    st.sidebar.info(f"""
    * **Total Workers:** {total_workers}
    * **Present:** {present_workers_count}
    * **Absent:** {absent_workers_count}
    """)

    return machine_eff, present_workers_count, absent_workers_count