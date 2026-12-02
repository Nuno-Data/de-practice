# Performance and Memory Profiling: Time code

from timeit import timeit

seconds = timeit("sum(range(100))", number=1000)
print(seconds > 0)

# Output: True
