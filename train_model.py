import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score
import joblib

print("⏳ Loading dataset and training model...")

# Load dataset
df = pd.read_csv("factory_production_20k.csv")

# Features (Input variables)
X = df[['active_workers', 'target_units', 'machine_efficiency', 'shortfall_units', 'risk_percentage']]


y = df['shortfall_units'] * 0.05 

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Random Forest Model Training
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Accuracy (R² Score) 
y_pred = model.predict(X_test)
r2 = r2_score(y_test, y_pred)

print(f"✅ Model Training Complete! R² Score (Accuracy): {r2:.4f}")

# Save Model
joblib.dump(model, "risk_model.pkl")
print("💾 Model saved successfully as 'risk_model.pkl'")