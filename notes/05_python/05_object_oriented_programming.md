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

## Deep Dive

**Objects bundle state with the rules that protect it**

If a piece of data has rules, such as a balance that must not be negative or a connection that must be closed, put the data and the rules together. If there are no rules and no lifecycle, a function and a simple record are clearer. Python does not force classes on you, and a class with only __init__ and one method is usually a function in disguise.

**Composition before inheritance**

Inheritance says that one thing is a kind of another. It couples the child to every detail of the parent. Composition says that one thing uses another through a small interface. A pipeline that has a reader, a transformer and a writer can be reconfigured and tested. A pipeline that inherits from BaseSparkS3RedshiftPipeline cannot. Use inheritance for true specialization with a stable base, and keep the hierarchy flat.

**Protocols: agreement without a family**

Python cares whether an object can do something, not where it comes from. A Protocol writes that expectation down: anything with write(rows) -> int is a Writer. Type checkers can verify it, and test doubles need no parent class. An abstract base class is useful when you also want shared code or want to prevent incomplete subclasses from being created.

**Dependency injection in one sentence**

Pass collaborators in rather than creating them inside. If Pipeline creates its own S3 client, every test needs S3. If it receives an object with write, the test passes a list-backed fake. You do not need a framework for this. Arguments are enough.

**Class attributes and shared state**

An attribute defined in the class body is shared by all instances. A list there is shared, and one object's append appears in all. Define instance state in __init__. Class attributes are good for constants.

**SOLID, translated**

- One reason to change per class: parsing and loading are different reasons
- Add a new source without editing the old ones
- A replacement must honor the expectations of the original
- Small interfaces: a reader should not need a delete method
- Depend on abstractions at important boundaries

These are guidelines for managing change. Applying all of them to a 60-line script makes it worse. The signal that you need them is that a change in one place repeatedly breaks another.

**Properties and invariants**

A property can validate on assignment, so an invalid object cannot exist. Better still, make the object immutable and validate at creation. Immutable objects can be shared between threads and used as keys, and there is only one place where they can be wrong.

**Special methods**

__repr__ helps debugging and should be unambiguous. __eq__ defines equality, and if you define it you must think about __hash__. __enter__ and __exit__ manage resources. __iter__ makes your object work in loops. Implement them to make objects behave naturally, not to be clever.

**Patterns that really occur in pipelines**

| Pattern | Use |
|---|---|
| Strategy | Different load types behind one interface |
| Factory | Create a reader from configuration |
| Adapter | Make a vendor client fit your interface |
| Template method | Fixed steps with variable parts |
| Repository | Hide storage details |

Name a pattern only if it helps the reader.

**What to avoid**

God classes that know everything, deep inheritance, getters and setters for every field, mutable globals disguised as singletons, and abstract layers with a single implementation and no test need. Every abstraction has a cost: one more jump for the reader.

**A test double without inheritance**

```python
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
```

**Output:** 1. The retry logic is tested without any real service.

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

## Interview Answers in Depth

**When do you use a class instead of functions?**

**Strong answer:** When state and behavior belong together, when several implementations share an interface, or when a resource has a lifecycle. For stateless transformations I use functions. I prefer composition and small protocols, so that parts can be replaced in tests.

**Trap:** reciting the four pillars without judgment.

**Composition versus inheritance, with a data example?**

**Strong answer:** Different sources should not be a tree of subclasses that also decide how to write. I compose a pipeline from a reader, a transform and a writer. Adding a new source means one new reader. With inheritance, combinations of sources and targets multiply classes.

**What is a Protocol?**

**Strong answer:** A structural interface: any object with the required methods satisfies it, without inheriting. It documents the expectation, is checked statically, and makes fakes simple.

## Links

- Type Hints, Dataclasses and Pydantic
- Pipeline Design Patterns
