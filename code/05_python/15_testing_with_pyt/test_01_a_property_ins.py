# Testing with pytest: A property instead of examples

import random

def allocate(total, weights):
    base = [total * w // sum(weights) for w in weights]
    for i in range(total - sum(base)):
        base[i % len(base)] += 1
    return base

def test_allocation_always_adds_up():
    rng = random.Random(7)
    for _ in range(500):
        weights = [rng.randint(1, 9) for _ in range(rng.randint(1, 6))]
        total = rng.randint(0, 10_000)
        parts = allocate(total, weights)
        assert sum(parts) == total
        assert all(p >= 0 for p in parts)

# Result: 1 passed, covering 500 generated cases
