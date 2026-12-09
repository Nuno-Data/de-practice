# Consumers and Consumer Groups: Python: preserve order by key

from collections import defaultdict

events = [("A", 1), ("B", 1), ("A", 2)]
lanes = defaultdict(list)
for key, value in events:
    lanes[key].append(value)
print(dict(lanes))

# Output: {'A': [1, 2], 'B': [1]}
