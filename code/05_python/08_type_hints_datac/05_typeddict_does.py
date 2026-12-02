# Type Hints, Dataclasses and Pydantic: TypedDict does not validate at runtime

from typing import TypedDict

class Row(TypedDict):
    id: int

row: Row = {"id": "not an integer"}
print(type(row["id"]).__name__)

# Output: str. A type checker should report the mistake.
