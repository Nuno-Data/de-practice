# Pipeline Design Patterns: Full refresh or incremental: calculate

def daily_cost(full_gb, change_gb, price, incremental_fixed):
    return round(full_gb * price, 2), round(change_gb * price + incremental_fixed, 2)

print(daily_cost(20, 1, 0.02, 1.0), daily_cost(5000, 50, 0.02, 1.0))

# Output: (0.4, 1.02) and (100.0, 2.0). With invented prices, small data is cheaper to rebuild, and large data is not.
