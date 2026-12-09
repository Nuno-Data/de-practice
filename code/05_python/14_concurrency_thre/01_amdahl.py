# Concurrency: Threads, Processes, Async: Amdahl

def speedup(parallel_fraction, workers):
    return round(1 / ((1 - parallel_fraction) + parallel_fraction / workers), 2)

print([speedup(0.8, n) for n in (1, 4, 16, 1000)])

# Output: [1.0, 2.5, 4.0, 4.98]. With 20 percent serial work, the limit is 5.
