# Schema Validation and Data Contracts: Python: validate records with Pydantic

from pydantic import BaseModel, Field, ValidationError

class Order(BaseModel):
    order_id: int
    amount: float = Field(ge=0)
    currency: str = Field(pattern="^[A-Z]{3}$")

good, bad = [], []
for raw in [{"order_id": "7", "amount": 10, "currency": "EUR"}, {"order_id": 8, "amount": -1, "currency": "eur"}]:
    try:
        good.append(Order(**raw))
    except ValidationError as e:
        bad.append(len(e.errors()))
print(len(good), bad)

# Output: 1 [2]. The string "7" was converted, the second record has two errors.
