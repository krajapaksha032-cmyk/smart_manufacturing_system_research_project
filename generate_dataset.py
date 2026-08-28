import pandas as pd
import numpy as np

# Random seed for reproducibility
np.random.seed(42)

# Number of rows
N = 30000

print("Generating 20,000 factory production records...")

# Generating synthetic features
total_workers = np.random.randint(8, 25, size=N)
absent_workers = np.array([np.random.randint(0, tw // 2) for tw in total_workers])
active_workers = total_workers - absent_workers

# Target units for a day
target_units = np.random.randint(2000, 8000, size=N)

# Standard shift is 8 hours
shift_hours = np.full(N, 8)

# Standard worker output rate (e.g., 250 - 350 units per hour)
std_worker_rate = np.random.normal(300, 20, size=N)

# Machine Efficiency (80% to 100%)
machine_efficiency = np.random.uniform(0.80, 1.0, size=N)

# Calculate Normal Shift Capacity (in 8 hours)
normal_shift_capacity = active_workers * std_worker_rate * shift_hours * machine_efficiency

# Calculate Shortfall
shortfall = target_units - normal_shift_capacity
shortfall = np.maximum(0, shortfall)

# Calculate Required OT Hours per active worker after 8-hour shift
# Formula: Shortfall / (Active Workers * Worker Speed)
required_ot_hours = np.where(
    active_workers > 0, 
    shortfall / (active_workers * std_worker_rate), 
    0
)

# Adding realistic noise/variance to OT hours
required_ot_hours += np.random.normal(0, 0.1, size=N)
required_ot_hours = np.maximum(0, np.round(required_ot_hours, 2))

# Risk Percentage calculation
risk_percentage = np.where(target_units > 0, (shortfall / target_units) * 100, 0)
risk_percentage = np.clip(np.round(risk_percentage, 1), 0, 100)

# Categorizing Risk Level
risk_level = []
for r in risk_percentage:
    if r <= 5:
        risk_level.append("LOW")
    elif r <= 25:
        risk_level.append("MODERATE")
    else:
        risk_level.append("CRITICAL")

# Creating DataFrame
df = pd.DataFrame({
    'total_workers': total_workers,
    'absent_workers': absent_workers,
    'active_workers': active_workers,
    'target_units': target_units,
    'shift_hours': shift_hours,
    'machine_efficiency': np.round(machine_efficiency, 2),
    'normal_capacity': np.round(normal_shift_capacity, 0),
    'shortfall_units': np.round(shortfall, 0),
    'risk_percentage': risk_percentage,
    'risk_level': risk_level,
    'required_ot_hours': required_ot_hours  # Target variable for ML Regression
})

# Save to CSV
csv_filename = "factory_production_20k.csv"
df.to_csv(csv_filename, index=False)
print(f"✅ Success! Dataset saved as '{csv_filename}' with {len(df)} rows.")