# Partitioning and Clustering: How partition size decides

def advice(table_gb, days):
    size_mb = table_gb * 1000 / days
    unit = "day" if size_mb >= 1000 else "month" if size_mb * 30 >= 1000 else "cluster only"
    return round(size_mb, 1), unit

print(advice(2000, 1095), advice(150, 1095), advice(5, 1095))

# Output: (1826.5, 'day') (137.0, 'month') (4.6, 'cluster only')
