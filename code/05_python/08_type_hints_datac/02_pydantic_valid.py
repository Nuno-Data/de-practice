# Type Hints, Dataclasses and Pydantic: Pydantic validation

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

# Output: order_id=1 total=20.5, then errors for an extra field and an invalid minimum
