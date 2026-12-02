# Decorators and Context Managers: Context manager with cleanup

from contextlib import contextmanager

@contextmanager
def stage(name):
    print("start", name)
    try:
        yield
    finally:
        print("end", name)

try:
    with stage("load"):
        raise ValueError("bad row")
except ValueError as error:
    print(error)

# Output: start load, end load, bad row
