# BigQuery Optimization and Cost: Python: compare partition pruning

full_days, selected_days, gb_per_day = 365, 7, 10
print(full_days * gb_per_day, selected_days * gb_per_day)

# Output: 3650 70 GB
