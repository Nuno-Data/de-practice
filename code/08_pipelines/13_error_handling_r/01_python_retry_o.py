# Error Handling, Retries and Dead Letters: Python: retry only temporary failures

import random, time

class TemporaryError(Exception):
    pass

def retry(operation, attempts=3, sleep=time.sleep):
    for attempt in range(attempts):
        try:
            return operation()
        except TemporaryError:
            if attempt == attempts - 1:
                raise
            sleep(random.uniform(0, min(30, 2 ** attempt)))

calls = 0
def unstable():
    global calls
    calls += 1
    if calls < 3:
        raise TemporaryError
    return "ok"

print(retry(unstable, sleep=lambda seconds: None), calls)

# Output: ok 3
