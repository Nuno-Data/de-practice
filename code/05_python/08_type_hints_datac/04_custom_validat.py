# Type Hints, Dataclasses and Pydantic: Custom validation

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

# Output: ana@example.com
