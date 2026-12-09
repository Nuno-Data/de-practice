# Keys: Primary, Foreign, Natural, Surrogate: Estimate collision risk

def collision_probability(keys, bits):
    import math
    return -math.expm1(-keys * (keys - 1) / 2 / 2 ** bits)

print(f"{collision_probability(100_000_000, 64):.5f}")
print(f"{collision_probability(5_000_000_000, 64):.2f}")
print(collision_probability(1_000_000_000, 128) < 1e-18)

# Output: 0.00027, then 0.49, then True
