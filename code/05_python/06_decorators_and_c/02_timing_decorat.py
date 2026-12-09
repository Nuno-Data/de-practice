# Decorators and Context Managers: Timing decorator

from functools import wraps
from time import perf_counter

def timed(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        start = perf_counter()
        try:
            return function(*args, **kwargs)
        finally:
            print(function.__name__, perf_counter() - start >= 0)
    return wrapper

@timed
def total(values):
    return sum(values)

print(total([1, 2, 3]))

# Output: total True, then 6
