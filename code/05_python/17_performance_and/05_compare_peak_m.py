# Performance and Memory Profiling: Compare peak memory

import tracemalloc

def peak(function):
    tracemalloc.start()
    function()
    result = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return result

list_peak = peak(lambda: sum([n for n in range(100_000)]))
generator_peak = peak(lambda: sum(n for n in range(100_000)))
print(generator_peak < list_peak)

# Output: True
