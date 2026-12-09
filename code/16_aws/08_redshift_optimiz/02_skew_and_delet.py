# Redshift Optimization and Cost: Skew and deleted rows

slices = [10] * 15 + [80]
ideal = sum(slices) / len(slices)
deleted_share = 0.6
print(round(max(slices) / ideal, 1), round(1 / (1 - deleted_share), 1))

# Output: 5.6 2.5. The slowest slice against the average, and how much more is read with 60 percent deleted rows.
