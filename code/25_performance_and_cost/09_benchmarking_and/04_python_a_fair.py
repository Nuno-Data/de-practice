# Benchmarking and Load Testing: Python: a fair micro-benchmark

import timeit

data = list(range(10000))
as_set = set(data)
t_list = min(timeit.repeat(lambda: 9999 in data, number=200, repeat=5))
t_set = min(timeit.repeat(lambda: 9999 in as_set, number=200, repeat=5))
print(t_list > 50 * t_set)

# Output: True. Several repeats and the minimum time reduce noise; a set lookup is far faster than a list scan.
