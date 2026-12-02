# Distributed Systems Basics: Python: retry with exponential backoff and jitter

import random, time

def retry(operation, attempts=4, base=0.01):
    for attempt in range(attempts):
        try:
            return operation()
        except TimeoutError:
            if attempt == attempts - 1:
                raise
            time.sleep(random.uniform(0, base * 2 ** attempt))

calls = 0
def unstable():
    global calls
    calls += 1
    if calls < 3:
        raise TimeoutError
    return "ok"

print(retry(unstable), calls)

# Output: ok 3
