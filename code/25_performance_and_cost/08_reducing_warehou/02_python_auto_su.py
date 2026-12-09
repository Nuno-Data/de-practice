# Reducing Warehouse and Compute Costs: Python: auto-suspend savings

credit_per_hour = 4
busy_hours = 6
print(24 * credit_per_hour, busy_hours * credit_per_hour, 1 - busy_hours / 24)

# Output: 96 24 0.75. A warehouse busy 6 hours a day that never suspends wastes 75 percent of its credits.
