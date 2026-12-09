# Reducing Warehouse and Compute Costs: Python: spot savings with retries

on_demand = 100.0
spot_discount = 0.65
rerun_share = 0.10
spot_cost = on_demand * (1 - spot_discount) * (1 + rerun_share)
print(round(spot_cost, 1))

# Output: 38.5. Even with 10 percent of work rerun after interruptions, spot costs about 39 instead of 100. Illustrative discount.
