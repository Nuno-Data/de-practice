# Comprehensions, Iterators and Generators: Lost rows and bounded memory

import heapq

rows = (n for n in range(5))
print(sum(1 for _ in rows), list(rows))
print(heapq.nlargest(3, (n * 37 % 101 for n in range(1000))))

# Output: 5 [] because the first pass consumed everything, then [100, 100, 100]
