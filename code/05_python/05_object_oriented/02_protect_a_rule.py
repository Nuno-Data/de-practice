# Object-Oriented Programming: Protect a rule with a property

class Batch:
    def __init__(self, size):
        self.size = size

    @property
    def size(self):
        return self._size

    @size.setter
    def size(self, value):
        if value <= 0:
            raise ValueError("size must be positive")
        self._size = value

try:
    Batch(0)
except ValueError as error:
    print(error)

# Output: size must be positive
