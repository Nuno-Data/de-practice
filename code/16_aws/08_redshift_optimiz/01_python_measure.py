# Redshift Optimization and Cost: Python: measure distribution skew

rows = [100, 110, 90, 700]
print(round(max(rows) / (sum(rows) / len(rows)), 2))

# Output: 2.8
