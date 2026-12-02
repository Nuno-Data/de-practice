# Concurrency: Threads, Processes, Async: Protect shared state

from concurrent.futures import ThreadPoolExecutor
from threading import Lock

total, lock = 0, Lock()
def add(value):
    global total
    with lock:
        total += value

with ThreadPoolExecutor() as pool:
    list(pool.map(add, range(101)))
print(total)

# Output: 5050
