# Memory Management and Tuning: Memory per task

def memory_per_task(heap_gb, cores, reserved_gb=0.3, fraction=0.6):
    return round((heap_gb - reserved_gb) * fraction / cores, 2)

print(memory_per_task(16, 8), memory_per_task(16, 4))

# Output: about 1.18 GB with 8 cores, and 2.35 GB with 4. This is a rough share, not a hard limit.
