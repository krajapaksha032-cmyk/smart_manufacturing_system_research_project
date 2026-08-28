from datetime import date, timedelta

import pandas as pd


def _risk_level(risk_percentage):
    if risk_percentage == 0:
        return "LOW"
    if risk_percentage < 20:
        return "MEDIUM"
    return "HIGH"


def _overtime_hours(shortfall_units, machine_efficiency):
    if shortfall_units > 0:
        return shortfall_units / 350.0
    if machine_efficiency < 0.80:
        return max(0.0, (0.80 - machine_efficiency) * 15.0)
    return 0.0


def build_seven_day_forecast(orders, present_workers_count, machine_efficiency, start_date=None):
    """Build a deterministic seven-day forecast from dated order history.

    Dates with no scheduled orders use the mean daily demand from the source.
    """
    forecast_start = start_date or date.today()
    daily_demand = orders.groupby("order_date")["target_units"].sum()
    demand_baseline = float(daily_demand.mean()) if not daily_demand.empty else 0.0
    active_capacity = present_workers_count * 7 * 300 * machine_efficiency

    rows = []
    for offset in range(7):
        forecast_date = forecast_start + timedelta(days=offset)
        target_units = float(daily_demand.get(forecast_date, demand_baseline))
        shortfall = max(0.0, target_units - active_capacity)
        risk_percentage = (shortfall / target_units * 100) if target_units else 0.0
        rows.append({
            "forecast_date": forecast_date,
            "target_units": round(target_units, 1),
            "active_capacity": round(active_capacity, 1),
            "shortfall_units": round(shortfall, 1),
            "risk_percentage": round(risk_percentage, 2),
            "risk_level": _risk_level(risk_percentage),
            "overtime_hours": round(_overtime_hours(shortfall, machine_efficiency), 2),
            "demand_source": "Scheduled orders" if forecast_date in daily_demand.index else "Historical daily average",
        })

    return pd.DataFrame(rows)