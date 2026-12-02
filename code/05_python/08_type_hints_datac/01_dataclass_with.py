# Type Hints, Dataclasses and Pydantic: Dataclass with a rule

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

# Output: Order(order_id=1, total=20.0, tags=[]). Frozen prevents field reassignment, but the list itself can still change.
