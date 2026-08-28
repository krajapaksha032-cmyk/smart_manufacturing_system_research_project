import pandas as pd
import numpy as np
from datetime import date, timedelta

# Seed for reproducibility
np.random.seed(42)

print("⏳ Creating all 5 Master CSV files for your Component...")

# ---------------------------------------------------------
# 1. Product Master Data (5 Biscuit Varieties)
# ---------------------------------------------------------
products_data = [
    {"product_id": "PRD-001", "product_name": "Marie Biscuit 🍪", "units_per_hour": 500, "material_per_unit_kg": 0.8},
    {"product_id": "PRD-002", "product_name": "Cream Cracker 🥠", "units_per_hour": 350, "material_per_unit_kg": 1.0},
    {"product_id": "PRD-003", "product_name": "Chocolate Cream 🍫", "units_per_hour": 250, "material_per_unit_kg": 1.3},
    {"product_id": "PRD-004", "product_name": "Glucose Biscuit ⚡", "units_per_hour": 450, "material_per_unit_kg": 0.7},
    {"product_id": "PRD-005", "product_name": "Nice Coconut 🥥", "units_per_hour": 300, "material_per_unit_kg": 0.9}
]
df_products = pd.DataFrame(products_data)
df_products.to_csv("products.csv", index=False)
print("✅ Saved: products.csv")

# ---------------------------------------------------------
# 2. Worker Master Data (50 Workers - 7-Hour Shift & Outputs)
# ---------------------------------------------------------
workers = []
statuses = ["Present 🟢", "Planned Leave 📅", "Emergency Sick 🔴"]

for i in range(1, 51):  # 50 Workers
    status = np.random.choice(statuses, p=[0.80, 0.13, 0.07])
    # Standard 7-hour target = approx 2,100 units
    target_units_7hr = 2100 if status == "Present 🟢" else 0
    actual_units_produced = int(np.random.normal(2050, 150)) if status == "Present 🟢" else 0
    
    workers.append({
        "worker_id": f"WRK-{100 + i}",
        "worker_name": f"Worker_{i}",
        "status": status,
        "standard_shift_hrs": 7,
        "daily_target_units": target_units_7hr,
        "actual_produced_units": max(0, actual_units_produced)
    })

df_workers = pd.DataFrame(workers)
df_workers.to_csv("workers.csv", index=False)
print("✅ Saved: workers.csv (50 Workers)")

# ---------------------------------------------------------
# 3. Inventory Stock Data
# ---------------------------------------------------------
inventory_data = [{
    "material_id": "MAT-FLOUR-01",
    "material_name": "Bakery Raw Material / Flour Stock (KG)",
    "available_stock_kg": 12000,
    "reorder_level_kg": 3000
}]
df_inventory = pd.DataFrame(inventory_data)
df_inventory.to_csv("inventory.csv", index=False)
print("✅ Saved: inventory.csv")

# ---------------------------------------------------------
# 4. Customer Master Data
# ---------------------------------------------------------
customers = []
for i in range(1, 101):
    tenure = round(np.random.uniform(0.5, 10.0), 1)
    tier = "VIP (Long-Term)" if tenure >= 5.0 else ("Regular" if tenure >= 2.0 else "New")
    customers.append({
        "customer_id": f"CUST-{100 + i}",
        "customer_name": f"Client_{i}",
        "tenure_years": tenure,
        "tier": tier
    })
df_customers = pd.DataFrame(customers)
df_customers.to_csv("customers.csv", index=False)
print("✅ Saved: customers.csv")

# ---------------------------------------------------------
# 5. Dated Daily Orders Queue
# ---------------------------------------------------------
orders = []
start_date = date.today() - timedelta(days=30)
for day_offset in range(45):
    order_date = start_date + timedelta(days=day_offset)
    num_orders = np.random.randint(50, 76)

    for order_number in range(1, num_orders + 1):
        cust = df_customers.sample(1).iloc[0]
        prod = df_products.sample(1).iloc[0]
        target_units = np.random.randint(100, 300)

        hours_needed = round(target_units / prod["units_per_hour"], 2)
        mat_needed_kg = round(target_units * prod["material_per_unit_kg"], 1)

        orders.append({
            "order_id": f"ORD-{100000 + day_offset * 100 + order_number}",
            "order_date": order_date.isoformat(),
            "customer_name": cust["customer_name"],
            "priority_tier": cust["tier"],
            "product_name": prod["product_name"],
            "target_units": target_units,
            "req_hours": hours_needed,
            "req_material_kg": mat_needed_kg,
            "due_in_days": np.random.randint(1, 3)
        })

df_orders = pd.DataFrame(orders)
df_orders.to_csv("daily_orders.csv", index=False)
print("✅ Saved: daily_orders.csv")

print("\n🎉 Step 1 Complete! All 5 Master CSV Files generated successfully.")