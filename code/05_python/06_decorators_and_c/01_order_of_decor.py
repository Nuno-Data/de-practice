# Decorators and Context Managers: Order of decorators

from functools import wraps

log = []
def tag(name):
    def decorate(f):
        @wraps(f)
        def wrapper(*a, **k):
            log.append(f"{name} start")
            try:
                return f(*a, **k)
            finally:
                log.append(f"{name} end")
        return wrapper
    return decorate

@tag("outer")
@tag("inner")
def work():
    log.append("work")

work()
print(log, work.__name__)

# Output: outer start, inner start, work, inner end, outer end, and the name is still work.
