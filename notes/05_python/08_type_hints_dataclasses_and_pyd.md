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

## Links

- Schema Validation and Data Contracts
- Working with APIs
