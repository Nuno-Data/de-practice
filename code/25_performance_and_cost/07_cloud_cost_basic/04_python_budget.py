# Cloud Cost Basics and FinOps: Python: budget alert thresholds

budget = 20_000
spent, day, days = 13_500, 18, 30
forecast = spent / day * days
print(round(forecast), [p for p in (50, 80, 100) if forecast >= budget * p / 100])

# Output: 22500 [50, 80, 100]. The forecast already passes 100 percent with 12 days left: act now, not at month end.
