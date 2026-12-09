# Type Hints, Dataclasses and Pydantic

## Summary

Type hints document expectations for people and tools. **Dataclasses** define data containers, while **Pydantic** validates and converts runtime input.

## Key Concepts

| Tool | Runtime validation | Good for |
|---|---|---|
| Type hints | No | Static checking and documentation |
| TypedDict | No | Typed dictionary shape |
| dataclass | Not by default | Internal objects |
| Pydantic | Yes | External data and configuration |

- Use str | None for an optional value
- Protocol describes behavior
- Strict validation avoids unwanted conversion

## Deep Dive

**Three levels of trust**

Type hints help people and tools before running. Dataclasses give structure while running, without checking. Pydantic checks at run time. Choose by how much you trust the data: values from your own code need structure, and values from outside need validation.

**Hints are not enforced**

def f(x: int) accepts a string at run time. The benefit comes from a type checker in your editor and CI. It finds forgotten None cases, wrong argument orders and changed return types across a large codebase, without running it. A hint that is never checked becomes a lie over time, like an old comment.

**The most valuable hint is None**

str | None tells every caller that the value can be missing. Most production AttributeErrors are a None nobody expected. A checker that forces you to handle it removes a whole class of errors.

**Any spreads**

A value of type Any turns checking off for whatever it touches. Data from JSON, pandas and untyped libraries arrives as Any. Convert it at the boundary into a typed object, and the inside of your program becomes checkable.

**Dataclasses in practice**

They generate __init__, __repr__ and equality. frozen=True prevents reassignment, but a list inside can still change. field(default_factory=list) avoids the shared mutable default. slots=True reduces memory and prevents accidental attributes. __post_init__ can check rules, but it does not convert types.

**Pydantic parses, not only validates**

By default it converts: "1" becomes 1 for an int field. That is convenient for configuration and CSV, and risky for data contracts, because it can hide a producer's error. Strict mode refuses conversions. Decide per boundary. The idea, parse rather than validate, means that after the boundary the rest of the code receives a type that cannot be invalid, so it never needs to check again.

**Constraints close to the data**

Ranges, patterns, allowed values and cross-field rules, such as end after start, belong in the model. Give errors that say which field and why. Collect all the errors of a record, not just the first, so producers can fix them in one round.

**Unknown fields: ignore, keep or forbid?**

For an external API that may add fields, ignoring is robust, but you will not notice changes. Forbidding detects drift, and breaks on harmless additions. A balanced choice: ignore in processing, keep the raw payload, and count unknown fields.

**Performance**

Validating one object takes microseconds. For a hundred million rows, per-row models are too slow. Use columnar validation: schemas in Arrow or Polars, SQL checks, or data-quality tools. Use Pydantic for configuration, API payloads and messages at moderate volume. Knowing this boundary shows experience.

**Versioned models**

Keep a model per event version and functions that upgrade to the newest. Use a discriminator, such as the version field, so that the right model is chosen. Do not make every field optional to accept all versions, because then nothing is guaranteed.

**Configuration as a model**

Load environment variables into one settings object at start. Missing or invalid values fail immediately with a clear message, instead of after 40 minutes. Mark secrets with a type that hides itself when printed.

**Serialization boundaries**

Dates, decimals and enums need rules when becoming JSON. A Decimal written as a float loses exactness. Define formats once, in the model, and test a round trip: object to JSON and back must be equal.

**Parse once, then trust**

```python
from datetime import date
from pydantic import BaseModel, Field, ValidationError, model_validator

class Booking(BaseModel):
    start: date
    end: date
    guests: int = Field(ge=1)

    @model_validator(mode="after")
    def check_dates(self):
        if self.end <= self.start:
            raise ValueError("end must be after start")
        return self

print(Booking(start="2026-01-01", end="2026-01-03", guests="2").guests + 1)
try:
    Booking(start="2026-01-05", end="2026-01-03", guests=2)
except ValidationError as error:
    print(error.errors()[0]["msg"])
```

**Output:** 3, then Value error, end must be after start

## Examples

**Dataclass with a rule**

```python
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Order:
    order_id: int
    total: float
    tags: list[str] = field(default_factory=list)

    def __post_init__(self):
        if self.total < 0:
            raise ValueError("total cannot be negative")

print(Order(1, 20.0))
```

**Output:** Order(order_id=1, total=20.0, tags=[]). Frozen prevents field reassignment, but the list itself can still change.

**Pydantic validation**

```python
from pydantic import BaseModel, ConfigDict, Field, ValidationError

class Order(BaseModel):
    model_config = ConfigDict(extra="forbid")
    order_id: int
    total: float = Field(ge=0)

print(Order.model_validate({"order_id": "1", "total": "20.5"}))
try:
    Order.model_validate({"order_id": 2, "total": -1, "unknown": "x"})
except ValidationError as error:
    print(sorted(item["type"] for item in error.errors()))
```

**Output:** order_id=1 total=20.5, then errors for an extra field and an invalid minimum

**Strict validation**

```python
from pydantic import BaseModel, ConfigDict, ValidationError

class StrictOrder(BaseModel):
    model_config = ConfigDict(strict=True)
    order_id: int

try:
    StrictOrder(order_id="1")
except ValidationError as error:
    print(error.errors()[0]["type"])
```

**Output:** int_type

**Custom validation**

```python
from pydantic import BaseModel, field_validator

class Customer(BaseModel):
    email: str

    @field_validator("email")
    @classmethod
    def normalize(cls, value):
        value = value.strip().lower()
        if "@" not in value:
            raise ValueError("invalid email")
        return value

print(Customer(email=" ANA@example.com ").email)
```

**Output:** ana@example.com

**TypedDict does not validate at runtime**

```python
from typing import TypedDict

class Row(TypedDict):
    id: int

row: Row = {"id": "not an integer"}
print(type(row["id"]).__name__)
```

**Output:** str. A type checker should report the mistake.

## Common Pitfalls

- Assuming type hints enforce values
- Using Any everywhere
- Accepting conversion where strict data is needed
- Validating every internal object repeatedly

## Interview Questions

**1. Dataclass or Pydantic?**

Use dataclasses for trusted internal data and Pydantic at validated boundaries.

**2. Are type hints enforced?**

Not by Python itself in normal execution.

**3. Why forbid extra fields?**

To detect unexpected schema changes when the contract requires it.

## Interview Answers in Depth

**Do type hints make Python faster or safer?**

**Strong answer:** Not faster by themselves in standard Python. Safer if checked in CI: they reveal None cases, wrong calls and refactoring mistakes. They do not validate external data at run time, so I combine them with parsing at the boundaries.

**Trap:** believing that hints are enforced.

**Dataclass or Pydantic?**

**Strong answer:** Dataclass for internal, trusted objects, because it is light. Pydantic for configuration, API and message boundaries, where conversion and validation matter. For millions of rows I validate in columns instead.

**How do you validate incoming JSON events?**

**Strong answer:** I parse into a versioned model, with strictness chosen per field, collect all errors, quarantine invalid events with reasons, keep the raw payload, count unknown fields, and stop if the failure rate passes a limit.

## Links

- Schema Validation and Data Contracts
- Working with APIs
