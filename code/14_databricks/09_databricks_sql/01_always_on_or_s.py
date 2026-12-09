# Databricks SQL: Always on or serverless

def daily(units_per_hour, price, hours):
    return round(units_per_hour * price * hours, 2)

print(daily(12, 0.55, 10), daily(12, 0.70, 3.5))

# Output: 66.0 29.4. An illustrative pro warehouse for 10 hours, and a dearer serverless price for the 3.5 hours used.
