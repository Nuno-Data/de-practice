# Object-Oriented Programming

## Summary

Object-oriented programming groups **state and behavior**. In data pipelines, use classes when an object has meaningful state or several implementations share an interface.

## Key Concepts

| Concept | Meaning |
|---|---|
| Class and object | Definition and instance |
| Encapsulation | Keeps details behind an interface |
| Inheritance | Extends another class |
| Composition | Uses other objects |
| Polymorphism | Different objects support the same operation |
| Protocol | Structural interface |

- Prefer composition when inheritance would create a fragile hierarchy
- An abstract base class can require methods

## AWS and GCP

| Interface | AWS implementation | GCP implementation |
|---|---|---|
| Object store | S3 client | Cloud Storage client |
| Warehouse | Redshift client | BigQuery client |
| Messages | SQS or Kinesis client | Pub/Sub client |

## Examples

**Protocol and composition**

```python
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
```

**Output:** 1 [{'total': 20}]

**Protect a rule with a property**

```python
class Batch:
    def __init__(self, size):
        self.size = size

    @property
    def size(self):
        return self._size

    @size.setter
    def size(self, value):
        if value <= 0:
            raise ValueError("size must be positive")
        self._size = value

try:
    Batch(0)
except ValueError as error:
    print(error)
```

**Output:** size must be positive

**Alternative constructor**

```python
class Connection:
    def __init__(self, host, port):
        self.host, self.port = host, port

    @classmethod
    def from_text(cls, text):
        host, port = text.rsplit(":", 1)
        return cls(host, int(port))

connection = Connection.from_text("localhost:5432")
print(connection.host, connection.port)
```

**Output:** localhost 5432

## Common Pitfalls

- Making a class when a function is enough
- Using deep inheritance trees
- Sharing mutable class attributes by accident
- Mixing storage, business rules and orchestration in one class

## Interview Questions

**1. Inheritance or composition?**

Inheritance models specialization. Composition assembles behavior and is often more flexible.

**2. What is polymorphism?**

Using different objects through the same interface.

**3. What is a Protocol?**

A structural type that describes required behavior.

## Links

- Type Hints, Dataclasses and Pydantic
- Pipeline Design Patterns
