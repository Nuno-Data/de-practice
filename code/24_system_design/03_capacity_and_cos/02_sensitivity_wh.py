# Capacity and Cost Estimation: Sensitivity: which assumption matters

def scan_cost(tb_scanned_per_query, queries_per_day, usd_per_tb=6.0):
    return round(tb_scanned_per_query * queries_per_day * 30 * usd_per_tb)

base = scan_cost(0.5, 200)
partitioned = scan_cost(0.02, 200)
print(base, partitioned)

# Output: 18000 720. Illustrative on-demand price: pruning partitions so each query scans 20 GB instead of 500 GB changes monthly cost by 25 times, far more than any storage decision.
