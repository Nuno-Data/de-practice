# Object-Oriented Programming: A test double without inheritance

from typing import Protocol

class Writer(Protocol):
    def write(self, rows: list[dict]) -> int: ...

class FlakyWriter:
    def __init__(self, failures):
        self.failures, self.rows = failures, []
    def write(self, rows):
        if self.failures:
            self.failures -= 1
            raise TimeoutError
        self.rows += rows
        return len(rows)

def load(writer: Writer, rows, attempts=3):
    for attempt in range(attempts):
        try:
            return writer.write(rows)
        except TimeoutError:
            if attempt == attempts - 1:
                raise

print(load(FlakyWriter(2), [{"id": 1}]))

# Output: 1. The retry logic is tested without any real service.
