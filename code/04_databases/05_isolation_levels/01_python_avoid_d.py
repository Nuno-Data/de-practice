# Isolation Levels and Locking: Python: avoid deadlock with consistent lock order

from threading import Lock

locks = {1: Lock(), 2: Lock()}
def transfer(source, target):
    first, second = sorted([source, target])
    with locks[first]:
        with locks[second]:
            return f"{source} to {target}"
print(transfer(2, 1))

# Output: 2 to 1
