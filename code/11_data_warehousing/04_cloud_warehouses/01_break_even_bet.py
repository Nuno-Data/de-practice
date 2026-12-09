# Cloud Warehouses: Separating Storage and Compute: Break-even between two price models

price_per_tib, capacity = 6, 2000
choice = ["on demand" if t * price_per_tib < capacity else "capacity" for t in (100, 400)]
print(round(capacity / price_per_tib), choice)

# Output: 333 ['on demand', 'capacity']
