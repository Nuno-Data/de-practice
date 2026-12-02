# Concurrency: Threads, Processes, Async: Threads for waiting

from concurrent.futures import ThreadPoolExecutor
from time import sleep

def fetch(number):
    sleep(0.01)
    return number * 10

with ThreadPoolExecutor(max_workers=3) as pool:
    print(list(pool.map(fetch, [1, 2, 3])))

# Output: [10, 20, 30]
