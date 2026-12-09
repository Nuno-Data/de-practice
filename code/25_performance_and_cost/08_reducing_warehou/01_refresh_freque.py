# Reducing Warehouse and Compute Costs: Refresh frequency and cost

scan_gb = 40
price_per_tb = 6.0
for minutes in (5, 60, 1440):
    runs = 30 * 24 * 60 // minutes
    print(minutes, round(runs * scan_gb / 1024 * price_per_tb))

# Output: 5 2025 / 60 169 / 1440 7. A 40 GB query costs about 2,000 dollars a month every 5 minutes, 169 hourly and 7 daily, at an illustrative 6 dollars per TB scanned.
