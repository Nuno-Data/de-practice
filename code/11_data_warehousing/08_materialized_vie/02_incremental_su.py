# Materialized Views and Caching: Incremental sum, and why MIN is different

rows, total, low = [10, 4, 7], 21, 4
removed = 4
rows.remove(removed)
total -= removed
print(total == sum(rows), low == min(rows), min(rows))

# Output: True False 7. The sum can be adjusted, the minimum needs a rescan.
