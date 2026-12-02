# Data Types and Data Structures: Count and group

from collections import Counter, defaultdict

events = [("Ana", 10), ("Rui", 20), ("Ana", 30)]
groups = defaultdict(list)
for name, amount in events:
    groups[name].append(amount)
print(dict(groups))
print(Counter(name for name, amount in events))

# Output: Ana has [10, 30] and Rui has [20]. The counts are 2 and 1.
