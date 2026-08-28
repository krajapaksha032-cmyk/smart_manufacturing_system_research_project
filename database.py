import math

class AdaptiveRiskPredictorEngine:
    def __init__(self, target_output, total_workers, absent_workers, shift_hours=8, std_worker_rate=300):
        self.target_output = target_output
        self.total_workers = total_workers
        self.absent_workers = absent_workers
        self.active_workers = max(0, total_workers - absent_workers)
        self.shift_hours = shift_hours
        self.std_worker_rate = std_worker_rate

    # Component 2 Core Logic: Risk Prediction & Dynamic Overtime (OT) Engine
    def predict_production_risk(self, machine_efficiency=0.95):
        # 1. Real Active Capacity Calculation
        normal_capacity = (self.active_workers * self.std_worker_rate * self.shift_hours) * machine_efficiency
        shortfall = self.target_output - normal_capacity
        
        # 2. Dynamic Risk Percentage Calculation
        if self.target_output > 0:
            risk_percentage = (shortfall / self.target_output) * 100
        else:
            risk_percentage = 0
            
        risk_percentage = max(0, round(risk_percentage, 1))

        # 3. Dynamic Overtime (OT) Hours Required per Active Worker
        if shortfall > 0 and self.active_workers > 0:
            ot_hours_required = shortfall / (self.active_workers * self.std_worker_rate)
        else:
            ot_hours_required = 0.0

        # 4. Risk Level Categorization & Action Plan
        if shortfall <= 0:
            risk_level = "LOW RISK 🟢"
            status_color = "success"
            action_plan = "Production is on schedule. No intervention required."
        elif risk_percentage <= 20:
            risk_level = "MODERATE RISK 🟡"
            status_color = "warning"
            action_plan = f"Shortfall detected. Allocate {round(ot_hours_required, 2)} hrs of Overtime (OT) to active workers."
        else:
            risk_level = "CRITICAL RISK 🔴"
            status_color = "error"
            action_plan = f"High capacity loss! OT ({round(ot_hours_required, 2)} hrs) + Shift re-allocation from lower priority lines needed!"

        return {
            "active_workers": self.active_workers,
            "normal_capacity": round(normal_capacity),
            "shortfall": max(0, round(shortfall)),
            "risk_percentage": risk_percentage,
            "risk_level": risk_level,
            "status_color": status_color,
            "ot_hours_required": round(ot_hours_required, 2),
            "action_plan": action_plan
        }