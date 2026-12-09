# ACID, Snapshots and Time Travel: Retained storage

def retained_tb(table_tb, rewritten_share, days):
    return round(table_tb * rewritten_share * days, 1)

print(retained_tb(2, 0.10, 30), retained_tb(2, 0.10, 7))

# Output: 6.0 1.4
