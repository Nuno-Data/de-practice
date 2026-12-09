# Performance and Memory Profiling: Profile functions

import cProfile, io, pstats

def work():
    return sum(n * n for n in range(1000))

profiler = cProfile.Profile()
profiler.enable()
work()
profiler.disable()
stream = io.StringIO()
pstats.Stats(profiler, stream=stream).sort_stats("cumulative").print_stats(10)
print("work" in stream.getvalue())

# Output: True
