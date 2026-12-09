# Data Profiling: Join match rate reveals a format problem

customers = {"00123", "00456", "00789"}
orders = ["123", "456", "00789", "999"]
raw = sum(o in customers for o in orders) / len(orders)
fixed = sum(o.zfill(5) in customers for o in orders) / len(orders)
print(raw, fixed)

# Output: 0.25 0.75. Leading zeros were lost, and one order still has an unknown customer.
