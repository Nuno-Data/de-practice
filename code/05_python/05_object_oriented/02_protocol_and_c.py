# Object-Oriented Programming: Protocol and composition

from typing import Protocol

class Writer(Protocol):
    def write(self, rows: list[dict]) -> int: ...

class MemoryWriter:
    def __init__(self):
        self.rows = []

    def write(self, rows):
        self.rows.extend(rows)
        return len(rows)

class Pipeline:
    def __init__(self, writer: Writer):
        self.writer = writer

    def run(self, rows):
        return self.writer.write([row for row in rows if row["total"] > 0])

writer = MemoryWriter()
print(Pipeline(writer).run([{"total": 20}, {"total": -1}]), writer.rows)

# Output: 1 [{'total': 20}]
