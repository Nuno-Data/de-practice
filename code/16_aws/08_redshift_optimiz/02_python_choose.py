# Redshift Optimization and Cost: Python: choose join movement (illustrative)

large_gb, small_gb, nodes = 1000, 0.2, 8
broadcast, redistribute = small_gb * nodes, large_gb + small_gb
print(broadcast, redistribute, "broadcast" if broadcast < redistribute else "redistribute")

# Output: 1.6 1000.2 broadcast
