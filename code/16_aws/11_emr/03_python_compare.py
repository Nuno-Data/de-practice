# EMR: Python: compare Spot retry cost (illustrative)

on_demand, spot, repeated_fraction = 100, 35, 0.25
print(on_demand, spot * (1 + repeated_fraction))

# Output: 100 43.75 with invented values
