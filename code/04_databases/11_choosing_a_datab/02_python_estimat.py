# Choosing a Database: Python: estimate storage

rows_per_day, bytes_per_row, days, copies = 2_000_000, 500, 365, 2
total_gb = rows_per_day * bytes_per_row * days * copies / 1_000_000_000
print(total_gb)

# Output: 730.0 GB before indexes, compression and other overhead
