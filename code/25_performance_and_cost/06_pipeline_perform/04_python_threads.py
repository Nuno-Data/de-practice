# Pipeline Performance and Parallelism: Python: threads for I/O-bound calls

import time
from concurrent.futures import ThreadPoolExecutor

def call(i):
    time.sleep(0.2)
    return i

t = time.perf_counter()
with ThreadPoolExecutor(max_workers=10) as ex:
    out = list(ex.map(call, range(20)))
print(len(out), round(time.perf_counter() - t, 1))

# Output: 20 0.4. Twenty calls of 0.2 seconds would take 4 seconds one by one; ten threads finish in about 0.4 seconds. Respect the API rate limit.
