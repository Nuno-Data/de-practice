# Cloud Warehouses: Separating Storage and Compute: Python: compare compute designs

hourly_rate = 4
always_on = 24 * 30 * hourly_rate
scheduled = 8 * 22 * hourly_rate
print(always_on, scheduled, round(1 - scheduled / always_on, 2))

# Output: 2880 704 0.76 with an illustrative rate
