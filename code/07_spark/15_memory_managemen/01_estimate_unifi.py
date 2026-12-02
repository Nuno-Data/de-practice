# Memory Management and Tuning: Estimate unified memory

heap_mb, reserved_mb, fraction = 8192, 300, 0.6
print(round((heap_mb - reserved_mb) * fraction))

# Output: 4735 MB with these example settings. Execution and storage share it.
