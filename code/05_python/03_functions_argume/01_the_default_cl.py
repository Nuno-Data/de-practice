# Functions, Arguments and Scope: The default clock bug

import time

def stamp_bad(when=time.perf_counter()):
    return when

def stamp_good(when=None):
    return time.perf_counter() if when is None else when

first, time_bad = stamp_good(), stamp_bad()
time.sleep(0.01)
print(stamp_bad() == time_bad, stamp_good() > first)

# Output: True True. The bad default never moves.
