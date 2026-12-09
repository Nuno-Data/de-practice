# Pipeline Performance and Parallelism: Rate limit as the real ceiling

import math

calls, per_second_limit, threads, call_seconds = 36_000, 20, 50, 0.5
by_threads = calls * call_seconds / threads
by_limit = calls / per_second_limit
print(round(by_threads), round(by_limit), math.ceil(per_second_limit * call_seconds))

# Output: 360 1800 10. Fifty threads could finish in 6 minutes, but the limit of 20 calls per second makes it 30 minutes; 10 threads already reach the limit.
