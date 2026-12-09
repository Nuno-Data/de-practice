# Continuous Delivery and Deployment: Python: feature flag for a new calculation

flags = {"new_revenue_logic": False}

def revenue(total, tax):
    return round(total / (1 + tax), 2) if flags["new_revenue_logic"] else total

print(revenue(123.0, 0.23))
flags["new_revenue_logic"] = True
print(revenue(123.0, 0.23))

# Output: 123.0 then 100.0. The code is deployed before the logic is switched on.
