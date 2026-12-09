# Decorators and Context Managers: Decorator with arguments

from functools import wraps

def retry(attempts, errors):
    def decorate(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            for attempt in range(attempts):
                try:
                    return function(*args, **kwargs)
                except errors:
                    if attempt == attempts - 1:
                        raise
        return wrapper
    return decorate

calls = 0
@retry(3, (TimeoutError,))
def fetch():
    global calls
    calls += 1
    if calls < 3:
        raise TimeoutError
    return "ok"

print(fetch(), calls)

# Output: ok 3. Add backoff and jitter for real services.
