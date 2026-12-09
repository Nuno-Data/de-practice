# Type Hints, Dataclasses and Pydantic: Parse once, then trust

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

# Output: 3, then Value error, end must be after start
