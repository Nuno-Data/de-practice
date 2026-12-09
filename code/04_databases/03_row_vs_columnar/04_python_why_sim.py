# Row vs Columnar Storage: Python: why similar values compress

import zlib

cities = ["Porto", "Lisbon", "Faro", "Braga"] * 500
sorted_bytes = ",".join(sorted(cities)).encode()
mixed_bytes = ",".join(cities[i * 7 % len(cities)] for i in range(len(cities))).encode()
print(len(sorted_bytes) == len(mixed_bytes))
print(len(zlib.compress(sorted_bytes)) < len(sorted_bytes))

# Output: True, then True
