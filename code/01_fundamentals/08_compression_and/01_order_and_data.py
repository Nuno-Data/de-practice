# Compression and Serialization: Order, and data that cannot be compressed

import gzip, os, random

random.seed(3)
values = [random.choice(["Porto", "Lisbon", "Faro", "Braga"]) for _ in range(50_000)]
mixed = gzip.compress("\n".join(values).encode())
ordered = gzip.compress("\n".join(sorted(values)).encode())
noise = os.urandom(100_000)
print(len(ordered) < len(mixed) / 10, len(gzip.compress(noise)) > len(noise))

# Output: True True. Sorting makes it over 10 times smaller, and random bytes become slightly larger.
