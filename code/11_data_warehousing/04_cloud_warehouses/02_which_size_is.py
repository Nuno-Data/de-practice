# Cloud Warehouses: Separating Storage and Compute: Which size is worth it?

runs = {1: 16, 2: 8, 4: 5, 8: 4}
print({size: round(size * minutes / 60, 2) for size, minutes in runs.items()})

# Output: {1: 0.27, 2: 0.27, 4: 0.33, 8: 0.53}
