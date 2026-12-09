# Memory Management and Tuning: Estimate container memory

heap_mb = 8192
overhead_mb = max(384, int(heap_mb * 0.10))
print(heap_mb + overhead_mb)

# Output: 9011 MB. Defaults vary by workload and Spark version, and Python may need more.
