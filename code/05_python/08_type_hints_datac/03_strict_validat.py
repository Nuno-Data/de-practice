# Type Hints, Dataclasses and Pydantic: Strict validation

from pydantic import BaseModel, ConfigDict, ValidationError

class StrictOrder(BaseModel):
    model_config = ConfigDict(strict=True)
    order_id: int

try:
    StrictOrder(order_id="1")
except ValidationError as error:
    print(error.errors()[0]["type"])

# Output: int_type
