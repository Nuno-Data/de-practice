# Concurrency: Threads, Processes, Async: Use a bounded queue for backpressure

from queue import Queue
from threading import Thread

queue, results = Queue(maxsize=2), []
def worker():
    while (item := queue.get()) is not None:
        results.append(item * 2)

thread = Thread(target=worker)
thread.start()
for item in [1, 2, 3, None]:
    queue.put(item)
thread.join()
print(results)

# Output: [2, 4, 6]
