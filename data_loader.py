import pandas as pd
import streamlit as st
from datetime import date


ORDER_COLUMNS = {
    "order_id",
    "order_date",
    "customer_name",
    "priority_tier",
    "product_name",
    "target_units",
    "req_hours",
    "req_material_kg",
    "due_in_days",
}

@st.cache_data
def load_all_data():
    """Load and validate the master tables and complete dated order source."""
    products = pd.read_csv("products.csv")
    workers = pd.read_csv("workers.csv")
    inventory = pd.read_csv("inventory.csv")
    customers = pd.read_csv("customers.csv")
    orders = pd.read_csv("daily_orders.csv")

    # Clean spaces from column names 
    # new comment - checking git push
    inventory.columns = inventory.columns.str.strip()

    # Normalize both supported inventory schemas.
    if "item_name" not in inventory.columns and "material_name" in inventory.columns:
        inventory.rename(columns={"material_name": "item_name"}, inplace=True)
    if "item_name" not in inventory.columns and len(inventory.columns) > 0:
        inventory.rename(columns={inventory.columns[0]: "item_name"}, inplace=True)
    if "available_stock_kg" not in inventory.columns:
        stock_column = next((column for column in inventory.columns if "stock" in column.lower()), None)
        if stock_column:
            inventory.rename(columns={stock_column: "available_stock_kg"}, inplace=True)

    missing_columns = ORDER_COLUMNS - set(orders.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"daily_orders.csv is missing required columns: {missing}")

    parsed_dates = pd.to_datetime(orders["order_date"], errors="coerce")
    if parsed_dates.isna().any():
        raise ValueError("daily_orders.csv contains an invalid order_date value")
    orders["order_date"] = parsed_dates.dt.date

    if orders.duplicated(["order_id", "order_date"]).any():
        raise ValueError("daily_orders.csv contains duplicate order_id and order_date pairs")

    return products, workers, inventory, customers, orders


def available_order_dates(orders):
    """Return sorted calendar dates represented in the order source."""
    return sorted(orders["order_date"].dropna().unique().tolist())


def orders_for_date(orders, selected_date):
    """Filter a validated order source to one calendar date."""
    if isinstance(selected_date, pd.Timestamp):
        selected_date = selected_date.date()
    if not isinstance(selected_date, date):
        raise TypeError("selected_date must be a datetime.date")
    return orders.loc[orders["order_date"] == selected_date].copy()