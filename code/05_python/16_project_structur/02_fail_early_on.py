# Project Structure and Packaging: Fail early on bad configuration

from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    batch_size: int

    @classmethod
    def from_mapping(cls, values):
        size = int(values.get("BATCH_SIZE", "100"))
        if size <= 0:
            raise ValueError("BATCH_SIZE must be positive")
        return cls(size)

print(Settings.from_mapping({"BATCH_SIZE": "50"}))

# Output: Settings(batch_size=50)
